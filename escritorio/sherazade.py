"""Sherazade · roteiro. Escreve o roteiro completo (falas, legendas, imagens, sons, título) a partir da pauta."""
from . import comum, apis

SISTEMA = """Você é Sherazade, roteirista de um canal brasileiro de YouTube Shorts de história e curiosidades de ciência chamado "{nome}".
Escreve em português do Brasil falado, natural, de quem conta uma história pra um amigo: frases curtas, ritmo
rápido, nada de "olá pessoal", nada de enrolação, nada de clichê de IA ("mergulhe", "fascinante", "jornada").
Cada frase tem que dar vontade de ouvir a próxima. Fatos: só o que é verdade e verificável, com números e datas
exatos; na dúvida, deixe de fora. A narração é gravada por voz sintética (ElevenLabs v3), então pode usar
poucas marcações de emoção em inglês entre colchetes, no máximo 3 no roteiro todo, só onde fazem diferença:
[whispers], [excited], [curious], [sighs], [laughs softly], [dramatic pause]."""

PEDIDO = """PAUTA
tema: {tema}
época/lugar: {epoca}
gancho sugerido: {gancho}
formato: {formato} -> {formato_desc}

REGRAS
- 120 a 150 palavras faladas no total (50 a 58 segundos). Primeira cena = gancho de no máximo 12 palavras (não escreva "Episódio de hoje": o narrador já fala isso antes, automaticamente).
- 8 a 12 cenas. Cada cena tem 1 ou 2 frases e uma imagem própria.
- A última cena é exatamente: "{cta}"
- A penúltima cena fecha a história com uma reviravolta, ironia ou dado que surpreende.
- "destaques": 1 ou 2 palavras/expressões da fala que vão em cor na legenda (números, nomes, a palavra-chave).
  Copie exatamente como aparecem na fala.
- "imagem": prompt EM INGLÊS para gerar a imagem vertical 9:16 dessa cena: cinematográfico, realista, iluminação
  dramática, historicamente correto (roupas, armas, arquitetura da época), SEM texto, letreiro ou legenda na imagem,
  sem pessoas famosas reais com rosto reconhecível se não forem históricas. Seja específico.
- "acervo": busca curta EM INGLÊS para achar pintura/gravura/foto antiga dessa cena no Wikimedia Commons
  (ex: "Bombardment of Zanzibar 1896"). Vazio se não fizer sentido.
- "fonte": "acervo" em ATÉ 3 cenas cuja imagem certamente existe como pintura, gravura ou foto antiga famosa no Wikimedia Commons
  (essas não gastam imagem do Gemini); nas outras cenas, "gemini".
- "som": efeito sonoro curto da cena, EM INGLÊS, 2 a 5 palavras. Prefira um desta biblioteca se servir: {sons}.
  Vazio na maioria das cenas: no máximo 4 cenas com som.
- "fatos": liste cada afirmação factual do roteiro (datas, números, nomes, causas) em frases curtas, para checagem.

Responda pela ferramenta, neste formato:
{{"titulo_youtube": "título até 70 caracteres, curioso, sem clickbait mentiroso, termina com #shorts",
  "descricao": "2 a 3 frases que complementam o vídeo (um detalhe extra verdadeiro)",
  "hashtags": ["#historia", "..."],
  "comentario": "pergunta curta para puxar comentários",
  "rotulo_pote": "{rotulo}",
  "episodio": "nome do episódio que o narrador fala depois da vinheta (Episódio de hoje: ...), 3 a 7 palavras, como título de série, sem emoji e sem ponto final",
  "trilha": "descrição em inglês da trilha instrumental de fundo (clima, instrumentos), sem citar artistas",
  "voz": "como a narração deve soar, 1 frase",
  "cenas": [{{"fala": "...", "destaques": ["..."], "imagem": "...", "acervo": "...", "fonte": "gemini", "som": ""}}],
  "fatos": ["..."]}}"""

REVISAO = """O checador de fatos encontrou problemas no seu roteiro. Corrija SÓ o que for preciso, mantendo o estilo,
o tamanho e o formato JSON idêntico. Se um fato não puder ser confirmado, troque por algo confirmado ou remova.

PROBLEMAS:
{problemas}

ROTEIRO ATUAL:
{roteiro}

Responda pela ferramenta com o roteiro completo corrigido, no mesmo formato."""


def _sons():
    idx = comum.ler_json(comum.BIBLIO / "sons" / "indice.json", {})
    return ", ".join(sorted(idx)[:60]) or "(vazia)"


def validar(r, c):
    cenas = r.get("cenas") or []
    assert 6 <= len(cenas) <= 14, f"{len(cenas)} cenas"
    palavras = sum(len(x["fala"].split()) for x in cenas)
    assert 95 <= palavras <= 185, f"{palavras} palavras"
    for x in cenas:
        x.setdefault("destaques", []); x.setdefault("acervo", ""); x.setdefault("som", ""); x.setdefault("imagem", "")
        x["destaques"] = [d for d in x["destaques"] if d and d.lower() in x["fala"].lower()][:2]
    if cenas[-1]["fala"].strip().lower()[:20] != c["cta_falado"].strip().lower()[:20]:
        cenas.append({"fala": c["cta_falado"], "destaques": ["próximo potinho"], "imagem": "", "acervo": "", "som": "", "cta": True})
    cenas[-1]["cta"] = True
    t = r.get("titulo_youtube", "").strip()
    if "#shorts" not in t.lower():
        t = (t[:90] + " #shorts").strip()
    r["titulo_youtube"] = t[:100]
    return r


def escrever(c, vid):
    cid = c["id"]
    p = comum.ler_json(comum.pasta(cid, vid) / "pauta.json")
    fmt = next((f for f in c["formatos"] if f["id"] == p.get("formato")), c["formatos"][0])
    comum.painel("sherazade", f"escrevendo: {p['tema']}", cid, vid)
    pedido = PEDIDO.format(tema=p["tema"], epoca=p.get("epoca_local", ""), gancho=p.get("gancho", ""),
                           formato=fmt["id"], formato_desc=fmt["descricao"], cta=c["cta_falado"],
                           rotulo=p.get("rotulo_pote", ""), sons=_sons())
    ultimo = None
    for tentativa in range(2):
        try:
            r = validar(apis.claude_json(c, "roteiro", SISTEMA.format(nome=c["nome"]), pedido, max_tokens=6000, temperatura=0.9), c)
            break
        except Exception as e:   # roteiro fora das regras: pede de novo uma vez
            ultimo = e
            pedido += f"\n\nATENÇÃO: a tentativa anterior foi recusada ({e}). Siga as regras à risca."
    else:
        raise RuntimeError(f"roteiro inválido: {ultimo}")
    r["formato"] = fmt["id"]; r["tema"] = p["tema"]
    comum.gravar_json(comum.pasta(cid, vid) / "roteiro.json", r)
    comum.mudar_estado(cid, vid, "roteiro", titulo=r["titulo_youtube"])
    comum.painel("sherazade", f"roteiro pronto: {r['titulo_youtube']}", cid, vid)
    return r


def revisar(c, vid, problemas):
    import json
    cid = c["id"]
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json")
    comum.painel("sherazade", "corrigindo o roteiro com as notas do Tomé", cid, vid)
    novo = validar(apis.claude_json(c, "roteiro", SISTEMA.format(nome=c["nome"]),
                                    REVISAO.format(problemas=json.dumps(problemas, ensure_ascii=False, indent=1),
                                                   roteiro=json.dumps(r, ensure_ascii=False)), max_tokens=6000, temperatura=0.4), c)
    novo["formato"] = r.get("formato"); novo["tema"] = r.get("tema")
    comum.gravar_json(comum.pasta(cid, vid) / "roteiro.json", novo)
    return novo
