"""Aprendizado da equipe. Os agentes aprendem com números reais, não com palpites:
- Hermes mede cada vídeo no YouTube (24h e 72h depois de ir ao ar) e conta pra equipe;
- a equipe compara por formato, voz, estilo de legenda e horário;
- Orfeu e Lumière usam o que funcionou melhor (e ainda testam o resto de vez em quando);
- erros viram lições e não se repetem.
Tudo grátis: só usa a API do YouTube (estatísticas públicas do próprio canal)."""
import random
from datetime import datetime, timezone, timedelta
from . import comum

ARQ = comum.PAINEL / "licoes.json"
DIMENSOES = {"formato": "formato", "voz": "voz", "estilo_legenda": "estilo de legenda", "faixa": "horário"}
FORMATOS = {"fato_absurdo": "fato absurdo", "tres_coisas": "3 coisas", "mito_ou_verdade": "mito ou verdade",
            "um_dia_na_vida": "um dia na vida", "personagem_esquecido": "personagem esquecido", "misterio": "mistério"}


def faixa(iso):
    h = (datetime.fromisoformat(iso) - timedelta(hours=3)).hour
    return "madrugada" if h < 6 else "manhã" if h < 12 else "tarde" if h < 18 else "noite"


def coletar(c, yt):
    """Hermes mede os vídeos que completaram 24h e 72h no ar."""
    cid = c["id"]
    agora = datetime.now(timezone.utc)
    pend = []
    for e in comum.videos(cid, ["publicado"]):
        if not e.get("youtube_id") or not e.get("publicado_em"):
            continue
        idade = agora - datetime.fromisoformat(e["publicado_em"])
        for marco, horas in (("m24", 24), ("m72", 72)):
            if idade >= timedelta(hours=horas) and marco not in e:
                pend.append((e, marco)); break
    if not pend:
        return
    ids = list({e["youtube_id"] for e, _ in pend})[:50]
    itens = yt.videos().list(part="statistics", id=",".join(ids)).execute().get("items", [])
    stats = {i["id"]: i.get("statistics", {}) for i in itens}
    for e, marco in pend:
        s = stats.get(e["youtube_id"])
        if not s:
            continue
        m = {"views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)), "comentarios": int(s.get("commentCount", 0))}
        comum.mudar_estado(cid, e["id"], "publicado", **{marco: m})
        t = (e.get("titulo") or e.get("tema", "")).replace(" #shorts", "")
        comum.conversa("hermes", "equipe", f"Medição de {marco[1:]}h: “{t[:60]}” está com {m['views']} views, "
                       f"{m['likes']} curtidas e {m['comentarios']} comentários.", cid, e["id"])
    licoes(c)


def _amostras(cid):
    out = []
    for e in comum.videos(cid, ["publicado"]):
        m = e.get("m24")
        if not m:
            continue
        out.append({"views": m["views"], "formato": e.get("formato"), "voz": e.get("voz"),
                    "estilo_legenda": e.get("estilo_legenda"), "faixa": faixa(e["publicado_em"])})
    return out


def medias(cid, dim):
    grupos = {}
    for a in _amostras(cid):
        if a.get(dim) is None:
            continue
        grupos.setdefault(str(a[dim]), []).append(a["views"])
    return {k: (sum(v) / len(v), len(v)) for k, v in grupos.items()}


def licoes(c):
    """Resume o que já dá pra afirmar com números (pelo menos 2 vídeos por grupo)."""
    cid = c["id"]
    atual = comum.ler_json(ARQ, {"itens": []})
    novas = [i for i in atual["itens"] if i.get("tipo") == "erro"][:10]
    total = len(_amostras(cid))
    for dim, nome in DIMENSOES.items():
        g = {k: v for k, v in medias(cid, dim).items() if v[1] >= 2}
        if len(g) < 2:
            continue
        melhor = max(g, key=lambda k: g[k][0]); pior = min(g, key=lambda k: g[k][0])
        rot = lambda k: FORMATOS.get(k, k) if dim == "formato" else (f"estilo {int(k)+1}" if dim == "estilo_legenda" else k)
        texto = (f"Em {nome}, “{rot(melhor)}” rende mais: média de {g[melhor][0]:.0f} views em 24h "
                 f"({g[melhor][1]} vídeos), contra {g[pior][0]:.0f} de “{rot(pior)}”.")
        novas.insert(0, {"tipo": "desempenho", "dimensao": dim, "melhor": melhor, "texto": texto, "base": total,
                         "quando": comum.agora()})
    antigos = {i["texto"] for i in atual["itens"]}
    for i in novas:
        if i["tipo"] == "desempenho" and i["texto"] not in antigos:
            quem = {"formato": "herodoto", "voz": "orfeu", "estilo_legenda": "lumiere", "faixa": "hermes"}[i["dimensao"]]
            comum.conversa("hermes", quem, i["texto"] + " Vou usar isso nas próximas escolhas.", cid)
    comum.gravar_json(ARQ, {"itens": novas[:30], "atualizado": comum.agora()})


def escolher(c, dim, opcoes, explorar=0.3):
    """O que funcionou melhor (70%) ou um teste com o menos usado (30%). Sem dados: o menos usado."""
    if not opcoes:
        return None
    g = medias(c["id"], dim)
    com_dados = [o for o in opcoes if str(o) in g and g[str(o)][1] >= 2]
    if com_dados and random.random() > explorar:
        return max(com_dados, key=lambda o: g[str(o)][0]), "melhor"
    return min(opcoes, key=lambda o: (g.get(str(o), (0, 0))[1], random.random())), "teste"


def erro(c, agente, vid, msg):
    """Erros viram lição: a equipe registra o que deu errado pra não repetir."""
    atual = comum.ler_json(ARQ, {"itens": []})
    atual["itens"].insert(0, {"tipo": "erro", "agente": agente, "texto": f"{comum.AGENTES.get(agente, agente).split(' · ')[0]} tropeçou: {msg[:140]}",
                              "video": vid, "quando": comum.agora()})
    atual["itens"] = atual["itens"][:30]
    comum.gravar_json(ARQ, atual)
