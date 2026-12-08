"""Indicadores de cada canal e estudo de cada vídeo (pedido do Victor em 07/12/2026: "pro time ir melhorando").

A cada turno, para cada canal com YouTube autorizado (inclusive o Finanças, que tem produção própria):
- mede os vídeos publicados em 24h, 72h, 7 dias e 30 dias e guarda a contagem atual dos últimos 90 dias;
- tira a foto do dia do canal (inscritos, views totais, vídeos) e calcula os indicadores;
- estuda cada vídeo: nota = views em 24h ÷ mediana do canal (1,0 = normal; 2,0 = o dobro) e o que ele tinha
  de diferente (formato, voz, legenda, horário, duração, título);
- tira lições por grupo (só com 2+ vídeos em cada lado) e escreve um relatório em texto que o Heródoto
  (e o Claude nas sessões de roteiro) lê antes de escolher os próximos temas.
Tudo com a API de dados do YouTube (estatísticas públicas, poucas unidades de cota). Sem IA, sem custo.
Retenção e "deslizou para o lado" só existem na API de Analytics, que precisa de outra autorização."""
import re, statistics
from datetime import datetime, timezone, timedelta
from . import comum

PASTA = comum.PAINEL / "desempenho"
MARCOS = (("m24", 24), ("m72", 72), ("m7d", 168), ("m30d", 720))
ROTULO = {"m24": "24h", "m72": "72h", "m7d": "7 dias", "m30d": "30 dias"}


def _agora():
    return datetime.now(timezone.utc)


def canais_medidos():
    """Canais ativos + os que têm `medir: true` (ex.: Finanças, que o turno não produz)."""
    out = []
    for c in comum.canais(so_ativos=False):
        if not (c.get("ativo", True) or c.get("medir")):
            continue
        tok = comum.RAIZ / c.get("youtube_token_arquivo", f"segredos/youtube_{c['id']}.enc")
        if tok.exists():
            out.append(c)
    return out


def _faixa(iso):
    h = (datetime.fromisoformat(iso) - timedelta(hours=3)).hour
    return "madrugada" if h < 6 else "manhã" if h < 12 else "tarde" if h < 18 else "noite"


def _stats(yt, ids):
    out = {}
    ids = [i for i in ids if i]
    for k in range(0, len(ids), 50):
        r = yt.videos().list(part="statistics", id=",".join(ids[k:k + 50])).execute()
        for it in r.get("items", []):
            s = it.get("statistics", {})
            out[it["id"]] = {"views": int(s.get("viewCount", 0)), "likes": int(s.get("likeCount", 0)),
                             "comentarios": int(s.get("commentCount", 0))}
    return out


def medir(c, yt):
    """Marcos de 24h/72h/7d/30d (o primeiro que faltar em cada vídeo) + contagem atual dos últimos 90 dias."""
    cid = c["id"]
    agora = _agora()
    pubs = [e for e in comum.videos(cid, ["publicado"]) if e.get("youtube_id") and e.get("publicado_em")]
    recentes = [e for e in pubs if agora - datetime.fromisoformat(e["publicado_em"]) <= timedelta(days=90)]
    if not recentes:
        return 0
    st = _stats(yt, [e["youtube_id"] for e in recentes])
    n = 0
    for e in recentes:
        s = st.get(e["youtube_id"])
        if not s:
            continue
        idade = agora - datetime.fromisoformat(e["publicado_em"])
        extra = {"atual": dict(s, quando=agora.isoformat(timespec="seconds"))}
        for marco, horas in MARCOS:
            # o marco vale se foi medido até 1,5x a idade certa (turno a cada 2h); depois disso não inventa número
            if marco not in e and timedelta(hours=horas) <= idade <= timedelta(hours=horas * 1.5 + 4):
                extra[marco] = s
                n += 1
        comum.anotar(cid, e["id"], **extra)
    return n


def _mediana(v):
    return statistics.median(v) if v else 0


def _video(cid, e):
    r = comum.ler_json(comum.pasta(cid, e["id"]) / "roteiro.json", {})
    tempos = comum.ler_json(comum.pasta(cid, e["id"]) / "tempos.json", {})
    titulo = (r.get("titulo_youtube") or e.get("titulo") or e.get("tema", "")).replace(" #shorts", "")
    dur = tempos.get("duracao") or e.get("duracao")
    cenas = r.get("cenas") or []
    gancho = len((cenas[0].get("fala") if cenas else "").split()) if cenas else None
    return {"id": e["id"], "youtube": e.get("youtube_id"), "titulo": titulo, "publicado_em": e.get("publicado_em"),
            "formato": e.get("formato"), "voz": e.get("voz"), "estilo_legenda": e.get("estilo_legenda"),
            "faixa": _faixa(e["publicado_em"]) if e.get("publicado_em") else None,
            "duracao": round(dur) if dur else None,
            "duracao_faixa": None if not dur else ("até 45s" if dur <= 45 else "45-60s" if dur <= 60 else "60-90s" if dur <= 90 else "mais de 90s"),
            "titulo_tem_numero": bool(re.search(r"\d", titulo)), "titulo_palavras": len(titulo.split()),
            "gancho_palavras": gancho,
            **{m: e.get(m) for m, _ in MARCOS}, "atual": e.get("atual")}


DIMENSOES = {"formato": "formato", "voz": "voz", "estilo_legenda": "estilo de legenda", "faixa": "horário de publicação",
             "duracao_faixa": "duração", "titulo_tem_numero": "número no título"}


def _rot(dim, k):
    if dim == "estilo_legenda":
        return f"estilo {int(k) + 1}"
    if dim == "titulo_tem_numero":
        return "com número" if k in (True, "True") else "sem número"
    return str(k).replace("_", " ")


def estudar(c):
    """Nota de cada vídeo e lições por grupo. Grava painel/desempenho/<canal>.json e .md."""
    cid = c["id"]
    vids = [_video(cid, e) for e in comum.videos(cid, ["publicado"])]
    vids.sort(key=lambda v: v["publicado_em"] or "", reverse=True)
    base24 = [v["m24"]["views"] for v in vids if v.get("m24")]
    med24 = _mediana(base24)
    for v in vids:
        v["nota"] = round(v["m24"]["views"] / med24, 2) if v.get("m24") and med24 else None
        m = v.get("m72") or v.get("m24") or v.get("atual")
        v["curtidas_por_mil"] = round(1000 * m["likes"] / m["views"], 1) if m and m.get("views") else None
    licoes = []
    medidos = [v for v in vids if v.get("nota") is not None]
    for dim, nome in DIMENSOES.items():
        g = {}
        for v in medidos:
            if v.get(dim) is None:
                continue
            g.setdefault(str(v[dim]), []).append(v["nota"])
        g = {k: (sum(x) / len(x), len(x)) for k, x in g.items() if len(x) >= 2}
        if len(g) < 2:
            continue
        melhor = max(g, key=lambda k: g[k][0]); pior = min(g, key=lambda k: g[k][0])
        if g[melhor][0] < g[pior][0] * 1.25:      # diferença pequena demais para virar regra
            continue
        licoes.append({"dimensao": dim, "melhor": melhor, "pior": pior,
                       "texto": f"Em {nome}, “{_rot(dim, melhor)}” rende {g[melhor][0]:.1f}x a mediana ".replace(".", ",")
                                + f"({g[melhor][1]} vídeos) contra {g[pior][0]:.1f}x de “{_rot(dim, pior)}” ({g[pior][1]} vídeos).".replace(".", ",", 1)})
    for v in medidos:
        obs = []
        if v["nota"] >= 1.5:
            obs.append("bem acima do normal do canal")
        elif v["nota"] <= 0.6:
            obs.append("bem abaixo do normal do canal")
        for l in licoes:
            if str(v.get(l["dimensao"])) == l["melhor"]:
                obs.append(f"{DIMENSOES[l['dimensao']]}: {_rot(l['dimensao'], l['melhor'])} (o que mais rende)")
            elif str(v.get(l["dimensao"])) == l["pior"]:
                obs.append(f"{DIMENSOES[l['dimensao']]}: {_rot(l['dimensao'], l['pior'])} (o que menos rende)")
        v["leitura"] = "; ".join(obs)
    return vids, med24, licoes


def kpis(c, yt, vids, med24):
    """Foto do dia do canal + indicadores. Histórico: uma linha por dia (a última medição do dia vale)."""
    cid = c["id"]
    arq = PASTA / f"{cid}.json"
    ant = comum.ler_json(arq, {})
    hist = ant.get("historico", [])
    hoje = (_agora() - timedelta(hours=3)).date().isoformat()
    try:
        ch = yt.channels().list(part="statistics", mine=True).execute()["items"][0]["statistics"]
        foto = {"data": hoje, "inscritos": int(ch.get("subscriberCount", 0)), "views": int(ch.get("viewCount", 0)),
                "videos": int(ch.get("videoCount", 0))}
        hist = [h for h in hist if h["data"] != hoje] + [foto]
    except Exception as ex:
        comum.painel("hermes", f"não consegui ler os números do canal ({str(ex)[:80]})", cid, None, "alerta")
    hist = hist[-120:]
    ult = hist[-1] if hist else {}

    def delta(dias, campo):
        alvo = (datetime.fromisoformat(hoje) - timedelta(days=dias)).date().isoformat()
        velhos = [h for h in hist if h["data"] <= alvo]
        return (ult.get(campo, 0) - velhos[-1][campo]) if velhos and ult else None

    agora = _agora()
    sete = [v for v in vids if v["publicado_em"] and agora - datetime.fromisoformat(v["publicado_em"]) <= timedelta(days=7)]
    v90 = sum((v.get("atual") or {}).get("views", 0) for v in vids
              if v["publicado_em"] and agora - datetime.fromisoformat(v["publicado_em"]) <= timedelta(days=90))
    curt = [v["curtidas_por_mil"] for v in vids if v.get("curtidas_por_mil") is not None]
    k = {"inscritos": ult.get("inscritos"), "views_total": ult.get("views"), "videos_no_canal": ult.get("videos"),
         "inscritos_7d": delta(7, "inscritos"), "views_7d": delta(7, "views"), "views_1d": delta(1, "views"),
         "publicados_7d": len(sete), "meta_por_dia": len(c.get("janelas", [])) or None,
         "mediana_views_24h": med24 or None, "curtidas_por_mil": round(_mediana(curt), 1) if curt else None,
         "views_90d_escritorio": v90,
         # monetização (YPP): 1.000 inscritos + 10 milhões de views de Shorts em 90 dias (ou 4.000h de vídeo longo)
         "progresso_inscritos": round(100 * (ult.get("inscritos") or 0) / 1000, 1),
         "progresso_views_shorts_90d": round(100 * v90 / 10_000_000, 2)}
    return k, hist


def relatorio_md(c, k, vids, licoes):
    nome = c.get("nome", c["id"])
    k = {a: ("—" if b is None else b) for a, b in k.items()}
    L = [f"# {nome} — desempenho", f"Atualizado: {comum.agora()}", "",
         "## Indicadores",
         f"- Inscritos: {k.get('inscritos')} (7 dias: {k.get('inscritos_7d')}) · meta de monetização: {k['progresso_inscritos']}% de 1.000",
         f"- Views do canal em 7 dias: {k.get('views_7d')} · ontem: {k.get('views_1d')}",
         f"- Views dos vídeos do escritório (90 dias): {k['views_90d_escritorio']} ({k['progresso_views_shorts_90d']}% dos 10 milhões)",
         f"- Publicados em 7 dias: {k['publicados_7d']} (meta {k.get('meta_por_dia')}/dia)",
         f"- Mediana em 24h: {k['mediana_views_24h']} views · curtidas por mil views: {k.get('curtidas_por_mil')}", ""]
    medidos = [v for v in vids if v.get("nota") is not None]
    if medidos:
        top = sorted(medidos, key=lambda v: -v["nota"])
        L += ["## Melhores (nota = views em 24h ÷ mediana do canal)"]
        L += [f"- {v['nota']:.1f}x · {v['titulo']} · {v.get('formato')} · {v.get('duracao')}s · {v.get('faixa')}" for v in top[:5]]
        piores = [v for v in top[::-1][:5] if v not in top[:5]]
        if piores:
            L += ["", "## Piores"]
            L += [f"- {v['nota']:.1f}x · {v['titulo']} · {v.get('formato')} · {v.get('duracao')}s · {v.get('faixa')}" for v in piores]
        L += [""]
    L += ["## Lições (só com 2+ vídeos de cada lado e diferença de 25% ou mais)"]
    L += [f"- {l['texto']}" for l in licoes] or ["- Ainda não há vídeos suficientes para afirmar nada. Continuar variando formatos e horários."]
    return "\n".join(L) + "\n"


def rotina(c, yt):
    """O que o turno roda para cada canal. Devolve os indicadores."""
    cid = c["id"]
    PASTA.mkdir(parents=True, exist_ok=True)
    if not c.get("ativo", True):
        # canais com produção própria (Finanças): o agendado cujo horário já passou conta como publicado
        for e in comum.videos(cid, ["agendado"]):
            if e.get("publicar_em") and datetime.fromisoformat(e["publicar_em"]) <= _agora():
                comum.mudar_estado(cid, e["id"], "publicado", publicado_em=e["publicar_em"])
        # comentário de abertura dos vídeos que saíram agendados (vídeo privado não aceita comentário)
        for e in comum.videos(cid, ["publicado"]):
            if e.get("comentario_pendente") and e.get("youtube_id"):
                try:
                    yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": e["youtube_id"], "topLevelComment": {
                        "snippet": {"textOriginal": e["comentario_pendente"]}}}}).execute()
                    comum.anotar(cid, e["id"], comentario_pendente=None)
                    comum.painel("iris", "comentário de abertura publicado", cid, e["id"])
                except Exception as ex:
                    comum.painel("iris", f"comentário de abertura ainda não entrou ({str(ex)[:80]})", cid, e["id"], "alerta")
    n = medir(c, yt)
    vids, med24, licoes = estudar(c)
    k, hist = kpis(c, yt, vids, med24)
    ant = comum.ler_json(PASTA / f"{cid}.json", {})
    novas = [l for l in licoes if l["texto"] not in {x["texto"] for x in ant.get("licoes", [])}]
    comum.gravar_json(PASTA / f"{cid}.json", {"canal": cid, "nome": c.get("nome", cid), "atualizado": comum.agora(),
                                               "kpis": k, "historico": hist, "licoes": licoes, "videos": vids[:60]})
    (PASTA / f"{cid}.md").write_text(relatorio_md(c, k, vids, licoes), encoding="utf-8")
    if n:
        comum.painel("hermes", f"medi {n} vídeo(s) e atualizei os indicadores do canal", cid)
    for l in novas:
        quem = {"formato": "herodoto", "voz": "orfeu", "estilo_legenda": "lumiere", "faixa": "hermes",
                "duracao_faixa": "sherazade", "titulo_tem_numero": "sherazade"}.get(l["dimensao"], "equipe")
        comum.conversa("minerva", quem, "Estudo de desempenho: " + l["texto"] + " Vamos puxar mais pro lado que rende.", cid)
    return k
