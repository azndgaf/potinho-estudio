"""Conversa com as APIs externas: Claude (Anthropic), ElevenLabs e Wikimedia Commons.
Tudo com novas tentativas curtas e contagem de gasto."""
import base64, json, os, re, time
import requests
from . import comum

UA = {"User-Agent": "PotinhoEstudio/1.0 (canal educativo de historia; github.com/azndgaf)"}


def _post(url, tentativas=4, **kw):
    limite = kw.pop("timeout", 300)
    for i in range(tentativas):
        try:
            r = requests.post(url, timeout=limite, **kw)
        except requests.RequestException:
            if i == tentativas - 1:
                raise
            time.sleep(4 * (i + 1)); continue
        if r.status_code in (429, 500, 502, 503, 504, 529) and i < tentativas - 1:
            time.sleep(min(60, 6 * (i + 1) ** 2)); continue
        return r
    return r


# ====================== Claude ======================
def claude(c, papel, sistema, mensagens, max_tokens=4000, busca=0, temperatura=None):
    """papel: 'roteiro' | 'checagem' | 'leve' (escolhe o modelo do canal).
    mensagens: lista no formato da API ou uma string.
    busca: número máximo de buscas na web (0 = sem busca). Devolve (texto, bruto)."""
    if not comum.pode_gastar_claude(c):
        raise comum.SemVerba("limite mensal do Claude atingido")
    modelo = c["modelos"][papel]
    if isinstance(mensagens, str):
        mensagens = [{"role": "user", "content": mensagens}]
    corpo = {"model": modelo, "max_tokens": max_tokens, "messages": mensagens,
             # prompt caching: o texto de sistema (longo e repetido) sai bem mais barato nas próximas chamadas
             "system": [{"type": "text", "text": sistema, "cache_control": {"type": "ephemeral"}}]}
    # modelos novos não aceitam mais "temperature": o parâmetro fica só por compatibilidade
    if busca:
        corpo["tools"] = [{"type": "web_search_20250305", "name": "web_search", "max_uses": busca}]
    h = {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"}
    r = _post("https://api.anthropic.com/v1/messages", headers=h, json=corpo)
    if r.status_code != 200:
        raise RuntimeError(f"Claude {r.status_code}: {r.text[:500]}")
    d = r.json()
    _contar(c, modelo, d)
    texto = "".join(b.get("text", "") for b in d["content"] if b["type"] == "text")
    return texto, d


def claude_json(c, papel, sistema, mensagens, max_tokens=4000, temperatura=None):
    """Pede a resposta por uma "ferramenta" com JSON livre: a API garante JSON válido (sem aspas quebradas)."""
    if not comum.pode_gastar_claude(c):
        raise comum.SemVerba("limite mensal do Claude atingido")
    modelo = c["modelos"][papel]
    if isinstance(mensagens, str):
        mensagens = [{"role": "user", "content": mensagens}]
    corpo = {"model": modelo, "max_tokens": max_tokens, "messages": mensagens,
             "system": [{"type": "text", "text": sistema, "cache_control": {"type": "ephemeral"}}],
             "tools": [{"name": "responder", "description": "Entrega a resposta final no formato pedido.",
                        "input_schema": {"type": "object", "properties": {"resposta": {
                            "description": "a resposta, exatamente na estrutura JSON pedida (objeto ou lista)"}},
                            "required": ["resposta"]}}],
             "tool_choice": {"type": "tool", "name": "responder"}}
    # modelos novos não aceitam mais "temperature": o parâmetro fica só por compatibilidade
    h = {"x-api-key": os.environ["ANTHROPIC_API_KEY"], "anthropic-version": "2023-06-01", "content-type": "application/json"}
    r = _post("https://api.anthropic.com/v1/messages", headers=h, json=corpo)
    if r.status_code == 400 and "tool_choice" in r.text:   # modelo não aceita forçar a ferramenta: pede com "auto"
        corpo["tool_choice"] = {"type": "auto"}
        corpo["messages"] = mensagens[:-1] + [_reforco(mensagens[-1])]
        r = _post("https://api.anthropic.com/v1/messages", headers=h, json=corpo)
    if r.status_code != 200:
        raise RuntimeError(f"Claude {r.status_code}: {r.text[:500]}")
    d = r.json()
    _contar(c, modelo, d)
    if d.get("stop_reason") == "max_tokens":
        raise RuntimeError("resposta cortada (max_tokens)")
    for b in d["content"]:
        if b["type"] == "tool_use":
            v = b["input"].get("resposta")
            if isinstance(v, str):
                v = json_de(v)
            return v
    return json_de("".join(b.get("text", "") for b in d["content"] if b["type"] == "text"))


def _reforco(msg):
    aviso = "\n\nIMPORTANTE: entregue a resposta chamando a ferramenta `responder`."
    if isinstance(msg["content"], str):
        return {"role": msg["role"], "content": msg["content"] + aviso}
    return {"role": msg["role"], "content": list(msg["content"]) + [{"type": "text", "text": aviso}]}


def _contar(c, modelo, d):
    u = d.get("usage", {})
    p = c["precos"].get(modelo, {"entrada": 3.0, "saida": 15.0})
    ent = u.get("input_tokens", 0) + 1.25 * u.get("cache_creation_input_tokens", 0) + 0.1 * u.get("cache_read_input_tokens", 0)
    nb = (u.get("server_tool_use") or {}).get("web_search_requests", 0)
    usd = ent / 1e6 * p["entrada"] + u.get("output_tokens", 0) / 1e6 * p["saida"] + nb * c["precos"].get("busca_web", 0.01)
    comum.somar_gasto(c["id"], claude_usd=usd, buscas=nb)


def json_de(texto):
    """Extrai o primeiro objeto/lista JSON de uma resposta."""
    m = re.search(r"```(?:json)?\s*(.*?)```", texto, re.S)
    s = m.group(1) if m else texto
    i = min([k for k in (s.find("{"), s.find("[")) if k >= 0], default=-1)
    if i < 0:
        raise ValueError("sem JSON na resposta: " + texto[:300])
    s = s[i:]
    dec = json.JSONDecoder()
    obj, _ = dec.raw_decode(s)
    return obj


def imagem_bloco(caminho, max_lado=768):
    """Imagem pequena em base64 pra o Claude olhar (barato)."""
    from PIL import Image
    import io
    im = Image.open(caminho).convert("RGB")
    im.thumbnail((max_lado, max_lado))
    b = io.BytesIO(); im.save(b, "JPEG", quality=80)
    return {"type": "image", "source": {"type": "base64", "media_type": "image/jpeg",
                                        "data": base64.b64encode(b.getvalue()).decode()}}


# ====================== ElevenLabs ======================
EL = "https://api.elevenlabs.io/v1"


def _elh():
    return {"xi-api-key": os.environ["ELEVENLABS_API_KEY"]}


def eleven_creditos_livres():
    r = requests.get(f"{EL}/user", headers=_elh(), timeout=60)
    if r.status_code != 200:
        return None
    s = r.json().get("subscription", {})
    return int(s.get("character_limit", 0)) - int(s.get("character_count", 0))


def eleven_vozes():
    r = requests.get(f"{EL}/voices", headers=_elh(), timeout=60)
    r.raise_for_status()
    return r.json().get("voices", [])


def eleven_fala(c, voz_id, texto, modelos, configuracao=None, anterior=None):
    """Narração + tempo de cada letra (pra legenda sincronizada). Tenta os modelos em ordem."""
    ultimo = None
    for m in modelos:
        corpo = {"text": texto, "model_id": m, "apply_text_normalization": "auto"}
        if configuracao:
            corpo["voice_settings"] = configuracao
        if m != "eleven_multilingual_v2":
            corpo["language_code"] = "pt"
        r = _post(f"{EL}/text-to-speech/{voz_id}/with-timestamps?output_format=mp3_44100_128",
                  headers={**_elh(), "content-type": "application/json"}, json=corpo)
        if r.status_code == 200:
            d = r.json()
            custo = int(r.headers.get("character-cost") or r.headers.get("x-character-count") or len(texto))
            comum.somar_gasto(c["id"], eleven=custo)
            return base64.b64decode(d["audio_base64"]), d.get("alignment") or d.get("normalized_alignment"), m
        ultimo = f"{m}: {r.status_code} {r.text[:300]}"
        if r.status_code in (401, 402):   # sem créditos / chave errada: não adianta tentar outro modelo
            break
    raise RuntimeError("ElevenLabs voz falhou -> " + str(ultimo))


def eleven_som(c, descricao, segundos):
    corpo = {"text": descricao, "duration_seconds": max(0.5, min(30, segundos)), "prompt_influence": 0.45,
             "model_id": c["modelos"]["som"]}
    r = _post(f"{EL}/sound-generation?output_format=mp3_44100_128", headers={**_elh(), "content-type": "application/json"}, json=corpo)
    if r.status_code != 200:
        raise RuntimeError(f"ElevenLabs som {r.status_code}: {r.text[:300]}")
    comum.somar_gasto(c["id"], eleven=int(r.headers.get("character-cost") or 200))
    return r.content


def eleven_musica(c, descricao, segundos):
    corpo = {"prompt": descricao, "music_length_ms": int(segundos * 1000), "model_id": c["modelos"]["musica"],
             "force_instrumental": True}
    r = _post(f"{EL}/music?output_format=mp3_44100_128", headers={**_elh(), "content-type": "application/json"}, json=corpo, timeout=600)
    if r.status_code != 200:
        raise RuntimeError(f"ElevenLabs música {r.status_code}: {r.text[:300]}")
    comum.somar_gasto(c["id"], eleven=int(r.headers.get("character-cost") or 900 * segundos / 60))
    return r.content


# ====================== Wikimedia Commons (domínio público) ======================
LIVRE = re.compile(r"^(public domain|pd|cc0|cc-zero|no restrictions)", re.I)


def commons_buscar(consulta, n=12):
    p = {"action": "query", "format": "json", "generator": "search", "gsrnamespace": 6, "gsrlimit": n,
         "gsrsearch": f"{consulta} filetype:bitmap", "prop": "imageinfo", "iiprop": "url|size|extmetadata|mime",
         "iiurlwidth": 1600}
    r = requests.get("https://commons.wikimedia.org/w/api.php", params=p, headers=UA, timeout=60)
    if r.status_code != 200:
        return []
    out = []
    for pg in (r.json().get("query", {}).get("pages") or {}).values():
        ii = (pg.get("imageinfo") or [{}])[0]
        md = ii.get("extmetadata", {})
        lic = (md.get("LicenseShortName", {}).get("value") or "")
        if not LIVRE.match(lic.strip()):
            continue
        if ii.get("mime") not in ("image/jpeg", "image/png") or min(ii.get("width", 0), ii.get("height", 0)) < 700:
            continue
        artista = re.sub(r"<[^>]+>", "", md.get("Artist", {}).get("value", "")).strip()[:80]
        out.append({"titulo": pg["title"], "url": ii.get("thumburl") or ii["url"], "pagina": ii.get("descriptionurl"),
                    "licenca": lic, "autor": artista, "w": ii.get("width"), "h": ii.get("height")})
    return out


def baixar(url, destino):
    r = requests.get(url, headers=UA, timeout=120)
    r.raise_for_status()
    open(destino, "wb").write(r.content)
    return destino


# ====================== Google (Gemini TTS) ======================
def gemini_fala(c, texto):
    """Narração com a voz do Google (Gemini TTS). Grátis no limite diário da chave. Devolve (mp3, modelo).
    O estilo de leitura vai como instrução em linguagem natural antes do texto (canais/<id>.yaml -> voz_gemini)."""
    import subprocess, tempfile
    cfg = c.get("voz_gemini") or {}
    modelo = cfg.get("modelo", "gemini-3.8-flash-tts")
    voz = cfg.get("voz", "Arlo")
    # 07/12/2026: o modelo LEU EM VOZ ALTA a instrução de estilo no começo de cada trecho ("Narre em português...").
    # Por isso o pedido agora é só o texto do roteiro. O tom vem da voz escolhida; a sincronia confere o resto
    # (orfeu._tempos_whisper recusa áudio com fala que não está no roteiro).
    pedido = texto
    ultimo = None
    for nome in ("GEMINI_API_KEY2", "GEMINI_API_KEY"):
        chave = os.environ.get(nome, "").strip()
        if not chave:
            continue
        corpo = {"contents": [{"parts": [{"text": pedido}]}],
                 "generationConfig": {"responseModalities": ["AUDIO"],
                                      "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": voz}}}}}
        r = _post(f"https://generativelanguage.googleapis.com/v1beta/models/{modelo}:generateContent",
                  headers={"x-goog-api-key": chave, "content-type": "application/json"}, json=corpo, timeout=240)
        if r.status_code != 200:
            ultimo = f"{nome}: {r.status_code} {r.text[:300]}"; continue
        parte = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
        taxa = "24000"
        if "rate=" in parte.get("mimeType", ""):
            taxa = parte["mimeType"].split("rate=")[1].split(";")[0]
        with tempfile.TemporaryDirectory() as d:
            pcm, mp3 = f"{d}/v.pcm", f"{d}/v.mp3"
            open(pcm, "wb").write(base64.b64decode(parte["data"]))
            # tira silêncio do começo e do fim (o Gemini às vezes deixa respiro longo) e grava em mp3
            subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", taxa, "-ac", "1", "-i", pcm,
                            "-af", "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                                   "silenceremove=start_periods=1:start_threshold=-45dB,areverse,"
                                   f"atempo={float(cfg.get('velocidade', 1.0)):.3f},adelay=120",
                            "-ar", "44100", "-b:a", "160k", mp3], check=True)
            return open(mp3, "rb").read(), modelo
    if " 429 " in str(ultimo) or "RESOURCE_EXHAUSTED" in str(ultimo):
        # cota grátis do dia acabou (volta por volta das 05h de Brasília): pausa sem contar como erro do vídeo
        raise comum.SemVerba("cota grátis de voz do Gemini acabou por hoje")
    raise RuntimeError("Gemini TTS falhou -> " + str(ultimo))
