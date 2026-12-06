"""Da Vinci · imagens. Usa o lote gerado com o dono (Gemini) e completa o que faltar com acervo de domínio público."""
import json, os, shutil, subprocess
from pathlib import Path
from PIL import Image
from . import comum, apis, argos

EXT = (".jpg", ".jpeg", ".png", ".webp", ".mp4")


def _gh(*args):
    return subprocess.run(["gh", *args], capture_output=True, text=True)


def lotes_disponiveis():
    """Tags de release lote-* existentes (cada lote = imagens de um vídeo)."""
    r = _gh("release", "list", "--limit", "200", "--json", "tagName")
    if r.returncode:
        return set()
    return {x["tagName"] for x in json.loads(r.stdout or "[]") if x["tagName"].startswith("lote-")}


def tag(vid):
    return f"lote-{vid}"[:120]


def baixar_lote(cid, vid):
    destino = comum.TRAB / cid / vid / "lote"
    if destino.exists() and any(destino.iterdir()):
        return destino
    destino.mkdir(parents=True, exist_ok=True)
    r = _gh("release", "download", tag(vid), "-D", str(destino), "--clobber")
    if r.returncode:
        return None
    for z in destino.glob("*.zip"):
        shutil.unpack_archive(z, destino); z.unlink()
    return destino


def guardar_no_lote(vid, arquivo):
    """Anexa um arquivo ao lote do vídeo (cria o lote se ainda não existir)."""
    if _gh("release", "view", tag(vid)).returncode:
        _gh("release", "create", tag(vid), "--title", tag(vid), "--notes", "arquivos de trabalho do vídeo", "--prerelease")
    _gh("release", "upload", tag(vid), str(arquivo), "--clobber")


def apagar_lote(vid):
    _gh("release", "delete", tag(vid), "--yes", "--cleanup-tag")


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
        out.append((f"c{i:02d}", x.get("imagem", "")))
    return out
