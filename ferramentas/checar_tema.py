"""Confere se um tema já existe no canal ou no escritório ANTES de escrever o roteiro (regra: nunca repetir).
uso: python3 ferramentas/checar_tema.py "tema" ["título"] ["rótulo"] [canal]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from escritorio import comum, repetidos  # noqa: E402

a = sys.argv[1:] + ["", "", "", ""]
tema, titulo, rotulo, cid = a[0], a[1], a[2], a[3] or "potinho"
sig = repetidos.assinatura_tema(tema, titulo, rotulo)
lista = repetidos.existentes(cid)
outros = []
for e in comum.videos(cid):
    r = comum.ler_json(comum.pasta(cid, e["id"]) / "roteiro.json", {})
    outros.append({"id": e["id"], "titulo": r.get("titulo_youtube") or e.get("tema", ""), "descricao": r.get("descricao", ""),
                   "origem": f"escritório ({e.get('estado')})"})
for h in comum.ler_json(comum.FILA / cid / "_historico.json", []):
    outros.append({"id": h.get("id"), "titulo": h.get("tema", ""), "origem": "histórico"})
ach = repetidos.parecidos(sig, lista) + repetidos.parecidos(sig, outros)
canal = comum.ler_json(comum.FILA / cid / "_canal.json", {})
print(f"lista do canal: {len(lista)} vídeos (atualizada {canal.get('atualizado', 'nunca')})")
if ach:
    print("REPETIDO — não escrever. Parecidos:")
    for x in ach:
        print(f"  [{x['origem']}] {x['titulo']}  (em comum: {', '.join(x['em_comum'])})")
    sys.exit(1)
print("tema novo: ok")
