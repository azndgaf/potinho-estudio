"""Revisa os vídeos guardados como artefatos do GitHub (pasta baixada com gh run download)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from escritorio import revisao  # noqa: E402

feitos = set()
for f in sorted(Path(sys.argv[1]).rglob("final.mp4")):
    vid, cid = f.parent.name, f.parent.parent.name
    if vid in feitos:
        continue
    feitos.add(vid)
    print("revisando", cid, vid)
    try:
        m = revisao.revisar(cid, vid, f)
        print("  alertas:", m["alertas"] or "nenhum")
    except Exception as e:
        print("  falhou:", e)
