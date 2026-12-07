"""Regra do canal: NUNCA repetir tema. Este módulo guarda a lista de todos os vídeos do canal
(fila/<canal>/_canal.json, atualizada pelo YouTube a cada turno) e compara cada tema novo com ela,
com os vídeos já feitos pelo escritório e com o resto da fila. Na dúvida, o tema sai da fila
(estado "repetido") e fica anotado o vídeo parecido, para conferência no chat."""
import re, unicodedata
from . import comum

PARE = set("""a o os as ao aos de da do das dos e em no na nos nas num numa um uma uns umas que por pra para pela pelo pelas
pelos com sem sobre como mais menos muito muita muitos muitas ja foi era eram ser sao ter tem tinha sua seu suas seus isso
esse essa este esta isto ele ela eles elas voce voces quem qual quais quando onde porque entre ate apos tambem so ainda
nao sim mas ou se lhe nem nunca sempre hoje agora depois antes the of and in to on at from with shorts short
cerca mil milhao milhoes dois duas tres quatro cinco dez cem foram teve ficou durante contra outro outra outros outras cada
mesmo mesma todo toda todos todas pouco poucos apenas alem quase tao tanto tanta vez vezes
about this that was were his her their its into after before once than then there what when where which who whom how why
did does has had have are not but all just even also very over under more most one two three four five six ten hundred
thousand million billion you your our they them can could would should will just only still some any every into onto
off out up down back here because while during until since within without these those such
went made make got took take said came come gave give became become used use like
potinh novo inscrev inscreve gent criou dela estar sold for new
janeiro fevereiro marco abril maio junho julho agosto setembro outubro novembro dezembro
january february march april may june july august september october november december""".split())
# palavras que aparecem em muitos temas de história: contam pouco para dizer que dois vídeos são iguais
AMPLAS = set("""guerr histori mund brasil brasileir imperi imperador rei rainh cidad ano anos dia vida primeir maior menor
curiosidad antig secul grand pequen homem mulher pesso povo pai terr temp noit verdad mit misteri cas segred famos
estranh incrivel inacreditavel real verdadeir lend acontec virou ficou dur durou caso fato coisa coisas vez
histor world america american king queen city war empire first biggest true weird fact secret myth mystery day year
peopl man woman time""".split())


def _sem_acento(t):
    return "".join(ch for ch in unicodedata.normalize("NFD", t) if unicodedata.category(ch) != "Mn")


def _raiz(p):
    if p.isdigit():
        return p
    if len(p) > 4 and p.endswith("s"):
        p = p[:-1]
    if len(p) > 4 and p[-1] in "aoe":
        p = p[:-1]
    return p


def palavras(texto):
    t = re.sub(r"[^a-z0-9]+", " ", _sem_acento(str(texto or "").lower()))
    return {_raiz(p) for p in t.split() if (len(p) >= 3 or (p.isdigit() and len(p) >= 2)) and p not in PARE}


def assinatura_tema(tema="", titulo="", rotulo="", descricao=""):
    frase = (descricao or "").split(".")[0]
    return palavras(" ".join([tema, titulo, rotulo, frase]))


def assinatura_existente(v):
    frase = (v.get("descricao") or "")[:220]
    return palavras(" ".join([v.get("titulo", ""), frase]))


def semelhanca(a, b):
    comum_ = (a & b) - AMPLAS
    return len(comum_), sorted(comum_)


def parecidos(sig, existentes, ignorar=()):
    achados = []
    for v in existentes:
        if v.get("id") in ignorar:
            continue
        outro = assinatura_existente(v)
        n, quais = semelhanca(sig, outro)
        # 07/12/2026: com "2 palavras em comum" a regra tirava da fila temas nada a ver (tulipas × Torre Eiffel por
        # "for, sold"; maratona de 1904 × relógio de pulso por "1904, louis"; Krakatoa × guerra de Zanzibar por
        # "27 de agosto"). Repetições de verdade no canal têm 4 ou mais (Zanzibar 9, pirâmide branca 4).
        if n >= 4 or (n >= 3 and n / max(1, min(len(sig), len(outro))) >= 0.3):
            achados.append({"titulo": v.get("titulo"), "id": v.get("id"), "origem": v.get("origem"), "em_comum": quais, "forca": n})
    return sorted(achados, key=lambda x: -x["forca"])


# ---------------- lista do canal ----------------
def atualizar_canal(c, yt):
    """Busca TODOS os vídeos do canal (inclusive privados e agendados) e guarda a lista."""
    cid = c["id"]
    ch = yt.channels().list(part="contentDetails", mine=True).execute()["items"][0]
    uploads = ch["contentDetails"]["relatedPlaylists"]["uploads"]
    lista, token = [], None
    while True:
        r = yt.playlistItems().list(part="snippet,status", playlistId=uploads, maxResults=50, pageToken=token).execute()
        for it in r.get("items", []):
            s = it["snippet"]
            lista.append({"id": s.get("resourceId", {}).get("videoId"), "titulo": s.get("title", ""),
                          "descricao": (s.get("description") or "")[:600], "publicado": s.get("publishedAt"),
                          "visibilidade": (it.get("status") or {}).get("privacyStatus"), "origem": "canal"})
        token = r.get("nextPageToken")
        if not token or len(lista) > 2000:
            break
    comum.gravar_json(comum.FILA / cid / "_canal.json", {"atualizado": comum.agora(), "videos": lista})
    return lista


def existentes(cid):
    """Vídeos do canal + tudo que o escritório já produziu ou tem na fila (com o tema de cada um)."""
    canal = comum.ler_json(comum.FILA / cid / "_canal.json", {}).get("videos", [])
    return canal


def _sig_video(cid, vid):
    p = comum.pasta(cid, vid)
    r = comum.ler_json(p / "roteiro.json", {})
    pa = comum.ler_json(p / "pauta.json", {})
    est = comum.estado(cid, vid) or {}
    return assinatura_tema(r.get("tema") or pa.get("tema") or est.get("tema", ""), r.get("titulo_youtube", ""),
                           r.get("rotulo_pote") or pa.get("rotulo_pote", ""), r.get("descricao", ""))


def checar(cid, vid):
    """Lista de vídeos parecidos com este (no canal e no resto do escritório). Vazia = tema novo."""
    est = comum.estado(cid, vid) or {}
    sig = _sig_video(cid, vid)
    ach = parecidos(sig, existentes(cid), ignorar={est.get("youtube_id")})
    # também contra os outros vídeos do escritório que vieram antes (feitos, agendados ou na fila)
    outros = []
    for e in comum.videos(cid):
        if e["id"] == vid or e.get("estado") in ("descartado", "repetido") or (e.get("criado") or "") > (est.get("criado") or ""):
            continue
        r = comum.ler_json(comum.pasta(cid, e["id"]) / "roteiro.json", {})
        outros.append({"id": e.get("youtube_id") or e["id"], "titulo": r.get("titulo_youtube") or e.get("tema", ""),
                       "descricao": r.get("descricao", ""), "origem": "escritório"})
    ach += parecidos(sig, outros, ignorar={est.get("youtube_id")})
    return ach


def varrer(c):
    """Tira da fila (estado 'repetido') todo vídeo ainda não publicado cujo tema já existe."""
    cid = c["id"]
    tirados = []
    for e in comum.videos(cid, ["pauta", "roteiro", "checado", "pronto_para_imagens", "imagens_ok", "voz_ok", "renderizado"]):
        ach = checar(cid, e["id"])
        if ach:
            comum.mudar_estado(cid, e["id"], "repetido", motivo="tema já existe: " + "; ".join(
                f"“{a['titulo']}” ({', '.join(a['em_comum'])})" for a in ach[:3]), parecidos=ach[:5])
            tirados.append((e["id"], ach[0]))
            comum.painel("minerva", f"tirei da fila: tema já existe no canal (“{ach[0]['titulo']}”)", cid, e["id"], "alerta")
            comum.conversa("minerva", "herodoto", f"Esse tema já existe: “{ach[0]['titulo']}”. Regra do canal: nunca repetir. "
                           "Tirei da fila.", cid, e["id"])
    return tirados
