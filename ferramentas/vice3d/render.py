"""Renderiza cenas do Palco Vice em mp4 (1080x1920, 30 fps) ou em foto.
uso: python3 render.py jobs.json            (lista de {"nome", "P", "dur", "saida"}; saida .mp4 ou .jpg)
     python3 render.py --teste nome [w h]  (mede o tempo por quadro e salva /tmp/teste_<nome>.jpg)"""
import asyncio, base64, json, subprocess, sys, time, threading, http.server, functools, os
from playwright.async_api import async_playwright

RAIZ = os.path.dirname(os.path.abspath(__file__))
FPS = 30


def servidor(porta=8771):
    h = functools.partial(http.server.SimpleHTTPRequestHandler, directory=RAIZ)
    h = functools.partial(type("H", (http.server.SimpleHTTPRequestHandler,), {"log_message": lambda *a, **k: None}), directory=RAIZ)
    s = http.server.ThreadingHTTPServer(("127.0.0.1", porta), h)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


async def abrir(p, w, h):
    b = await p.chromium.launch(args=["--use-gl=angle", "--use-angle=swiftshader", "--enable-unsafe-swiftshader",
                                      "--ignore-gpu-blocklist", "--disable-gpu-vsync"])
    pg = await b.new_page(viewport={"width": w, "height": h})
    erros = []
    pg.on("pageerror", lambda e: erros.append(str(e)))
    pg.on("console", lambda m: erros.append(m.text) if m.type == "error" else None)
    await pg.goto(f"http://127.0.0.1:8771/index.html?w={w}&h={h}")
    await pg.wait_for_function("window.pronto === true", timeout=60000)
    return b, pg, erros


async def uma(pg, job, erros):
    P = dict(job.get("P", {})); dur = float(job.get("dur", 9)); P["dur"] = dur
    await pg.evaluate("([n,P]) => preparar(n,P)", [job["nome"], P])
    saida = job["saida"]
    if saida.endswith(".jpg"):
        d = await pg.evaluate("t => quadro(t, 0.95)", float(job.get("t", dur * 0.6)))
        open(saida, "wb").write(base64.b64decode(d.split(",", 1)[1])); return
    n = int(round(dur * FPS))
    ff = subprocess.Popen(["ffmpeg", "-y", "-v", "error", "-f", "image2pipe", "-framerate", str(FPS), "-c:v", "mjpeg", "-i", "-",
                           "-c:v", "libx264", "-preset", "veryfast", "-crf", "16", "-pix_fmt", "yuv420p", saida], stdin=subprocess.PIPE)
    t0 = time.time()
    for i in range(n):
        d = await pg.evaluate("t => quadro(t)", i / FPS)
        ff.stdin.write(base64.b64decode(d.split(",", 1)[1]))
    ff.stdin.close(); ff.wait()
    print(f"  {os.path.basename(saida)}: {n} quadros em {time.time() - t0:.0f}s", flush=True)
    if erros:
        print("  ERROS:", erros[:5], flush=True); erros.clear()


async def main():
    servidor()
    async with async_playwright() as p:
        if sys.argv[1] == "--teste":
            nome = sys.argv[2]; w, h = (int(sys.argv[3]), int(sys.argv[4])) if len(sys.argv) > 4 else (1080, 1920)
            b, pg, erros = await abrir(p, w, h)
            t0 = time.time(); await pg.evaluate("([n,P]) => preparar(n,P)", [nome, {"dur": 9}]); print("preparar", round(time.time() - t0, 1), "s")
            for k in range(4):
                t0 = time.time(); d = await pg.evaluate("t => quadro(t)", 1.0 + k); print("quadro", round(time.time() - t0, 2), "s")
            open(f"/tmp/teste_{nome}.jpg", "wb").write(base64.b64decode(d.split(",", 1)[1]))
            print("erros:", erros[:8]); await b.close(); return
        jobs = json.load(open(sys.argv[1]))
        w, h = 1080, 1920
        b, pg, erros = await abrir(p, w, h)
        for j in jobs:
            if os.path.exists(j["saida"]) and "--refazer" not in sys.argv:
                continue
            try:
                await uma(pg, j, erros)
            except Exception as e:
                print("  FALHOU", j["saida"], e, flush=True)
                await b.close(); b, pg, erros = await abrir(p, w, h)
        await b.close()


asyncio.run(main())
