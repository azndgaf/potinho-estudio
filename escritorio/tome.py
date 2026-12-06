"""Tomé · checagem de fatos. Confere cada afirmação do roteiro na web antes de qualquer gasto com voz ou imagem."""
import json
from . import comum, apis, sherazade

SISTEMA = """Você é Tomé, checador de fatos rigoroso de um canal de história. Só aprova o que encontra confirmado
em fontes confiáveis (enciclopédias, museus, universidades, livros, imprensa séria). Simplificações didáticas são
aceitáveis; números, datas, nomes e relações de causa errados não são. Lendas contadas como fato não são aceitas,
a menos que o roteiro deixe claro que é lenda. Também reprove qualquer coisa ofensiva ou imprópria para público
geral."""

PEDIDO = """Cheque este roteiro. Use a busca na web para confirmar os fatos mais duvidosos (você tem poucas buscas,
priorize números, datas e o fato central).

FATOS DECLARADOS:
{fatos}

FALA COMPLETA:
{fala}

Responda só com JSON:
{{"aprovado": true/false,
  "problemas": [{{"trecho": "...", "problema": "...", "correcao": "como deveria ser"}}],
  "fontes": ["url", "..."]}}
Aprove (true) se não houver nenhum erro factual. Problemas de estilo não contam."""


def checar(c, vid, buscas=4):
    cid = c["id"]
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json")
    comum.painel("tome", f"checando {len(r.get('fatos', []))} fatos", cid, vid)
    fala = " ".join(x["fala"] for x in r["cenas"])
    txt, _ = apis.claude(c, "checagem", SISTEMA, PEDIDO.format(fatos="\n".join(f"- {f}" for f in r.get("fatos", [])), fala=fala),
                         max_tokens=3000, busca=buscas, temperatura=0)
    try:
        v = apis.json_de(txt)
    except Exception:   # JSON quebrado: o modelo barato só reformata o parecer (não muda o conteúdo)
        v = apis.claude_json(c, "leve", "Você só converte texto em JSON, sem mudar o conteúdo.",
                             "Converta este parecer de checagem em JSON com as chaves aprovado (bool), problemas "
                             "(lista de {trecho, problema, correcao}) e fontes (lista de urls):\n\n" + txt, max_tokens=2000, temperatura=0)
    v["aprovado"] = bool(v.get("aprovado")) and not v.get("problemas")
    return r, v


def processar(c, vid):
    """Checa; se tiver erro, a Sherazade corrige uma vez e o Tomé confere de novo. Senão, descarta."""
    cid = c["id"]
    r, v = checar(c, vid)
    if not v["aprovado"]:
        comum.painel("tome", f"achou {len(v.get('problemas', []))} problema(s); devolvendo pra Sherazade", cid, vid, "alerta")
        sherazade.revisar(c, vid, v.get("problemas", []))
        r, v = checar(c, vid, buscas=2)
    comum.gravar_json(comum.pasta(cid, vid) / "checagem.json", v)
    if not v["aprovado"]:
        comum.mudar_estado(cid, vid, "descartado", motivo="fatos não confirmados")
        comum.painel("tome", "não consegui confirmar os fatos; pauta descartada", cid, vid, "alerta")
        return False
    r["fontes"] = v.get("fontes", [])
    comum.gravar_json(comum.pasta(cid, vid) / "roteiro.json", r)
    comum.mudar_estado(cid, vid, "pronto_para_imagens")
    comum.painel("tome", "fatos confirmados ✔", cid, vid)
    return True
