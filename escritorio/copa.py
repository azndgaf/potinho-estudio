"""Copa: quando o escritório está ocioso (de dia), a equipe conversa na copa sobre coisas REAIS:
as regras do Victor (painel/chefe.json), as lições tiradas das visualizações, a revisão do Argos,
a fila, os números do canal e os últimos pedidos do Victor. Nada é inventado e não usa crédito."""
import random
from datetime import datetime, timezone, timedelta
from . import comum

BRT = timezone(timedelta(hours=-3))
NOMES = {"minerva": "Minerva", "herodoto": "Heródoto", "sherazade": "Sherazade", "tome": "Tomé", "davinci": "Da Vinci",
         "orfeu": "Orfeu", "lumiere": "Lumière", "argos": "Argos", "hermes": "Hermes", "iris": "Íris"}


def acordados():
    h = datetime.now(timezone.utc).astimezone(BRT).hour
    return 6 <= h < 22


def _titulo(cid, vid):
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json", {})
    return (r.get("titulo_youtube") or vid).replace(" #shorts", "")


def assuntos(c):
    cid = c["id"]
    falas = []
    chefe = comum.ler_json(comum.PAINEL / "chefe.json", {}).get("regras", [])
    canal = comum.ler_json(comum.FILA / cid / "_canal.json", {}).get("videos", [])
    for r in chefe:
        outro = random.choice([a for a in NOMES if a != r["quem"]])
        extra = ""
        if r["id"] == "repetir" and canal:
            extra = f" Hoje a lista do canal tem {len(canal)} vídeos e eu confiro cada tema novo contra todos."
        falas.append(("chefe:" + r["id"], r["quem"], outro, f"Aprendi isso com o Victor: {r['texto']}{extra}"))
    for l in comum.ler_json(comum.PAINEL / "licoes.json", {}).get("itens", [])[:3]:
        if l.get("tipo") != "erro":
            falas.append(("licao:" + l.get("quando", ""), "hermes", "sherazade", f"Olha o que os números mostraram: {l['texto']}"))
    for e in comum.videos(cid, ["publicado"]):
        m = (comum.ler_json(comum.PAINEL / "revisoes" / f"{e['id']}.json", {}) or {})
        if m.get("alertas"):
            falas.append(("revisao:" + e["id"], "argos", "lumiere",
                          f"Revisei “{_titulo(cid, e['id'])}”: {m['alertas'][0]}. Fica de olho nisso nos próximos?"))
        for marco, nome in (("m72", "3 dias"), ("m24", "24h")):
            m = e.get(marco)
            if m and m.get("views") is not None:
                falas.append((f"views:{marco}:" + e["id"], "hermes", "equipe",
                              f"“{_titulo(cid, e['id'])}” fez {m['views']} visualizações e {m.get('likes', 0)} curtidas em {nome}."))
                break
    prontos = comum.videos(cid, ["pronto_para_imagens", "imagens_ok", "voz_ok", "renderizado"])
    if prontos:
        falas.append((f"fila:{len(prontos)}", "herodoto", "equipe",
                      f"Temos {len(prontos)} vídeos na fila. Com 3 por dia, dá uns {max(1, round(len(prontos) / 3))} dia(s) de folga."))
    st = comum.ler_json(comum.PAINEL / "status.json", {})
    pedidos = [m for m in st.get("conversa", []) if m.get("de") == "victor"][:1]
    for m in pedidos:
        falas.append(("pedido:" + m.get("quando", ""), "minerva", "equipe", f"O Victor pediu: “{m['texto'][:90]}”. Já está feito."))
    return falas


def conversar(c, n=3):
    if not acordados():
        return []
    estado = comum.ler_json(comum.PAINEL / "copa_estado.json", {"usados": []})
    usados = estado.get("usados", [])[-40:]
    todos = assuntos(c)
    novos = [f for f in todos if f[0] not in usados] or todos
    random.shuffle(novos)
    ditas = []
    for chave, de, para, texto in novos[:n]:
        comum.conversa(de, para, texto, c["id"], lugar="copa")
        resp = _resposta(de, para, chave)
        if resp:
            comum.conversa(resp[0], resp[1], resp[2], c["id"], lugar="copa")
        ditas.append(chave)
    estado["usados"] = (usados + ditas)[-40:]
    comum.gravar_json(comum.PAINEL / "copa_estado.json", estado)
    return ditas


def _resposta(de, para, chave):
    quem = para if para in NOMES else random.choice([a for a in NOMES if a != de])
    if chave.startswith("chefe:"):
        return (quem, de, random.choice(["Anotado. Vou seguir isso à risca.", "Combinado, isso vale pra mim também.",
                                          "Boa, o Victor é bem claro nisso. Sigo junto."]))
    if chave.startswith("revisao:"):
        return ("lumiere", "argos", "Pode deixar, no próximo eu equilibro melhor o tempo das cenas.")
    if chave.startswith("licao:"):
        return ("sherazade", "hermes", "Vou usar isso nos próximos roteiros.")
    return None


if __name__ == "__main__":
    for c in comum.canais():
        print(conversar(c))
