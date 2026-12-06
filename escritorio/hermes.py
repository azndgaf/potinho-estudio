"""Hermes · publicação. Sobe o Short no YouTube, marca como conteúdo feito com IA e deixa o comentário."""
import base64, hashlib, json, os
from cryptography.fernet import Fernet
from google.oauth2.credentials import Credentials
from googleapiclient.discovery import build
from googleapiclient.http import MediaFileUpload
from . import comum

ESCOPOS = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]


def youtube(c):
    seg = os.environ["YT_CLIENT_SECRET"].strip()
    chave = Fernet(base64.urlsafe_b64encode(hashlib.sha256(("potinho|" + seg).encode()).digest()))
    arq = comum.RAIZ / c.get("youtube_token_arquivo", f"segredos/youtube_{c['id']}.enc")
    dados = json.loads(chave.decrypt(arq.read_bytes()))
    cred = Credentials(None, refresh_token=dados["refresh_token"], token_uri="https://oauth2.googleapis.com/token",
                       client_id=os.environ["YT_CLIENT_ID"].strip(), client_secret=seg, scopes=ESCOPOS)
    return build("youtube", "v3", credentials=cred, cache_discovery=False)


def descricao(c, r, imagens_info):
    partes = [r.get("descricao", "").strip(), "", " ".join(r.get("hashtags", [])[:5]), "", c.get("descricao_padrao", "").strip()]
    if r.get("fontes"):
        partes += ["", "Fontes:"] + [f"• {u}" for u in r["fontes"][:4]]
    if imagens_info and imagens_info.get("creditos"):
        partes += ["", "Imagens de acervo (domínio público):"] + [f"• {x}" for x in imagens_info["creditos"][:8]]
    return "\n".join(partes)[:4900]


def publicar(c, vid, arquivo):
    cid = c["id"]
    p = comum.pasta(cid, vid)
    r = comum.ler_json(p / "roteiro.json"); im = comum.ler_json(p / "imagens.json", {})
    yt = youtube(c)
    comum.painel("hermes", "enviando o vídeo pro YouTube", cid, vid)
    tags = [h.lstrip("#") for h in r.get("hashtags", [])][:12] + ["história", "curiosidades", "shorts"]
    corpo = {"snippet": {"title": r["titulo_youtube"][:100], "description": descricao(c, r, im), "tags": tags,
                         "categoryId": c.get("categoria_youtube", "27"), "defaultLanguage": "pt-BR", "defaultAudioLanguage": "pt-BR"},
             "status": {"privacyStatus": c.get("privacidade", "public"), "selfDeclaredMadeForKids": False,
                        "containsSyntheticMedia": True, "embeddable": True}}
    req = yt.videos().insert(part="snippet,status", body=corpo,
                             media_body=MediaFileUpload(arquivo, mimetype="video/mp4", chunksize=8 * 1024 * 1024, resumable=True))
    resp = None
    while resp is None:
        _, resp = req.next_chunk()
    yid = resp["id"]
    status = resp.get("status", {}).get("privacyStatus")
    comum.painel("hermes", f"no ar: youtu.be/{yid} ({status})", cid, vid)
    if r.get("comentario"):
        try:
            yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": yid, "topLevelComment": {
                "snippet": {"textOriginal": r["comentario"]}}}}).execute()
            comum.painel("hermes", "comentário publicado", cid, vid)
        except Exception as e:
            comum.painel("hermes", f"não consegui comentar ({str(e)[:120]})", cid, vid, "alerta")
    trancado = c.get("privacidade", "public") == "public" and status == "private"
    comum.mudar_estado(cid, vid, "publicado", youtube_id=yid, privacidade=status, publicado_em=comum.agora(),
                       aguardando_auditoria=trancado)
    if trancado:
        comum.painel("hermes", "o YouTube deixou como privado (API ainda sem auditoria): publique no Studio", cid, vid, "alerta")
    return yid, status
