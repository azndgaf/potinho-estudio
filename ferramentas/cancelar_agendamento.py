"""Cancela o agendamento de um vídeo: ele fica privado, sem data de publicação. uso: <canal> <youtube_id>"""
import sys, time
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from escritorio import comum, hermes  # noqa: E402

cid, yid = sys.argv[1], sys.argv[2]
yt = hermes.youtube(comum.canal(cid))
st = yt.videos().list(part="status", id=yid).execute()["items"][0]["status"]
print("antes:", st.get("privacyStatus"), st.get("publishAt"))
if st.get("privacyStatus") == "private" and not st.get("publishAt"):
    print("ok: já está privado e sem agendamento"); sys.exit(0)
yt.videos().update(part="status", body={"id": yid, "status": {"privacyStatus": "private",
                                                               "selfDeclaredMadeForKids": st.get("selfDeclaredMadeForKids", False)}}).execute()
for _ in range(6):            # a leitura do YouTube demora alguns segundos para refletir a mudança
    time.sleep(5)
    st = yt.videos().list(part="status", id=yid).execute()["items"][0]["status"]
    if st.get("privacyStatus") == "private" and not st.get("publishAt"):
        print("ok: privado e sem agendamento"); sys.exit(0)
sys.exit(f"o agendamento NÃO foi cancelado: {st.get('privacyStatus')} {st.get('publishAt')}")
