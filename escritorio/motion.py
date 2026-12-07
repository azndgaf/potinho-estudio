"""Motor de vídeo animado do Finanças Descomplicadas (vídeo longo 16:9 e Shorts 9:16).

Cada quadro é desenhado em canvas por assets/financas/motion.html (determinístico pelo tempo t) e
vai direto para o ffmpeg. Nada de imagem gerada por IA obrigatória: gráficos, números e listas animados
em código, na identidade do canal (azul-marinho, verde e dourado)."""
import base64, json, subprocess
from pathlib import Path
from . import comum

HTML = comum.ASSETS / "financas" / "motion.html"


def _data_uri(caminho):
    c = Path(caminho)
    if not c.is_absolute():
        c = HTML.parent / c
    tipo = "png" if c.suffix.lower() == ".png" else "jpeg"
    return f"data:image/{tipo};base64," + base64.b64encode(c.read_bytes()).decode()


def _preparar(spec):
    """Imagens viram data URI (canvas com imagem de arquivo local não pode ser exportado)."""
    s = json.loads(json.dumps(spec))
    if s.get("logo") and not str(s["logo"]).startswith("data:"):
        s["logo"] = _data_uri(s["logo"])
    for b in s.get("blocos", []):
        v = b.get("visual") or {}
        if v.get("img") and not str(v["img"]).startswith("data:"):
            v["img"] = _data_uri(v["img"])
    return s


def renderizar(spec, arq_saida, fps=30, inicio=0.0, fim=None, a_cada=1):
    """spec: {largura, altura, duracao, blocos:[{ini,fim,fala,visual}], palavras:[{w,ini,fim,bloco}], logo}.
    Grava um mp4 sem áudio. a_cada > 1 pula quadros (só para prévias rápidas)."""
    from playwright.sync_api import sync_playwright
    fim = spec["duracao"] if fim is None else fim
    n = int(round((fim - inicio) * fps))
    W, H = spec["largura"], spec["altura"]
    ff = subprocess.Popen(["ffmpeg", "-y", "-loglevel", "error", "-f", "image2pipe", "-framerate", str(fps / a_cada),
                           "-c:v", "mjpeg", "-i", "-", "-vf", f"fps={fps},format=yuv420p", "-c:v", "libx264",
                           "-preset", "veryfast", "-crf", "18", "-pix_fmt", "yuv420p", "-movflags", "+faststart",
                           str(arq_saida)], stdin=subprocess.PIPE)
    with sync_playwright() as p:
        nav = p.chromium.launch(args=["--disable-gpu-vsync", "--font-render-hinting=none"])
        pg = nav.new_page(viewport={"width": W, "height": H})
        pg.goto(HTML.as_uri())
        pg.evaluate("s => iniciar(s)", _preparar(spec))
        for i in range(0, n, a_cada):
            t = inicio + i / fps
            url = pg.evaluate("t => desenhar(t)", t)
            ff.stdin.write(base64.b64decode(url.split(",", 1)[1]))
        nav.close()
    ff.stdin.close(); ff.wait()
    if ff.returncode:
        raise RuntimeError("ffmpeg falhou no motor de animação")
    return str(arq_saida)


def quadro(spec, t, arq):
    """Um quadro só (para conferir o visual)."""
    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        nav = p.chromium.launch()
        pg = nav.new_page(viewport={"width": spec["largura"], "height": spec["altura"]})
        pg.goto(HTML.as_uri())
        pg.evaluate("s => iniciar(s)", _preparar(spec))
        url = pg.evaluate("t => desenhar(t)", t)
        Path(arq).write_bytes(base64.b64decode(url.split(",", 1)[1]))
        nav.close()
    return arq
