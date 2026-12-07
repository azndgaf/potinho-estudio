"""Folha de contato de um lote: python3 folha.py <vid>  -> /tmp/folha_<vid>.jpg e imprime o SHA do branch."""
import io, subprocess, sys
from PIL import Image, ImageDraw

REPO = "/home/claude/potinho-estudio"
vid = sys.argv[1]
br = f"lote/{vid}"
g = lambda *a, **k: subprocess.run(["git", "-C", REPO, *a], capture_output=True, **k)
assert g("fetch", "-q", "origin", f"refs/heads/{br}").returncode == 0, "branch não existe"
sha = g("rev-parse", "FETCH_HEAD", text=True).stdout.strip()
nomes = sorted(n for n in g("ls-tree", "--name-only", "-r", "FETCH_HEAD", text=True).stdout.split() if n.lower().endswith((".jpg", ".png")))
ims = []
for n in nomes:
    im = Image.open(io.BytesIO(g("show", f"FETCH_HEAD:{n}").stdout)).convert("RGB")
    im.thumbnail((300, 534)); ims.append((n, im))
W = 310 * len(ims); folha = Image.new("RGB", (W, 570), "white"); d = ImageDraw.Draw(folha)
for i, (n, im) in enumerate(ims):
    folha.paste(im, (i * 310 + 5, 5)); d.text((i * 310 + 8, 545), f"{n} {im.size[0]}x{im.size[1]}", fill="black")
out = f"/tmp/folha_{vid}.jpg"; folha.save(out, quality=85)
print(sha, out, nomes)
