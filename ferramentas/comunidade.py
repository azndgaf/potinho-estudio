"""Sessão de comunidade no chat (sem gastar crédito).

  python3 ferramentas/comunidade.py mostrar [canal]                       -> comentários esperando resposta + radar do nicho
  python3 ferramentas/comunidade.py responder <id_comentario> "texto" [canal]  -> deixa a resposta na fila; a Íris posta no próximo turno
"""
import json, sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parent.parent


def _ler(p, padrao):
    try:
        return json.loads(p.read_text())
    except Exception:
        return padrao


def mostrar(cid):
    caixa = _ler(RAIZ / "fila" / cid / "_comentarios.json", {"itens": []})
    fila = _ler(RAIZ / "fila" / cid / "_respostas.json", {"itens": []})
    na_fila = {r["comentario"] for r in fila["itens"] if not r.get("erro")}
    pend = [x for x in caixa["itens"] if x["status"] == "pendente" and x["id"] not in na_fila]
    print(f"== {len(pend)} comentário(s) esperando resposta")
    for x in pend:
        print(f"\n[{x['id']}] {x['autor']} em “{x['titulo_video']}” ({x.get('curtidas', 0)} curtidas)\n  {x['texto']}")
    radar = _ler(RAIZ / "fila" / cid / "_radar.json", {})
    print(f"\n== radar do nicho ({radar.get('feito', 'ainda não feito')})")
    for i in radar.get("itens", []):
        print(f"  {i.get('views', 0):>9,} views  https://youtube.com/shorts/{i['id']}  {i['canal']}: {i['titulo']}")


def responder(cid, alvo, texto):
    caixa = _ler(RAIZ / "fila" / cid / "_comentarios.json", {"itens": []})
    if alvo not in {x["id"] for x in caixa["itens"]}:
        sys.exit(f"comentário {alvo} não está na caixa")
    texto = texto.strip()
    if not (2 <= len(texto) <= 1000):
        sys.exit("resposta vazia ou longa demais")
    import re
    if not re.search("[\U0001F300-\U0001FAFF\u2600-\u27BF]", texto):
        sys.exit("resposta sem emoji: no padrão do canal, toda resposta tem pelo menos um emoji (ex.: 🏺 😄 🙌 💬)")
    p = RAIZ / "fila" / cid / "_respostas.json"
    fila = _ler(p, {"itens": []})
    if any(r["comentario"] == alvo and not r.get("erro") for r in fila["itens"]):
        sys.exit("esse comentário já tem resposta na fila")
    fila["itens"].append({"comentario": alvo, "texto": texto})
    p.write_text(json.dumps(fila, ensure_ascii=False, indent=1))
    print("na fila: a Íris posta no próximo turno")


if __name__ == "__main__":
    a = sys.argv[1:]
    if a and a[0] == "mostrar":
        mostrar(a[1] if len(a) > 1 else "potinho")
    elif len(a) >= 3 and a[0] == "responder":
        responder(a[3] if len(a) > 3 else "potinho", a[1], a[2])
    else:
        print(__doc__)
