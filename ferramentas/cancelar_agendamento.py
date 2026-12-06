"""Cancela o agendamento de um vídeo: ele fica privado, sem data de publicação. uso: <canal> <youtube_id>"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from escritorio import comum, hermes  # noqa: E402

cid, yid = sys.argv[1], sys.argv[2]
c = comum.canal(cid)
yt = hermes.youtube(c)
it = yt.videos().list(part="status", id=yid).execute().get("items", [])
if not it:
    sys.exit("vídeo não encontrado")
st = it[0]["status"]
print("antes:", st.get("privacyStatus"), st.get("publishAt"))
yt.videos().update(part="status", body={"id": yid, "status": {"privacyStatus": "private", "publishAt": None,
                                                               "selfDeclaredMadeForKids": st.get("selfDeclaredMadeForKids", False)}}).execute()
st = yt.videos().list(part="status", id=yid).execute()["items"][0]["status"]
print("depois:", st.get("privacyStatus"), st.get("publishAt"))
if st.get("privacyStatus") != "private" or st.get("publishAt"):
    sys.exit("o agendamento NÃO foi cancelado")
