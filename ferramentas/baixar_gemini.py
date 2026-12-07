"""Baixa imagens geradas numa conversa compartilhada do Gemini para caminhos do repositório.

uso: python ferramentas/baixar_gemini.py <link> "1:assets/potinho/intro_1.png,2:assets/potinho/intro_2.png"
     número negativo conta do fim (-1 = a última imagem gerada)
"""
import sys
from pathlib import Path

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ))


def videos_da_conversa(link):
    """Vídeos gerados numa conversa compartilhada, na ordem da página (bytes do mp4)."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_page(viewport={"width": 1280, "height": 2000})
        vistos = {}
        def _resp(r):
            try:
                if r.ok and r.headers.get("content-type", "").startswith("video/") and r.status == 200:
                    vistos[r.url] = r.body()
            except Exception:
                pass
        pg.on("response", _resp)
        pg.goto(link, wait_until="networkidle", timeout=90000)
        for _ in range(8):
            pg.mouse.wheel(0, 4000); pg.wait_for_timeout(700)
        srcs = pg.evaluate("() => [...document.querySelectorAll('video')].map(v => v.currentSrc || v.src || (v.querySelector('source')||{}).src).filter(Boolean)")
        print(f"{len(srcs)} vídeo(s) na página")
        saida = []
        for u in srcs:
            dados = None
            if "googleusercontent.com" in u:          # pede a maior qualidade (37 = 1080p, 22 = 720p) em vez da prévia
                base = u.split("=")[0]
                for q in ("m37", "m22"):
                    try:
                        r = pg.request.get(f"{base}={q}", timeout=120000)
                        if r.ok and r.headers.get("content-type", "").startswith("video/"):
                            dados = r.body(); print(f"  qualidade {q}: {len(dados) // 1024} KB"); break
                    except Exception:
                        pass
            dados = dados or vistos.get(u)
            if not dados:
                try:
                    r = pg.request.get(u, timeout=120000)
                    dados = r.body() if r.ok else None
                except Exception as e:
                    print("  não baixou:", str(e)[:120])
            saida.append(dados)
        nav.close()
        return saida


def main():
    if sys.argv[1] == "--video":
        link, pares = sys.argv[2], [p.strip() for p in sys.argv[3].split(",") if p.strip()]
        vids = videos_da_conversa(link)
        for par in pares:
            n, caminho = par.split(":", 1); n = int(n)
            if n < 0:
                n = len(vids) + 1 + n
            if not 1 <= n <= len(vids) or not vids[n - 1]:
                sys.exit(f"vídeo {n} não encontrado")
            if not caminho.startswith(("assets/", "painel_site/")):
                sys.exit(f"caminho fora de assets/ ou painel_site/: {caminho}")
            destino = RAIZ / caminho; destino.parent.mkdir(parents=True, exist_ok=True)
            destino.write_bytes(vids[n - 1]); print(f"  vídeo {n} ({len(vids[n - 1]) // 1024} KB) -> {caminho}")
        return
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
