"""Confere se um tema já existe no canal ou no escritório ANTES de escrever o roteiro (regra: nunca repetir).
uso: python3 ferramentas/checar_tema.py "tema" ["título"] ["rótulo"] [canal] ["chave em inglês"]
Confere o canal E os outros canais do escritório (09/12/2026: nenhum canal repete tema de outro, em nenhuma língua).
A chave é a mesma que vai em "chave_tema" no roteiro: poucas palavras em inglês com nome, lugar e ano do fato."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from escritorio import comum, repetidos  # noqa: E402

a = sys.argv[1:] + ["", "", "", "", ""]
tema, titulo, rotulo, cid, chave = a[0], a[1], a[2], a[3] or "potinho", a[4]
sig = repetidos.assinatura_tema(tema, titulo, rotulo)
lista = repetidos.existentes(cid)
outros = []
for e in comum.videos(cid):
    r = comum.ler_json(comum.pasta(cid, e["id"]) / "roteiro.json", {})
    outros.append({"id": e["id"], "titulo": r.get("titulo_youtube") or e.get("tema", ""), "descricao": r.get("descricao", ""),
                   "origem": f"escritório ({e.get('estado')})"})
for h in comum.ler_json(comum.FILA / cid / "_historico.json", []):
    outros.append({"id": h.get("id"), "titulo": h.get("tema", ""), "origem": "histórico"})
ach = repetidos.parecidos(sig, lista) + repetidos.parecidos(sig, outros) + \
    repetidos.comparar_cruzado(chave, titulo or tema, tema, repetidos.temas_outros_canais(cid))
if not chave:
    print("aviso: sem chave em inglês a comparação com os outros canais usa só nomes e anos; passe a chave")
canal = comum.ler_json(comum.FILA / cid / "_canal.json", {})
print(f"lista do canal: {len(lista)} vídeos (atualizada {canal.get('atualizado', 'nunca')})")
if ach:
    print("REPETIDO — não escrever. Parecidos:")
    for x in ach:
        print(f"  [{x['origem']}] {x['titulo']}  (em comum: {', '.join(x['em_comum'])})")
    sys.exit(1)
print("tema novo: ok")
