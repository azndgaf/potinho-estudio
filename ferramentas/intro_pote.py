"""Vinheta padrão do Um Potinho de Curiosidades: o pote da marca se abre e sai uma luz dourada.

Gera assets/potinho/intro.mp4 (só imagem, 1080x1920, 30 fps) e assets/potinho/intro.wav (som da vinheta).
Fica igual em todos os vídeos; o nome do episódio vem depois, na voz do narrador ("Episódio de hoje: ...").

uso: python ferramentas/intro_pote.py [--previa]   (--previa também grava intro_previa.mp4 com o som junto)
"""
import subprocess, sys, wave
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

RAIZ = Path(__file__).resolve().parents[1]
P = RAIZ / "assets" / "potinho"
W, H, FPS = 1080, 1920, 30
DUR = 3.0            # duração da vinheta; o vídeo tem 0,45 s a mais para a transição com o episódio
EXTRA = 0.45
SR = 48000


def cobrir(im, w=W, h=H):
    im = im.convert("RGB")
    k = max(w / im.width, h / im.height)
    im = im.resize((round(im.width * k), round(im.height * k)), Image.LANCZOS)
    x, y = (im.width - w) // 2, (im.height - h) // 2
    return im.crop((x, y, x + w, y + h))


def alinhar(base, outra):
    """Acerta escala e posição da imagem editada pelo Gemini em cima da original, pelo rótulo e corpo do pote
    (que não mudam quando a tampa abre): assim o pote não pula no fade."""
    import cv2
    k = 4
    a = cv2.cvtColor(np.asarray(base.resize((W // k, H // k))), cv2.COLOR_RGB2GRAY)
    tpl = a[int(a.shape[0] * .47):int(a.shape[0] * .70), int(a.shape[1] * .22):int(a.shape[1] * .78)]   # rótulo + vidro
    ty, tx = int(a.shape[0] * .47), int(a.shape[1] * .22)
    melhor = (-1, 1.0, 0, 0)
    for esc in np.arange(0.70, 1.31, 0.01):
        bb = cv2.cvtColor(np.asarray(outra.resize((round(W * esc) // k, round(H * esc) // k))), cv2.COLOR_RGB2GRAY)
        if bb.shape[0] < tpl.shape[0] or bb.shape[1] < tpl.shape[1]:
            continue
        r = cv2.matchTemplate(bb, tpl, cv2.TM_CCOEFF_NORMED)
        _, v, _, (mx, my) = cv2.minMaxLoc(r)
        if v > melhor[0]:
            melhor = (v, esc, mx - tx, my - ty)
    v, esc, dx, dy = melhor
    # a outra, na escala achada, deslocada para o rótulo cair no mesmo lugar
    g = outra.resize((round(W * esc), round(H * esc)), Image.LANCZOS)
    tela = Image.new("RGB", (W, H))
    tela.paste(g, (-dx * k, -dy * k))
    # bordas que ficaram vazias: completa com a própria imagem esticada (não aparece preto)
    fundo = outra.resize((W, H), Image.LANCZOS).filter(ImageFilter.GaussianBlur(30))
    m = Image.new("L", (W, H), 0); m.paste(255, (max(0, -dx * k), max(0, -dy * k), min(W, g.width - dx * k), min(H, g.height - dy * k)))
    tela = Image.composite(tela, fundo, m)
    print(f"  alinhamento: escala {esc:.2f}, deslocamento {dx * k},{dy * k} (confiança {v:.2f})")
    return tela


def zoom(im, z, cx=0.5, cy=0.5):
    w, h = W / z, H / z
    x0 = min(max(cx * W - w / 2, 0), W - w)
    y0 = min(max(cy * H - h / 2, 0), H - h)
    return im.resize((W, H), Image.LANCZOS, box=(x0, y0, x0 + w, y0 + h))


def suave(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def quadros(fechado, meio, aberto, boca):
    rng = np.random.default_rng(7)
    n = int(round((DUR + EXTRA) * FPS))
    poeira = [(rng.uniform(.32, .68), rng.uniform(0, 1), rng.uniform(.6, 1.6), rng.uniform(2, 5)) for _ in range(70)]
    for i in range(n):
        t = i / FPS
        # sequência: fechado -> tampa entreaberta -> tampa aberta com luz; câmera empurrando até a boca do pote
        if t < 0.85:
            img = fechado
        elif t < 1.35:
            img = Image.blend(fechado, meio, suave((t - 0.85) / 0.5))
        elif t < 1.75:
            img = meio
        elif t < 2.05:
            img = Image.blend(meio, aberto, suave((t - 1.8) / 0.25)) if t > 1.8 else meio
        else:
            img = aberto
        z = 1.0 + 0.10 * suave(t / 2.2) + (0.75 * suave((t - 2.2) / (DUR + EXTRA - 2.2)) ** 1.6 if t > 2.2 else 0)
        cy = 0.5 + (boca[1] - 0.5) * suave((t - 1.8) / 1.4)
        cx = 0.5 + (boca[0] - 0.5) * suave((t - 1.8) / 1.4)
        q = zoom(img, z, cx, cy)
        # brilho dourado que cresce no fim (a luz do pote toma a tela e vira o episódio)
        luz = Image.new("RGB", (W, H), (255, 214, 150))
        bx, by = (boca[0] - cx) * z * W + W / 2, (boca[1] - cy) * z * H + H / 2
        m = Image.new("L", (W, H), 0)
        d = ImageDraw.Draw(m)
        r = 260 + 900 * suave((t - 1.9) / 1.3)
        clarao = 0.35 * np.exp(-((t - 1.93) / 0.12) ** 2)        # clarão rápido na hora que a tampa abre de vez
        forca = min(1.0, (0.0 if t < 1.6 else 0.55 * suave((t - 1.6) / 0.8) + 0.45 * suave((t - 2.4) / 0.6)) + clarao)
        if forca > 0:
            for k in range(6):
                rr = r * (1 - k * 0.14)
                d.ellipse((bx - rr, by - rr * 1.1, bx + rr, by + rr * 0.9), fill=int(255 * forca * (k + 1) / 6))
            m = m.filter(ImageFilter.GaussianBlur(90))
            q = Image.composite(luz, q, m)
        # no fim a luz toma a tela toda: o corte para o episódio sai do dourado, sem o rótulo aparecendo por baixo
        cheia = 0.95 * suave((t - 2.45) / 0.6)
        if cheia > 0:
            q = Image.blend(q, luz, cheia)
        # poeira dourada subindo da boca do pote
        if t > 1.5:
            dd = ImageDraw.Draw(q)
            for j, (px, f, vel, tam) in enumerate(poeira):
                k = (f + (t - 1.5) * vel * 0.35) % 1
                x = bx + (px - 0.5) * W * (0.25 + k * 0.9) + np.sin(t * 2 + j) * 18
                y = by - k * H * 0.55
                a = int(255 * np.sin(k * np.pi) * min(1, (t - 1.5) * 2))
                s = tam * (1 + k)
                dd.ellipse((x - s, y - s, x + s, y + s), fill=(255, 236, 170) if a > 128 else (230, 190, 110))
        # abre do preto
        if t < 0.35:
            q = Image.blend(Image.new("RGB", (W, H)), q, suave(t / 0.35))
        yield q


def som():
    n = int((DUR + EXTRA) * SR)
    t = np.arange(n) / SR
    y = np.zeros(n)
    rng = np.random.default_rng(3)

    def em(t0, sinal):
        a = int(t0 * SR)
        y[a:a + len(sinal)] += sinal[:n - a]
    # trava de metal abrindo (clique) e a tampa de vidro descolando (pop grave)
    k = np.arange(int(0.05 * SR)) / SR
    em(0.86, rng.normal(0, 1, len(k)) * np.exp(-k * 140) * 0.5 + np.sin(2 * np.pi * 2400 * k) * np.exp(-k * 90) * 0.3)
    k = np.arange(int(0.25 * SR)) / SR
    em(1.72, np.sin(2 * np.pi * (180 - 260 * k) * k) * np.exp(-k * 18) * 0.7 + rng.normal(0, 1, len(k)) * np.exp(-k * 60) * 0.15)
    # brilho mágico: arpejo de sininhos subindo + sopro
    notas = [784, 988, 1175, 1568, 1976, 2349]
    for j, f in enumerate(notas):
        k = np.arange(int(1.4 * SR)) / SR
        em(1.8 + j * 0.09, (np.sin(2 * np.pi * f * k) + 0.4 * np.sin(2 * np.pi * f * 2.01 * k)) * np.exp(-k * 3.2) * 0.16)
    k = np.arange(int(1.6 * SR)) / SR
    sopro = rng.normal(0, 1, len(k))
    import scipy.signal as sg
    sopro = sg.sosfilt(sg.butter(2, [1800, 7000], "band", fs=SR, output="sos"), sopro)
    em(1.75, sopro * np.sin(np.pi * k / 1.6) * 0.18)
    # acorde quente por baixo
    k = np.arange(int(1.7 * SR)) / SR
    acorde = sum(np.sin(2 * np.pi * f * k) for f in (196, 247, 294, 392)) / 4
    em(1.75, acorde * np.sin(np.pi * np.clip(k / 1.7, 0, 1)) * 0.25)
    y = y / (np.abs(y).max() + 1e-9) * 0.85
    st = np.stack([y, y * 0.96 + np.roll(y, 240) * 0.04], 1)
    with wave.open(str(P / "intro.wav"), "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes((st * 32767).astype("<i2").tobytes())


def main():
    fechado = cobrir(Image.open(P / "marca.jpg"))
    meio = alinhar(fechado, cobrir(Image.open(P / "intro_meio.png")))
    aberto = alinhar(fechado, cobrir(Image.open(P / "intro_aberto.png")))
    boca = (0.5, 0.27)        # boca do pote na marca (fração da tela)
    proc = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}", "-r", str(FPS),
                             "-i", "-", "-an", "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p",
                             str(P / "intro.mp4")], stdin=subprocess.PIPE)
    for q in quadros(fechado, meio, aberto, boca):
        proc.stdin.write(q.tobytes())
    proc.stdin.close(); proc.wait()
    som()
    if "--previa" in sys.argv:
        subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(P / "intro.mp4"), "-i", str(P / "intro.wav"), "-c:v", "copy",
                        "-c:a", "aac", "-shortest", str(P / "intro_previa.mp4")], check=True)
    print("ok: intro.mp4 e intro.wav")


if __name__ == "__main__":
    main()
