"""Deixa os vídeos já enviados no padrão profissional do canal:
- descrição no formato novo (título e tags ficam como estão);
- comentário do canal: posta se não existir; se existir sem emoji, edita para o formato novo.
uso: python ferramentas/padronizar_videos.py <canal> [--testar]
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from escritorio import comum, hermes  # noqa: E402

cid = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else "potinho"
testar = "--testar" in sys.argv
c = comum.canal(cid)
yt = hermes.youtube(c)
feitos = 0
for e in comum.videos(cid, ["publicado", "agendado"]):
    yid = e.get("youtube_id")
    p = comum.pasta(cid, e["id"])
    r = comum.ler_json(p / "roteiro.json")
    if not yid or not r:
        continue
    im = comum.ler_json(p / "imagens.json", {})
    it = yt.videos().list(part="snippet", id=yid).execute().get("items", [])
    if not it:
        print(f"{yid}: não encontrado no YouTube, pulei"); continue
    sn = it[0]["snippet"]
    nova = hermes.descricao(c, r, im)
    print(f"\n=== {sn['title']} ({yid})")
    if sn.get("description", "").strip() != nova.strip():
        print("  descrição: vai para o formato novo")
        if not testar:
            corpo = {k: sn[k] for k in ("title", "categoryId", "tags", "defaultLanguage", "defaultAudioLanguage") if sn.get(k)}
            corpo["description"] = nova
            yt.videos().update(part="snippet", body={"id": yid, "snippet": corpo}).execute()
            feitos += 1
    else:
        print("  descrição: já está no formato novo")
    texto = hermes.comentario_profissional(c, r)
    if not texto:
        continue
    top = hermes.comentario_do_canal(yt, yid)
    if not top:
        print("  comentário: o canal ainda não comentou, vou postar")
        if not testar:
            yt.commentThreads().insert(part="snippet", body={"snippet": {"videoId": yid, "topLevelComment": {
                "snippet": {"textOriginal": texto}}}}).execute(); feitos += 1
    elif not hermes._tem_emoji(top["snippet"].get("textOriginal") or top["snippet"].get("textDisplay")):
        print("  comentário: existe mas sem emoji, vou editar para o formato novo")
        if not testar:
            yt.comments().update(part="snippet", body={"id": top["id"], "snippet": {"textOriginal": texto}}).execute(); feitos += 1
    else:
        print("  comentário: já está no padrão")
print(f"\n{'(teste) ' if testar else ''}mudanças feitas: {feitos}")
