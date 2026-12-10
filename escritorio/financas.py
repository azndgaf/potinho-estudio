"""Finanças Descomplicadas · produção do vídeo longo (16:9) e do Short (9:16) que chama para ele.

Roteiro (fila/financas/<vid>/roteiro.json) = lista de blocos {fala, visual}. Para cada vídeo:
voz do Google em português (grátis) -> tempo de cada palavra pelo Whisper -> motor de animação
(assets/financas/motion.html) -> trilha sintetizada por baixo -> YouTube (capítulos na descrição, comentário fixo).

Formato desde 08/12/2026 (pedido do Victor): 1 vídeo longo de ~10 min por dia + 3 cortes em Shorts tirados dele
(roteiro["cortes"] = [{blocos: [índices], titulo_youtube, descricao, tags, comentario}]): os cortes reaproveitam a
narração e as animações do longo (sem gastar voz), na vertical, com cartão final chamando para o vídeo completo.

uso: python -m escritorio.financas <vid_longo> [<vid_short>] [--sem-publicar] [--dia=AAAA-MM-DD]
     python -m escritorio.financas --auto      (agendamento diário: mantém N dias agendados)"""
import json, random, subprocess, sys, tempfile
from datetime import datetime, timedelta, timezone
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
        for tentativa in range(3):
            if tentativa == 0 and guardado.exists():
                arq.write_bytes(guardado.read_bytes())
                comum.painel("orfeu", f"trecho {k + 1}: reaproveitando a voz já gravada", CID, vid)
            else:
                comum.painel("orfeu", f"gravando o trecho {k + 1} da narração" + (f" (tentativa {tentativa + 1})" if tentativa else ""), CID, vid)
                audio, _ = apis.gemini_fala(c, texto)
                arq.write_bytes(audio)
                _guardar_voz(vid, [arq])
            try:
                ps, lim, taxa = _tempos_whisper(arq, cenas, "pt")
                if taxa < 0.85:
                    raise RuntimeError(f"só {taxa:.0%} das palavras casaram")
                break
            except Exception as e:
                erro = e
                # a voz do Gemini às vezes repete ou inventa frases: regrava o trecho (de graça) antes de aproximar
                if tentativa < 2:
                    comum.painel("orfeu", f"trecho {k + 1}: a voz saiu diferente do roteiro ({str(e)[:80]}); regravando", CID, vid, "alerta")
                    continue
                comum.painel("orfeu", f"trecho {k + 1}: alinhamento aproximado ({erro})", CID, vid, "alerta")
                APROXIMADOS.append((vid, k + 1, str(erro)[:120]))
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


def _finalizar(vid, trab, nome, largura, altura, narr, dur_narr, spec_blocos, palavras, D, cauda=2.2):
    """Anima os blocos, põe a trilha sintetizada por baixo da voz e devolve o mp4 final."""
    fim_total = dur_narr + D + cauda
    spec = {"largura": largura, "altura": altura, "duracao": fim_total, "blocos": spec_blocos, "logo": "marca_dagua.png",
            "palavras": palavras}
    comum.painel("lumiere", f"animando {len(spec_blocos)} blocos ({fim_total / 60:.1f} min) · {nome}", CID, vid)
    video = trab / f"visual_{nome}.mp4"
    motion.renderizar(spec, video)
    # trilha sintetizada (custa zero), bem baixinha e abaixando sob a voz
    from .lumiere import pad_gratis
    pad = trab / f"pad_{nome}.wav"; pad_gratis(fim_total, str(pad), 7)
    final = trab / f"final_{nome}.mp4"
    fc = (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(D * 1000)}|{int(D * 1000)},apad,asplit=2[nar][sc];"
          f"[2:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.22,afade=t=in:st=0:d=1.5,afade=t=out:st={fim_total - 2:.2f}:d=2[m0];"
          f"[m0][sc]sidechaincompress=threshold=0.03:ratio=5:attack=40:release=700[mus];"
          f"[nar][mus]amix=inputs=2:duration=first:normalize=0,atrim=0:{fim_total:.3f},loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(video), "-i", str(narr), "-i", str(pad), "-filter_complex", fc,
                    "-map", "0:v", "-map", "[a]", "-c:v", "copy", "-c:a", "aac", "-b:a", "192k", "-ar", "48000",
                    "-movflags", "+faststart", "-t", f"{fim_total:.3f}", str(final)], check=True)
    return final, fim_total


def montar(c, vid, r, trab, largura, altura):
    """Vídeo inteiro. Devolve (mp4, duração, capítulos, narração) — a narração é reaproveitada nos cortes."""
    blocos = r["blocos"]
    narr, palavras, inicios, dur = narrar(c, vid, blocos, trab)
    D = 0.6                                   # meio segundo de respiro antes da primeira fala
    fim_total = dur + D + 2.2
    spec_blocos = []
    for i, b in enumerate(blocos):
        ini = max(0.0, inicios[i] + D - (0.25 if i else D))
        fim = (inicios[i + 1] + D - 0.25) if i + 1 < len(blocos) else fim_total
        spec_blocos.append({"ini": round(ini, 3), "fim": round(fim, 3), "fala": b["fala"], "visual": b.get("visual") or {"tipo": "frase", "texto": b["fala"]}})
    final, fim_total = _finalizar(vid, trab, "longo" if largura > altura else "vertical", largura, altura, narr, dur,
                                  spec_blocos, [dict(p, ini=p["ini"] + D, fim=p["fim"] + D) for p in palavras], D)
    capitulos = [(spec_blocos[i]["ini"], b["visual"].get("texto")) for i, b in enumerate(blocos)
                 if (b.get("visual") or {}).get("tipo") == "titulo"]
    return final, fim_total, capitulos, {"narr": narr, "palavras": palavras, "inicios": inicios, "dur": dur}


def _corridas(idx):
    out = []
    for i in idx:
        if out and i == out[-1][-1] + 1:
            out[-1].append(i)
        else:
            out.append([i])
    return out


def cortar(c, vid, r, trab, base, k, corte):
    """Short vertical feito com um pedaço do vídeo longo: mesma narração (sem gastar voz), mesmas animações na
    vertical e um cartão final chamando para o vídeo completo. corte = {blocos: [índices], titulo_youtube, ...}."""
    blocos = r["blocos"]; idx = corte["blocos"]
    narr, palavras, inicios = base["narr"], base["palavras"], base["inicios"]
    GAP, D = 0.3, 0.4
    pedacos, novas, ini_novo, off = [], [], {}, 0.0
    for j, run in enumerate(_corridas(idx)):
        ws = [p for p in palavras if p["bloco"] in run]
        t0 = max(0.0, inicios[run[0]] - 0.12)
        t1 = max(p["fim"] for p in ws) + 0.35
        pc = trab / f"corte{k}_{j}.wav"
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-ss", f"{t0:.3f}", "-to", f"{t1:.3f}", "-i", str(narr),
                        "-ar", "44100", "-ac", "1", str(pc)], check=True)
        pedacos.append(pc)
        for p in ws:
            novas.append(dict(p, ini=p["ini"] - t0 + off + D, fim=p["fim"] - t0 + off + D, bloco=idx.index(p["bloco"])))
        for i in run:
            ini_novo[i] = inicios[i] - t0 + off
        off += (t1 - t0) + GAP
    dur = off - GAP
    sil = trab / "gap.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "lavfi", "-i", "anullsrc=r=44100:cl=mono", "-t", str(GAP), str(sil)], check=True)
    lista = trab / f"corte{k}.txt"
    lista.write_text("\n".join(f"file '{x}'" + (f"\nfile '{sil}'" if n < len(pedacos) - 1 else "") for n, x in enumerate(pedacos)))
    audio = trab / f"corte{k}.wav"
    subprocess.run(["ffmpeg", "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", str(lista), "-c", "copy", str(audio)], check=True)
    cartao = 2.6
    spec_blocos = []
    for n, i in enumerate(idx):
        ini = 0.0 if n == 0 else ini_novo[i] + D - 0.2
        fim = (ini_novo[idx[n + 1]] + D - 0.2) if n + 1 < len(idx) else dur + D + 0.3
        v = blocos[i].get("visual") or {"tipo": "frase", "texto": blocos[i]["fala"]}
        if v.get("tipo") == "fim":
            v = {"tipo": "frase", "texto": v.get("texto", "")}
        if v.get("tipo") == "titulo" and str(v.get("rotulo", "")).lower().startswith(("capítulo", "capitulo")):
            v = dict(v, rotulo="Finanças Descomplicadas")    # "Capítulo 4" não faz sentido num Short
        spec_blocos.append({"ini": round(ini, 3), "fim": round(fim, 3), "fala": blocos[i]["fala"], "visual": v})
    spec_blocos.append({"ini": round(dur + D + 0.3, 3), "fim": round(dur + D + cartao + 0.5, 3), "fala": "",
                        "visual": {"tipo": "fim", "texto": corte.get("cartao", "O vídeo completo está no canal")}})
    final, total = _finalizar(vid, trab, f"corte{k}", 1080, 1920, audio, dur, spec_blocos, novas, D, cauda=cartao + 0.5)
    if total > 90:
        comum.painel("lumiere", f"corte {k} ficou com {total:.0f}s (Shorts rendem mais até ~60s)", CID, vid, "alerta")
    return final, total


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


def publicar(c, vid, arq, titulo, desc, tags, comentario=None, capa=None, publicar_em=None):
    """Sobe o vídeo. Com publicar_em (datetime UTC), sobe privado e agenda a publicação no YouTube."""
    yt = hermes.youtube(c)
    comum.painel("hermes", "enviando o vídeo pro YouTube" + (f" (agendado para {publicar_em.astimezone(hermes.BRT):%d/%m %H:%M})" if publicar_em else ""), CID, vid)
    corpo = {"snippet": {"title": titulo[:100], "description": desc, "tags": tags[:20],
                         "categoryId": c.get("categoria_youtube", "27"), "defaultLanguage": "pt-BR", "defaultAudioLanguage": "pt-BR"},
             "status": {"privacyStatus": "public", "selfDeclaredMadeForKids": False, "containsSyntheticMedia": True, "embeddable": True}}
    if publicar_em:
        corpo["status"]["privacyStatus"] = "private"
        corpo["status"]["publishAt"] = publicar_em.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")
    req = yt.videos().insert(part="snippet,status", body=corpo,
                             media_body=MediaFileUpload(str(arq), mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    try:
        while resp is None:
            _, resp = req.next_chunk()
    except Exception as e:
        # 08/12/2026: canal sem verificação por telefone tem limite de envios por dia; não é erro do vídeo
        if "exceeded the number of videos" in str(e) or "uploadLimitExceeded" in str(e):
            raise comum.SemVerba("limite diário de envios do YouTube atingido (verificar o canal por telefone aumenta)")
        raise
    yid = resp["id"]
    comum.painel("hermes", f"no ar: youtu.be/{yid}", CID, vid)
    if capa:
        try:
            yt.thumbnails().set(videoId=yid, media_body=MediaFileUpload(str(capa), mimetype="image/jpeg")).execute()
            comum.painel("hermes", "capa personalizada aplicada", CID, vid)
            comum.anotar(CID, vid, capa_ok=True)
        except Exception as e:
            comum.painel("hermes", f"capa personalizada ainda não liberada pelo YouTube ({str(e)[:80]})", CID, vid, "alerta")
    if comentario and publicar_em:
        return yid, comentario          # vídeo agendado (privado) não aceita comentário: fica pra quando sair
    if comentario:
        try:
            yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": yid, "topLevelComment": {
                "snippet": {"textOriginal": comentario}}}}).execute()
        except Exception as e:
            comum.painel("hermes", f"comentário ficou pra depois ({str(e)[:80]})", CID, vid, "alerta")
    return yid, None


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


def _horario(dia, faixa):
    """dia (date) + faixa "HH:MM-HH:MM" de Brasília -> datetime UTC num minuto aleatório da faixa."""
    a, b = [datetime.strptime(x, "%H:%M").time() for x in faixa.split("-")]
    ini = datetime.combine(dia, a, tzinfo=hermes.BRT); fim = datetime.combine(dia, b, tzinfo=hermes.BRT)
    return (ini + timedelta(seconds=random.randint(0, int((fim - ini).total_seconds())))).astimezone(timezone.utc)


def _pasta_corte(vid, k, corte, link):
    """Cada corte vira um 'vídeo' na fila (fila/financas/<vid>-corte<k>) para ser medido e estudado como os outros."""
    cv = f"{vid}-corte{k}"
    rc = {"titulo_youtube": corte["titulo_youtube"], "tema": corte["titulo_youtube"], "formato": "corte", "origem": vid,
          "blocos_origem": corte["blocos"], "descricao": corte.get("descricao", ""), "hashtags": corte.get("hashtags", []),
          "tags": corte.get("tags", []), "comentario": corte.get("comentario"), "link_longo": link}
    comum.gravar_json(comum.pasta(CID, cv) / "roteiro.json", rc)
    return cv, rc


def produzir(vid_longo, vid_short=None, publicar_agora=True, dia=None):
    """Vídeo longo + (cortes do roteiro, se houver; senão o Short separado do modo antigo).
    dia (date): agenda o longo e os cortes nos horários do canal; sem dia, publica na hora (modo antigo)."""
    c = _canal()
    feitos = {}
    r = comum.ler_json(comum.pasta(CID, vid_longo) / "roteiro.json")
    trab = comum.TRAB / CID / vid_longo; trab.mkdir(parents=True, exist_ok=True)
    arq, dur, caps, base = montar(c, vid_longo, r, trab, 1920, 1080)
    comum.mudar_estado(CID, vid_longo, "renderizado", duracao=round(dur, 1))
    _folha(vid_longo, arq, dur); previa(vid_longo, arq)
    feitos[vid_longo] = (r, arq, dur, caps)
    print(f"::notice::{vid_longo}: {dur:.1f}s")
    cortes = []
    for k, corte in enumerate(r.get("cortes", []), 1):
        a, d = cortar(c, vid_longo, r, trab, base, k, corte)
        nome = f"{vid_longo}-corte{k}"
        _folha(nome, a, d, n=6); previa(nome, a)
        cortes.append((k, corte, a, d))
        print(f"::notice::corte {k}: {d:.1f}s · {corte['titulo_youtube']}")
    if vid_short and not cortes:
        rs = comum.ler_json(comum.pasta(CID, vid_short) / "roteiro.json")
        ts = comum.TRAB / CID / vid_short; ts.mkdir(parents=True, exist_ok=True)
        a, d, _, _ = montar(c, vid_short, rs, ts, 1080, 1920)
        comum.mudar_estado(CID, vid_short, "renderizado", duracao=round(d, 1))
        _folha(vid_short, a, d); previa(vid_short, a)
        feitos[vid_short] = (rs, a, d, [])
    if APROXIMADOS:
        print("::error::legenda sem alinhamento em:", APROXIMADOS)
        raise SystemExit("não publico com legenda fora de sincronia")
    if not publicar_agora:
        return feitos
    h = c.get("horarios", {})
    quando = _horario(dia, h.get("longo", "10:15-10:45")) if dia else None
    cp = capa(r, trab / "capa.jpg")
    yid, pend = publicar(c, vid_longo, arq, r["titulo_youtube"], descricao(c, r, caps), r.get("tags", []), r.get("comentario"), cp, quando)
    comum.mudar_estado(CID, vid_longo, "agendado" if quando else "publicado", youtube_id=yid, privacidade="public", comentario_pendente=pend,
                       **({"publicar_em": quando.isoformat()} if quando else {"publicado_em": comum.agora()}))
    link = f"https://youtu.be/{yid}"
    print(f"::notice::Longo: {link}" + (f" (sai {quando.astimezone(hermes.BRT):%d/%m %H:%M})" if quando else ""))
    faixas = h.get("cortes", ["12:15-12:45", "16:15-16:45", "20:15-20:45"])
    for k, corte, a, d in cortes:
        cv, rc = _pasta_corte(vid_longo, k, corte, link)
        q = _horario(dia, faixas[(k - 1) % len(faixas)]) if dia else None
        com = (corte.get("comentario") or "") + f"\n\n▶️ Vídeo completo: {link}"
        y, pend = publicar(c, cv, a, corte["titulo_youtube"], descricao(c, rc, link_longo=link), corte.get("tags", []), com.strip(), None, q)
        comum.mudar_estado(CID, cv, "agendado" if q else "publicado", youtube_id=y, privacidade="public", duracao=round(d, 1), comentario_pendente=pend,
                           formato="corte", **({"publicar_em": q.isoformat()} if q else {"publicado_em": comum.agora()}))
        print(f"::notice::Corte {k}: https://youtu.be/{y}" + (f" (sai {q.astimezone(hermes.BRT):%d/%m %H:%M})" if q else ""))
    if vid_short in feitos:
        rs, a, d, _ = feitos[vid_short]
        com = (rs.get("comentario") or "") + f"\n\n▶️ Vídeo completo: {link}"
        y, _ = publicar(c, vid_short, a, rs["titulo_youtube"], descricao(c, rs, link_longo=link), rs.get("tags", []), com)
        comum.mudar_estado(CID, vid_short, "publicado", youtube_id=y, publicado_em=comum.agora(), privacidade="public")
    return feitos


def _ja_saiu():
    """Agendados cujo horário já passou viram 'publicado' (para a medição de desempenho)."""
    agora = datetime.now(timezone.utc)
    for e in comum.videos(CID, ["agendado"]):
        if e.get("publicar_em") and datetime.fromisoformat(e["publicar_em"]) <= agora:
            comum.mudar_estado(CID, e["id"], "publicado", publicado_em=e["publicar_em"])


def aplicar_capas(c):
    """Capa personalizada nos vídeos longos que subiram antes de o canal ser verificado (o YouTube recusava)."""
    yt = None
    for e in comum.videos(CID, ["agendado", "publicado"]):
        if e.get("capa_ok") or not e.get("youtube_id") or "-corte" in e["id"] or "short" in e["id"]:
            continue
        r = comum.ler_json(comum.pasta(CID, e["id"]) / "roteiro.json", {})
        if not r.get("blocos"):
            continue
        arq = Path(tempfile.mkdtemp()) / "capa.jpg"
        capa(r, arq)
        yt = yt or hermes.youtube(c)
        try:
            yt.thumbnails().set(videoId=e["youtube_id"], media_body=MediaFileUpload(str(arq), mimetype="image/jpeg")).execute()
            comum.anotar(CID, e["id"], capa_ok=True)
            comum.painel("hermes", "capa personalizada aplicada (vídeo que tinha subido sem)", CID, e["id"])
            print(f"::notice::capa aplicada: {e['id']}")
        except Exception as ex:
            comum.painel("hermes", f"capa ainda não aceita pelo YouTube ({str(ex)[:80]})", CID, e["id"], "alerta")
            return


def automatico():
    """O que o agendamento diário roda: mantém `agendar_adiante_dias` dias com longo + cortes já agendados.
    Um vídeo por execução (cabe no tempo e na cota grátis de voz). Sem cota de voz: para e tenta na próxima."""
    c = _canal()
    _ja_saiu()
    if (comum.RAIZ / "LIGADO").read_text().strip() != "sim" if (comum.RAIZ / "LIGADO").exists() else True:
        print("::notice::escritório desligado (LIGADO)"); return
    aplicar_capas(c)
    if not c.get("automatico"):
        print("::notice::Finanças ainda no modo manual (automatico: false no canais/financas.yaml)"); return
    hoje = datetime.now(hermes.BRT).date()
    dias = sorted({datetime.fromisoformat(e["publicar_em"]).astimezone(hermes.BRT).date()
                   for e in comum.videos(CID, ["agendado"]) if e.get("publicar_em") and "-corte" not in e["id"]})
    alvo = int(c.get("agendar_adiante_dias", 3))
    futuros = [d for d in dias if d >= hoje]
    if len(futuros) >= alvo:
        print(f"::notice::{len(futuros)} dias já agendados (meta {alvo}); nada a fazer"); return
    # próximo dia livre: hoje, se ainda dá tempo de sair no horário do longo; senão amanhã em diante
    faixa = c.get("horarios", {}).get("longo", "10:15-10:45")
    h0 = datetime.combine(hoje, datetime.strptime(faixa.split("-")[0], "%H:%M").time(), tzinfo=hermes.BRT)
    dia = hoje if datetime.now(hermes.BRT) < h0 - timedelta(hours=2) else hoje + timedelta(days=1)
    while dia in dias:
        dia += timedelta(days=1)
    prontos = [e for e in comum.videos(CID, ["pronto"])
               if comum.ler_json(comum.pasta(CID, e["id"]) / "roteiro.json", {}).get("cortes")]
    if not prontos:
        comum.painel("herodoto", "Finanças: acabaram os roteiros prontos. Preciso de uma sessão de roteiros com o Victor.", CID, None, "alerta")
        print("::warning::sem roteiro pronto (com cortes) na fila do Finanças"); return
    vid = sorted(prontos, key=lambda e: e["id"])[0]["id"]
    # limite de envios do YouTube nas últimas 24h (canal sem verificação: ~10). Não começa o que não vai conseguir subir.
    from datetime import datetime as _dt
    lim = int(c.get("limite_envios_24h", 10))
    desde = datetime.now(timezone.utc) - timedelta(hours=24)
    env = 0
    for e in comum.videos(CID, ["agendado", "publicado"]):
        t = next((h[0] for h in e.get("historico", []) if h[1] in ("agendado", "publicado")), None)
        if t and _dt.fromisoformat(t) >= desde:
            env += 1
    n = 1 + len(comum.ler_json(comum.pasta(CID, vid) / "roteiro.json", {}).get("cortes", []))
    if env + n > lim:
        comum.painel("hermes", f"Finanças: {env} envios nas últimas 24h; o limite é {lim}. Produzo no próximo horário.", CID, vid, "alerta")
        print(f"::notice::{env} envios em 24h (limite {lim}); fica pra próxima rodada"); return
    try:
        produzir(vid, None, True, dia)
    except comum.SemVerba as s:
        comum.painel("orfeu", f"pausa: {s}. Continuo na próxima rodada (a voz já gravada fica guardada).", CID, vid, "alerta")
        print(f"::warning::{s}")


if __name__ == "__main__":
    if "--auto" in sys.argv:
        automatico()
    else:
        a = [x for x in sys.argv[1:] if not x.startswith("--")]
        dia = next((x.split("=", 1)[1] for x in sys.argv if x.startswith("--dia=")), None)
        produzir(a[0], a[1] if len(a) > 1 and a[1] else None, publicar_agora="--sem-publicar" not in sys.argv,
                 dia=datetime.strptime(dia, "%Y-%m-%d").date() if dia else None)
