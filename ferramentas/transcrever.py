"""Transcreve o áudio da prévia (branch previa/<vid>) com faster-whisper e grava painel/revisoes/<vid>.txt (conferência de sincronia)."""
import sys, subprocess, tempfile, pathlib
vid, idioma = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "pt")
tmp = pathlib.Path(tempfile.mkdtemp())
if ":" in vid:                  # "branch:arquivo" (ex.: voz/<vid>:trecho_x.mp3)
    br, arq = vid.split(":", 1)
    subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", f"refs/heads/{br}"], check=True)
    (tmp / "x.mp3").write_bytes(subprocess.run(["git", "show", f"FETCH_HEAD:{arq}"], check=True, capture_output=True).stdout)
    vid = arq.replace("/", "_").rsplit(".", 1)[0]
    achados = [tmp / "x.mp3"]
else:
    achados = None
achados = achados or sorted(pathlib.Path("videos").rglob(f"*{vid}*/final.mp4")) + sorted(pathlib.Path("videos").rglob(f"*{vid}*.mp4"))
if achados:                     # vídeo de um turno (artefato baixado pelo workflow)
    mp4 = achados[0]
else:                           # prévia guardada na branch previa/<vid>
    subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", f"refs/heads/previa/{vid}"], check=True)
    subprocess.run(f"git archive FETCH_HEAD | tar -x -C {tmp}", shell=True, check=True)
    mp4 = next(tmp.glob("*.mp4"))
print("arquivo:", mp4)
import numpy as np
pcm = subprocess.run(["ffmpeg", "-v", "error", "-i", str(mp4), "-f", "s16le", "-ac", "1", "-ar", "16000", "-"], check=True, capture_output=True).stdout
audio = np.frombuffer(pcm, np.int16).astype(np.float32) / 32768.0   # PyAV quebrado no runner: decodifica com ffmpeg
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
seg, _ = m.transcribe(audio, language=idioma)
out = [f"{s.start:6.1f}-{s.end:6.1f} {s.text.strip()}" for s in seg]
p = pathlib.Path("painel/revisoes") / f"{vid}.txt"; p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("\n".join(out)); print("\n".join(out))
