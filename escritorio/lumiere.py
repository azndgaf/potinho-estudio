"""Lumière · edição. Monta o Short: abertura da marca, mergulho no potinho, Ken Burns suave, transições
de fade, poeira dourada, legendas sincronizadas, CTA, trilha abaixada sob a voz e som final normalizado."""
import json, random, re, subprocess, sys, zlib
import numpy as np
from PIL import ImageFont
from . import comum
from .orfeu import sem_tags

FPS, W, H = 30, 1080, 1920
T = 0.70          # duração das transições
D = 2.0           # abertura antes da narração (3,0 quando o canal tem a vinheta do pote: assets/<canal>/intro.mp4)
D_VINHETA = 3.0
COMUM = comum.ASSETS / "comum"
FONTE = str(COMUM / "Anton-Regular.ttf")


def run(cmd):
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode:
        raise RuntimeError("ffmpeg: " + r.stderr[-1500:])


def enc(arq):
    return ["-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", "-r", str(FPS), str(arq)]


def ease(x):
    return f"(3*pow({x},2)-2*pow({x},3))"


def ken_burns(src, dur, mov, arq, extra=""):
    n = max(2, int(round(dur * FPS)))
    z0, z1, cx0, cy0, cx1, cy1 = mov
    p = ease(f"(on/{n-1})")
    vf = (f"scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,"
          f"zoompan=z='{z0}+({z1}-{z0})*{p}':x='(iw-iw/zoom)*({cx0}+({cx1}-{cx0})*{p})':"
          f"y='(ih-ih/zoom)*({cy0}+({cy1}-{cy0})*{p})':d={n}:s={W}x{H}:fps={FPS},setsar=1{extra},format=yuv420p")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-i", src, "-vf", vf, "-frames:v", str(n), *enc(arq)])


def clipe(src, dur, arq):
    n = max(2, int(round(dur * FPS)))
    vf = (f"fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
          f"scale=iw*(1+0.06*n/{n}):-1:eval=frame,crop={W}:{H},setsar=1,format=yuv420p")
    run(["ffmpeg", "-y", "-v", "error", "-stream_loop", "-1", "-i", src, "-vf", vf, "-frames:v", str(n), *enc(arq)])


def abertura_marca(marca, dur, arq):
    n = int(round(dur * FPS)); p = ease(f"(on/{n-1})")
    vf = (f"scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,"
          f"zoompan=z='1.0+0.07*{p}':x='(iw-iw/zoom)*0.5':y='(ih-ih/zoom)*0.6':d={n}:s={W}x{H}:fps={FPS},"
          f"fade=t=in:st=0:d=0.6,setsar=1,format=yuv420p")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-i", marca, "-vf", vf, "-frames:v", str(n), *enc(arq)])


def vinheta(intro, dur, arq):
    """A vinheta padrão do canal (o pote da marca se abrindo), cortada no tamanho da abertura."""
    run(["ffmpeg", "-y", "-v", "error", "-i", str(intro), "-vf", f"fps={FPS},scale={W}:{H},setsar=1,format=yuv420p",
         "-t", f"{dur:.3f}", *enc(arq)])


def _atempo(v):
    """atempo só aceita 0,5 a 2: encadeia quando passa disso."""
    f = []
    while v > 2.0:
        f.append("atempo=2.0"); v /= 2.0
    while v < 0.5:
        f.append("atempo=0.5"); v /= 0.5
    return ",".join(f + [f"atempo={v:.4f}"])


def vinheta_mergulho(intro, t_nuvem, dur, arq, wav):
    """Vinheta do Gemini (o pote abre, a câmera mergulha e tudo vira nuvem) no ritmo da voz:
    a parte do pote cabe até o narrador dizer "Episódio de hoje" (t_nuvem) e a nuvem preenche o resto,
    onde a legenda escreve o nome do episódio. Marcas do clipe em <intro>.json: ini e nuvem (segundos)."""
    m = comum.ler_json(intro.with_suffix(".json"), {})
    ini, nuv = float(m.get("ini", 0.3)), float(m.get("nuvem", 3.8))
    src = float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(intro)],
                               capture_output=True, text=True).stdout.strip())
    ta = min(max(0.9, t_nuvem), dur - 0.4)
    sa, sb = (nuv - ini) / ta, (src - nuv) / max(0.4, dur - ta)
    fc = (f"[0:v]trim={ini}:{nuv},setpts=(PTS-STARTPTS)/{sa:.4f}[a];[0:v]trim={nuv}:{src},setpts=(PTS-STARTPTS)/{sb:.4f}[b];"
          f"[a][b]concat=n=2:v=1:a=0,fps={FPS},scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H},"
          f"setsar=1,format=yuv420p[v]")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(intro), "-filter_complex", fc, "-map", "[v]", "-t", f"{dur:.3f}", *enc(arq)])
    af = (f"[0:a]atrim={ini}:{nuv},asetpts=PTS-STARTPTS,{_atempo(sa)}[x];[0:a]atrim={nuv}:{src},asetpts=PTS-STARTPTS,{_atempo(sb)}[y];"
          f"[x][y]concat=n=2:v=0:a=1,atrim=0:{dur:.3f},afade=t=out:st={max(0, dur - 0.9):.3f}:d=0.9[s]")
    run(["ffmpeg", "-y", "-v", "error", "-i", str(intro), "-filter_complex", af, "-map", "[s]", "-ar", "48000", str(wav)])


def mergulho_pote(pote, dur, arq):
    """Empurra devagar e mergulha no potinho, com um brilho quente suave no fim (sem flash)."""
    n = int(round(dur * FPS)); k = int(n * 0.40)
    brilho = ("color=c=0xFFE7B8:s=1080x1920:r=30:d=%s,format=rgba,"
              "geq=r='r(X,Y)':g='g(X,Y)':b='b(X,Y)':a='200*pow(clip((T-%.2f)/0.7,0,1),2)'" % (dur, dur - 0.7))
    fc = (f"[0:v]scale=1620:2880:force_original_aspect_ratio=increase,crop=1620:2880,"
          f"zoompan=z='if(lt(on,{k}),1+0.05*on/{k},1.05+2.3*pow((on-{k})/{n-k},2.2))':"
          f"x='(iw-iw/zoom)*0.5':y='(ih-ih/zoom)*0.68':d={n}:s={W}x{H}:fps={FPS},setsar=1,format=yuv420p[b];"
          f"{brilho}[g];[b][g]overlay=format=auto,format=yuv420p[v]")
    run(["ffmpeg", "-y", "-v", "error", "-loop", "1", "-framerate", str(FPS), "-i", pote,
         "-filter_complex", fc, "-map", "[v]", "-frames:v", str(n), *enc(arq)])


def movimento(rng, largura_maior):
    """Movimentos suaves variados; imagens deitadas ganham panorâmica lateral."""
    if largura_maior:
        a, b = rng.choice([(0.15, 0.85), (0.85, 0.15)])
        return (1.0, 1.08, a, 0.5, b, 0.5)
    op = [(1.0, 1.22, 0.5, 0.5, 0.5, 0.42), (1.25, 1.03, 0.5, 0.4, 0.5, 0.5), (1.05, 1.28, 0.45, 0.55, 0.58, 0.38),
          (1.22, 1.0, 0.6, 0.35, 0.5, 0.5), (1.0, 1.20, 0.5, 0.65, 0.5, 0.45), (1.15, 1.32, 0.4, 0.5, 0.6, 0.45)]
    return op[rng.integers(len(op))]


# ---------------- legendas ----------------
def blocos(palavras):
    """Junta palavras em blocos de 1 a 4 (quebra em pontuação), como as legendas dos vídeos do canal."""
    out, atual = [], []
    for i, p in enumerate(palavras):
        atual.append(p)
        txt = " ".join(x["w"] for x in atual)
        fim_frase = re.search(r"[.,!?;:…]$", p["w"])
        prox_cena = i + 1 < len(palavras) and palavras[i + 1]["cena"] != p["cena"]
        if fim_frase or prox_cena or len(atual) >= 4 or len(txt) >= 18:
            out.append(atual); atual = []
    if atual:
        out.append(atual)
    return out


def ass_legendas(t, roteiro, estilo, fim_total, cta_ini, primeira_imagem, ep=""):
    fonte = ImageFont.truetype(FONTE, 112)
    cor = estilo["destaque"]
    destaques = [(d.upper(), ci) for ci, c in enumerate(roteiro["cenas"]) for d in c.get("destaques", [])]
    ass = ("[Script Info]\nScriptType: v4.00+\nPlayResX: 1080\nPlayResY: 1920\nWrapStyle: 0\n\n[V4+ Styles]\n"
           "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n"
           f"Style: Cap,Anton,112,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,1,0,1,{estilo.get('contorno', 7)},4,2,50,50,560,1\n"
           "Style: Ep,Anton,120,&H0066D9FF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,6,0,1,6,4,8,50,50,230,1\n"
           "Style: Nome,Anton,104,&H00FFFFFF,&H00FFFFFF,&H00000000,&H96000000,0,0,0,0,100,100,2,0,1,7,4,8,90,90,390,1\n\n"
           "[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n")

    def ts(x):
        x = max(0, x); return f"{int(x//3600)}:{int(x%3600//60):02d}:{x%60:05.2f}"
    entra = r"{\fad(260,150)\fscx90\fscy90\t(0,450,\fscx100\fscy100)}"
    pal = t["palavras"]; npf = t.get("prefixo", 0) or 0
    nome = (t.get("episodio") or ep or "").upper().replace("{", "(").replace("}", ")")
    tt = (estilo.get("titulo_tela") or "").upper().replace("{", "(").replace("}", ")")
    capa = r"{\an8\pos(540,300)\fad(0,180)}"      # visível já no quadro 0, no alto (a legenda comum fica embaixo)
    if estilo.get("mergulho") and npf and len(pal) > npf:
        # vinheta curta: o narrador diz só a marca; o título fica escrito do 1º quadro até ~2,4 s dentro do gancho
        sai = pal[npf]["ini"] + D - 0.12
        if tt:
            ass += f"Dialogue: 1,{ts(0)},{ts(sai + 2.4)},Nome,,0,0,0,,{capa}{tt}\n"
        pal = pal[npf:]
    elif npf and len(pal) > npf:
        # o narrador fala "Episódio de hoje: <nome>": o texto grande acompanha a voz, sem legenda comum por cima
        nm = estilo.get("marca_palavras", 0) or 0
        a0, a1 = pal[nm]["ini"] + D, pal[min(nm + 3, npf - 1)]["ini"] + D
        sai = pal[npf]["ini"] + D - (0.12 if estilo.get("mergulho") else 0)
        p_ep, p_nome = (r"{\an5\pos(540,800)}", r"{\an8\pos(540,900)}") if estilo.get("mergulho") else ("", "")
        ass += f"Dialogue: 1,{ts(a0)},{ts(sai)},Ep,,0,0,0,,{p_ep}{entra}EPISÓDIO DE HOJE:\n"
        if nome:
            ass += f"Dialogue: 1,{ts(a1)},{ts(sai)},Nome,,0,0,0,,{p_nome}{entra}{nome}\n"
        pal = pal[npf:]
    elif "vinheta" in estilo:
        ass += f"Dialogue: 1,{ts(D + 0.05)},{ts(D + 1.9)},Ep,,0,0,0,,{entra}EPISÓDIO DE HOJE:\n"
        if nome:
            ass += f"Dialogue: 1,{ts(D + 0.35)},{ts(D + 1.9)},Nome,,0,0,0,,{entra}{nome}\n"
    elif tt:
        # abertura rápida: título escrito por cima do gancho desde o quadro 0
        ass += f"Dialogue: 1,{ts(0)},{ts(min(2.8, max(1.8, (pal[1]['ini'] + D) if len(pal) > 1 else 2.4) + 1.6))},Nome,,0,0,0,,{capa}{tt}\n"
    pop = r"{\fad(140,60)\fscx92\fscy92\t(0,220,\fscx100\fscy100)}"
    bl = [b for b in blocos(pal) if b[0]["ini"] + D < cta_ini - 0.05]
    for k, b in enumerate(bl):
        a = b[0]["ini"] + D
        fim = (bl[k + 1][0]["ini"] + D) if k + 1 < len(bl) else cta_ini
        txt = " ".join(sem_tags(x["w"]) for x in b).upper().strip()
        if not txt:
            continue
        txt = txt.replace("{", "(").replace("}", ")")
        for d, ci in destaques:
            if ci == b[0]["cena"] or ci == b[-1]["cena"]:
                txt = re.sub(re.escape(d), lambda m: "{\\c" + cor + "}" + m.group(0) + "{\\c&HFFFFFF&}", txt)
        plain = re.sub(r"\{[^}]*\}", "", txt)
        larg = fonte.getlength(plain) + len(plain) + 14
        fs = r"{\fs%d}" % int(112 * 940 / larg) if larg > 940 else ""
        pos = r"{\an8\pos(540,140)}" if a < primeira_imagem else ""   # durante o potinho, legenda no alto
        ass += f"Dialogue: 0,{ts(a)},{ts(min(fim, a + 3.0))},Cap,,0,0,0,,{pos}{fs}{pop}{txt}\n"
    return ass


# ---------------- áudio ----------------
def pad_gratis(dur, arq, seed):
    """Trilha de reserva sintetizada (custa zero): pad quente em acordes lentos."""
    SR = 48000; t = np.arange(int(dur * SR)) / SR
    rng = np.random.default_rng(seed)
    progs = [[(110, 164.8, 220, 261.6), (87.3, 130.8, 174.6, 220), (65.4, 130.8, 196, 261.6), (98, 146.8, 196, 246.9)],
             [(73.4, 110, 146.8, 174.6), (58.3, 116.5, 174.6, 233.1), (87.3, 130.8, 174.6, 220), (65.4, 98, 130.8, 164.8)]]
    prog = progs[rng.integers(len(progs))]; passo = dur / len(prog)
    y = np.zeros_like(t)
    for k, fr in enumerate(prog):
        t0, t1 = k * passo, (k + 1) * passo
        w = np.clip((t - t0 + 1.5) / 3, 0, 1) * np.clip((t1 + 1.5 - t) / 3, 0, 1)
        for f in fr:
            y += w * (np.sin(2 * np.pi * f * t) + 0.3 * np.sin(2 * np.pi * 2 * f * t + 1)) * (0.8 + 0.2 * np.sin(2 * np.pi * 0.11 * t + f))
    import scipy.signal as sg
    y = sg.sosfilt(sg.butter(2, 1400, "low", fs=SR, output="sos"), y)
    y *= np.clip(t / 3, 0, 1) * np.clip((dur - t) / 2, 0, 1)
    y = y / (np.abs(y).max() + 1e-9) * 0.6
    st = np.stack([y, y], 1)
    import wave
    with wave.open(str(arq), "wb") as wv:
        wv.setnchannels(2); wv.setsampwidth(2); wv.setframerate(SR); wv.writeframes((st * 32767).astype("<i2").tobytes())


# ---------------- vinhetas em rodízio (09/12/2026) ----------------
def escolher_vinheta(cid, vid):
    """Várias aberturas em assets/<canal>/intros/NN.mp4 (som junto no mp4 ou em NN.wav ao lado).
    Cada vídeo leva a menos usada; nunca a mesma do vídeo anterior; o mesmo vídeo refeito leva a mesma.
    Sem a pasta, usa a vinheta única assets/<canal>/intro.mp4 + intro.wav."""
    pasta = comum.ASSETS / cid / "intros"
    opcoes = sorted(pasta.glob("*.mp4")) if pasta.exists() and vinhetas_novas(cid) else []
    if not opcoes:
        return comum.ASSETS / cid / "intro.mp4", comum.ASSETS / cid / "intro.wav"
    reg_arq = comum.FILA / cid / "_vinhetas.json"
    reg = comum.ler_json(reg_arq, {"usos": {}, "por_video": {}, "ultima": None})
    nome = reg["por_video"].get(vid)
    if nome not in [o.name for o in opcoes]:
        cand = [o.name for o in opcoes if o.name != reg.get("ultima")] or [o.name for o in opcoes]
        menor = min(reg["usos"].get(n, 0) for n in cand)
        cand = [n for n in cand if reg["usos"].get(n, 0) == menor]
        nome = cand[zlib.crc32(vid.encode()) % len(cand)]
        reg["usos"][nome] = reg["usos"].get(nome, 0) + 1
        reg["por_video"][vid] = nome; reg["ultima"] = nome
        comum.gravar_json(reg_arq, reg)
    mp4 = pasta / nome
    wav = mp4.with_suffix(".wav")
    tem_audio = subprocess.run(["ffprobe", "-v", "error", "-select_streams", "a", "-show_entries", "stream=index",
                                "-of", "csv=p=0", str(mp4)], capture_output=True, text=True).stdout.strip()
    return mp4, (wav if wav.exists() else (mp4 if tem_audio else None))


def _titulo_tela(c, vid):
    """Título ESCRITO no 1º quadro (10/12/2026: no feed o Short já começa tocando, o 1º quadro é a capa).
    roteiro.titulo_tela > roteiro.episodio > título do YouTube sem hashtag/emoji."""
    r = comum.ler_json(comum.pasta(c["id"], vid) / "roteiro.json", {})
    t = r.get("titulo_tela") or r.get("episodio") or re.sub(r"#\S+", "", r.get("titulo_youtube", ""))
    t = re.sub(r"[^\w\s.,!?:'’\-–—()%$&/ÀÁÂÃÇÉÊÍÓÔÕÚÜàáâãçéêíóôõúü]", "", t)
    return re.sub(r"\s+", " ", t).strip()


def vinhetas_novas(cid):
    """As vinhetas em rodízio só entram depois do OK do Victor (vinhetas: ligadas no canal) ou numa prévia."""
    import os
    c = next((x for x in comum.canais(False) if x["id"] == cid), {})
    return c.get("vinhetas") == "ligadas" or os.environ.get("PREVIA_VINHETAS") == "1"


def tem_vinheta(cid):
    pasta = comum.ASSETS / cid / "intros"
    return (comum.ASSETS / cid / "intro.mp4").exists() or (pasta.exists() and any(pasta.glob("*.mp4")))


# ---------------- montagem ----------------
def montar(c, vid, imagens, sons, trilha_arq):
    global D
    cid = c["id"]
    intro, som_intro = escolher_vinheta(cid, vid)
    som_intro = som_intro or comum.ASSETS / cid / "__sem_som__"
    comum.anotar(cid, vid, vinheta=intro.name)
    rapida = c.get("abertura") == "rapida"      # canal sem marca na abertura: a voz começa já no primeiro quadro (gancho)
    mergulho = intro.exists() and intro.with_suffix(".json").exists()   # vinheta nova: a voz já começa em cima dela
    D = 0.35 if mergulho else (D_VINHETA if intro.exists() else (0.25 if rapida else 2.0))
    pasta = comum.pasta(cid, vid)
    r = comum.ler_json(pasta / "roteiro.json"); t = comum.ler_json(pasta / "tempos.json")
    trab = comum.TRAB / cid / vid / "edicao"; trab.mkdir(parents=True, exist_ok=True)
    narr = comum.TRAB / cid / vid / "narracao.mp3"
    rng = np.random.default_rng(zlib.crc32(vid.encode()))
    from . import aprendizado
    i_estilo, _ = aprendizado.escolher(c, "estilo_legenda", list(range(len(c["estilos_legenda"]))))
    estilo = dict(c["estilos_legenda"][i_estilo])
    if intro.exists():
        estilo["vinheta"] = True
    n_marca = len(str(c.get("marca_falada") or "").split()) if mergulho else 0
    estilo["marca_palavras"] = n_marca
    estilo["mergulho"] = mergulho
    estilo["titulo_tela"] = _titulo_tela(c, vid)
    comum.anotar(cid, vid, estilo_legenda=i_estilo)
    fim = t["duracao"] + D + 1.6
    lim = [x + D for x in t["cenas"]]          # início de cada cena (tempo do vídeo)
    n_cenas = len(r["cenas"])
    cta_ini = lim[-1]
    comum.painel("lumiere", "montando as cenas", cid, vid)

    # Segmentos: (nome, função ou None, início, fim, transição, imagem)
    # cena 0 (gancho) começa no mergulho do potinho e termina na imagem c01; cenas 1..n-2 usam c02..; última = CTA.
    trans = ["fade", "fade", "fadeblack", "dissolve"]
    gancho = lim[1] - lim[0]
    fim_pote = lim[0] + min(2.6, gancho - 0.9)
    npf = t.get("prefixo", 0) or 0
    if npf and len(t["palavras"]) > npf:      # o potinho do episódio fica na tela enquanto o narrador fala o nome
        fim_pote = max(fim_pote, t["palavras"][npf - 1]["fim"] + D + 0.45)
        if fim_pote > lim[1] - 0.9:
            fim_pote = lim[1]
    if fim_pote < lim[0] + 1.2 or rapida:
        fim_pote = lim[1]
    ini_musica = (D - 1.2) if intro.exists() else 0
    if mergulho:
        pal0 = t["palavras"]
        sai = (pal0[npf]["ini"] + D - 0.12) if npf and len(pal0) > npf else D + 2.2
        t_ep = (pal0[npf - 1]["fim"] + D - 0.1) if npf else sai - 0.3     # a nuvem chega quando a marca termina de ser dita
        fim_pote = lim[1] if lim[1] - sai < 3.6 else sai + 2.6
        ini_musica = sai - 0.6
        som_intro = trab / "vinheta.wav"
        segs = [("s00_vinheta", lambda d, a: vinheta_mergulho(intro, t_ep, d, a, som_intro), 0.0, sai, None, None),
                ("s01_pote", lambda d, a: ken_burns(imagens["pote"], d, (1.0, 1.14, 0.5, 0.5, 0.5, 0.45), a), sai, fim_pote, "fade", None)]
    elif rapida:
        segs = [("s01_pote", lambda d, a: ken_burns(imagens["pote"], d, (1.0, 1.16, 0.5, 0.5, 0.5, 0.44), a), 0.0, fim_pote, None, None)]
    elif intro.exists():
        segs = [("s00_vinheta", lambda d, a: vinheta(intro, d, a), 0.0, D - 0.35, None, None),
                ("s01_pote", lambda d, a: mergulho_pote(imagens["pote"], d, a), D - 0.35, fim_pote, "fade", None)]
    else:
        segs = [("s00_marca", lambda d, a: abertura_marca(str(comum.ASSETS / cid / "marca.jpg"), d, a), 0.0, D - 0.6, None, None),
                ("s01_pote", lambda d, a: mergulho_pote(imagens["pote"], d, a), D - 0.6, fim_pote, "fadeblack", None)]
    if fim_pote < lim[1]:
        segs.append(("s02_c01", None, fim_pote, lim[1], "fade", imagens["c01"]))
    for i in range(1, n_cenas - 1):
        segs.append((f"s{i+2:02d}_c{i+1:02d}", None, lim[i], lim[i + 1], trans[int(rng.integers(len(trans)))],
                     imagens.get(f"c{i+1:02d}") or imagens["pote"]))
    segs.append(("s99_cta", lambda d, a: ken_burns(imagens["pote"], d, (1.0, 1.06, 0.5, 0.6, 0.5, 0.6), a, ",eq=brightness=-0.10"),
                 cta_ini, fim, "fade", None))
    feitos = []
    for j, (nome, fn, a, b, tr, src) in enumerate(segs):
        dur = (b - a) + (T if j < len(segs) - 1 else 0)
        arq = trab / f"{nome}.mp4"
        if fn:
            fn(round(dur, 3), arq)
        else:
            if src.endswith(".mp4"):
                clipe(src, dur, arq)
            else:
                from PIL import Image
                w0, h0 = Image.open(src).size
                ken_burns(src, dur, movimento(rng, w0 > h0 * 0.9), arq)
        feitos.append((arq, a, tr))

    # corrente de transições + poeira + cor
    comum.painel("lumiere", "juntando transições, poeira dourada e cor", cid, vid)
    ins, fc = [], ""
    for i, (arq, a, tr) in enumerate(feitos):
        ins += ["-i", str(arq)]
        fc += f"[{i}:v]fps={FPS},settb=AVTB,setpts=PTS-STARTPTS,format=yuv420p[s{i}];"
    cur = "s0"
    for i, (arq, a, tr) in enumerate(feitos[1:], start=1):
        fc += f"[{cur}][s{i}]xfade=transition={tr}:duration={T}:offset={a:.3f}[x{i}];"; cur = f"x{i}"
    di = len(feitos)
    grade = [("1.05", "1.08", "1.0"), ("1.06", "1.02", "0.98"), ("1.04", "1.12", "1.02")][int(rng.integers(3))]
    po = float(c.get("poeira", 0.40))   # 11/12/2026: o Vice em 3D não usa a poeira dourada do Potinho
    if po > 0:
        ins += ["-stream_loop", "-1", "-i", str(COMUM / "poeira.mp4")]
        fc += (f"[{di}:v]scale={W}:{H},format=gbrp,colorchannelmixer=rr=1:gg=0.82:bb=0.5[du];"
               f"[{cur}]format=gbrp[bg];[bg][du]blend=all_mode=screen:all_opacity={po:.2f},"
               f"eq=contrast={grade[0]}:saturation={grade[1]}:gamma={grade[2]},vignette=angle=PI/4.2,noise=alls=5:allf=t,format=yuv420p[v]")
    else:
        fc += f"[{cur}]eq=contrast=1.04:saturation=1.06,vignette=angle=PI/5,noise=alls=3:allf=t,format=yuv420p[v]"
    visual = trab / "visual.mp4"
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", "[v]", "-t", f"{fim:.3f}",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "17", "-pix_fmt", "yuv420p", str(visual)])

    # legendas + CTA + áudio
    comum.painel("lumiere", "legendas, CTA e mixagem", cid, vid)
    from .orfeu import nome_episodio
    (trab / "legendas.ass").write_text(ass_legendas(t, r, estilo, fim, cta_ini, 0.0 if (rapida or mergulho) else fim_pote, nome_episodio(r)), encoding="utf-8")
    cta_p = [p for p in t["palavras"] if p["cena"] == n_cenas - 1]
    alvo = c.get("cta_alvos") or ["coment", "curt", "inscrev", "sininho"]   # palavras da fala que acendem cada botão
    t_rows = []
    for k, a in enumerate(alvo):
        x = next((p["ini"] + D for p in cta_p if p["w"].lower().startswith(a)), None)
        t_rows.append(x if x else cta_ini + 0.6 + 0.9 * k)
    ys = [470, 640, 810, 980]
    ins = ["-i", str(visual), "-i", str(narr)]
    fc = f"[0:v]ass={trab}/legendas.ass:fontsdir={COMUM}[v0];"; cur = "v0"
    for i, (tt, y) in enumerate(zip(t_rows, ys)):
        ins += ["-loop", "1", "-framerate", str(FPS), "-t", f"{fim:.3f}", "-i", str(comum.ASSETS / cid / f"row{i}.png") if (comum.ASSETS / cid / f"row{i}.png").exists() else str(COMUM / f"row{i}.png")]
        fc += (f"[{2+i}:v]format=rgba,fade=t=in:st={tt:.2f}:d=0.18:alpha=1[r{i}];"
               f"[{cur}][r{i}]overlay=x='(W-w)/2+if(lt(t,{tt:.2f}+0.22),(1-(t-{tt:.2f})/0.22)*-140,0)':y={y}:enable='gte(t,{tt:.2f})'[v{i+1}];")
        cur = f"v{i+1}"
    nxt = 6
    if not trilha_arq:
        trilha_arq = str(trab / "pad.wav"); pad_gratis(fim, trilha_arq, int(rng.integers(1 << 30)))
    ins += ["-stream_loop", "-1", "-i", trilha_arq]
    mi = nxt; nxt += 1
    mix = [f"[nar]"]
    fc += (f"[1:a]aresample=48000,aformat=channel_layouts=stereo,adelay={int(D*1000)}|{int(D*1000)},apad,asplit=2[nar][sc];"
           f"[{mi}:a]aresample=48000,aformat=channel_layouts=stereo,atrim=0:{fim:.3f},volume=0.30,"
           f"afade=t=in:st={max(0, ini_musica):.2f}:d=1.2,afade=t=out:st={fim-1.6:.2f}:d=1.6[mus0];"
           f"[mus0][sc]sidechaincompress=threshold=0.03:ratio=6:attack=40:release=600[mus];")
    mix.append("[mus]")
    if intro.exists() and som_intro.exists():       # som da vinheta (trava, tampa e brilho)
        ins += ["-i", str(som_intro)]
        fc += f"[{nxt}:a]aresample=48000,aformat=channel_layouts=stereo,volume={0.6 if mergulho else 0.8},apad[vin];"
        mix.append("[vin]"); nxt += 1
    for ci, arq in (sons or {}).items():
        ci = int(ci)
        if ci >= len(lim):
            continue
        ins += ["-i", arq]
        at = int(lim[ci] * 1000)
        fc += f"[{nxt}:a]aresample=48000,aformat=channel_layouts=stereo,volume=0.32,afade=t=out:st=2.6:d=1.2,adelay={at}|{at}[fx{nxt}];"
        mix.append(f"[fx{nxt}]"); nxt += 1
    for i, tt in enumerate(t_rows):
        ins += ["-f", "lavfi", "-t", "0.25", "-i", f"sine=f={660+i*110}:r=48000"]
        fc += (f"[{nxt}:a]volume='0.35*exp(-t*18)':eval=frame,adelay={int(tt*1000)}|{int(tt*1000)},"
               f"aformat=channel_layouts=stereo,apad[p{i}];")
        mix.append(f"[p{i}]"); nxt += 1
    fc += (f"{''.join(mix)}amix=inputs={len(mix)}:duration=longest:normalize=0,atrim=0:{fim:.3f},"
           f"afade=t=out:st={fim-0.5:.2f}:d=0.5,loudnorm=I=-14:TP=-1.5:LRA=11[a]")
    final = comum.TRAB / cid / vid / "final.mp4"
    run(["ffmpeg", "-y", "-v", "error", *ins, "-filter_complex", fc, "-map", f"[{cur}]", "-map", "[a]",
         "-c:v", "libx264", "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p",
         "-c:a", "aac", "-b:a", "192k", "-ar", "48000", "-movflags", "+faststart", "-t", f"{fim:.3f}", str(final)])
    comum.mudar_estado(cid, vid, "renderizado")
    comum.painel("lumiere", f"vídeo montado ({fim:.1f}s) ✔", cid, vid)
    return str(final), fim
