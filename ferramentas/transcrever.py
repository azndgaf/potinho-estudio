"""Transcreve o áudio da prévia (branch previa/<vid>) com faster-whisper e grava painel/revisoes/<vid>.txt (conferência de sincronia)."""
import sys, subprocess, tempfile, pathlib
vid, idioma = sys.argv[1], (sys.argv[2] if len(sys.argv) > 2 else "pt")
tmp = pathlib.Path(tempfile.mkdtemp())
subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", f"refs/heads/previa/{vid}"], check=True)
subprocess.run(f"git archive FETCH_HEAD | tar -x -C {tmp}", shell=True, check=True)
mp4 = next(tmp.glob("*.mp4"))
subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", str(mp4), "-ac", "1", "-ar", "16000", str(tmp / "a.wav")], check=True)
from faster_whisper import WhisperModel
m = WhisperModel("small", device="cpu", compute_type="int8")
seg, _ = m.transcribe(str(tmp / "a.wav"), language=idioma)
out = [f"{s.start:6.1f}-{s.end:6.1f} {s.text.strip()}" for s in seg]
p = pathlib.Path("painel/revisoes") / f"{vid}.txt"; p.parent.mkdir(parents=True, exist_ok=True)
p.write_text("\n".join(out)); print("\n".join(out))
