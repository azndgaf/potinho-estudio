"""Da Vinci · imagens. Usa o lote gerado com o dono (Gemini) e completa o que faltar com acervo de domínio público.

Mistura combinada (07/12/2026): ~5 cenas por vídeo vêm do Gemini e ~3 do acervo (cenas marcadas com "fonte": "acervo"
no roteiro), para caber no limite diário de imagens do Gemini sem gastar nada."""
import json, os, shutil, subprocess
from pathlib import Path
from PIL import Image
from . import comum, apis, argos

EXT = (".jpg", ".jpeg", ".png", ".webp", ".mp4")


def _git(*args, cwd=None):
    return subprocess.run(["git", *args], capture_output=True, text=True, cwd=cwd or comum.RAIZ)


# Cada lote vive num branch próprio "lote/<id>" (imagens + narração). Depois de publicado, o branch é apagado
# e o GitHub descarta os arquivos: o histórico principal continua leve.
def tag(vid):
    return f"lote/{vid}"


def lotes_no_github():
    """{branch: commit} de todos os lotes, conferidos ou não."""
    r = _git("ls-remote", "--heads", "origin", "lote/*")
    return {l.split("refs/heads/", 1)[1]: l.split()[0] for l in r.stdout.splitlines() if "refs/heads/" in l}


CONFERIDOS = comum.RAIZ / "painel" / "lotes_conferidos.json"


IMAGENS = (".jpg", ".jpeg", ".png", ".webp")
_so_extras_cache = {}


def _so_extras(br, base, cabeca):
    """True se o lote só ganhou arquivos que não são imagem (narração, tempos) depois da versão conferida.
    07/12/2026: o próprio escritório guarda a narração no lote (guardar_no_lote) e isso mudava o commit,
    invalidando a conferência (o Melaço ficou sem imagens por isso). Imagem nova ou trocada continua invalidando."""
    k = (br, base, cabeca)
    if k not in _so_extras_cache:
        ok = False
        if _git("fetch", "-q", "--depth", "30", "origin", f"refs/heads/{br}").returncode == 0:
            if _git("merge-base", "--is-ancestor", base, "FETCH_HEAD").returncode == 0:
                mud = _git("diff", "--name-only", base, "FETCH_HEAD").stdout.split()
                ok = not any(m.lower().endswith(IMAGENS) for m in mud)
        _so_extras_cache[k] = ok
    return _so_extras_cache[k]


def lotes_disponiveis():
    """Só os lotes conferidos imagem por imagem, na versão conferida (ou numa posterior que só acrescentou
    arquivos que não são imagem). Se alguma imagem mudar depois da conferência, o lote volta a não valer."""
    ok = comum.ler_json(CONFERIDOS, {})
    disp = set()
    for b, sha in lotes_no_github().items():
        base = ok.get(b[len("lote/"):], {}).get("commit")
        if base and (base == sha or _so_extras(b, base, sha)):
            disp.add(b)
    return disp


def baixar_lote(cid, vid):
    if tag(vid) not in lotes_disponiveis():
        return None     # lote ainda não conferido: não uso
    destino = comum.TRAB / cid / vid / "lote"
    if destino.exists() and any(destino.iterdir()):
        return destino
    r = _git("fetch", "--depth", "1", "origin", f"refs/heads/{tag(vid)}")
    if r.returncode:
        return None
    destino.mkdir(parents=True, exist_ok=True)
    arq = subprocess.run(["git", "archive", "FETCH_HEAD"], capture_output=True, cwd=comum.RAIZ).stdout
    subprocess.run(["tar", "-x", "-C", str(destino)], input=arq, check=True)
    return destino


def guardar_no_lote(vid, *arquivos):
    """Acrescenta arquivos ao branch do lote (cria se não existir)."""
    import tempfile
    tmp = Path(tempfile.mkdtemp())
    wt = tmp / "wt"
    existe = _git("fetch", "--depth", "1", "origin", f"refs/heads/{tag(vid)}").returncode == 0
    if existe:
        _git("worktree", "add", "--detach", str(wt), "FETCH_HEAD")
    else:
        _git("worktree", "add", "--detach", str(wt))
        _git("checkout", "--orphan", "lote-tmp", cwd=wt)
        _git("rm", "-rfq", ".", cwd=wt)
    for a in arquivos:
        shutil.copy(a, wt / Path(a).name)
    _git("add", "-A", cwd=wt)
    _git("-c", "user.name=Da Vinci", "-c", "user.email=davinci@users.noreply.github.com",
         "commit", "-qm", f"lote {vid}", cwd=wt)
    r = _git("push", "-q", "origin", f"HEAD:refs/heads/{tag(vid)}", cwd=wt)
    _git("worktree", "remove", "--force", str(wt))
    _git("branch", "-D", "lote-tmp")
    return r.returncode == 0


def apagar_lote(vid):
    _git("push", "-q", "origin", "--delete", tag(vid))


def _normalizar(src, dst):
    """Converte pra JPEG leve (lado maior 2400) e confere que não está corrompida."""
    if str(src).endswith(".mp4"):
        shutil.copy(src, dst.with_suffix(".mp4")); return dst.with_suffix(".mp4")
    im = Image.open(src).convert("RGB")
    im.thumbnail((2400, 2400))
    im.save(dst, "JPEG", quality=90)
    return dst


def preparar(c, vid, permitir_acervo=True):
    """Monta imagens/<cena>.jpg pra todas as cenas. Devolve dict com caminhos e créditos, ou None se não der."""
    cid = c["id"]
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json")
    saida = comum.TRAB / cid / vid / "imagens"; saida.mkdir(parents=True, exist_ok=True)
    lote = baixar_lote(cid, vid)
    achados = {}
    if lote:
        comum.painel("davinci", "abrindo o lote de imagens do vídeo", cid, vid)
        for f in sorted(lote.rglob("*")):
            if f.suffix.lower() in EXT:
                achados[f.stem.lower()] = f
    imgs, creditos = {}, []
    # potinho do tema (abertura) — se não tiver, usa o pote da marca
    pote = achados.get("pote")
    imgs["pote"] = str(_normalizar(pote, saida / "pote.jpg")) if pote else str(comum.ASSETS / cid / "marca.jpg")
    cenas = [x for x in r["cenas"] if not x.get("cta")]
    faltando = []
    for i, x in enumerate(cenas, 1):
        k = f"c{i:02d}"
        if k in achados:
            imgs[k] = str(_normalizar(achados[k], saida / f"{k}.jpg"))
        else:
            faltando.append((i, k, x))
    if faltando and not permitir_acervo:
        return None
    if faltando:
        comum.painel("davinci", f"procurando {len(faltando)} imagem(ns) no acervo de domínio público", cid, vid)
        usados = set()
        for i, k, x in faltando:
            achou = None
            for consulta in [x.get("acervo"), r.get("tema")]:
                if not consulta:
                    continue
                cands = [a for a in apis.commons_buscar(consulta) if a["url"] not in usados][:4]
                if not cands:
                    continue
                arqs = []
                for j, a in enumerate(cands):
                    try:
                        arqs.append((a, apis.baixar(a["url"], saida / f"{k}_cand{j}.jpg")))
                    except Exception:
                        pass
                esc = argos.escolher_imagem(c, x["fala"], x.get("imagem", ""), [p for _, p in arqs], cid, vid)
                if esc is not None:
                    a, p = arqs[esc]
                    achou = _normalizar(p, saida / f"{k}.jpg"); usados.add(a["url"])
                    creditos.append(f"{a['titulo'].replace('File:', '')} ({a['licenca']}, Wikimedia Commons)")
                    break
            if achou:
                imgs[k] = str(achou)
        for f in saida.glob("*_cand*.jpg"):
            f.unlink()
    # cena sem imagem: repete a anterior com outro enquadramento (no máximo ~1/3 das cenas)
    sem = [f"c{i:02d}" for i in range(1, len(cenas) + 1) if f"c{i:02d}" not in imgs]
    if len(sem) > max(1, len(cenas) // 3):
        comum.painel("davinci", f"faltaram {len(sem)} imagens; vídeo fica para o próximo lote", cid, vid, "alerta")
        return None
    for i in range(1, len(cenas) + 1):
        k = f"c{i:02d}"
        if k not in imgs:
            vizinho = imgs.get(f"c{i-1:02d}") or imgs.get(f"c{i+1:02d}") or imgs["pote"]
            imgs[k] = vizinho
    info = {"imagens": imgs, "creditos": creditos, "lote": bool(lote)}
    comum.gravar_json(comum.pasta(cid, vid) / "imagens.json", {"creditos": creditos, "lote": bool(lote)})
    comum.mudar_estado(cid, vid, "imagens_ok")
    comum.painel("davinci", "imagens prontas ✔", cid, vid)
    return info


def prompts_do_lote(cid, vid):
    """Lista o que precisa ser gerado no Gemini pra esse vídeo (usado nas sessões de lote com o dono)."""
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json")
    out = [("pote", f"potinho com o rótulo {r.get('rotulo_pote', '')}")]
    for i, x in enumerate([x for x in r["cenas"] if not x.get("cta")], 1):
        if x.get("fonte") == "acervo":      # essa cena vem do acervo de domínio público: não gasta imagem do Gemini
            continue
        out.append((f"c{i:02d}", x.get("imagem", "")))
    return out
