"""Bonecos do escritório: busca as imagens de uma conversa compartilhada do Gemini (fundo magenta liso),
recorta o boneco, reduz para o grid de pixel real e grava painel_site/sprites/<nome>.png (quadro 128x128).

uso: python ferramentas/sprites_gemini.py <link> <nomes> [altura] [--testar]
  nomes: "iris:2,minerva:3" = nome do arquivo : número da imagem gerada na conversa
  altura: altura do boneco em pixels (padrão 110)
"""
import sys
from pathlib import Path
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
Q = 128
SAIDA = Path(__file__).resolve().parents[1] / "painel_site" / "sprites"


def mascara_fundo(a):
    """True onde é fundo: preenchimento a partir das bordas, só por pixels com o tom do fundo (inclui a sombra).
    Cores parecidas DENTRO do contorno do boneco (blusa rosa, por exemplo) não são tocadas."""
    h, w, _ = a.shape
    bg = np.median(np.concatenate([a[:6, :6].reshape(-1, 3), a[:6, -6:].reshape(-1, 3),
                                   a[-6:, :6].reshape(-1, 3), a[-6:, -6:].reshape(-1, 3)]), axis=0)
    f = a.astype(np.float32)
    perto = ((f - bg) ** 2).sum(-1) < 50 ** 2
    s = f.sum(-1, keepdims=True) + 1
    tom = f / s; tb = bg / (bg.sum() + 1)
    br = f.sum(-1) / (bg.sum() + 1)
    pode = perto | ((np.abs(tom - tb).sum(-1) < 0.07) & (br < 1.05) & (br > 0.3))
    m = np.zeros((h, w), bool)
    pilha = [(0, x) for x in range(w)] + [(h - 1, x) for x in range(w)] + [(y, 0) for y in range(h)] + [(y, w - 1) for y in range(h)]
    while pilha:
        y, x = pilha.pop()
        if m[y, x] or not pode[y, x]:
            continue
        m[y, x] = True
        if x > 0: pilha.append((y, x - 1))
        if x < w - 1: pilha.append((y, x + 1))
        if y > 0: pilha.append((y - 1, x))
        if y < h - 1: pilha.append((y + 1, x))
    return m


def pixelizar(img, altura=110, cores=32):
    if altura > Q - 8:
        cores = 48
    a = np.asarray(img.convert("RGB"))
    fundo = mascara_fundo(a)
    ys, xs = np.where(~fundo)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    esc = altura / (y1 - y0 + 1)
    tw, th = round((x1 - x0 + 1) * esc), altura
    quadro = Q if altura <= Q - 8 else None   # salas e cenários: quadro do tamanho da imagem
    if quadro and tw > Q - 4:            # boneco largo demais: reduz pela largura
        esc = (Q - 4) / (x1 - x0 + 1); tw, th = Q - 4, round((y1 - y0 + 1) * esc)
    out = np.zeros((th, tw, 3), np.uint8); cheio = np.zeros((th, tw), bool)
    for ty in range(th):
        sy0 = int(y0 + ty / esc); sy1 = max(int(y0 + (ty + 1) / esc), sy0 + 1)
        for tx in range(tw):
            sx0 = int(x0 + tx / esc); sx1 = max(int(x0 + (tx + 1) / esc), sx0 + 1)
            bloco = a[sy0:sy1, sx0:sx1].reshape(-1, 3); fb = fundo[sy0:sy1, sx0:sx1].reshape(-1)
            dentro = bloco[~fb]
            if len(dentro) / max(1, len(bloco)) <= 0.5:
                continue
            # cor mais frequente (não a média): preserva contorno e cel-shading
            k = ((dentro[:, 0] >> 3).astype(np.int32) << 10) | ((dentro[:, 1] >> 3).astype(np.int32) << 5) | (dentro[:, 2] >> 3)
            v, c = np.unique(k, return_counts=True); m = v[c.argmax()]
            out[ty, tx] = [(m >> 10) * 8 + 4, ((m >> 5) & 31) * 8 + 4, (m & 31) * 8 + 4]; cheio[ty, tx] = True
    # paleta limitada (k-means)
    px = out[cheio].astype(np.float32)
    cen = px[np.linspace(0, len(px) - 1, cores).astype(int)].copy()
    for _ in range(14):
        lab = ((px[:, None, :] - cen[None]) ** 2).sum(-1).argmin(1)
        for j in range(cores):
            if (lab == j).any():
                cen[j] = px[lab == j].mean(0)
    lab = ((px[:, None, :] - cen[None]) ** 2).sum(-1).argmin(1)
    out[cheio] = cen[lab].round().astype(np.uint8)
    # tira pixels soltos na borda
    viz = np.zeros_like(cheio, int)
    viz[1:] += cheio[:-1]; viz[:-1] += cheio[1:]; viz[:, 1:] += cheio[:, :-1]; viz[:, :-1] += cheio[:, 1:]
    cheio &= viz > 1
    QW, QH = (Q, Q) if quadro else (tw, th)
    q = np.zeros((QH, QW, 4), np.uint8)
    ox, oy = ((Q - tw) // 2, Q - 4 - th) if quadro else (0, 0)
    q[oy:oy + th, ox:ox + tw, :3] = out; q[oy:oy + th, ox:ox + tw, 3] = cheio * 255
    return Image.fromarray(q, "RGBA"), (tw, th)


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    link, nomes = args[0], [n.strip() for n in args[1].split(",") if n.strip()]
    altura = int(args[2]) if len(args) > 2 else 110
    from ferramentas.lote_gemini import imagens_da_conversa
    geradas = [d for d in imagens_da_conversa(link) if not d["enviada"]]
    print(f"{len(geradas)} imagens geradas na conversa")
    SAIDA.mkdir(parents=True, exist_ok=True)
    for par in nomes:
        nome, n = par.split(":"); n = int(n)
        if not 1 <= n <= len(geradas):
            sys.exit(f"{nome}: imagem {n} não existe na conversa")
        spr, (w, h) = pixelizar(geradas[n - 1]["img"], altura)
        print(f"  {nome}: imagem {n} -> {w}x{h} px")
        if "--testar" not in sys.argv:
            spr.save(SAIDA / f"{nome}.png", optimize=True)


if __name__ == "__main__":
    main()
