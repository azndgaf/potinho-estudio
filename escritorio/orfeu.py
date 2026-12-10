"""Orfeu · voz, sons e trilha. Grava a narração (com o tempo de cada palavra), escolhe efeitos e trilha,
sempre reaproveitando a biblioteca antes de gastar créditos."""
import random, re, subprocess, unicodedata
from . import comum, apis

TAG = re.compile(r"\[[^\]]{1,40}\]")


def sem_tags(s):
    return re.sub(r"\s{2,}", " ", TAG.sub("", s)).strip()


def _n(ch):
    ch = unicodedata.normalize("NFKD", ch.lower())
    ch = "".join(x for x in ch if not unicodedata.combining(x))
    return ch if ch.isalnum() else ""


# ---------------- vozes ----------------
def escolher_voz(c):
    cid = c["id"]
    cache = comum.FILA / cid / "_vozes.json"
    dados = comum.ler_json(cache, {"usos": {}})
    vozes = apis.eleven_vozes()
    if c.get("vozes"):
        vozes = [v for v in vozes if v["name"] in c["vozes"]]
    else:
        minhas = [v for v in vozes if v.get("category") in ("cloned", "generated", "professional")]
        vozes = minhas or vozes
    if not vozes:
        raise RuntimeError("nenhuma voz disponível no ElevenLabs")
    from . import aprendizado
    nome, _ = aprendizado.escolher(c, "voz", [x["name"] for x in vozes])
    v = next(x for x in vozes if x["name"] == nome)
    dados["usos"][v["voice_id"]] = dados["usos"].get(v["voice_id"], 0) + 1
    dados["nomes"] = {x["voice_id"]: x["name"] for x in vozes}
    comum.gravar_json(cache, dados)
    return v


# ---------------- tempos ----------------
def _tempos_de_alinhamento(al, cenas):
    """Mapeia cada palavra (sem marcações) no alinhamento por letra do ElevenLabs."""
    chars = al["characters"]; ini = al["character_start_times_seconds"]; fim = al["character_end_times_seconds"]
    texto = "".join(chars)
    # remove marcações [..] do alinhamento
    vivo = [True] * len(chars)
    for m in TAG.finditer(texto):
        for k in range(m.start(), m.end()):
            vivo[k] = False
    fluxo = [(_n(ch), k) for k, ch in enumerate(chars) if vivo[k] and _n(ch)]
    pos = 0
    palavras, limites = [], []
    for ci, cena in enumerate(cenas):
        primeira = None
        for w in sem_tags(cena["fala"]).split():
            alvo = "".join(_n(x) for x in w)
            if not alvo:
                continue
            # procura a palavra a partir da posição atual (tolerante a pequenas diferenças)
            achou = None
            for p in range(pos, min(pos + 40, len(fluxo))):
                if "".join(x[0] for x in fluxo[p:p + len(alvo)]) == alvo:
                    achou = p; break
            if achou is None:      # número normalizado etc.: avança proporcionalmente
                achou = min(pos, len(fluxo) - 1)
                fimp = min(achou + max(1, len(alvo)) - 1, len(fluxo) - 1)
            else:
                fimp = achou + len(alvo) - 1
            a, b = ini[fluxo[achou][1]], fim[fluxo[fimp][1]]
            palavras.append({"w": w, "ini": a, "fim": max(b, a + 0.05), "cena": ci})
            if primeira is None:
                primeira = a
            pos = fimp + 1
        limites.append(primeira if primeira is not None else (palavras[-1]["fim"] if palavras else 0.0))
    return palavras, limites


def _duracao(arq):
    return float(subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", arq],
                                capture_output=True, text=True).stdout.strip() or 0)


def _tempos_proporcionais(arq, cenas):
    """Plano B sem alinhamento: espalha as palavras pelo áudio pelo tamanho de cada uma."""
    dur = _duracao(arq)
    ws = [(ci, w) for ci, c in enumerate(cenas) for w in sem_tags(c["fala"]).split()]
    pesos = [len(w) + 2 for _, w in ws]; tot = sum(pesos); acc = 0
    palavras, limites, vistos = [], [], set()
    for (ci, w), p in zip(ws, pesos):
        a = 0.15 + (dur - 0.4) * acc / tot; acc += p; b = 0.15 + (dur - 0.4) * acc / tot
        palavras.append({"w": w, "ini": a, "fim": b, "cena": ci})
        if ci not in vistos:
            vistos.add(ci); limites.append(a)
    return palavras, limites


def _expandir(palavra, idioma):
    """Palavra -> lista de pedaços normalizados; números viram extenso (o roteiro e o Whisper escrevem diferente:
    'trezentos' x '300', '%' x 'por cento')."""
    lang = "pt_BR" if idioma.startswith("pt") else "en"
    w = palavra.replace("%", " %").replace("R$", "").replace("$", " ").replace("-", " ").replace("–", " ")
    out = []
    for tk in w.split():
        if tk == "%":
            out += ["por", "cento"] if lang == "pt_BR" else ["percent"]; continue
        nums = re.sub(r"[^0-9,\.]", "", tk)
        if nums and re.search(r"\d", nums):
            try:
                from num2words import num2words
                if lang == "pt_BR":
                    v = float(nums.replace(".", "").replace(",", ".")) if ("," in nums or re.search(r"\.\d{3}", nums)) else float(nums)
                else:
                    v = float(nums.replace(",", ""))
                txt = num2words(int(v) if v == int(v) else v, lang=lang)
                resto = re.sub(r"[0-9,\.]", " ", tk)
                out += ["".join(_n(x) for x in p) for p in (txt + " " + resto).replace("-", " ").split()]
                continue
            except Exception:
                pass
        n = "".join(_n(x) for x in tk)
        if n:
            out += SINONIMOS.get(n, [n])
    return [x for x in out if x]


# 08/12/2026: o roteiro escreve como se fala ("pra", "pro") e o Whisper escreve a forma padrão ("para", "para o");
# sem isso, trechos com muito "pra" casavam só 66% das palavras e a legenda era recusada.
SINONIMOS = {"pra": ["para"], "pro": ["para", "o"], "pros": ["para", "os"], "pras": ["para", "as"],
             "ta": ["esta"], "to": ["estou"], "ce": ["voce"], "num": ["em", "um"], "numa": ["em", "uma"]}


def _tempos_whisper(arq, cenas, idioma="en"):
    """Tempo de cada palavra para vozes sem alinhamento (Gemini): reconhece a narração com o Whisper (grátis, roda
    no Actions) e casa palavra a palavra com o roteiro; o que não casar é interpolado."""
    # 1º passe SEM dica: é o mais confiável pra achar fala fora do roteiro (com dica, o Whisper às vezes "repete"
    # o texto da dica). Se acusar fala extra, recusa. Se casar pouco (nomes difíceis), tenta com dica só pros tempos.
    r = _tempos_whisper_passe(arq, cenas, idioma, False)
    if r[2] >= 0.85:
        return r
    r2 = _tempos_whisper_passe(arq, cenas, idioma, True, conferir=False)
    return r2 if r2[2] > r[2] else r


def _tempos_whisper_passe(arq, cenas, idioma, com_dica, conferir=True, so_conferir=False):
    import difflib
    from faster_whisper import WhisperModel
    modelo = WhisperModel("base.en" if idioma.startswith("en") else "small", device="cpu", compute_type="int8")
    texto = " ".join(sem_tags(c["fala"]) for c in cenas)
    # decodifica com o ffmpeg (não depende do PyAV, que mudou de versão e quebrou o decode do faster-whisper)
    import numpy as np
    pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(arq), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"],
                         capture_output=True, check=True).stdout
    onda = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0
    # temperatura 0 e sem condicionar no texto anterior: resultado igual a cada execução e menos "eco" da dica
    segs, _ = modelo.transcribe(onda, language=idioma[:2], word_timestamps=True, initial_prompt=texto[:400] if com_dica else None,
                                vad_filter=False, beam_size=5, temperature=0.0, condition_on_previous_text=False)
    ouv = []
    for sg in segs:
        for w in (sg.words or []):
            pedacos = _expandir(w.word, idioma)
            a0, a1 = float(w.start), float(w.end)
            for i, pd in enumerate(pedacos):     # número por extenso: divide o tempo da palavra entre os pedaços
                ouv.append((pd, a0 + (a1 - a0) * i / len(pedacos), a0 + (a1 - a0) * (i + 1) / len(pedacos)))
    rot = [(ci, w) for ci, c in enumerate(cenas) for w in sem_tags(c["fala"]).split()]
    # cada palavra do roteiro vira 1+ pedaços; o tempo dela vai do 1º ao último pedaço casado
    ped, dono = [], []
    for k, (_, w) in enumerate(rot):
        for pd in (_expandir(w, idioma) or ["_"]):
            ped.append(pd); dono.append(k)
    t_ped = [None] * len(ped)
    sm = difflib.SequenceMatcher(a=ped, b=[x[0] for x in ouv], autojunk=False)
    for bl in sm.get_matching_blocks():
        for k in range(bl.size):
            t_ped[bl.a + k] = (ouv[bl.b + k][1], ouv[bl.b + k][2])
    tempos = [None] * len(rot)
    for i, tp in enumerate(t_ped):
        if tp:
            k = dono[i]
            tempos[k] = tp if tempos[k] is None else (min(tempos[k][0], tp[0]), max(tempos[k][1], tp[1]))
    rot = [(ci, w, "") for ci, w in rot]
    dur = _duracao(str(arq))
    # interpola os buracos (números falados por extenso, palavras que o Whisper ouviu diferente)
    k = 0
    while k < len(rot):
        if tempos[k] is not None:
            k += 1; continue
        j = k
        while j < len(rot) and tempos[j] is None:
            j += 1
        a = tempos[k - 1][1] if k > 0 else 0.1
        b = tempos[j][0] if j < len(rot) else dur - 0.1
        pesos = [len(rot[m][1]) + 2 for m in range(k, j)]; tot = sum(pesos) or 1; acc = 0
        for m in range(k, j):
            x0 = a + (b - a) * acc / tot; acc += pesos[m - k]; x1 = a + (b - a) * acc / tot
            tempos[m] = (x0, max(x1, x0 + 0.05))
        k = j
    palavras, limites, vistos = [], [], set()
    for (ci, w, _), (a, b) in zip(rot, tempos):
        palavras.append({"w": w, "ini": a, "fim": max(b, a + 0.05), "cena": ci})
        if ci not in vistos:
            vistos.add(ci); limites.append(a)
    casadas = sum(1 for x in t_ped if x)
    # fala que NÃO está no roteiro (ex.: o modelo de voz lendo a instrução em voz alta): recusa o áudio
    usados = set()
    for bl in sm.get_matching_blocks():
        usados.update(range(bl.b, bl.b + bl.size))
    if usados and conferir:
        antes = min(usados); depois = len(ouv) - 1 - max(usados)
        sobra = len(ouv) - len(usados)
        faltam = len(ped) - casadas          # pedaços do roteiro que o Whisper ouviu diferente (números, sotaque)
        extra = sobra - faltam               # o que sobra disso é fala que não existe no roteiro
        if antes > 3 or depois > 3 or extra > max(12, 0.08 * len(ped)):
            raise RuntimeError(f"fala fora do roteiro no áudio ({antes} palavras antes, {depois} depois, {extra} a mais no total)")
    if so_conferir:
        return None
    return palavras, limites, casadas / max(1, len(ped))


def narrar_gemini(c, vid, cenas, trab, n_pref, ep):
    """Narração com a voz do Google (canal com modelos.voz = [gemini]) + tempos pelo Whisper."""
    from . import davinci
    cid = c["id"]
    arq = trab / "narracao.mp3"
    comum.painel("orfeu", "gravando a narração com a voz do Google", cid, vid)
    audio, modelo = apis.gemini_fala(c, " ".join(sem_tags(x["fala"]).strip() for x in cenas))
    arq.write_bytes(audio)
    try:
        palavras, limites, taxa = _tempos_whisper(arq, cenas, c.get("idioma", "en"))
        comum.painel("orfeu", f"legenda sincronizada pelo Whisper ({taxa:.0%} das palavras casadas)", cid, vid)
        if taxa < 0.85:
            raise RuntimeError(f"poucas palavras casadas ({taxa:.0%})")
        origem = f"whisper {taxa:.0%}"
    except Exception as e:
        comum.painel("orfeu", f"alinhamento falhou ({e}); sem legenda sincronizada o vídeo não vai ao ar", cid, vid, "alerta")
        palavras, limites = _tempos_proporcionais(str(arq), cenas)
        origem = "proporcional"
    dur = _duracao(str(arq))
    voz = (c.get("voz_gemini") or {}).get("voz", "gemini")
    t = {"voz": voz, "modelo": modelo, "duracao": dur, "palavras": palavras, "cenas": limites,
         "prefixo": n_pref, "episodio": ep, "alinhamento": origem}
    comum.gravar_json(comum.pasta(cid, vid) / "tempos.json", t)
    if origem != "proporcional":
        davinci.guardar_no_lote(vid, arq, comum.pasta(cid, vid) / "tempos.json")
    comum.painel("orfeu", f"narração pronta ({dur:.1f}s)", cid, vid)
    return t


def prefixo_fala(c, ep):
    """O que o narrador fala antes do roteiro: a marca (se o canal tiver marca_falada) e o nome do episódio."""
    from .lumiere import vinhetas_novas
    m = str(c.get("marca_falada") or "").strip() if vinhetas_novas(c["id"]) else ""
    if m:
        return m          # vinheta curta (10/12): só a marca; o título do episódio vai ESCRITO na tela desde o 1º quadro
    return f"Episódio de hoje: {ep}."


def nome_episodio(r):
    """Nome do episódio que o narrador fala logo depois da vinheta ("Episódio de hoje: ...")."""
    ep = (r.get("episodio") or "").strip()
    if not ep:
        ep = re.split(r",|:| — | - ", (r.get("tema") or "").strip())[0].strip()
    return ep.rstrip(".! ")


def narrar(c, vid):
    from . import davinci
    cid = c["id"]
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json")
    # a fala começa anunciando o episódio; o resto do roteiro não muda
    # (só quando o canal tem a vinheta padrão em assets/<canal>/intro.mp4)
    from .lumiere import tem_vinheta
    ep = nome_episodio(r) if tem_vinheta(cid) else ""
    cenas = [dict(x) for x in r["cenas"]]
    n_pref = 0
    if ep:
        pref = prefixo_fala(c, ep)
        cenas[0]["fala"] = pref + " " + cenas[0]["fala"].strip()
        n_pref = len(pref.split())
    trab = comum.TRAB / cid / vid; trab.mkdir(parents=True, exist_ok=True)
    arq = trab / "narracao.mp3"
    # já gravada num turno anterior: reaproveita (não paga de novo), mas só se áudio e tempos forem o mesmo par
    lote = davinci.baixar_lote(cid, vid)
    if lote and (lote / "narracao.mp3").exists():
        par = comum.ler_json(lote / "tempos.json") or comum.ler_json(comum.pasta(cid, vid) / "tempos.json")
        dur_lote = _duracao(str(lote / "narracao.mp3"))
        if par and abs(dur_lote - par.get("duracao", 0)) < 0.08 and (par.get("prefixo") or 0) == n_pref:
            arq.write_bytes((lote / "narracao.mp3").read_bytes())
            comum.gravar_json(comum.pasta(cid, vid) / "tempos.json", par)
            comum.painel("orfeu", "reaproveitando a narração já gravada (áudio e tempos conferidos)", cid, vid)
            return par
        comum.painel("orfeu", "a narração guardada não bate com os tempos; gravo de novo pra não sair dessincronizado", cid, vid, "alerta")
    if (c.get("modelos", {}).get("voz") or [""])[0] == "gemini":
        return narrar_gemini(c, vid, cenas, trab, n_pref, ep)
    livres = apis.eleven_creditos_livres()
    custo = sum(len(x["fala"]) for x in cenas) + 50
    if livres is not None and livres - custo < c.get("reserva_creditos_eleven", 3000):
        raise comum.SemVerba(f"créditos ElevenLabs baixos ({livres})")
    voz = escolher_voz(c)
    comum.anotar(cid, vid, voz=voz["name"])
    comum.painel("orfeu", f"gravando a narração com a voz {voz['name']}", cid, vid)
    modelos = c["modelos"]["voz"]
    texto_v3 = " ".join(x["fala"].strip() for x in cenas)
    try:
        audio, al, modelo = apis.eleven_fala(c, voz["voice_id"], texto_v3, [m for m in modelos if "v3" in m or "v4" in m] or modelos,
                                             {"stability": 0.5, "similarity_boost": 0.8, "style": 0.35, "use_speaker_boost": True})
    except RuntimeError:
        # modelos sem marcação de emoção: tira os [colchetes] pra não serem lidos em voz alta
        audio, al, modelo = apis.eleven_fala(c, voz["voice_id"], " ".join(sem_tags(x["fala"]) for x in cenas),
                                             [m for m in modelos if "v3" not in m and "v4" not in m] or ["eleven_multilingual_v2"],
                                             {"stability": 0.45, "similarity_boost": 0.8, "style": 0.3, "use_speaker_boost": True})
    arq.write_bytes(audio)
    if al and al.get("characters"):
        palavras, limites = _tempos_de_alinhamento(al, cenas); origem = "elevenlabs"
    else:
        palavras, limites = _tempos_proporcionais(str(arq), cenas); origem = "proporcional"
    dur = _duracao(str(arq))
    t = {"voz": voz["name"], "modelo": modelo, "duracao": dur, "palavras": palavras, "cenas": limites,
         "prefixo": n_pref, "episodio": ep, "alinhamento": origem}
    comum.gravar_json(comum.pasta(cid, vid) / "tempos.json", t)
    # guarda áudio + tempos juntos fora do repositório, pra um turno seguinte não pagar de novo
    davinci.guardar_no_lote(vid, arq, comum.pasta(cid, vid) / "tempos.json")
    comum.painel("orfeu", f"narração pronta ({dur:.1f}s)", cid, vid)
    return t


# ---------------- efeitos e trilha ----------------
def _livres_ok(c, custo):
    livres = apis.eleven_creditos_livres()
    return livres is None or livres - custo > c.get("reserva_creditos_eleven", 3000)


def sons(c, vid):
    """Devolve {indice_cena: arquivo}. Reaproveita a biblioteca; gera no máximo N efeitos novos por vídeo."""
    cid = c["id"]
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json")
    pasta = comum.BIBLIO / "sons"; pasta.mkdir(parents=True, exist_ok=True)
    idx = comum.ler_json(pasta / "indice.json", {})
    novos, out = 0, {}
    for i, x in enumerate(r["cenas"]):
        nome = (x.get("som") or "").strip().lower()
        if not nome:
            continue
        k = comum.slug(nome, 40)
        if k not in idx:
            # tenta um parecido que já exista (mesma palavra principal)
            parecido = next((n for n in idx if set(k.split("-")) & set(n.split("-")) - {"of", "the", "a", "and", "in"}), None)
            if parecido:
                k = parecido
            elif novos < c.get("sons_novos_por_video", 2) and _livres_ok(c, 300):
                try:
                    comum.painel("orfeu", f"criando efeito novo: {nome}", cid, vid)
                    (pasta / f"{k}.mp3").write_bytes(apis.eleven_som(c, nome, 4.0))
                    idx[k] = {"descricao": nome, "usos": 0, "criado": comum.agora()}
                    novos += 1
                except Exception as e:
                    comum.painel("orfeu", f"efeito não saiu ({e}); sigo sem ele", cid, vid, "alerta")
                    continue
            else:
                continue
        idx[k]["usos"] = idx[k].get("usos", 0) + 1
        out[i] = str(pasta / f"{k}.mp3")
    comum.gravar_json(pasta / "indice.json", idx)
    return out


def trilha(c, vid):
    """Escolhe uma trilha da biblioteca; só compõe nova enquanto a biblioteca é pequena."""
    cid = c["id"]
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json")
    pasta = comum.BIBLIO / "trilhas"; pasta.mkdir(parents=True, exist_ok=True)
    idx = comum.ler_json(pasta / "indice.json", {})
    desejo = r.get("trilha", "soft cinematic historical documentary underscore")
    if len(idx) < c.get("trilhas_na_biblioteca", 8) and _livres_ok(c, 1200):
        try:
            comum.painel("orfeu", "compondo uma trilha nova pra biblioteca", cid, vid)
            k = f"t{len(idx)+1:02d}-{comum.slug(desejo, 30)}"
            prompt = (desejo + ". Instrumental underscore for narration, soft and steady, no vocals, no drums solo, "
                      "gentle dynamics, loopable, no sudden loud hits.")
            (pasta / f"{k}.mp3").write_bytes(apis.eleven_musica(c, prompt, 60))
            idx[k] = {"descricao": desejo, "usos": 0, "criado": comum.agora()}
        except Exception as e:
            comum.painel("orfeu", f"trilha nova não saiu ({e}); uso a biblioteca", cid, vid, "alerta")
    if not idx:
        return None   # Lumière usa o pad sintetizado (grátis)
    # Trilhas exclusivas: um canal com "trilhas: [prefixos]" só usa essas; as dos outros canais ficam fora pra ele.
    exclusivas = {p for cc in comum.canais(False) for p in (cc.get("trilhas") or [])}
    proprias = c.get("trilhas") or []
    cand = [k for k in idx if any(k.startswith(p) for p in proprias)] if proprias else \
           [k for k in idx if not any(k.startswith(p) for p in exclusivas)]
    if not cand:
        return None
    palavras = set(comum.slug(desejo).split("-"))
    escolha = max(cand, key=lambda k: (len(palavras & set(idx[k]["descricao"].lower().split())) - 0.5 * idx[k].get("usos", 0),
                                      random.random()))
    idx[escolha]["usos"] = idx[escolha].get("usos", 0) + 1
    comum.gravar_json(pasta / "indice.json", idx)
    return str(pasta / f"{escolha}.mp3")


def processar(c, vid):
    t = narrar(c, vid)
    s = sons(c, vid)
    m = trilha(c, vid)
    comum.gravar_json(comum.pasta(c["id"], vid) / "audio.json", {"sons": s, "trilha": m})
    comum.mudar_estado(c["id"], vid, "voz_ok")
    return t, s, m
