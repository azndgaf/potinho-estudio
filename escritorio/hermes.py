"""Hermes · publicação. Sobe o Short no YouTube, marca como conteúdo feito com IA e deixa o comentário."""
import base64, hashlib, json, os, re
from datetime import datetime, timezone, timedelta
from cryptography.fernet import Fernet
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from . import comum

BRT = timezone(timedelta(hours=-3))
ESCOPOS = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]


def youtube(c):
    seg = os.environ["YT_CLIENT_SECRET"].strip()
    chave = Fernet(base64.urlsafe_b64encode(hashlib.sha256(("potinho|" + seg).encode()).digest()))
    arq = comum.RAIZ / c.get("youtube_token_arquivo", f"segredos/youtube_{c['id']}.enc")
    dados = json.loads(chave.decrypt(arq.read_bytes()))
    cred = Credentials(None, refresh_token=dados["refresh_token"], token_uri="https://oauth2.googleapis.com/token",
                       client_id=os.environ["YT_CLIENT_ID"].strip(), client_secret=seg, scopes=ESCOPOS)
    return build("youtube", "v3", credentials=cred, cache_discovery=False)


EMOJI = re.compile("[\U0001F300-\U0001FAFF\u2600-\u27BF]")


def _tem_emoji(t):
    return bool(EMOJI.search(t or ""))


def descricao(c, r, imagens_info):
    """Descrição de canal profissional: gancho, resumo, chamada para ação, fontes e hashtags."""
    titulo = (r.get("titulo_youtube") or "").replace("#shorts", "").strip()
    resumo = (r.get("descricao") or "").strip()
    pergunta = (r.get("comentario") or "").strip()
    en = c.get("idioma", "pt-BR").startswith("en")
    partes = [f"{c.get('emoji_titulo', '🏺')} {titulo}" if titulo else "", "", resumo]
    if pergunta:
        partes += ["", f"💬 {pergunta} " + ("Tell us in the comments!" if en else "Conta pra gente nos comentários!")]
    partes += ["", c.get("descricao_padrao", "").strip()]
    if r.get("fontes"):
        partes += ["", "📚 Sources:" if en else "📚 Fontes consultadas:"] + [f"▸ {u}" for u in r["fontes"][:5]]
    if imagens_info and imagens_info.get("creditos"):
        partes += ["", "🖼️ Archive images (public domain):" if en else "🖼️ Imagens de acervo (domínio público):"] + [f"▸ {x}" for x in imagens_info["creditos"][:8]]
    tags = r.get("hashtags", [])[:5]
    if tags:
        partes += ["", " ".join(tags + (["#shorts"] if "#shorts" not in tags else []))]
    return "\n".join(x for x in partes if x is not None).strip()[:4900]


def comentario_profissional(c, r):
    """Primeiro comentário do canal: pergunta que puxa conversa + chamada para curtir, inscrever e ativar o sininho."""
    base = (r.get("comentario") or "").strip()
    if not base:
        return ""
    if _tem_emoji(base) and len(base) > 120:
        return base   # já veio pronto do roteiro
    if c.get("idioma", "pt-BR").startswith("en"):
        return (f"{c.get('emoji_titulo', '🤯')} {base} 🤔\n\n"
                "👇 Answer below, we read every comment!\n"
                "👍 If this blew your mind, hit like.\n"
                "🔔 Subscribe and hit the bell: a new one every day.")
    return (f"🏺 {base} 🤔\n\n"
            "👇 Responde aqui embaixo, a gente lê todos os comentários!\n"
            "👍 Se curtiu esse potinho, deixa o like.\n"
            "🔔 Se inscreve e ativa o sininho: tem curiosidade nova todo dia.")


def publicar(c, vid, arquivo, publicar_em=None):
    """publicar_em (datetime UTC): sobe privado e o YouTube solta sozinho no horário exato."""
    cid = c["id"]
    p = comum.pasta(cid, vid)
    r = comum.ler_json(p / "roteiro.json"); im = comum.ler_json(p / "imagens.json", {})
    yt = youtube(c)
    comum.painel("hermes", "enviando o vídeo pro YouTube", cid, vid)
    tags = [h.lstrip("#") for h in r.get("hashtags", [])][:12] + (c.get("tags_fixas") or ["história", "curiosidades", "shorts"])
    titulo, desc = r["titulo_youtube"][:100], descricao(c, r, im)
    if c.get("seo") == "feed":
        # Short de história vive do feed (10/12/2026): título sem hashtag, descrição só com créditos obrigatórios, sem tags
        titulo = re.sub(r"\s*#\S+", "", titulo).strip()[:100]
        cred = (im or {}).get("creditos") or []
        en = c.get("idioma", "pt-BR").startswith("en")
        desc = ("\n".join((["Archive images:" if en else "Imagens de acervo:"] + [f"▸ {x}" for x in cred[:8]])) if cred else "")
        if c.get("aviso_feed"):     # aviso obrigatório do canal (ex.: canal de fãs, sem ligação com a Rockstar)
            desc = (c["aviso_feed"].strip() + ("\n\n" + desc if desc else "")).strip()
        tags = []
    corpo = {"snippet": {"title": titulo, "description": desc, "tags": tags,
                         "categoryId": c.get("categoria_youtube", "27"), "defaultLanguage": c.get("idioma", "pt-BR"), "defaultAudioLanguage": c.get("idioma", "pt-BR")},
             "status": {"privacyStatus": c.get("privacidade", "public"), "selfDeclaredMadeForKids": False,
                        "containsSyntheticMedia": True, "embeddable": True}}
    if publicar_em:
        corpo["status"]["privacyStatus"] = "private"
        corpo["status"]["publishAt"] = publicar_em.strftime("%Y-%m-%dT%H:%M:%S.000Z")
    req = yt.videos().insert(part="snippet,status", body=corpo,
                             media_body=MediaFileUpload(arquivo, mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True))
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
    status = resp.get("status", {}).get("privacyStatus")
    if publicar_em:
        hora = publicar_em.astimezone(BRT).strftime("%d/%m %H:%M")
        comum.painel("hermes", f"agendado: youtu.be/{yid} vai ao ar {hora} (Brasília)", cid, vid)
        pendente = bool(r.get("comentario")) and not comentar(yt, c, vid, yid, comentario_profissional(c, r), silencioso=True)
        comum.mudar_estado(cid, vid, "agendado", youtube_id=yid, publicar_em=publicar_em.isoformat(timespec="seconds"),
                           comentario_pendente=pendente)
        return yid, "agendado"
    comum.painel("hermes", f"no ar: youtu.be/{yid} ({status})", cid, vid)
    if r.get("comentario"):
        comentar(yt, c, vid, yid, comentario_profissional(c, r))
    trancado = c.get("privacidade", "public") == "public" and status == "private"
    comum.mudar_estado(cid, vid, "publicado", youtube_id=yid, privacidade=status, publicado_em=comum.agora(),
                       aguardando_auditoria=trancado)
    if trancado:
        comum.painel("hermes", "o YouTube deixou como privado (API ainda sem auditoria): publique no Studio", cid, vid, "alerta")
    return yid, status


def comentario_do_canal(yt, yid):
    """O comentário principal que o próprio canal já deixou no vídeo (ou None)."""
    canal = yt.videos().list(part="snippet", id=yid).execute()["items"][0]["snippet"]["channelId"]
    r = yt.commentThreads().list(part="snippet", videoId=yid, maxResults=100, order="time").execute()
    for th in r.get("items", []):
        top = th["snippet"]["topLevelComment"]
        if top["snippet"].get("authorChannelId", {}).get("value") == canal:
            return top
    return None


def comentar(yt, c, vid, yid, texto, silencioso=False):
    try:
        if comentario_do_canal(yt, yid):       # nunca comenta duas vezes no mesmo vídeo
            comum.painel("hermes", "o comentário do canal já estava no vídeo", c["id"], vid)
            return True
    except Exception:
        pass
    try:
        yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": yid, "topLevelComment": {
            "snippet": {"textOriginal": texto}}}}).execute()
        comum.painel("hermes", "comentário publicado", c["id"], vid)
        return True
    except Exception as e:
        if not silencioso:
            comum.painel("hermes", f"não consegui comentar ({str(e)[:120]})", c["id"], vid, "alerta")
        return False


def conferir_agendados(c):
    """Vídeos agendados que já foram ao ar: confirma, deixa o comentário e marca como publicado.
    Devolve o horário do agendado que ainda vai sair (ou None)."""
    cid = c["id"]
    agora = datetime.now(timezone.utc)
    futuro = None
    yt = None
    for e in comum.videos(cid, ["agendado"]):
        quando = datetime.fromisoformat(e["publicar_em"])
        if quando > agora:
            futuro = min(futuro, quando) if futuro else quando
            continue
        yt = yt or youtube(c)
        if e.get("comentario_pendente"):
            r = comum.ler_json(comum.pasta(cid, e["id"]) / "roteiro.json")
            ok = comentar(yt, c, e["id"], e["youtube_id"], comentario_profissional(c, r))
            if not ok and e.get("tentativas_comentario", 0) < 3:
                comum.mudar_estado(cid, e["id"], "agendado", tentativas_comentario=e.get("tentativas_comentario", 0) + 1)
                continue
        status = None
        try:
            it = yt.videos().list(part="status", id=e["youtube_id"]).execute().get("items", [])
            status = it[0]["status"]["privacyStatus"] if it else None
        except Exception:
            pass
        comum.mudar_estado(cid, e["id"], "publicado", publicado_em=e["publicar_em"], privacidade=status or "public",
                           comentario_pendente=False)
        comum.painel("hermes", f"foi ao ar: youtu.be/{e['youtube_id']}", cid, e["id"])
        comum.conversa("hermes", "equipe", f"“{(e.get('titulo') or '').replace(' #shorts', '')}” foi ao ar no horário marcado"
                       + (" e o comentário do canal já está lá (fixar só dá pelo Studio)." if not e.get("comentario_pendente") else "."), cid, e["id"])
    return futuro


def dentro_da_janela(c, margem_min=6):
    """True se agora (Brasília) está dentro de uma janela de postagem, com pelo menos margem_min até o fim."""
    h = datetime.now(timezone.utc).astimezone(BRT)
    m = h.hour * 60 + h.minute
    for j in c.get("janelas", ["06:00-07:00", "12:00-13:00", "17:00-18:00"]):
        a, b = j.split("-")
        ini, fim = int(a[:2]) * 60 + int(a[3:]), int(b[:2]) * 60 + int(b[3:])
        if ini <= m <= fim - margem_min:
            return True
    return False


def proximo_horario(c):
    """Próximo horário de ir ao ar: um minuto aleatório dentro da próxima janela livre (horário de Brasília).
    Janelas padrão: 06h-07h, 12h-13h e 17h-18h. Um vídeo por janela; nunca menos de 40 min a partir de agora."""
    import random
    agora = datetime.now(timezone.utc)
    ult = None
    for e in comum.videos(c["id"], ["publicado", "agendado"]):
        t = e.get("publicar_em") or e.get("publicado_em")
        if t:
            t = datetime.fromisoformat(t)
            ult = max(ult, t) if ult else t
    base = agora + timedelta(minutes=40)
    if ult and ult + timedelta(minutes=90) > base:
        base = ult + timedelta(minutes=90)
    intervalo = float(c.get("intervalo_horas", 0) or 0)      # ritmo do canal: ex. 44 = um vídeo a cada 2 dias
    if ult and intervalo and ult + timedelta(hours=intervalo) > base:
        base = ult + timedelta(hours=intervalo)
    janelas = []
    for j in c.get("janelas", ["06:00-07:00", "12:00-13:00", "17:00-18:00"]):
        a, b = j.split("-")
        janelas.append((int(a[:2]) * 60 + int(a[3:]), int(b[:2]) * 60 + int(b[3:])))
    dia0 = base.astimezone(BRT).replace(hour=0, minute=0, second=0, microsecond=0)
    for d in range(6):
        for ini_m, fim_m in sorted(janelas):
            ini_t = dia0 + timedelta(days=d, minutes=ini_m)
            fim_t = dia0 + timedelta(days=d, minutes=fim_m)
            de = max(ini_t + timedelta(minutes=2), base)
            ate = fim_t - timedelta(minutes=2)
            if (ate - de).total_seconds() < 300:
                continue
            if c.get("horario_fixo"):
                # horário fixo todo dia (10/12/2026): o início exato da janela; se já passou, a próxima janela
                if base > ini_t:
                    continue
                return ini_t.astimezone(timezone.utc).replace(microsecond=0)
            seg = random.randint(0, int((ate - de).total_seconds()))
            alvo = de + timedelta(seconds=seg)
            if alvo.minute in (0, 30):
                alvo += timedelta(minutes=random.choice([3, 7, 11]))
                if alvo > ate:
                    alvo -= timedelta(minutes=14)
            return alvo.astimezone(timezone.utc).replace(microsecond=0)
    return (base + timedelta(minutes=random.randint(5, 50))).replace(microsecond=0)
