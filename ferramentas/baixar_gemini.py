"""Baixa imagens geradas numa conversa compartilhada do Gemini para caminhos do repositório.

uso: python ferramentas/baixar_gemini.py <link> "1:assets/potinho/intro_1.png,2:assets/potinho/intro_2.png"
     número negativo conta do fim (-1 = a última imagem gerada)
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))


def main():
    link, pares = sys.argv[1], [p.strip() for p in sys.argv[2].split(",") if p.strip()]
    from ferramentas.lote_gemini import imagens_da_conversa
    geradas = [d for d in imagens_da_conversa(link) if not d["enviada"]]
    print(f"{len(geradas)} imagens geradas na conversa")
    for par in pares:
        n, caminho = par.split(":", 1)
        n = int(n)
        if n < 0:
            n = len(geradas) + 1 + n
        if not 1 <= n <= len(geradas):
            sys.exit(f"imagem {n} não existe na conversa")
        destino = (RAIZ / caminho).resolve()
        if RAIZ not in destino.parents or not str(caminho).startswith(("assets/", "painel_site/")):
            sys.exit(f"caminho fora de assets/ ou painel_site/: {caminho}")
        destino.parent.mkdir(parents=True, exist_ok=True)
        im = geradas[n - 1]["img"]
        if destino.suffix.lower() in (".jpg", ".jpeg"):
            im.convert("RGB").save(destino, quality=94)
        else:
            im.save(destino)
        print(f"  imagem {n} ({im.size[0]}x{im.size[1]}) -> {caminho}")


if __name__ == "__main__":
    main()
