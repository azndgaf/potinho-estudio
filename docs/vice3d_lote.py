"""Renderiza as cenas 3D de um vídeo do lote vice2 e guarda no branch lote/<id> (c01.mp4..., pote.jpg).
uso: python3 vice3d_lote.py <trecho-do-id> [...] [--subir]"""
import json, math, os, subprocess, sys
sys.argv_orig = list(sys.argv); sys.argv = ["x"]
exec(open("/home/claude/roteiros/vice2.py").read().split("if __name__")[0])
sys.argv = sys.argv_orig
OUT = "/home/claude/v3d/out"; os.makedirs(OUT, exist_ok=True)
sel = [a for a in sys.argv[1:] if not a.startswith("--")]
for x in R:
    vid = x["vid"]
    if sel and not any(s in vid for s in sel):
        continue
    pasta = f"{OUT}/{vid}"; os.makedirs(pasta, exist_ok=True)
    jobs, pares = [], []
    cenas = [c for c in x["r"]["cenas"] if not c.get("cta")]
    for i, c in enumerate(cenas, 1):
        n = len(c["fala"].split()); dur = round(max(5.0, n / 2.3 + 2.5), 1)
        cz = c["cena3d"]; jobs.append({"nome": cz["nome"], "P": cz["P"], "dur": dur, "saida": f"{pasta}/c{i:02d}.mp4"})
        pares.append(f"c{i:02d}={pasta}/c{i:02d}.mp4")
    c1 = cenas[0]["cena3d"]; jobs.append({"nome": c1["nome"], "P": c1["P"], "dur": 8, "t": 5.0, "saida": f"{pasta}/pote.jpg"})
    pares.append(f"pote={pasta}/pote.jpg")
    json.dump(jobs, open(f"{pasta}/jobs.json", "w"))
    print(vid, len(jobs), "trabalhos", flush=True)
    subprocess.run(["python3", "/home/claude/v3d/render.py", f"{pasta}/jobs.json"], check=True)
    if "--subir" in sys.argv:
        subprocess.run(["python3", "/home/claude/potinho-estudio/ferramentas/subir_lote.py", vid, *pares], check=True, cwd="/home/claude/potinho-estudio")
