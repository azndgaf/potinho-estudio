"""Prévia de um vídeo: produz como o turno (imagens, narração, edição e conferências), mas NÃO publica.
O mp4 vai para o branch "previas" (previas/<canal>-<vídeo>.mp4) pra ver antes de ligar um formato novo.
uso: PREVIA_VINHETAS=1 python ferramentas/previa.py <canal> <video>"""
import shutil, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from escritorio import argos, comum, davinci, lumiere, minerva, orfeu  # noqa: E402

cid, vid = sys.argv[1], sys.argv[2]
c = next(x for x in comum.canais(False) if x["id"] == cid)
imgs = davinci.preparar(c, vid, permitir_acervo=True)   # na prévia vale acervo: o que se confere é o formato
if not imgs:
    sys.exit("sem imagens (lote do Gemini) para esse vídeo")
orfeu.processar(c, vid)
audio = comum.ler_json(comum.pasta(cid, vid) / "audio.json")
minerva.narracao(c, vid)
arq, dur = lumiere.montar(c, vid, imgs["imagens"], audio["sons"], audio["trilha"])
prob = argos.conferir_video(c, vid, arq, dur)
print(f"duração {dur:.1f}s; Argos: {'; '.join(prob) if prob else 'aprovado'}")
dest = Path("/tmp/previa_repo")
subprocess.run(["git", "worktree", "add", "-f", "--orphan", "-b", "previas", str(dest)], check=False, capture_output=True)
if not dest.exists():
    subprocess.run(["git", "fetch", "-q", "origin", "previas"], check=False)
    subprocess.run(["git", "worktree", "add", "-f", str(dest), "origin/previas"], check=True)
    subprocess.run(["git", "-C", str(dest), "checkout", "-B", "previas"], check=True)
(dest / "previas").mkdir(exist_ok=True)
# cópia leve só pra assistir (o vídeo de verdade tem ~200 MB e o GitHub aceita até 100 MB por arquivo)
subprocess.run(["ffmpeg", "-y", "-v", "error", "-i", str(arq), "-vf", "scale=720:1280:flags=lanczos", "-c:v", "libx264",
                "-preset", "veryfast", "-crf", "24", "-c:a", "aac", "-b:a", "160k", "-movflags", "+faststart",
                str(dest / "previas" / f"{cid}-{vid}.mp4")], check=True)
g = ["git", "-C", str(dest)]
subprocess.run(g + ["add", "previas"], check=True)
subprocess.run(g + ["-c", "user.name=Escritório Potinho", "-c", "user.email=escritorio@users.noreply.github.com",
                    "commit", "-qm", f"prévia {cid}/{vid}"], check=True)
subprocess.run(g + ["push", "-q", "origin", "previas"], check=True)
print(f"::notice::Prévia em previas/{cid}-{vid}.mp4 ({dur:.1f}s)")
