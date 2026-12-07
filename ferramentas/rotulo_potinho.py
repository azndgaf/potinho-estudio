"""Troca o texto do rótulo do pote da marca (e dos quadros da vinheta) mantendo papel, moldura e enfeite.
Usado na mudança de 'Um Potinho de História' para 'Um Potinho de Curiosidades' (07/12/2026).

uso: python ferramentas/rotulo_potinho.py "UM POTINHO" "DE CURIOSIDADES" [--previa]"""
import sys
from pathlib import Path
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont

RAIZ = Path(__file__).resolve().parents[1]
P = RAIZ / "assets" / "potinho"
FONTE = str(RAIZ / "assets" / "comum" / "Anton-Regular.ttf")
# região aproximada das duas linhas de texto (acima do enfeite) em cada imagem
REGIOES = {"marca.jpg": (420, 1300, 1030, 1640), "intro_meio.png": (228, 705, 548, 866), "intro_aberto.png": (228, 705, 548, 866)}


def trocar(arq, l1, l2, saida):
    im = np.array(Image.open(arq).convert("RGB"))
    x0, y0, x1, y1 = REGIOES[arq.name]
    reg = im[y0:y1, x0:x1]
    escuro = (cv2.cvtColor(reg, cv2.COLOR_RGB2HSV)[..., 2] < 105).astype(np.uint8)
    ys, xs = np.nonzero(escuro)
    tx0, tx1, ty0, ty1 = x0 + xs.min(), x0 + xs.max(), y0 + ys.min(), y0 + ys.max()   # caixa do texto antigo
    k = max(5, (x1 - x0) // 60)
    mask = np.zeros(im.shape[:2], np.uint8)
    mask[y0:y1, x0:x1] = cv2.dilate(escuro * 255, np.ones((k, k), np.uint8))
    limpo = cv2.inpaint(im, mask, k, cv2.INPAINT_TELEA)
    # grão do papel de volta onde foi retocado (ruído suave, igual ao resto do rótulo)
    rng = np.random.default_rng(11)
    grao = cv2.GaussianBlur(rng.normal(0, 7, im.shape[:2]).astype(np.float32), (0, 0), 1.1)
    m = cv2.GaussianBlur(mask.astype(np.float32) / 255, (0, 0), 2)
    limpo = np.clip(limpo.astype(np.float32) + (grao * m)[..., None], 0, 255)
    W, H = tx1 - tx0, ty1 - ty0

    def caber(txt, alt):
        s = int(alt * 1.35)
        while s > 8:
            f = ImageFont.truetype(FONTE, s); b = f.getbbox(txt)
            if b[2] - b[0] <= W and b[3] - b[1] <= alt:
                return f
            s -= 1
        return ImageFont.truetype(FONTE, s)
    gap = H * 0.16
    alt = (H - gap) / 2
    f1, f2 = caber(l1, alt), caber(l2, alt)
    camada = Image.new("L", (im.shape[1], im.shape[0]), 0); d = ImageDraw.Draw(camada)
    b1, b2 = f1.getbbox(l1), f2.getbbox(l2)
    h1, h2 = b1[3] - b1[1], b2[3] - b2[1]
    topo = ty0 + (H - (h1 + h2 + gap)) / 2
    d.text((tx0 + (W - (b1[2] - b1[0])) / 2 - b1[0], topo - b1[1]), l1, font=f1, fill=255)
    d.text((tx0 + (W - (b2[2] - b2[0])) / 2 - b2[0], topo + h1 + gap - b2[1]), l2, font=f2, fill=255)
    a = np.array(camada).astype(np.float32) / 255
    furos = cv2.GaussianBlur((rng.random(a.shape) < 0.04).astype(np.float32), (0, 0), max(0.8, W / 700)) * 2.4
    a = cv2.GaussianBlur(np.clip(a * (1 - np.clip(furos, 0, 0.8)), 0, 1), (0, 0), max(0.5, W / 900))
    tinta = np.array([36, 32, 29], np.float32)
    out = limpo * (1 - a[..., None] * 0.94) + tinta * (a[..., None] * 0.94)
    Image.fromarray(out.clip(0, 255).astype(np.uint8)).save(saida, quality=95)
    return (tx0, ty0, tx1, ty1)


if __name__ == "__main__":
    l1, l2 = sys.argv[1], sys.argv[2]
    previa = "--previa" in sys.argv
    for nome in REGIOES:
        src = P / nome
        dst = Path("/tmp") / ("novo_" + nome) if previa else src
        print(nome, trocar(src, l1, l2, dst))
