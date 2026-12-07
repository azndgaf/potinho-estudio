"""Finanças Descomplicadas · produção do vídeo longo (16:9) e do Short (9:16) que chama para ele.

Roteiro (fila/financas/<vid>/roteiro.json) = lista de blocos {fala, visual}. Para cada vídeo:
voz do Google em português (grátis) -> tempo de cada palavra pelo Whisper -> motor de animação
(assets/financas/motion.html) -> trilha sintetizada por baixo -> YouTube (capítulos na descrição, comentário fixo).

uso: python -m escritorio.financas <vid_longo> [<vid_short>] [--sem-publicar]"""
import json, subprocess, sys, tempfile
from pathlib import Path
from googleapiclient.http import MediaFileUpload
from . import comum, apis, hermes, motion
from .orfeu import _tempos_whisper, _tempos_proporcionais, _duracao

CID = "financas"
PAUSA = 0.45          # respiro entre trechos de narração
APROXIMADOS = []      # trechos que ficaram sem alinhamento palavra a palavra (não publica se houver)


def _canal():
    return next(c for c in comum.canais(so_ativos=False) if c["id"] == CID)


def _cache_voz(vid):
    """Trechos de voz já gravados (branch voz/<vid>): se o turno cair no meio (limite diário do Google),
    o próximo reaproveita o que já foi gravado em vez de pedir de novo."""
    from . import davinci
    pasta = comum.TRAB / CID / vid / "cache_voz"; pasta.mkdir(parents=True, exist_ok=True)
    if davinci._git("fetch", "-q", "--depth", "1", "origin", f"refs/heads/voz/{vid}").returncode == 0:
        subprocess.run(f"git archive FETCH_HEAD | tar -x -C {pasta}", shell=True, cwd=comum.RAIZ)
    return pasta


def _guardar_voz(vid, arqs):
    from . import davinci
    tmp = Path(tempfile.mkdtemp()); wt = tmp / "wt"
    existe = davinci._git("fetch", "-q", "--depth", "1", "origin", f"refs/heads/voz/{vid}").returncode == 0
    if existe:
        davinci._git("worktree", "add", "--detach", str(wt), "FETCH_HEAD")
    else:
        davinci._git("worktree", "add", "--detach", str(wt))
        davinci._git("checkout", "--orphan", "voz-tmp", cwd=wt); davinci._git("rm", "-rfq", ".", cwd=wt)
    import shutil
    for a in arqs:
        shutil.copy(a, wt / Path(a).name)
    davinci._git("add", "-A", cwd=wt)
    davinci._git("-c", "user.name=Orfeu", "-c", "user.email=orfeu@users.noreply.github.com", "commit", "-qm", f"voz {vid}", cwd=wt)
    davinci._git("push", "-q", "origin", f"HEAD:refs/heads/voz/{vid}", cwd=wt)
    davinci._git("worktree", "remove", "--force", str(wt)); davinci._git("branch", "-D", "voz-tmp")


def _trechos(blocos, max_palavras=300):
    """Junta blocos em trechos de narração (uma chamada de voz por trecho, para soar contínuo)."""
    out, atual, n = [], [], 0
    for i, b in enumerate(blocos):
        k = len(b["fala"].split())
        if atual and n + k > max_palavras:
            out.append(atual); atual, n = [], 0
        atual.append(i); n += k
    if atual:
        out.append(atual)
    return out


def narrar(c, vid, blocos, trab):
    """Grava a narração inteira em trechos e devolve (arquivo, palavras, inícios dos blocos, duração)."""
    palavras, inicios, partes, t0 = [], [0.0] * len(blocos), [], 0.0
    cache = _cache_voz(vid)
    for k, grupo in enumerate(_trechos(blocos)):
        cenas = [{"fala": blocos[i]["fala"]} for i in grupo]
        texto = " ".join(x["fala"] for x in cenas)
        import hashlib
        chave = hashlib.sha1((texto + json.dumps(c.get("voz_gemini"), sort_keys=True)).encode()).hexdigest()[:12]
        arq = trab / f"trecho_{chave}.mp3"
        guardado = cache / arq.name
        if guardado.exists():
            arq.write_bytes(guardado.read_bytes())
            comum.painel("orfeu", f"trecho {k + 1}: reaproveitando a voz já gravada", CID, vid)
        else:
            comum.painel("orfeu", f"gravando o trecho {k + 1} da narração", CID, vid)
            audio, _ = apis.gemini_fala(c, texto)
            arq.write_bytes(audio)
            _guardar_voz(vid, [arq])
        try:
            ps, lim, taxa = _tempos_whisper(arq, cenas, "pt")
            if taxa < 0.85:
                raise RuntimeError(f"só {taxa:.0%} das palavras casaram")
        except Exception as e:
            comum.painel("orfeu", f"trecho {k + 1}: alinhamento aproximado ({e})", CID, vid, "alerta")
            APROXIMADOS.append((vid, k + 1, str(e)[:120]))
            ps, lim = _tempos_proporcionais(str(arq), cenas)
        for p in ps:
            palavras.append({"w": p["w"], "ini": p["ini"] + t0, "fim": p["fim"] + t0, "bloco": grupo[p["cena"]]})
        for j, i in enumerate(grupo):
            inicios[i] = lim[j] + t0
        d = _duracao(str(arq)); partes.append((arq, d)); t0 += d + PAUSA
    # junta os trechos com o respiro entre eles
    lista = trab / "lista.txt"
    sil = trab / "pausa.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", f"anullsrc=r=44100:cl=mono", "-t", str(PAUSA), str(sil)], check=True)
    linhas = []
    for i, (a, _) in enumerate(partes):
        wav = trab / f"t{i:02d}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(a), "-ar", "44100", "-ac", "1", str(wav)], check=True)
        linhas.append(f"file '{wav}'")
        if i < len(partes) - 1:
            linhas.append(f"file '{sil}'")
    lista.write_text("\n".join(linhas))
    narr = trab / "narracao.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(narr)], check=True)
    return narr, palavras, inicios, _duracao(str(narr))


def montar(c, vid, r, trab, largura, altura):
    blocos = r["blocos"]
    narr, palavras, inicios, dur = narrar(c, vid, blocos, trab)
    D = 0.6                                   # meio segundo de respiro antes da primeira fala
    fim_total = dur + D + 2.2
    spec_blocos = []
    for i, b in enumerate(blocos):
        ini = max(0.0, inicios[i] + D - (0.25 if i else D))
        fim = (inicios[i + 1] + D - 0.25) if i + 1 < len(blocos) else fim_total
        spec_blocos.append({"ini": round(ini, 3), "fim": round(fim, 3), "fala": b["fala"], "visual": b.get("visual") or {"tipo": "frase", "texto": b["fala"]}})
    spec = {"largura": largura, "altura": altura, "duracao": fim_total, "blocos": spec_blocos, "logo": "marca_dagua.png",
            "palavras": [dict(p, ini=p["ini"] + D, fim=p["fim"] + D) for p in palavras]}
    comum.painel("lumiere", f"animando {len(blocos)} blocos ({fim_total / 60:.1f} min)", CID, vid)
    video = trab / "visual.mp4"
    motion.renderizar(spec, video)
    # trilha sintetizada (custa zero), bem baixinha e abaixando sob a voz
    from .lumiere import pad_gratis
    pad = trab / "pad.wav"; pad_gratis(fim_total, str(pad), 7)
    final = trab / "final.mp4"
    fc = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(D * 1000)}|{int(D * 1000)},apad,asplit=2[nar][sc];"
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22,afade=t=in:st=0:d=1.5,afade=t=out:st={fim_total - 2:.2f}:d=2[m0];"
          f"[m0][sc]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=700[mus];"
          f"[nar][mus]amix=inputs=2:duration=first:normalize=0,atrim=0:{fim_total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(narr), "-i", str(pad), "-filter_complex", fc,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-t", f"{fim_total:.3f}", str(final)], check=True)
    capitulos = [(spec_blocos[i]["ini"], b["visual"].get("texto")) for i, b in enumerate(blocos)
                 if (b.get("visual") or {}).get("tipo") == "titulo"]
    return final, fim_total, capitulos


def _ts(s):
    s = int(s); return f"{s // 60}:{s % 60:02d}" if s < 3600 else f"{s // 3600}:{s % 3600 // 60:02d}:{s % 60:02d}"


def descricao(c, r, capitulos=None, link_longo=None):
    partes = [r.get("descricao", "").strip()]
    if link_longo:
        partes += ["", f"▶️ Vídeo completo: {link_longo}"]
    if capitulos and len(capitulos) >= 3:
        cap = [(0.0, "Introdução")] + [(t, txt) for t, txt in capitulos if t > 10]
        partes += ["", "📌 Capítulos"] + [f"{_ts(t)} {txt}" for t, txt in cap]
    partes += ["", c.get("descricao_padrao", "").strip()]
    if r.get("fontes"):
        partes += ["", "📚 Fontes:"] + [f"▸ {u}" for u in r["fontes"][:6]]
    if r.get("hashtags"):
        partes += ["", " ".join(r["hashtags"][:5])]
    return "\n".join(partes).strip()[:4900]


def publicar(c, vid, arq, titulo, desc, tags, comentario=None, capa=None):
    yt = hermes.youtube(c)
    comum.painel("hermes", "enviando o vídeo pro YouTube", CID, vid)
    corpo = {"snippet": {"title": titulo[:100], "description": desc, "tags": tags[:20],
                         "categoryId": c.get("categoria_youtube", "27"), "defaultLanguage": "pt-BR", "defaultAudioLanguage": "pt-BR"},
             "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True, "embeddable": True}}
    req = yt.videos().insert(part="snippet,status", body=corpo,
                             media_body=MediaFileUpload(str(arq), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    yid = resp["id"]
    comum.painel("hermes", f"no ar: youtu.be/{yid}", CID, vid)
    if capa:
        try:
            yt.thumbnails().set(videoId=yid, media_body=MediaFileUpload(str(capa), mimetype="image/jpeg")).execute()
            comum.painel("hermes", "capa personalizada aplicada", CID, vid)
        except Exception as e:
            comum.painel("hermes", f"capa personalizada ainda não liberada pelo YouTube ({str(e)[:80]})", CID, vid, "alerta")
    if comentario:
        try:
            yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": yid, "topLevelComment": {
                "snippet": {"textOriginal": comentario}}}}).execute()
        except Exception as e:
            comum.painel("hermes", f"comentário ficou pra depois ({str(e)[:80]})", CID, vid, "alerta")
    return yid


def capa(r, arq):
    """Capa 1280x720 desenhada pelo motor (título grande + número de impacto)."""
    v = r.get("capa") or {"tipo": "titulo", "rotulo": "Finanças Descomplicadas", "texto": r["titulo_youtube"], "destaques": []}
    spec = {"largura": 1280, "altura": 720, "duracao": 5, "logo": "marca_dagua.png", "palavras": [],
            "blocos": [{"ini": 0, "fim": 5, "fala": "", "visual": v}]}
    return motion.quadro(spec, 2.5, arq)


def previa(vid, arq):
    """Cópia leve (480p) do vídeo num branch previa/<vid>, para conferência no chat antes de publicar."""
    from . import davinci
    p = Path(tempfile.mkdtemp()) / "previa.mp4"
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(arq), "-vf", "scale='if(gt(iw,ih),854,480)':-2",
                    "-c:v", "libx264", "-preset", "veryfast", "-crf", "30", "-c:a", "aac", "-b:a", "96k", str(p)], check=True)
    tmp = Path(tempfile.mkdtemp()); wt = tmp / "wt"
    davinci._git("worktree", "add", "--detach", str(wt))
    davinci._git("checkout", "--orphan", "previa-tmp", cwd=wt); davinci._git("rm", "-rfq", ".", cwd=wt)
    import shutil; shutil.copy(p, wt / "previa.mp4")
    t = comum.pasta(CID, vid) / "tempos.json"
    davinci._git("add", "-A", cwd=wt)
    davinci._git("-c", "user.name=Lumiere", "-c", "user.email=lumiere@users.noreply.github.com", "commit", "-qm", f"prévia {vid}", cwd=wt)
    davinci._git("push", "-qf", "origin", f"HEAD:refs/heads/previa/{vid}", cwd=wt)
    davinci._git("worktree", "remove", "--force", str(wt)); davinci._git("branch", "-D", "previa-tmp")


def _folha(vid, arq, dur, n=12):
    """Folha de contato (12 quadros) em painel/revisoes, para conferência no chat."""
    from PIL import Image
    pasta = comum.RAIZ / "painel" / "revisoes"; pasta.mkdir(parents=True, exist_ok=True)
    ims = []
    for i in range(n):
        t = dur * (i + 0.5) / n
        q = Path(tempfile.mktemp(suffix=".jpg"))
        subprocess.run(["ffmpeg", "-v", "error", "-y", "-ss", f"{t:.2f}", "-i", str(arq), "-frames:v", "1", "-vf", "scale=480:-2", str(q)], check=True)
        ims.append(Image.open(q).convert("RGB"))
    w, h = ims[0].size; cols = 4 if w > h else 6
    folha = Image.new("RGB", (w * cols, h * ((n + cols - 1) // cols)))
    for i, im in enumerate(ims):
        folha.paste(im, ((i % cols) * w, (i // cols) * h))
    folha.save(pasta / f"{vid}.jpg", quality=80)


def produzir(vid_longo, vid_short=None, publicar_agora=True):
    c = _canal()
    feitos = {}
    for vid, (w, h) in [(vid_longo, (1920, 1080)), (vid_short, (1080, 1920))]:
        if not vid:
            continue
        r = comum.ler_json(comum.pasta(CID, vid) / "roteiro.json")
        trab = comum.TRAB / CID / vid; trab.mkdir(parents=True, exist_ok=True)
        arq, dur, caps = montar(c, vid, r, trab, w, h)
        comum.mudar_estado(CID, vid, "renderizado", duracao=round(dur, 1))
        _folha(vid, arq, dur)
        previa(vid, arq)
        feitos[vid] = (r, arq, dur, caps)
        print(f"::notice::{vid}: {dur:.1f}s em {arq}")
    if APROXIMADOS:
        print("::error::legenda sem alinhamento em:", APROXIMADOS)
        raise SystemExit("não publico com legenda fora de sincronia")
    if not publicar_agora:
        return feitos
    link = None
    if vid_longo in feitos:
        r, arq, dur, caps = feitos[vid_longo]
        cp = capa(r, comum.TRAB / CID / vid_longo / "capa.jpg")
        yid = publicar(c, vid_longo, arq, r["titulo_youtube"], descricao(c, r, caps), r.get("tags", []), r.get("comentario"), cp)
        comum.mudar_estado(CID, vid_longo, "publicado", youtube_id=yid, publicado_em=comum.agora(), privacidade="public")
        link = f"https://youtu.be/{yid}"
        print(f"::notice::Publicado longo: {link}")
    if vid_short in feitos:
        r, arq, dur, caps = feitos[vid_short]
        com = (r.get("comentario") or "") + (f"\n\n▶️ Vídeo completo: {link}" if link else "")
        yid = publicar(c, vid_short, arq, r["titulo_youtube"], descricao(c, r, link_longo=link), r.get("tags", []), com)
        comum.mudar_estado(CID, vid_short, "publicado", youtube_id=yid, publicado_em=comum.agora(), privacidade="public")
        print(f"::notice::Publicado short: https://youtu.be/{yid}")
    return feitos


if __name__ == "__main__":
    a = [x for x in sys.argv[1:] if not x.startswith("--")]
    produzir(a[0], a[1] if len(a) > 1 else None, publicar_agora="--sem-publicar" not in sys.argv)
