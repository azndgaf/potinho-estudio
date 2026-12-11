"""Guarda o lote de imagens de um vídeo no branch lote/<id> (fora do histórico principal).

uso: python ferramentas/subir_lote.py <video_id> pote=/caminho.jpg c01=/caminho.jpg ...
"""
import sys, tempfile, shutil
from pathlib import Path
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from escritorio import davinci  # noqa: E402


def main():
    vid, pares = sys.argv[1], sys.argv[2:]
    tmp = Path(tempfile.mkdtemp())
    arqs = []
    for p in pares:
        k, src = p.split("=", 1)
        if src.endswith(".mp4"):     # cena em vídeo (ex.: Palco Vice 3D) vai como está
            dst = tmp / f"{k}.mp4"; shutil.copy(src, dst); arqs.append(str(dst)); continue
        im = Image.open(src).convert("RGB")
        im.thumbnail((2400, 2400))
        dst = tmp / f"{k}.jpg"
        im.save(dst, "JPEG", quality=90)
        arqs.append(str(dst))
    ok = davinci.guardar_no_lote(vid, *arqs)
    print("ok" if ok else "FALHOU", davinci.tag(vid), len(arqs), "arquivos")
    sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
