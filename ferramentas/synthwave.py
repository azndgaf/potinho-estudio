"""Trilha synthwave (clima Miami anos 80) sintetizada do zero, sem custo e sem direitos de terceiros.
Uso: python3 ferramentas/synthwave.py <saida.mp3> <semente> [bpm] [tom]
Gera 64 compassos curtos (~38 s a 100 bpm) que fazem loop sem emenda: o vídeo repete com -stream_loop.
Camadas: baixo em colcheias (serra filtrada), pad de acordes com chorus, arpejo, bateria eletrônica leve
(bumbo, caixa com reverb, chimbal) e eco. Mixada baixa, pra ficar embaixo da narração."""
import subprocess, sys, wave
import numpy as np
import scipy.signal as sg

SR = 44100


def serra(f, t, desafina=0.0):
    ph = (f * (1 + desafina) * t) % 1.0
    return 2 * ph - 1


def env(n, a, d, s, r, nota):
    """ADSR em amostras para uma nota de `nota` amostras."""
    e = np.full(nota, s, dtype=float)
    a, d, r = int(a * SR), int(d * SR), int(r * SR)
    e[:a] = np.linspace(0, 1, max(a, 1))[:len(e[:a])]
    e[a:a + d] = np.linspace(1, s, max(d, 1))[:len(e[a:a + d])]
    if r:
        e[-r:] *= np.linspace(1, 0, r)
    return e[:n]


def lp(x, fc, ordem=2):
    return sg.sosfilt(sg.butter(ordem, fc, "low", fs=SR, output="sos"), x)


def hp(x, fc, ordem=2):
    return sg.sosfilt(sg.butter(ordem, fc, "high", fs=SR, output="sos"), x)


def reverb(x, seg=1.6, mix=0.25, seed=0):
    rng = np.random.default_rng(seed)
    n = int(seg * SR)
    ir = rng.standard_normal(n) * np.exp(-np.linspace(0, 7, n))
    ir = lp(ir, 5000)
    w = sg.fftconvolve(x, ir)[:len(x)]
    return x * (1 - mix) + w / (np.abs(w).max() + 1e-9) * np.abs(x).max() * mix


def gerar(saida, semente=1, bpm=100, tom=0):
    rng = np.random.default_rng(semente)
    batida = 60 / bpm
    progs = [[(57, [57, 60, 64]), (53, [53, 57, 60]), (48, [48, 52, 55]), (55, [55, 59, 62])],   # Am F C G
             [(50, [50, 53, 57]), (46, [46, 50, 53]), (48, [48, 52, 55]), (45, [45, 49, 52])],   # Dm Bb C A
             [(52, [52, 55, 59]), (48, [48, 52, 55]), (55, [55, 59, 62]), (50, [50, 54, 57])]]   # Em C G D
    prog = progs[semente % len(progs)]
    voltas = 4                                   # 4 voltas de 4 acordes, 1 compasso (4 tempos) cada
    total = int(voltas * len(prog) * 4 * batida * SR)
    t = np.arange(total) / SR
    mf = lambda m: 440 * 2 ** ((m + tom - 69) / 12)
    baixo = np.zeros(total); pad = np.zeros(total); arp = np.zeros(total); bat = np.zeros(total)
    comp = int(4 * batida * SR); col = int(batida / 2 * SR); sem = int(batida / 4 * SR)
    for v in range(voltas):
        for k, (raiz, acorde) in enumerate(prog):
            i0 = (v * len(prog) + k) * comp
            # baixo: colcheias na fundamental, oitava abaixo, com "pump"
            for j in range(8):
                a = i0 + j * col; n = min(col, total - a)
                tt = np.arange(n) / SR
                f = mf(raiz - 24)
                s = 0.6 * serra(f, tt) + 0.4 * serra(f, tt, 0.004)
                baixo[a:a + n] += lp(s, 520 + 300 * (j % 2)) * env(n, .004, .12, .55, .04, n)
            # pad: acorde inteiro, ataque lento, 3 vozes desafinadas (chorus)
            n = min(comp, total - i0); tt = np.arange(n) / SR
            for m in acorde:
                for dz in (-0.006, 0.0, 0.006):
                    pad[i0:i0 + n] += serra(mf(m), tt, dz) / 3
            pad[i0:i0 + n] *= env(n, .35, .4, .8, .3, n)
            # arpejo: semicolcheias subindo o acorde + oitava (só a partir da 2ª volta)
            if v >= 1:
                notas = acorde + [acorde[0] + 12]
                for j in range(16):
                    a = i0 + j * sem; n = min(sem, total - a); tt = np.arange(n) / SR
                    m = notas[j % 4] + 12
                    s = np.sign(np.sin(2 * np.pi * mf(m) * tt)) * 0.5 + 0.5 * np.sin(2 * np.pi * mf(m) * tt)
                    arp[a:a + n] += s * env(n, .002, .08, .2, .03, n)
            # bateria: bumbo 1 e 3, caixa 2 e 4, chimbal em colcheias (entra na 2ª volta; bumbo desde o início, mais leve)
            for b in range(4):
                a = i0 + b * int(batida * SR)
                n = min(int(.35 * SR), total - a); tt = np.arange(n) / SR
                if b % 2 == 0:
                    f = 50 + 90 * np.exp(-tt * 28)
                    bat[a:a + n] += (1.0 if v else 0.55) * np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-tt * 9)
                elif v >= 1:
                    ru = hp(rng.standard_normal(n), 1200) * np.exp(-tt * 14)
                    bat[a:a + n] += 0.45 * ru + 0.25 * np.sin(2 * np.pi * 190 * tt) * np.exp(-tt * 20)
            if v >= 1:
                for j in range(8):
                    a = i0 + j * col; n = min(int(.06 * SR), total - a)
                    bat[a:a + n] += 0.09 * hp(rng.standard_normal(n), 7000) * np.exp(-np.arange(n) / SR * 60)
    # sidechain: o pad "respira" no tempo do bumbo
    fase = (t % batida) / batida
    pump = 0.55 + 0.45 * np.clip(fase * 3, 0, 1)
    pad = lp(pad, 2200) * pump
    arp = lp(arp, 3500)
    eco = np.zeros(total); d = int(batida * 0.75 * SR)
    eco[d:] = arp[:-d] * 0.4
    arp = arp + eco
    bat = reverb(bat, 1.2, 0.18, semente)
    pad = reverb(pad, 2.4, 0.3, semente + 1)
    mix = 0.6 * baixo / (np.abs(baixo).max() + 1e-9) + 0.55 * pad / (np.abs(pad).max() + 1e-9) \
        + 0.34 * arp / (np.abs(arp).max() + 1e-9) + 0.45 * bat / (np.abs(bat).max() + 1e-9)
    # emenda do loop: 30 ms de crossfade entre o fim e o começo
    x = int(.03 * SR); mix[:x] = mix[:x] * np.linspace(0, 1, x) + mix[-x:] * np.linspace(1, 0, x); mix = mix[:-x]
    mix = np.tanh(mix / np.abs(mix).max() * 1.4) / np.tanh(1.4) * 0.85
    esq = mix + 0.08 * np.roll(arp[:len(mix)], 300) / (np.abs(arp).max() + 1e-9)
    dir_ = mix + 0.08 * np.roll(pad[:len(mix)], 450) / (np.abs(pad).max() + 1e-9)
    st = np.stack([esq, dir_], 1); st /= np.abs(st).max() / 0.89
    st *= min(1.0, 10 ** (-20 / 20) / np.sqrt((st ** 2).mean()))   # ~-20 dBFS RMS, como o resto da biblioteca
    wav = saida.rsplit(".", 1)[0] + ".wav"
    with wave.open(wav, "wb") as w:
        w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((st * 32767).astype("<i2").tobytes())
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-i", wav, "-b:a", "192k", saida], check=True)
    return len(mix) / SR


if __name__ == "__main__":
    a = sys.argv
    print(f"{gerar(a[1], int(a[2]), int(a[3]) if len(a) > 3 else 100, int(a[4]) if len(a) > 4 else 0):.1f}s")
