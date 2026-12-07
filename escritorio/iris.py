"""Íris · comunidade. Cuida das pessoas que chegam pelo canal, sem gastar crédito nenhum:
- traz os comentários novos dos nossos vídeos para a fila de respostas (fila/<canal>/_comentarios.json);
- posta as respostas que foram escritas à mão no chat (fila/<canal>/_respostas.json), uma por comentário;
- uma vez por dia faz o radar do nicho: os Shorts que mais cresceram nos últimos dias (fila/<canal>/_radar.json),
  para o Victor escolher onde comentar ele mesmo.
Nunca comenta nem curte vídeo de outros canais sozinha (isso fere as regras do YouTube contra engajamento falso)."""
import time
from datetime import datetime, timezone, timedelta
from . import comum

MAX_RESPOSTAS_POR_TURNO = 15
DIAS_ACOMPANHADOS = 21


def _arq(cid, nome):
    return comum.FILA / cid / nome


def _meu_canal(yt, c):
    est = comum.ler_json(_arq(c["id"], "_comunidade.json"), {})
    if not est.get("canal_youtube_id"):
        it = yt.channels().list(part="id", mine=True).execute().get("items", [])
        est["canal_youtube_id"] = it[0]["id"] if it else ""
        comum.gravar_json(_arq(c["id"], "_comunidade.json"), est)
    return est["canal_youtube_id"]


def coletar(c, yt):
    """Comentários de pessoas nos nossos vídeos que ainda não têm resposta nossa."""
    cid = c["id"]
    eu = _meu_canal(yt, c)
    caixa = comum.ler_json(_arq(cid, "_comentarios.json"), {"itens": []})
    conhecidos = {x["id"] for x in caixa["itens"]}
    limite = datetime.now(timezone.utc) - timedelta(days=DIAS_ACOMPANHADOS)
    novos = 0
    for e in comum.videos(cid, ["publicado"]):
        yid = e.get("youtube_id")
        quando = e.get("publicado_em")
        if not yid or (quando and datetime.fromisoformat(quando) < limite):
            continue
        try:
            r = yt.commentThreads().list(part="snippet,replies", videoId=yid, maxResults=50, order="time",
                                         textFormat="plainText").execute()
        except Exception as ex:
            if "commentsDisabled" not in str(ex):
                comum.painel("iris", f"não consegui ler os comentários de um vídeo ({str(ex)[:90]})", cid, e["id"], "alerta")
            continue
        for t in r.get("items", []):
            top = t["snippet"]["topLevelComment"]["snippet"]
            autor_id = (top.get("authorChannelId") or {}).get("value", "")
            if t["id"] in conhecidos or autor_id == eu:
                continue
            ja_respondi = any((rp["snippet"].get("authorChannelId") or {}).get("value") == eu
                              for rp in (t.get("replies") or {}).get("comments", []))
            caixa["itens"].append({"id": t["id"], "video": e["id"], "youtube": yid,
                                   "titulo_video": (e.get("titulo") or "").replace(" #shorts", ""),
                                   "autor": top.get("authorDisplayName", ""), "texto": top.get("textDisplay", "")[:600],
                                   "curtidas": top.get("likeCount", 0), "quando": top.get("publishedAt"),
                                   "status": "respondido" if ja_respondi else "pendente"})
            conhecidos.add(t["id"])
            novos += 0 if ja_respondi else 1
    caixa["itens"] = caixa["itens"][-400:]
    comum.gravar_json(_arq(cid, "_comentarios.json"), caixa)
    pend = sum(1 for x in caixa["itens"] if x["status"] == "pendente")
    if novos:
        comum.painel("iris", f"{novos} comentário(s) novo(s) nos nossos vídeos", cid)
        comum.conversa("iris", "equipe", f"Chegaram {novos} comentário(s) novo(s). Ficam guardados pra responder um por um "
                       f"na próxima sessão com o Victor ({pend} esperando resposta).", cid)
    return pend


def responder(c, yt):
    """Posta as respostas escritas no chat. Cada uma vai só no comentário a que se refere."""
    cid = c["id"]
    fila = comum.ler_json(_arq(cid, "_respostas.json"), {"itens": []})
    caixa = comum.ler_json(_arq(cid, "_comentarios.json"), {"itens": []})
    por_id = {x["id"]: x for x in caixa["itens"]}
    feitas = 0
    for r in fila["itens"]:
        if r.get("postada") or r.get("erro") or feitas >= MAX_RESPOSTAS_POR_TURNO:
            continue
        alvo = por_id.get(r["comentario"])
        if alvo and alvo["status"] == "respondido":
            r["erro"] = "já respondido"
            continue
        try:
            yt.comments().insert(part="snippet", body={"snippet": {"parentId": r["comentario"],
                                                                   "textOriginal": r["texto"][:1000]}}).execute()
            r["postada"] = comum.agora()
            if alvo:
                alvo["status"] = "respondido"
            feitas += 1
            time.sleep(4)
        except Exception as ex:
            r["erro"] = str(ex)[:200]
            comum.painel("iris", f"uma resposta não saiu ({str(ex)[:90]})", cid, None, "alerta")
    comum.gravar_json(_arq(cid, "_respostas.json"), fila)
    comum.gravar_json(_arq(cid, "_comentarios.json"), caixa)
    if feitas:
        comum.painel("iris", f"{feitas} resposta(s) publicada(s) nos comentários", cid)
        comum.conversa("iris", "equipe", f"Respondi {feitas} pessoa(s) nos comentários. Conversa puxa conversa!", cid)
    return feitas


def radar(c, yt):
    """Uma vez por dia: Shorts do nicho que mais cresceram nos últimos 3 dias (só leitura)."""
    cid = c["id"]
    atual = comum.ler_json(_arq(cid, "_radar.json"), {})
    agora = datetime.now(timezone.utc)
    if atual.get("feito") and agora - datetime.fromisoformat(atual["feito"]) < timedelta(hours=20):
        return
    itens, ids = [], []
    for termo in c.get("radar_buscas", ["curiosidades históricas", "história shorts"])[:2]:
        r = yt.search().list(part="snippet", q=termo, type="video", videoDuration="short", order="viewCount",
                             publishedAfter=(agora - timedelta(days=3)).strftime("%Y-%m-%dT%H:%M:%SZ"),
                             regionCode=c.get("regiao", "BR"), relevanceLanguage=c.get("idioma", "pt-BR")[:2], maxResults=12).execute()
        for it in r.get("items", []):
            v = it["id"].get("videoId")
            if v and v not in ids:
                ids.append(v)
                itens.append({"id": v, "titulo": it["snippet"]["title"], "canal": it["snippet"]["channelTitle"],
                              "publicado": it["snippet"]["publishedAt"]})
    if ids:
        st = yt.videos().list(part="statistics", id=",".join(ids[:50])).execute().get("items", [])
        num = {s["id"]: s.get("statistics", {}) for s in st}
        for i in itens:
            s = num.get(i["id"], {})
            i["views"] = int(s.get("viewCount", 0)); i["comentarios"] = int(s.get("commentCount", 0))
        itens.sort(key=lambda i: i["views"], reverse=True)
    comum.gravar_json(_arq(cid, "_radar.json"), {"feito": agora.isoformat(timespec="seconds"), "itens": itens[:15]})
    comum.painel("iris", f"radar do nicho atualizado ({len(itens[:15])} vídeos em alta)", cid)
    if itens:
        comum.conversa("iris", "herodoto", f"Radar do dia: o Short que mais cresceu no nicho foi “{itens[0]['titulo'][:80]}”. "
                       "Heródoto, vale olhar o tema pras próximas pautas.", cid)


def turno(c, yt):
    for etapa in (responder, coletar, radar):
        try:
            etapa(c, yt)
        except Exception as ex:
            comum.painel("iris", f"{etapa.__name__}: {str(ex)[:120]}", c["id"], None, "alerta")
