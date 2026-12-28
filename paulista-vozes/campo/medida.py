"""Medidas e corte das pontas de cada fala. Usado por grava.py e confere.py. Precisa de numpy e ffmpeg."""
import re, subprocess
import numpy as np
SR = 48000


def abre(c, sr=SR):
    b = subprocess.run(['ffmpeg', '-v', 'error', '-i', c, '-ac', '1', '-ar', str(sr), '-f', 'f32le', '-'], capture_output=True, check=True).stdout
    return np.frombuffer(b, np.float32).copy()


def quadros(x, ms=5, sr=SR):
    n = int(sr * ms / 1000); k = len(x) // n
    return 10 * np.log10((x[:k * n].reshape(k, n) ** 2).mean(1) + 1e-12)


def pontas(x):
    """Primeiro e ultimo instante com som, em segundos (45 dB abaixo do trecho mais forte)."""
    q = quadros(x); forte = np.where(q > max(-58, q.max() - 45))[0]
    return (forte[0] * .005, (forte[-1] + 1) * .005) if len(forte) else (0, len(x) / SR)


def apara(x, antes=.04, depois=.08):
    """Deixa no maximo 40 ms antes e 80 ms depois, com entrada e saida suaves para nao estalar. Devolve o som e quanto saiu do comeco."""
    a, b = pontas(x); i = max(0, int((a - antes) * SR)); f = min(len(x), int((b + depois) * SR)); y = x[i:f].copy()
    e, s = min(len(y), int(.004 * SR)), min(len(y), int(.025 * SR)); y[:e] *= np.linspace(0, 1, e); y[-s:] *= np.linspace(1, 0, s)
    p = float(np.abs(y).max()) if len(y) else 0
    return (y * (.89 / p) if p > .89 else y), i / SR      # folga de 1 dB: o Opus passa um pouco do pico e estourava


def volume(x):
    """LUFS integrado e pico verdadeiro. Fala menor que 1 s e repetida, porque a norma precisa de pelo menos 400 ms."""
    y = np.tile(x, int(np.ceil(1.2 * SR / max(1, len(x))))) if len(x) < SR else x
    e = subprocess.run(['ffmpeg', '-hide_banner', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-af', 'ebur128=peak=true', '-f', 'null', '-'], input=y.astype(np.float32).tobytes(), capture_output=True).stderr.decode()
    I = re.findall(r'I:\s+(-?[\d.]+) LUFS', e); P = re.findall(r'Peak:\s+(-?[\d.]+) dBFS', e)
    return float(I[-1]) if I else -20., float(P[-1]) if P else -3.


def ganho(lu, pk): return round(min(10 ** ((-20 - max(lu, -45)) / 20), 10 ** ((3 - pk) / 20), 4), 2)      # a mesma conta do vozes_jeito.py da main


def grava_opus(x, c, taxa='64k'):
    subprocess.run(['ffmpeg', '-y', '-v', 'error', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libopus', '-b:a', taxa, c], input=x.astype(np.float32).tobytes(), check=True)


def altura(x, sr=16000):
    """Altura da voz por autocorrelacao: mediana e faixa (percentis 10 e 90), em Hz. x em 16 kHz."""
    n, h = int(.04 * sr), int(.01 * sr); f = []; forte = np.sqrt((x ** 2).mean()) * .5
    for i in range(0, len(x) - n, h):
        w = x[i:i + n]
        if np.sqrt((w ** 2).mean()) < forte: continue
        w = (w - w.mean()) * np.hanning(n); s = np.fft.irfft(np.abs(np.fft.rfft(w, 2 * n)) ** 2)[:n]; s = s / (s[0] + 1e-9)
        jan = np.correlate(np.hanning(n), np.hanning(n), 'full')[n - 1:]; s = s / (jan / jan[0] + .05)
        a, b = sr // 420, sr // 65; k = a + int(np.argmax(s[a:b]))
        if s[k] > .55: f.append(sr / k)
    return [round(float(v)) for v in np.percentile(f, [50, 10, 90])] if len(f) > 5 else None


def mede(x):
    q = quadros(x, 10); a, b = pontas(x); d = len(x) / SR; lu, pk = volume(x); top = np.percentile(q, 95)
    m = {'d': round(d, 2), 'lufs': round(lu, 1), 'pico': round(pk, 1), 'g': ganho(lu, pk), 'antes': round(a, 3), 'depois': round(d - b, 3)}
    # corte seco: som forte ja no primeiro quadro, ou ainda forte no ultimo
    m['corta'] = ('c' if q[0] > top - 14 else '') + ('f' if q[-1] > top - 14 else '')
    S = np.abs(np.fft.rfft(x)) ** 2; fr = np.fft.rfftfreq(len(x), 1 / SR); t = S.sum() + 1e-12
    m['agudo'] = round(float(10 * np.log10(S[fr > 8000].sum() / t + 1e-12)), 1)                     # energia acima de 8 kHz: abafado ou chiado
    m['centro'] = round(float((fr * S).sum() / t)); m['fundo'] = round(float(np.percentile(q, 5) - top), 1)      # fundo: quanto o trecho mais quieto fica abaixo da fala
    m['estoura'] = int((np.abs(x) > .999).sum())
    return m


def turnos(x, letras):
    """Quando cada linha de uma conversa comeca e acaba, so pelo som: divide pelo tamanho do texto e puxa cada troca para a pausa mais funda por perto. Para audio que veio do historico, sem os tempos do servico."""
    q = quadros(x, 10); q = np.convolve(np.maximum(q, q.max() - 50), np.ones(9) / 9, 'same'); a, b = pontas(x); n = len(letras); peso = np.array([l + 6. for l in letras]); fim = a + np.cumsum(peso) / peso.sum() * (b - a)
    # escolhe as n-1 trocas juntas: pausa funda vale, longe do esperado custa
    S = [int(s * 100) for s in np.arange(a + .15, b - .15, .02)]; custo = lambda k, s: (q[s] - q.max()) / 50 + 1 + 1.1 * ((s / 100 - fim[k]) / (.35 + .06 * (b - a))) ** 2
    m = [custo(0, s) for s in S]; volta = []
    for k in range(1, n - 1):
        melhor, ant, novo = (1e9, -1), [], []; j = 0
        for i, s in enumerate(S):
            while j < i and s - S[j] >= 30: melhor = min(melhor, (m[j], j)); j += 1
            novo.append(melhor[0] + custo(k, s)); ant.append(melhor[1])
        volta.append(ant); m = novo
    i = int(np.argmin(m)); c = [i]
    for ant in reversed(volta): i = ant[i]; c.append(i)
    c = [S[i] / 100 for i in reversed(c)]; L = [a] + c + [b]
    return [[k, round(L[k], 2), round(L[k + 1], 2)] for k in range(n)]
