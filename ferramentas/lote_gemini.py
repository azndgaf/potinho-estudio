"""Leva imagens de uma conversa compartilhada do Gemini (link público) direto para o lote de um vídeo,
sem passar pelo computador de ninguém. Roda no GitHub Actions.

uso: python ferramentas/lote_gemini.py <link> <video_id> <nomes> [--testar]
  nomes: lista separada por vírgula, na ordem das ÚLTIMAS imagens geradas da conversa
         (ex.: "pote"  ou  "c01,c02,c03")
  --testar: só lista as imagens encontradas, sem gravar nada
"""
import base64, sys, tempfile
from pathlib import Path
from io import BytesIO
from PIL import Image
from playwright.sync_api import sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))


def imagens_da_conversa(link):
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_page(viewport={"width": 1280, "height": 2000})
        respostas = []
        def _resp(r):
            try:
                if r.request.resource_type in ("image", "fetch", "xhr") and r.ok:
                    ct = r.headers.get("content-type", "")
                    if ct.startswith("image/"):
                        respostas.append((r.url, r.body()))
            except Exception:
                pass
        pg.on("response", _resp)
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
            b64 = pg.evaluate("""async (u) => {
                const img = [...document.querySelectorAll('img')].find(i => (i.currentSrc || i.src) === u);
                if (!img) return null;
                if (!img.complete) await new Promise(r => { img.onload = r; setTimeout(r, 8000); });
                try {
                    const c = document.createElement('canvas');
                    c.width = img.naturalWidth; c.height = img.naturalHeight;
                    c.getContext('2d').drawImage(img, 0, 0);
                    return c.toDataURL('image/png').split(',')[1];
                } catch (e) { return null; }
            }""", a["src"])
            if not b64:
                print("  não consegui ler", a["src"][:60]); continue
            raw = base64.b64decode(b64)
            im = Image.open(BytesIO(raw))
            dados.append({"enviada": a["enviada"], "img": im.convert("RGB"), "bytes": len(raw)})
        grandes = []
        for u, corpo in respostas:
            try:
                im = Image.open(BytesIO(corpo))
                if im.size[0] >= 400 and im.size[1] >= 400:
                    grandes.append((u, im.size, len(corpo)))
            except Exception:
                pass
        print("respostas de imagem da rede:")
        for u, sz, n in grandes:
            print("  ", sz, n // 1024, "KB", u[:90])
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
