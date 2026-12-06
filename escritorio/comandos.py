"""Comandos do Victor para o escritório, escritos numa issue do GitHub (ou pela caixa do painel).
Não usa IA nem crédito: entende frases curtas e responde na própria issue.

  fila                      lista os vídeos (com número)
  cancelar 3 | cancelar <palavras do título>
                            agendado -> fica privado e sem data; na fila -> sai da fila
  próximo 3 | próximo <palavras>   esse vídeo passa na frente da fila
  pausar | ligar            desliga ou liga o escritório
  ajuda
"""
import os, re, sys, unicodedata
from datetime import datetime, timezone
from . import comum

EM_FILA = ["pauta", "roteiro", "checado", "pronto_para_imagens", "imagens_ok", "voz_ok", "renderizado"]


def _n(t):
    t = "".join(ch for ch in unicodedata.normalize("NFD", str(t or "").lower()) if unicodedata.category(ch) != "Mn")
    return re.sub(r"[^a-z0-9]+", " ", t).strip()


def _titulo(cid, e):
    r = comum.ler_json(comum.pasta(cid, e["id"]) / "roteiro.json", {})
    return (r.get("titulo_youtube") or e.get("titulo") or e.get("tema") or e["id"]).replace(" #shorts", "")


def lista(cid):
    """Agendados primeiro, depois a fila na ordem em que será produzida."""
    from .gerente import EM_PRODUCAO
    ag = sorted(comum.videos(cid, ["agendado"]), key=lambda e: e.get("publicar_em", ""))
    ordem = {s: i for i, s in enumerate(EM_PRODUCAO)}
    fila = sorted(comum.videos(cid, EM_FILA), key=lambda e: (not e.get("prioridade"), -ordem.get(e["estado"], 0), e.get("criado", "")))
    return ag + fila


def achar(cid, alvo):
    itens = lista(cid)
    alvo = alvo.strip()
    if alvo.isdigit():
        i = int(alvo)
        return [itens[i - 1]] if 1 <= i <= len(itens) else []
    palavras = [p for p in _n(alvo).split() if len(p) >= 3]
    if not palavras:
        return []
    todos = itens + comum.videos(cid, ["publicado"])
    return [e for e in todos if all(p in _n(_titulo(cid, e) + " " + e.get("tema", "") + " " + e["id"]) for p in palavras)]


def _cancelar(c, e):
    cid = c["id"]
    t = _titulo(cid, e)
    if e["estado"] == "publicado":
        return f"“{t}” já está no ar. Não tiro vídeo público do ar sozinho: se quiser, mude a visibilidade no YouTube Studio."
    if e["estado"] == "agendado" and e.get("youtube_id"):
        from . import hermes
        import time
        yt = hermes.youtube(c)
        st = yt.videos().list(part="status", id=e["youtube_id"]).execute()["items"][0]["status"]
        yt.videos().update(part="status", body={"id": e["youtube_id"], "status": {
            "privacyStatus": "private", "selfDeclaredMadeForKids": st.get("selfDeclaredMadeForKids", False)}}).execute()
        ok = False
        for _ in range(6):
            time.sleep(5)
            st = yt.videos().list(part="status", id=e["youtube_id"]).execute()["items"][0]["status"]
            if st.get("privacyStatus") == "private" and not st.get("publishAt"):
                ok = True
                break
        if not ok:
            return f"⚠️ Tentei cancelar “{t}”, mas o YouTube ainda mostra agendado. Confira no YouTube Studio."
        comum.mudar_estado(cid, e["id"], "descartado", motivo="cancelado pelo Victor (comando)", comentario_pendente=False)
        return f"✅ Cancelado: “{t}” não vai mais ao ar (ficou privado, sem data). Saiu da fila."
    comum.mudar_estado(cid, e["id"], "descartado", motivo="cancelado pelo Victor (comando)")
    return f"✅ “{t}” saiu da fila e não será produzido."


def executar(c, texto):
    cid = c["id"]
    linha = texto.strip().splitlines()[0] if texto.strip() else ""
    cmd = _n(linha)
    if not cmd or cmd.startswith("ajuda"):
        return __doc__.split("\n\n", 1)[1]
    if cmd.startswith(("fila", "status", "lista")):
        partes = []
        for i, e in enumerate(lista(cid), 1):
            quando = ""
            if e["estado"] == "agendado" and e.get("publicar_em"):
                q = datetime.fromisoformat(e["publicar_em"]).astimezone(timezone.utc)
                quando = " — vai ao ar " + q.astimezone(__import__("escritorio.hermes", fromlist=["BRT"]).BRT).strftime("%d/%m %H:%M")
            partes.append(f"{i}. {_titulo(cid, e)} [{e['estado']}{', prioridade' if e.get('prioridade') else ''}]{quando}")
        return "Fila do escritório:\n" + ("\n".join(partes) or "(vazia)")
    if cmd.startswith(("pausar", "desligar", "parar")):
        (comum.RAIZ / "LIGADO").write_text("nao\n")
        return "⏸️ Escritório desligado. Nenhum turno novo roda até você mandar “ligar”. (O que já está agendado no YouTube continua agendado.)"
    if cmd.startswith(("ligar", "retomar", "voltar")):
        (comum.RAIZ / "LIGADO").write_text("sim\n")
        return "▶️ Escritório ligado de novo."
    m = re.match(r"^(cancelar|cancela|cancele|tirar|remover|apagar|proximo|prioridade|primeiro)\s+(.+)$", cmd)
    if not m:
        return "Não entendi. Comandos: fila · cancelar <número ou título> · próximo <número ou título> · pausar · ligar · ajuda"
    acao, alvo = m.group(1), linha.split(None, 1)[1] if len(linha.split(None, 1)) > 1 else ""
    achados = achar(cid, alvo)
    if not achados:
        return f"Não achei nenhum vídeo com “{alvo}”. Mande “fila” pra ver os números."
    if len(achados) > 1:
        return "Achei mais de um vídeo; mande o número:\n" + "\n".join(
            f"- {_titulo(cid, e)} [{e['estado']}]" for e in achados[:8])
    e = achados[0]
    if acao in ("proximo", "prioridade", "primeiro"):
        if e["estado"] not in EM_FILA:
            return f"“{_titulo(cid, e)}” não está na fila (estado: {e['estado']})."
        for o in comum.videos(cid, EM_FILA):
            if o.get("prioridade"):
                comum.anotar(cid, o["id"], prioridade=False)
        comum.anotar(cid, e["id"], prioridade=True)
        return f"⏭️ “{_titulo(cid, e)}” é o próximo a ser produzido."
    return _cancelar(c, e)


def main():
    texto = os.environ.get("COMANDO", "")
    cid = os.environ.get("CANAL", "potinho")
    c = comum.canal(cid)
    try:
        resp = executar(c, texto)
    except Exception as ex:
        resp = f"⚠️ Deu erro ao executar: {str(ex)[:300]}"
    comum.conversa("victor", "equipe", texto.strip()[:200], cid)
    comum.conversa("minerva", "victor", resp.split("\n")[0][:200], cid)
    comum.painel("minerva", "comando do Victor: " + texto.strip()[:80], cid)
    with open(os.environ.get("RESPOSTA", "resposta.md"), "w") as f:
        f.write(resp + "\n")
    print(resp)


if __name__ == "__main__":
    main()
