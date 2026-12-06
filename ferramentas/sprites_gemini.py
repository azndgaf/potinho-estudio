"""Bonecos do escritório: busca as imagens de uma conversa compartilhada do Gemini (fundo magenta liso),
recorta o boneco, reduz para o grid de pixel real e grava painel_site/sprites/<nome>.png (quadro 128x128).

uso: python ferramentas/sprites_gemini.py <link> <nomes> [altura] [--testar]
  nomes: "iris:2,minerva:3" = nome do arquivo : número da imagem gerada na conversa
         "davinci_anda:13:4" = folha de animação com 4 quadros lado a lado (vira uma faixa 512x128)
         "davinci:11:folha" = folha completa 4x6 -> davinci_frente, _costas, _parado, _trabalho (6 quadros cada);
                              "davinci:11:folha:2" espelha a fileira 2 (se ela vier virada para o outro lado)
  altura: altura do boneco em pixels (padrão 110); "L300" = largura fixa de 300 px (salas com o mesmo piso)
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
    # cor do fundo = a cor mais comum na borda (o asfalto ou o chão podem encostar nas bordas, então a mediana dos cantos falha)
    borda = np.concatenate([a[0], a[-1], a[:, 0], a[:, -1]]).astype(np.int32)
    k = (borda[:, 0] >> 3 << 10) | (borda[:, 1] >> 3 << 5) | (borda[:, 2] >> 3)
    v, c = np.unique(k, return_counts=True); m = v[c.argmax()]
    bg = np.median(borda[k == m], axis=0)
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
    # vãos fechados (entre pernas de mesa, caixa d'água...) com a cor praticamente igual à do fundo também saem
    m |= ((f - bg) ** 2).sum(-1) < 26 ** 2
    return m


def _reduzir(a, fundo, esc):
    """Reduz a região do boneco (bbox fora do fundo) pela escala dada; cor mais frequente por bloco."""
    ys, xs = np.where(~fundo)
    y0, y1, x0, x1 = ys.min(), ys.max(), xs.min(), xs.max()
    tw, th = max(1, round((x1 - x0 + 1) * esc)), max(1, round((y1 - y0 + 1) * esc))
    out = np.zeros((th, tw, 3), np.uint8); cheio = np.zeros((th, tw), bool)
    for ty in range(th):
        sy0 = int(y0 + ty / esc); sy1 = max(int(y0 + (ty + 1) / esc), sy0 + 1)
        for tx in range(tw):
            sx0 = int(x0 + tx / esc); sx1 = max(int(x0 + (tx + 1) / esc), sx0 + 1)
            bloco = a[sy0:sy1, sx0:sx1].reshape(-1, 3); fb = fundo[sy0:sy1, sx0:sx1].reshape(-1)
            dentro = bloco[~fb]
            if len(dentro) / max(1, len(bloco)) <= 0.5:
                continue
            k = ((dentro[:, 0] >> 3).astype(np.int32) << 10) | ((dentro[:, 1] >> 3).astype(np.int32) << 5) | (dentro[:, 2] >> 3)
            v, c = np.unique(k, return_counts=True); m = v[c.argmax()]
            out[ty, tx] = [(m >> 10) * 8 + 4, ((m >> 5) & 31) * 8 + 4, (m & 31) * 8 + 4]; cheio[ty, tx] = True
    return out, cheio


def _paleta(partes, cores):
    """Uma paleta só (k-means) para todas as partes: quadros de animação não piscam de cor."""
    px = np.concatenate([o[c] for o, c in partes]).astype(np.float32)
    cen = px[np.linspace(0, len(px) - 1, cores).astype(int)].copy()
    for _ in range(14):
        lab = ((px[:, None, :] - cen[None]) ** 2).sum(-1).argmin(1)
        for j in range(cores):
            if (lab == j).any():
                cen[j] = px[lab == j].mean(0)
    for o, c in partes:
        q = o[c].astype(np.float32)
        o[c] = cen[((q[:, None, :] - cen[None]) ** 2).sum(-1).argmin(1)].round().astype(np.uint8)
        viz = np.zeros_like(c, int)
        viz[1:] += c[:-1]; viz[:-1] += c[1:]; viz[:, 1:] += c[:, :-1]; viz[:, :-1] += c[:, 1:]
        c &= viz > 1


def alinhar(q):
    """Quadro 128x128 RGBA: pés exatamente na linha 123 e centro do tronco na coluna 64.
    Assim o boneco pisa no chão e não pula de um quadro para o outro."""
    a = q[..., 3] > 0
    ys, xs = np.where(a)
    if not len(ys):
        return q
    y0, y1 = ys.min(), ys.max(); h = y1 - y0 + 1
    meio = (ys >= y0 + h * .3) & (ys <= y0 + h * .75)
    cx = int(round(xs[meio].mean())) if meio.any() else (xs.min() + xs.max()) // 2
    dy, dx = 123 - y1, 64 - cx
    novo = np.zeros_like(q)
    sy0, sy1 = max(0, -dy), min(Q, Q - dy); sx0, sx1 = max(0, -dx), min(Q, Q - dx)
    novo[sy0 + dy:sy1 + dy, sx0 + dx:sx1 + dx] = q[sy0:sy1, sx0:sx1]
    return novo


def _no_quadro(out, cheio, quadro=True):
    th, tw = cheio.shape
    if quadro:
        q = np.zeros((Q, Q, 4), np.uint8); ox, oy = (Q - tw) // 2, Q - 4 - th
    else:
        q = np.zeros((th, tw, 4), np.uint8); ox, oy = 0, 0
    q[oy:oy + th, ox:ox + tw, :3] = out; q[oy:oy + th, ox:ox + tw, 3] = cheio * 255
    return alinhar(q) if quadro else q


def pixelizar(img, altura=110, cores=32, largura=None):
    a = np.asarray(img.convert("RGB"))
    fundo = mascara_fundo(a)
    ys, xs = np.where(~fundo)
    quadro = largura is None and altura <= Q - 8          # salas e cenários: quadro do tamanho da imagem
    if not quadro:
        cores = 48
    # largura fixa: todas as salas com o mesmo tamanho de piso (o losango do chão ocupa a largura inteira)
    esc = largura / (xs.max() - xs.min() + 1) if largura else altura / (ys.max() - ys.min() + 1)
    if quadro and (xs.max() - xs.min() + 1) * esc > Q - 4:
        esc = (Q - 4) / (xs.max() - xs.min() + 1)
    out, cheio = _reduzir(a, fundo, esc)
    _paleta([(out, cheio)], cores)
    th, tw = cheio.shape
    return Image.fromarray(_no_quadro(out, cheio, quadro), "RGBA"), (tw, th)


def quadros(img, n, altura=107, cores=32):
    """Folha de animação: n bonecos lado a lado -> faixa de n quadros de 128x128, mesma escala e mesma paleta."""
    a = np.asarray(img.convert("RGB"))
    fundo = mascara_fundo(a)
    col = (~fundo).sum(0) > 0
    # trechos de colunas com boneco, separados por colunas vazias
    trechos, x = [], 0
    while x < len(col):
        if col[x]:
            x0 = x
            while x < len(col) and col[x]:
                x += 1
            trechos.append([x0, x])
        x += 1
    trechos = [t for t in trechos if t[1] - t[0] > 6]
    while len(trechos) > n:            # junta pedaços soltos (pincel, sombra) ao vizinho mais perto
        k = min(range(len(trechos) - 1), key=lambda i: trechos[i + 1][0] - trechos[i][1])
        trechos[k] = [trechos[k][0], trechos[k + 1][1]]; del trechos[k + 1]
    if len(trechos) != n:
        sys.exit(f"esperava {n} quadros na folha, achei {len(trechos)}")
    alturas = []
    for x0, x1 in trechos:
        ys = np.where((~fundo[:, x0:x1]).any(1))[0]; alturas.append(ys.max() - ys.min() + 1)
    esc = altura / max(alturas)
    partes = [_reduzir(a[:, x0:x1], fundo[:, x0:x1], esc) for x0, x1 in trechos]
    _paleta(partes, cores)
    faixa = np.zeros((Q, Q * n, 4), np.uint8)
    for i, (o, c) in enumerate(partes):
        th, tw = c.shape
        if tw > Q - 2 or th > Q - 4:
            sys.exit(f"quadro {i + 1} grande demais ({tw}x{th})")
        faixa[:, i * Q:(i + 1) * Q] = _no_quadro(o, c)
    return Image.fromarray(faixa, "RGBA"), [c.shape[::-1] for _, c in partes]


def _faixas(ocupado, n, minimo=6):
    """Trechos [i0, i1) com conteúdo, separados por vãos vazios; junta ou corta até sobrar n."""
    tr, i = [], 0
    while i < len(ocupado):
        if ocupado[i]:
            i0 = i
            while i < len(ocupado) and ocupado[i]:
                i += 1
            tr.append([i0, i])
        i += 1
    tr = [t for t in tr if t[1] - t[0] > minimo]
    while len(tr) > n:                 # pedaço solto (pincel, sombra): junta ao vizinho mais perto
        k = min(range(len(tr) - 1), key=lambda j: tr[j + 1][0] - tr[j][1])
        tr[k] = [tr[k][0], tr[k + 1][1]]; del tr[k + 1]
    return tr


FILEIRAS = ["frente", "costas", "parado", "trabalho"]


def _espelhar_faixa(im):
    """Espelha cada quadro 128x128 da faixa no lugar (a ordem dos quadros não muda)."""
    novo = Image.new("RGBA", im.size)
    for i in range(im.width // Q):
        novo.paste(im.crop((i * Q, 0, (i + 1) * Q, Q)).transpose(Image.FLIP_LEFT_RIGHT), (i * Q, 0))
    return novo


def _sem_grade(a):
    """Linhas de grade claras (o Gemini às vezes desenha mesmo pedindo que não) viram cor de fundo,
    senão elas fecham cada célula e o preenchimento do fundo não entra."""
    a = a.copy(); h, w, _ = a.shape
    claro = (a.min(-1) > 170) & (a.max(-1).astype(int) - a.min(-1) < 40)
    borda = np.concatenate([a[2], a[-3], a[:, 2], a[:, -3]]).astype(np.int32)
    k = (borda[:, 0] >> 3 << 10) | (borda[:, 1] >> 3 << 5) | (borda[:, 2] >> 3)
    v, c = np.unique(k, return_counts=True)
    bg = np.median(borda[k == v[c.argmax()]], axis=0).astype(np.uint8)
    for y in np.where(claro.mean(1) > .5)[0]:
        a[max(0, y - 1):y + 2] = bg
    for x in np.where(claro.mean(0) > .5)[0]:
        a[:, max(0, x - 1):x + 2] = bg
    return a


def folha(img, linhas=4, colunas=6, altura=106, cores=40):
    """Folha completa (linhas x colunas): cada fileira vira uma faixa de quadros 128x128.
    Mesma escala e mesma paleta para a folha inteira, pés alinhados na mesma linha.
    Devolve {nome_da_fileira: Image} na ordem de FILEIRAS."""
    a = _sem_grade(np.asarray(img.convert("RGB")))
    fundo = mascara_fundo(a)
    linhas_tr = _faixas((~fundo).sum(1) > 2, linhas)
    if len(linhas_tr) != linhas:
        sys.exit(f"esperava {linhas} fileiras, achei {len(linhas_tr)}")
    celulas = []
    for y0, y1 in linhas_tr:
        tr = _faixas((~fundo[y0:y1]).sum(0) > 0, colunas)
        if len(tr) != colunas:
            sys.exit(f"fileira em y={y0}: esperava {colunas} quadros, achei {len(tr)}")
        celulas.append([(y0, y1, x0, x1) for x0, x1 in tr])
    # escala pela altura das fileiras de andar/parado (o trabalho pode levantar o braço)
    def alt(c):
        y0, y1, x0, x1 = c; ys = np.where((~fundo[y0:y1, x0:x1]).any(1))[0]; return ys.max() - ys.min() + 1
    # cada fileira na sua própria escala: o Gemini às vezes desenha uma fileira maior que as outras,
    # e o boneco não pode mudar de tamanho quando passa de andar para parado ou trabalhando
    meds = [float(np.median([alt(c) for c in fila])) for fila in celulas]
    ref = float(np.median(meds[:3]))
    for i, m in enumerate(meds):
        if abs(m / ref - 1) > .06:
            print(f"  aviso: fileira {i + 1} veio {m / ref:.0%} do tamanho das outras; ajustei a escala")
    partes = [[_reduzir(a[y0:y1, x0:x1], fundo[y0:y1, x0:x1], altura / m) for y0, y1, x0, x1 in fila]
              for fila, m in zip(celulas, meds)]
    _paleta([p for fila in partes for p in fila], cores)
    saida = {}
    for nome, fila in zip(FILEIRAS, partes):
        faixa = np.zeros((Q, Q * len(fila), 4), np.uint8)
        for i, (o, c) in enumerate(fila):
            th, tw = c.shape
            if tw > Q - 2 or th > Q - 2:
                sys.exit(f"{nome} quadro {i + 1} grande demais ({tw}x{th})")
            faixa[:, i * Q:(i + 1) * Q] = _no_quadro(o, c)
        saida[nome] = Image.fromarray(faixa, "RGBA")
    return saida


def main():
    args = [x for x in sys.argv[1:] if not x.startswith("--")]
    link, nomes = args[0], [n.strip() for n in args[1].split(",") if n.strip()]
    medida = args[2] if len(args) > 2 else "110"
    largura = int(medida[1:]) if medida.lower().startswith("l") else None   # "L300" = 300 px de largura
    altura = 110 if largura else int(medida)
    from ferramentas.lote_gemini import imagens_da_conversa
    geradas = [d for d in imagens_da_conversa(link) if not d["enviada"]]
    print(f"{len(geradas)} imagens geradas na conversa")
    if "--listar" in sys.argv:
        for i, d in enumerate(geradas, 1):
            print(f"  {i}: {d['img'].size[0]}x{d['img'].size[1]}")
        return
    SAIDA.mkdir(parents=True, exist_ok=True)
    for par in nomes:
        partes = par.split(":"); nome, n = partes[0], int(partes[1])
        if n < 0:                      # contando do fim: -1 = a última imagem da conversa
            n = len(geradas) + 1 + n
        if not 1 <= n <= len(geradas):
            sys.exit(f"{nome}: imagem {n} não existe na conversa")
        if len(partes) > 2 and partes[2] == "folha":
            # "davinci:11:folha[:12]" = folha completa 4x6; o 4º campo diz quais fileiras espelhar
            # (padrão: fileira 1 de frente indo para a esquerda, fileira 2 de costas indo para a esquerda)
            fol = folha(geradas[n - 1]["img"], altura=altura)
            espelhar = partes[3] if len(partes) > 3 else ""
            for i, (fil, im) in enumerate(fol.items()):
                if str(i + 1) in espelhar:
                    im = _espelhar_faixa(im)
                print(f"  {nome}_{fil}: {im.width // Q} quadros")
                if "--testar" not in sys.argv:
                    im.save(SAIDA / f"{nome}_{fil}.png", optimize=True)
            continue
        if len(partes) > 2:            # "davinci_anda:13:4" = folha com 4 quadros
            spr, tam = quadros(geradas[n - 1]["img"], int(partes[2]), altura)
            print(f"  {nome}: imagem {n} -> {len(tam)} quadros {tam}")
        else:
            spr, (w, h) = pixelizar(geradas[n - 1]["img"], altura, largura=largura)
            print(f"  {nome}: imagem {n} -> {w}x{h} px")
        if "--testar" not in sys.argv:
            spr.save(SAIDA / f"{nome}.png", optimize=True)


if __name__ == "__main__":
    main()
