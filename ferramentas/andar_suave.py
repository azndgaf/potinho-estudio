"""Caminhada suave a partir do boneco parado (um desenho só = nada pisca).
Gera <nome>_anda.png com N quadros de 128x128 lado a lado: corpo sobe e desce, pernas alternam o passo,
braços balançam ao contrário das pernas.

uso: python ferramentas/andar_suave.py minerva [iris ...] [--quadros 24]
"""
import sys, math
from pathlib import Path
import numpy as np
from PIL import Image

SPR = Path(__file__).resolve().parents[1] / "painel_site" / "sprites"
Q = 128


def partes(a):
    """Onde ficam cabeça, tronco, braços e pernas no boneco parado."""
    m = a[..., 3] > 0
    ys, xs = np.where(m)
    y0, y1 = ys.min(), ys.max(); h = y1 - y0 + 1
    cint = y0 + int(h * .72)            # começo das pernas
    ombro = y0 + int(h * .46)           # começo do tronco (abaixo da cabeça grande do chibi)
    # centro e largura do tronco: linhas logo abaixo do ombro
    faixa = m[ombro:cint]
    cols = np.where(faixa.any(0))[0]
    meio = int(round(np.where(faixa)[1].mean()))
    # largura do tronco "de verdade": colunas preenchidas em pelo menos 60% das linhas do tronco
    cheio = np.where(faixa.mean(0) > .6)[0]
    t0, t1 = (cheio.min(), cheio.max()) if len(cheio) else (meio - 10, meio + 10)
    return dict(y0=y0, y1=y1, cint=cint, ombro=ombro, meio=meio, t0=t0, t1=t1, x0=cols.min(), x1=cols.max())


def cola(dst, src, mask, dx, dy):
    """Copia os pixels de src marcados em mask para dst, deslocados (dx, dy)."""
    ys, xs = np.where(mask)
    ny, nx = ys + dy, xs + dx
    ok = (ny >= 0) & (ny < Q) & (nx >= 0) & (nx < Q)
    dst[ny[ok], nx[ok]] = src[ys[ok], xs[ok]]


def quadro(a, P, fase):
    s = math.sin(fase)
    m = a[..., 3] > 0
    out = np.zeros_like(a)
    yy, xx = np.mgrid[0:Q, 0:Q]
    bob = -int(round(abs(math.sin(fase)) * 1.6))            # sobe no meio do passo
    # pernas: metade esquerda e metade direita, em fases opostas
    pernas = m & (yy >= P["cint"])
    esq = pernas & (xx < P["meio"]); dir_ = pernas & (xx >= P["meio"])
    passo = 2.2
    le_dx, le_dy = int(round(s * passo)), -int(round(max(0, s) * 2))
    ld_dx, ld_dy = int(round(-s * passo)), -int(round(max(0, -s) * 2))
    cola(out, a, dir_, ld_dx, ld_dy + 0)
    cola(out, a, esq, le_dx, le_dy + 0)
    # tronco e cabeça (tudo acima das pernas, menos os braços) com o balanço do corpo
    corpo = m & (yy < P["cint"])
    bracos = corpo & (yy >= P["ombro"] + 4) & ((xx < P["t0"]) | (xx > P["t1"]))
    cola(out, a, corpo & ~bracos, 0, bob)
    # braços: balançam ao contrário das pernas (sobem/descem e vão um pouco pra frente/trás)
    be = bracos & (xx < P["meio"]); bd = bracos & (xx >= P["meio"])
    cola(out, a, be, 0, bob + int(round(-s * 1.2)))
    cola(out, a, bd, 0, bob + int(round(s * 1.2)))
    # fecha buracos de 1 px que o deslocamento abre na cintura
    vazio = out[..., 3] == 0
    for y in range(P["cint"] - 3, P["cint"] + 3):
        for x in range(P["x0"], P["x1"] + 1):
            if 0 <= y < Q and vazio[y, x] and m[y, x]:
                out[y, x] = a[y, x]
    return out


def gerar(nome, n=24):
    a = np.array(Image.open(SPR / f"{nome}.png").convert("RGBA"))[:, :Q]
    P = partes(a)
    faixa = np.zeros((Q, Q * n, 4), np.uint8)
    for i in range(n):
        faixa[:, i * Q:(i + 1) * Q] = quadro(a, P, 2 * math.pi * i / n)
    return Image.fromarray(faixa, "RGBA")


if __name__ == "__main__":
    av = sys.argv[1:]; args, n, destino, i = [], 24, None, 0
    while i < len(av):
        if av[i] == "--quadros": n = int(av[i + 1]); i += 2
        elif av[i] == "--saida": destino = av[i + 1]; i += 2
        else: args.append(av[i]); i += 1
    for nome in args:
        im = gerar(nome, n)
        (Path(destino) if destino else SPR).mkdir(parents=True, exist_ok=True)
        im.save((Path(destino) if destino else SPR) / f"{nome}_anda.png", optimize=True)
        print(nome, im.size)
