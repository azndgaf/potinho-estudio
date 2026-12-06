"""Heródoto · pautas. Mantém uma lista curta de ideias e abre a pasta de cada vídeo novo."""
import random
from . import comum, apis

SISTEMA = """Você é Heródoto, o pauteiro de um canal brasileiro de YouTube Shorts de história chamado "{nome}".
Você propõe temas de curiosidades históricas REAIS, verificáveis em fontes confiáveis, que prendem a atenção nos
2 primeiros segundos. Varie bastante: épocas (antiguidade, idade média, moderna, contemporânea), continentes
(inclua Brasil e América Latina com frequência), tipos de história (absurdos, inventos, pessoas esquecidas,
mistérios, cotidiano, guerras estranhas, animais na história, comida, doenças, arquitetura).
Evite temas sensíveis demais para um canal familiar (sem violência gráfica, sem tragédias recentes, sem política
atual). Evite repetir ou chegar perto dos temas já feitos."""

PEDIDO = """Temas já feitos ou na fila (NÃO repetir nem fazer parecido):
{feitos}

Formatos disponíveis (use o id):
{formatos}

Proponha {n} pautas novas. Responda pela ferramenta, com uma lista de objetos:
[{{"tema": "frase curta do tema", "gancho": "primeira frase do vídeo, chocante e curta (até 12 palavras)",
   "formato": "id do formato", "rotulo_pote": "rótulo curto para o potinho, 1 a 3 palavras em MAIÚSCULAS, ex: EGITO ANTIGO",
   "epoca_local": "ex: Zanzibar, 1896",
   "acervo_publico": true ou false (existem pinturas/gravuras/fotos antigas em domínio público sobre isso?),
   "por_que_prende": "uma frase"}}]"""


def _historico(cid):
    return comum.ler_json(comum.FILA / cid / "_historico.json", [])


def _ideias(cid):
    return comum.ler_json(comum.FILA / cid / "_pautas.json", [])


def abastecer_ideias(c, minimo=3, n=8):
    cid = c["id"]
    ideias = _ideias(cid)
    if len(ideias) >= minimo:
        return ideias
    comum.painel("herodoto", "pesquisando temas novos", cid)
    feitos = [h["tema"] for h in _historico(cid)] + [i["tema"] for i in ideias]
    formatos = "\n".join(f"- {f['id']}: {f['descricao']}" for f in c["formatos"])
    res = apis.claude_json(c, "leve", SISTEMA.format(nome=c["nome"]),
                           PEDIDO.format(feitos="\n".join(f"- {t}" for t in feitos[-150:]) or "(nenhum)",
                                         formatos=formatos, n=n), max_tokens=4000, temperatura=1.0)
    if isinstance(res, dict):
        res = next((v for v in res.values() if isinstance(v, list)), [])
    novas = [i for i in res if isinstance(i, dict) and i.get("tema")]
    validos = {f["id"] for f in c["formatos"]}
    for i in novas:
        if i.get("formato") not in validos:
            i["formato"] = random.choice(sorted(validos))
    ideias += novas
    comum.gravar_json(comum.FILA / cid / "_pautas.json", ideias)
    comum.painel("herodoto", f"{len(novas)} temas novos na lista", cid)
    return ideias


def proxima_pauta(c):
    """Escolhe a próxima ideia equilibrando formatos e abre a pasta do vídeo."""
    cid = c["id"]
    ideias = abastecer_ideias(c)
    if not ideias:
        return None
    hist = _historico(cid)
    recentes = [h.get("formato") for h in hist[-6:]]
    ideias.sort(key=lambda i: recentes.count(i.get("formato")))   # formato menos usado recentemente primeiro
    pauta = ideias.pop(0)
    comum.gravar_json(comum.FILA / cid / "_pautas.json", ideias)
    vid = f"{comum.agora()[:10].replace('-', '')}-{comum.slug(pauta['tema'], 36)}"
    pauta["id"] = vid
    comum.gravar_json(comum.pasta(cid, vid) / "pauta.json", pauta)
    hist.append({"id": vid, "tema": pauta["tema"], "formato": pauta.get("formato"), "quando": comum.agora()})
    comum.gravar_json(comum.FILA / cid / "_historico.json", hist)
    comum.mudar_estado(cid, vid, "pauta", tema=pauta["tema"], formato=pauta.get("formato"))
    comum.painel("herodoto", f"pauta escolhida: {pauta['tema']}", cid, vid)
    return vid
