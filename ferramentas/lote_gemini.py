"""Leva imagens de uma conversa compartilhada do Gemini (link público) direto para o lote de um vídeo,
sem passar pelo computador de ninguém. Roda no GitHub Actions.

uso: python ferramentas/lote_gemini.py <link> <video_id> <nomes> [--testar]
  nomes: lista separada por vírgula, na ordem das ÚLTIMAS imagens geradas da conversa
         (ex.: "pote"  ou  "c01,c02,c03")
  --testar: só lista as imagens encontradas, sem gravar nada
"""
import sys, tempfile
from pathlib import Path
from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def imagens_da_conversa(link):
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_page(viewport={"width": 1280, "height": 2000})
        pg.goto(link, wait_until="networkidle", timeout=90000)
        for _ in range(12):
            pg.mouse.wheel(0, 4000)
            pg.wait_for_timeout(700)
        pg.wait_for_timeout(2500)
        achadas = pg.evaluate("""() => [...document.querySelectorAll('img')]
            .map(i => ({src: i.currentSrc || i.src, w: i.naturalWidth, h: i.naturalHeight,
                        enviada: !!i.closest('user-query, .user-query-container, [class*=user-query]')}))
            .filter(o => o.w >= 400 && o.h >= 400)""")
        vistos, lista = set(), []
        for a in achadas:
            base = a["src"].split("=")[0]
            if base in vistos:
                continue
            vistos.add(base)
            lista.append(a)
        dados = []
        for a in lista:
            melhor = None
            for url in (a["src"].split("=")[0] + "=s0", a["src"].split("=")[0] + "=d", a["src"]):
                try:
                    r = pg.request.get(url, timeout=60000)
                    if r.ok and r.headers.get("content-type", "").startswith("image/"):
                        b = r.body()
                        im = Image.open(BytesIO(b))
                        if not melhor or im.size[0] * im.size[1] > melhor[1].size[0] * melhor[1].size[1]:
                            melhor = (b, im)
                except Exception as e:
                    print("  falhou", url[:60], str(e)[:80])
            if melhor:
                dados.append({"enviada": a["enviada"], "img": melhor[1].convert("RGB"), "bytes": len(melhor[0])})
        nav.close()
        return dados


def main():
    link, vid, nomes = sys.argv[1], sys.argv[2], [n.strip() for n in sys.argv[3].split(",") if n.strip()]
    testar = "--testar" in sys.argv
    achadas = imagens_da_conversa(link)
    geradas = [d for d in achadas if not d["enviada"]]
    print(f"{len(achadas)} imagens na conversa ({len(geradas)} geradas pelo Gemini)")
    for i, d in enumerate(geradas, 1):
        print(f"  #{i}: {d['img'].size[0]}x{d['img'].size[1]} ({d['bytes']//1024} KB)")
    if len(geradas) < len(nomes):
        sys.exit(f"esperava {len(nomes)} imagens geradas, achei {len(geradas)}")
    escolhidas = geradas[-len(nomes):]
    for n, d in zip(nomes, escolhidas):
        w, h = d["img"].size
        if h <= w:
            sys.exit(f"{n}: a imagem não é vertical ({w}x{h})")
    if testar:
        print("teste ok; nada gravado"); return
    from escritorio import davinci
    tmp = Path(tempfile.mkdtemp())
    arqs = []
    for n, d in zip(nomes, escolhidas):
        im = d["img"]; im.thumbnail((2400, 2400))
        dst = tmp / f"{n}.jpg"; im.save(dst, "JPEG", quality=90); arqs.append(str(dst))
    ok = davinci.guardar_no_lote(vid, *arqs)
    print(("gravado em " if ok else "FALHOU ao gravar em ") + davinci.tag(vid), ", ".join(nomes))
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
