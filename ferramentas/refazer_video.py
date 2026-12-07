"""Refaz um vídeo já publicado (ex.: legenda fora de sincronia) e publica a versão nova na hora.
Depois apaga o vídeo antigo do YouTube, se pedido (só com OK do Victor: apagar é permanente).

uso: python ferramentas/refazer_video.py <canal> <video_id> [--apagar <youtube_id_antigo>]"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from escritorio import comum, gerente, hermes  # noqa: E402

cid, vid = sys.argv[1], sys.argv[2]
antigo = sys.argv[sys.argv.index("--apagar") + 1] if "--apagar" in sys.argv else None
c = next(x for x in comum.canais(so_ativos=False) if x["id"] == cid)
est = comum.estado(cid, vid) or {}
comum.mudar_estado(cid, vid, "pronto_para_imagens", prioridade=True, youtube_id=antigo or est.get("youtube_id"))
hermes.conferir_agendados = lambda c: None          # o agendado de outro vídeo não impede este
hermes.proximo_horario = lambda c: None             # vai ao ar na hora
yid = gerente.publicar(c)
if not yid:
    sys.exit("não publiquei a versão nova; o antigo continua no ar")
comum.mudar_estado(cid, vid, comum.estado(cid, vid)["estado"], prioridade=False)
if antigo and antigo != yid:
    hermes.youtube(c).videos().delete(id=antigo).execute()
    comum.painel("hermes", f"vídeo antigo youtu.be/{antigo} apagado (pedido do Victor)", cid, vid)
    print(f"::notice::Apagado o antigo {antigo}; novo: https://youtu.be/{yid}")
