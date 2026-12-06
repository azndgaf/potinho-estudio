"""O gerente do escritório: a cada turno, publica um vídeo por canal e mantém a fila de roteiros abastecida.

  python -m escritorio.gerente turno            # o que o agendamento roda
  python -m escritorio.gerente roteiros         # só escreve/checa roteiros
  python -m escritorio.gerente publicar [canal] # só tenta publicar
  python -m escritorio.gerente lote [canal]     # lista o que gerar no Gemini (sessão de lote com o dono)
"""
import os, sys, traceback
from . import comum, herodoto, sherazade, tome, davinci, orfeu, lumiere, argos, hermes

EM_PRODUCAO = ["pronto_para_imagens", "imagens_ok", "voz_ok", "renderizado"]


def _erro(agente, c, vid, e):
    cid = c["id"]
    comum.painel(agente, f"erro: {str(e)[:200]}", cid, vid, "erro")
    traceback.print_exc()
    if vid:
        est = comum.estado(cid, vid) or {}
        n = est.get("erros", 0) + 1
        if n >= 3:
            comum.mudar_estado(cid, vid, "descartado", motivo=f"3 erros seguidos: {str(e)[:200]}", erros=n)
        else:
            comum.mudar_estado(cid, vid, est.get("estado", "pauta"), erros=n, ultimo_erro=str(e)[:300])


def abastecer(c):
    """Mantém N roteiros checados na fila, criando no máximo X por turno."""
    cid = c["id"]
    if os.environ.get("ROTEIROS_POR_TURNO"):
        c = dict(c, roteiros_por_turno=int(os.environ["ROTEIROS_POR_TURNO"]))
    prontos = len(comum.videos(cid, EM_PRODUCAO))
    falta = max(0, c.get("roteiros_na_fila", 6) - prontos)
    feitos = 0
    # termina o que ficou pela metade primeiro (não desperdiça o que já foi pago)
    for e in comum.videos(cid, ["pauta", "roteiro"]):
        if feitos >= c.get("roteiros_por_turno", 1):
            return
        try:
            if e["estado"] == "pauta":
                sherazade.escrever(c, e["id"])
            tome.processar(c, e["id"])
            feitos += 1; falta -= 1
        except comum.SemVerba as s:
            comum.painel("herodoto", f"pausa: {s}", cid, None, "alerta"); return
        except Exception as ex:
            _erro("sherazade", c, e["id"], ex)
    while falta > 0 and feitos < c.get("roteiros_por_turno", 1):
        vid = None
        try:
            vid = herodoto.proxima_pauta(c)
            if not vid:
                return
            sherazade.escrever(c, vid)
            tome.processar(c, vid)
            feitos += 1; falta -= 1
        except comum.SemVerba as s:
            comum.painel("herodoto", f"pausa: {s}", cid, vid, "alerta"); return
        except Exception as ex:
            _erro("sherazade", c, vid, ex); return


def escolher_para_publicar(c):
    """Prioridade: o que já está mais adiantado; depois os que têm lote de imagens; depois o mais antigo."""
    cid = c["id"]
    lotes = davinci.lotes_disponiveis()
    cands = comum.videos(cid, EM_PRODUCAO)
    if not cands:
        return None, False
    ordem = {s: i for i, s in enumerate(EM_PRODUCAO)}
    cands.sort(key=lambda e: (-ordem[e["estado"]], davinci.tag(e["id"]) not in lotes, e.get("criado", "")))
    e = cands[0]
    return e["id"], davinci.tag(e["id"]) in lotes


def publicar(c):
    cid = c["id"]
    token = comum.RAIZ / c.get("youtube_token_arquivo", f"segredos/youtube_{cid}.enc")
    if not token.exists():
        comum.painel("hermes", "YouTube ainda não autorizado pra este canal; não publico", cid, None, "alerta")
        return None
    agendado = hermes.conferir_agendados(c)
    if agendado:
        comum.painel("hermes", "já tem vídeo agendado para " + agendado.astimezone(hermes.BRT).strftime("%d/%m %H:%M"), cid)
        return None
    vid, tem_lote = escolher_para_publicar(c)
    if not vid:
        comum.painel("hermes", "nada pronto pra publicar neste turno", cid, None, "alerta")
        return None
    if not tem_lote and c.get("sem_lote", "dominio_publico") == "esperar":
        comum.painel("davinci", "sem lote de imagens; esperando a próxima sessão de lote", cid, vid, "alerta")
        return None
    agente = "davinci"
    try:
        imgs = davinci.preparar(c, vid, permitir_acervo=c.get("sem_lote") != "esperar")
        if not imgs:
            return None
        agente = "orfeu"
        orfeu.processar(c, vid)
        audio = comum.ler_json(comum.pasta(cid, vid) / "audio.json")
        agente = "lumiere"
        arq, dur = lumiere.montar(c, vid, imgs["imagens"], audio["sons"], audio["trilha"])
        agente = "argos"
        prob = argos.conferir_video(c, vid, arq, dur)
        if prob:
            raise RuntimeError("Argos barrou: " + "; ".join(prob))
        agente = "hermes"
        quando = hermes.proximo_horario(c) if c.get("horario_aleatorio", True) else None
        yid, _ = hermes.publicar(c, vid, arq, publicar_em=quando)
        davinci.apagar_lote(vid)          # libera o espaço das imagens/narração
        print(f"::notice::Publicado {cid}/{vid}: https://youtu.be/{yid}")
        return yid
    except comum.SemVerba as s:
        comum.painel(agente, f"pausa: {s}", cid, vid, "alerta")
    except Exception as ex:
        _erro(agente, c, vid, ex)
    return None


def turno(acao="turno", so_canal=None):
    for c in comum.canais():
        if so_canal and c["id"] != so_canal:
            continue
        if acao in ("turno", "publicar"):
            publicar(c)
        if acao in ("turno", "roteiros"):
            abastecer(c)
    for a in comum.AGENTES:
        comum.descansar(a)


def lote(so_canal=None, n=9):
    for c in comum.canais():
        if so_canal and c["id"] != so_canal:
            continue
        lotes = davinci.lotes_disponiveis()
        pend = [e for e in comum.videos(c["id"], ["pronto_para_imagens"]) if davinci.tag(e["id"]) not in lotes][:n]
        for e in pend:
            print(f"\n=== {c['id']} / {e['id']} — {e.get('titulo', e.get('tema'))}")
            for k, p in davinci.prompts_do_lote(c["id"], e["id"]):
                print(f"  {k}: {p}")


if __name__ == "__main__":
    a = sys.argv[1] if len(sys.argv) > 1 else "turno"
    alvo = sys.argv[2] if len(sys.argv) > 2 else None
    if a == "lote":
        lote(alvo)
    else:
        turno(a, alvo)
