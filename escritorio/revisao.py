"""Argos · revisão. Assiste a um vídeo pronto (de graça, só com ffmpeg) e guarda para a equipe:
- painel/revisoes/<id>.jpg  folha de contato: os quadros principais lado a lado
- painel/revisoes/<id>.json números objetivos: duração, cenas, ritmo da fala, gancho, silêncios, volume, telas pretas
A análise "de olho" (o que está bonito ou estranho) é feita no chat, olhando a folha de contato; as conclusões
viram lições em painel/licoes.json."""
import json, re, subprocess, tempfile
from pathlib import Path
from PIL import Image, ImageDraw
from . import comum

PASTA = comum.PAINEL / "revisoes"


def _ff(*args):
    return subprocess.run(["ffmpeg", "-hide_banner", "-nostats", *args], capture_output=True, text=True).stderr


def _probe(arq):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=width,height,r_frame_rate,codec_type",
                          "-of", "json", str(arq)], capture_output=True, text=True).stdout
    return json.loads(out or "{}")


def medir(arq):
    p = _probe(arq)
    dur = float(p.get("format", {}).get("duration", 0))
    v = next((s for s in p.get("streams", []) if s.get("codec_type") == "video"), {})
    log = _ff("-i", str(arq), "-af", "ebur128=peak=true,silencedetect=n=-40dB:d=0.6", "-vf", "blackdetect=d=0.3:pix_th=0.08",
              "-f", "null", "-")
    lufs = re.findall(r"I:\s+(-?[\d.]+) LUFS", log)
    pico = re.findall(r"Peak:\s+(-?[\d.]+) dBFS", log)
    silencios = [(float(a), float(b)) for a, b in re.findall(r"silence_start: ([\d.]+)[\s\S]*?silence_end: ([\d.]+)", log)]
    pretos = re.findall(r"black_start:([\d.]+) black_end:([\d.]+)", log)
    cortes = _ff("-i", str(arq), "-vf", "select='gt(scene,0.30)',showinfo", "-f", "null", "-")
    trocas = [float(x) for x in re.findall(r"pts_time:([\d.]+)", cortes)]
    return {"duracao": round(dur, 2), "resolucao": f"{v.get('width')}x{v.get('height')}",
            "volume_lufs": float(lufs[-1]) if lufs else None, "pico_dbfs": float(pico[-1]) if pico else None,
            "silencios": [[round(a, 1), round(b - a, 1)] for a, b in silencios if 1.0 < a < dur - 1.5],
            "telas_pretas": [[round(float(a), 1), round(float(b) - float(a), 1)] for a, b in pretos],
            "trocas_de_imagem": [round(t, 1) for t in trocas]}


def folha(arq, destino, n=12):
    dur = float(_probe(arq).get("format", {}).get("duration", 0)) or 1
    tmp = Path(tempfile.mkdtemp())
    quadros = []
    for i in range(n):
        t = 0.4 + (dur - 0.8) * i / (n - 1)
        f = tmp / f"q{i:02d}.jpg"
        subprocess.run(["ffmpeg", "-v", "error", "-ss", f"{t:.2f}", "-i", str(arq), "-frames:v", "1", "-vf", "scale=216:384", str(f)])
        if f.exists():
            quadros.append((t, f))
    col, larg, alt = 6, 216, 384
    lin = (len(quadros) + col - 1) // col
    fol = Image.new("RGB", (col * larg, lin * (alt + 22)), "#111")
    d = ImageDraw.Draw(fol)
    for k, (t, f) in enumerate(quadros):
        x, y = (k % col) * larg, (k // col) * (alt + 22)
        fol.paste(Image.open(f), (x, y + 22))
        d.text((x + 6, y + 5), f"{t:5.1f}s", fill="#ffd166")
    fol.save(destino, "JPEG", quality=82)


def revisar(cid, vid, arq):
    PASTA.mkdir(parents=True, exist_ok=True)
    m = medir(arq)
    t = comum.ler_json(comum.pasta(cid, vid) / "tempos.json", {})
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json", {})
    est = comum.estado(cid, vid) or {}
    if t.get("palavras"):
        m["fala_palavras_por_segundo"] = round(len(t["palavras"]) / max(1, t.get("duracao", 1)), 2)
        lim = t.get("cenas") or []
        if len(lim) > 1:
            dur_cenas = [round(b - a, 1) for a, b in zip(lim, lim[1:] + [t["duracao"]])]
            m["duracao_das_cenas"] = dur_cenas
            m["gancho_segundos"] = dur_cenas[0]
    cenas = r.get("cenas", [])
    if cenas:
        m["gancho_texto"] = cenas[0].get("fala", "")
    m.update({"titulo": r.get("titulo_youtube"), "formato": r.get("formato"), "voz": est.get("voz"),
              "estilo_legenda": est.get("estilo_legenda"), "youtube": est.get("youtube_id"), "revisado": comum.agora()})
    alertas = []
    if m.get("volume_lufs") is not None and not (-17 <= m["volume_lufs"] <= -12):
        alertas.append(f"volume fora do padrão ({m['volume_lufs']} LUFS)")
    if m["telas_pretas"]:
        alertas.append(f"{len(m['telas_pretas'])} tela(s) preta(s)")
    if any(d >= 1.2 for _, d in m["silencios"]):
        alertas.append("silêncio longo no meio do vídeo")
    if m.get("gancho_segundos", 0) > 4.5:
        alertas.append(f"gancho longo ({m['gancho_segundos']}s); o ideal é até ~3s")
    if m.get("fala_palavras_por_segundo") and not (2.2 <= m["fala_palavras_por_segundo"] <= 3.4):
        alertas.append(f"ritmo da fala {m['fala_palavras_por_segundo']} palavras/s")
    longas = [i + 1 for i, d in enumerate(m.get("duracao_das_cenas", [])) if d > 8]
    if longas:
        alertas.append("cena(s) longa(s) demais: " + ", ".join(map(str, longas)))
    m["alertas"] = alertas
    comum.gravar_json(PASTA / f"{vid}.json", m)
    folha(arq, PASTA / f"{vid}.jpg")
    txt = ("Revisei o vídeo: " + "; ".join(alertas) + ".") if alertas else "Revisei o vídeo: nada fora do padrão nos números."
    comum.painel("argos", txt, cid, vid, "alerta" if alertas else "info")
    comum.conversa("argos", "equipe", txt + " Folha de contato guardada pra revisão no chat.", cid, vid)
    return m
