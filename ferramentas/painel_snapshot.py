"""Resumo do escritório para o painel ao vivo (artefato). Imprime JSON no stdout.

uso: python ferramentas/painel_snapshot.py > /tmp/painel.json
"""
import json, sys
from datetime import datetime, timezone, timedelta
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from escritorio import comum  # noqa: E402

PAPEIS = {"herodoto": "pautas", "sherazade": "roteiro", "tome": "checagem de fatos", "davinci": "imagens",
          "orfeu": "voz, sons e trilha", "lumiere": "edição", "argos": "controle de qualidade", "hermes": "publicação"}


def proximo_turno(agora):
    # cron "37 */4 * * *" (UTC)
    t = agora.replace(minute=37, second=0, microsecond=0)
    while t <= agora or t.hour % 4:
        t += timedelta(hours=1)
    return t


def main():
    agora = datetime.now(timezone.utc)
    st = comum.ler_json(comum.PAINEL / "status.json", {"agentes": {}, "eventos": []})
    ligado = (comum.RAIZ / "LIGADO").exists() and (comum.RAIZ / "LIGADO").read_text().strip() == "sim"
    out = {"gerado": agora.isoformat(timespec="seconds"), "ligado": ligado,
           "proximo_turno": proximo_turno(agora).isoformat(timespec="seconds"),
           "agentes": {}, "eventos": [], "canais": []}
    for a, nome in comum.AGENTES.items():
        s = st.get("agentes", {}).get(a, {})
        out["agentes"][a] = {"nome": nome.split(" · ")[0], "papel": PAPEIS[a], "acao": s.get("acao", "descansando"),
                             "quando": s.get("quando"), "nivel": s.get("nivel", "folga")}
    for e in st.get("eventos", [])[:25]:
        out["eventos"].append({"agente": e["agente"], "acao": e["acao"], "quando": e["quando"], "nivel": e.get("nivel", "info")})
    try:
        from escritorio import davinci
        lotes = davinci.lotes_disponiveis()
    except Exception:
        lotes = set()
    g = comum.gastos()
    for c in comum.canais():
        cid = c["id"]
        fila, pub, ag = [], [], []
        for e in comum.videos(cid):
            p = comum.pasta(cid, e["id"])
            r = comum.ler_json(p / "roteiro.json", {})
            item = {"titulo": (r.get("titulo_youtube") or e.get("titulo") or e.get("tema", "")).replace(" #shorts", ""),
                    "pote": r.get("rotulo_pote", ""), "formato": e.get("formato"), "estado": e["estado"]}
            if e["estado"] == "publicado":
                pub.append(dict(item, youtube=e.get("youtube_id"), quando=e.get("publicado_em")))
            elif e["estado"] == "agendado":
                ag.append(dict(item, youtube=e.get("youtube_id"), quando=e.get("publicar_em")))
            elif e["estado"] != "descartado":
                fila.append(dict(item, imagens=davinci.tag(e["id"]) in lotes if lotes else False))
        pub.sort(key=lambda x: x["quando"] or "", reverse=True)
        ag.sort(key=lambda x: x["quando"] or "")
        gc = g.get("por_canal", {}).get(cid, {})
        out["canais"].append({"id": cid, "nome": c.get("nome", cid), "fila": fila, "publicados": pub[:8],
                              "agendados": ag, "gasto_claude_usd": round(gc.get("claude_usd", 0), 2),
                              "limite_claude_usd": c.get("limite_claude_usd_mes"),
                              "creditos_eleven": gc.get("eleven_creditos", 0)})
    print(json.dumps(out, ensure_ascii=False))


if __name__ == "__main__":
    main()
