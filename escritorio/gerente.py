"""O gerente do escritório: a cada turno, publica um vídeo por canal e mantém a fila de roteiros abastecida.

  python -m escritorio.gerente turno            # o que o agendamento roda
  python -m escritorio.gerente roteiros         # só escreve/checa roteiros
  python -m escritorio.gerente publicar [canal] # só tenta publicar
  python -m escritorio.gerente lote [canal]     # lista o que gerar no Gemini (sessão de lote com o dono)
"""
import os, sys, traceback
from . import desempenho
from . import comum, herodoto, sherazade, tome, davinci, orfeu, lumiere, argos, hermes, aprendizado, vitrine, minerva, iris, revisao, repetidos

EM_PRODUCAO = ["pronto_para_imagens", "imagens_ok", "voz_ok", "renderizado"]


def _erro(agente, c, vid, e):
    cid = c["id"]
    comum.painel(agente, f"erro: {str(e)[:200]}", cid, vid, "erro")
    try:
        aprendizado.erro(c, agente, vid, str(e))
        comum.conversa(agente, "equipe", f"Tropecei: {str(e)[:140]}. Anotei a lição; tentamos de novo no próximo turno.", cid, vid)
    except Exception:
        pass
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


def escolher_para_publicar(c, pular=()):
    """Prioridade: o que já está mais adiantado; depois os que têm lote de imagens; depois o mais antigo."""
    cid = c["id"]
    lotes = davinci.lotes_disponiveis()
    cands = [e for e in comum.videos(cid, EM_PRODUCAO) if e["id"] not in pular]
    if not cands:
        return None, False
    ordem = {s: i for i, s in enumerate(EM_PRODUCAO)}
    cands.sort(key=lambda e: (not e.get("prioridade"), -ordem[e["estado"]], davinci.tag(e["id"]) not in lotes, e.get("criado", "")))
    e = cands[0]
    return e["id"], davinci.tag(e["id"]) in lotes


def _saudacao():
    from datetime import datetime, timezone, timedelta
    h = (datetime.now(timezone.utc) - timedelta(hours=3)).hour
    return "Bom dia" if 5 <= h < 12 else "Boa tarde" if 12 <= h < 18 else "Boa noite"


def _titulo(cid, vid):
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json", {})
    return (r.get("titulo_youtube") or vid).replace(" #shorts", "")


PAUSA = "pausa"


def _agendados_futuros(cid):
    from datetime import datetime, timezone
    agora = datetime.now(timezone.utc)
    return sorted(datetime.fromisoformat(e["publicar_em"]) for e in comum.videos(cid, ["agendado"])
                  if e.get("publicar_em") and datetime.fromisoformat(e["publicar_em"]) > agora)


def publicar(c):
    """Mantém o canal com `agendar_adiante` vídeos já subidos e agendados no YouTube (pedido do Victor em 07/12/2026:
    "pelo menos uns 7 prontos"), produzindo no máximo `produzir_por_turno` por turno. Se um vídeo não tiver imagens,
    tenta o próximo da fila em vez de desistir do canal."""
    import time
    cid = c["id"]
    token = comum.RAIZ / c.get("youtube_token_arquivo", f"segredos/youtube_{cid}.enc")
    if not token.exists():
        comum.painel("hermes", "YouTube ainda não autorizado pra este canal; não publico", cid, None, "alerta")
        return None
    comum.painel("hermes", "conferindo a agenda do YouTube", cid)
    try:
        aprendizado.coletar(c, hermes.youtube(c))
    except Exception as ex:
        comum.painel("hermes", f"não consegui medir os vídeos agora ({str(ex)[:100]})", cid, None, "alerta")
    try:
        iris.turno(c, hermes.youtube(c))
    except Exception as ex:
        comum.painel("iris", f"comunidade ficou pra depois ({str(ex)[:100]})", cid, None, "alerta")
    hermes.conferir_agendados(c)
    alvo = int(c.get("agendar_adiante", 7))
    por_turno = int(os.environ.get("PRODUZIR_POR_TURNO") or c.get("produzir_por_turno", 2))
    fut = _agendados_futuros(cid)
    if len(fut) >= alvo:
        comum.painel("hermes", f"{len(fut)} vídeos já agendados (até {fut[-1].astimezone(hermes.BRT).strftime('%d/%m %H:%M')}); meta {alvo}", cid)
        comum.conversa("hermes", "equipe", f"Temos {len(fut)} vídeos agendados, a meta é {alvo}. Podem descansar.", cid)
        return None
    # regra do canal: nunca repetir tema. Atualiza a lista de vídeos do canal e tira da fila o que já existe.
    try:
        repetidos.atualizar_canal(c, hermes.youtube(c))
    except Exception as ex:
        comum.painel("minerva", f"não consegui baixar a lista de vídeos do canal ({str(ex)[:90]}); uso a última", cid, None, "alerta")
    if not (comum.FILA / cid / "_canal.json").exists():
        comum.painel("minerva", "sem a lista de vídeos do canal não dá pra garantir tema novo; não produzo agora", cid, None, "alerta")
        return None
    repetidos.varrer(c)
    feitos, tentados, ultimo = 0, set(), None
    inicio = time.time()
    limite_s = float(os.environ.get("TURNO_MINUTOS_CANAL", "28")) * 60
    while len(fut) + feitos < alvo and feitos < por_turno and len(tentados) < por_turno + 4:
        if time.time() - inicio > limite_s:
            comum.painel("hermes", "tempo do turno deste canal acabou; continuo no próximo", cid)
            break
        vid, tem_lote = escolher_para_publicar(c, pular=tentados)
        if not vid:
            comum.painel("hermes", "nada pronto pra publicar neste turno", cid, None, "alerta")
            comum.conversa("herodoto", "equipe", "A fila acabou. Preciso de uma sessão com o Victor: roteiros novos e imagens no Gemini.", cid)
            break
        tentados.add(vid)
        if not tem_lote and c.get("sem_lote", "dominio_publico") == "esperar":
            comum.painel("davinci", "sem lote de imagens; esperando a próxima sessão de lote", cid, vid, "alerta")
            continue
        r = _produzir(c, vid)
        if r == PAUSA:
            break
        if r:
            feitos += 1; ultimo = r
    return ultimo


def _produzir(c, vid):
    """Produz, confere, sobe e agenda um vídeo. Devolve o id do YouTube, PAUSA (falta verba/cota) ou None."""
    cid = c["id"]
    t = _titulo(cid, vid)
    comum.conversa("hermes", "davinci", f"{_saudacao()}, Da Vinci! O próximo é “{t}”. Separa as imagens pra gente?", cid, vid)
    agente = "davinci"
    try:
        imgs = davinci.preparar(c, vid, permitir_acervo=c.get("sem_lote") != "esperar")
        if not imgs:
            comum.conversa("davinci", "hermes", "Não tenho imagens suficientes pra esse. Pula pro próximo da fila.", cid, vid)
            return None
        n = len(imgs.get("imagens", {}))
        origem = "do lote do Gemini" if comum.ler_json(comum.pasta(cid, vid) / "imagens.json", {}).get("lote") else "do acervo público"
        comum.conversa("davinci", "minerva", f"{n} imagens prontas, {origem}, com a abertura do tema. Minerva, confere?", cid, vid)
        agente = "minerva"
        minerva.roteiro_e_imagens(c, vid, imgs)
        agente = "orfeu"
        orfeu.processar(c, vid)
        audio = comum.ler_json(comum.pasta(cid, vid) / "audio.json")
        est = comum.estado(cid, vid) or {}
        tempos = comum.ler_json(comum.pasta(cid, vid) / "tempos.json", {})
        dur_n = tempos.get("duracao") or 0
        comum.conversa("orfeu", "lumiere", f"Narração gravada com a voz {est.get('voz') or tempos.get('voz', '?')}"
                       + (f" ({dur_n:.0f}s)" if dur_n else "") + f", {len(audio.get('sons') or {})} efeitos e "
                       + ("trilha da biblioteca." if audio.get("trilha") else "trilha leve gerada aqui.") + " Minerva, confere?", cid, vid)
        agente = "minerva"
        minerva.narracao(c, vid)
        agente = "lumiere"
        arq, dur = lumiere.montar(c, vid, imgs["imagens"], audio["sons"], audio["trilha"])
        agente = "minerva"
        minerva.video(c, vid, arq, dur)
        agente = "lumiere"
        est = comum.estado(cid, vid) or {}
        comum.conversa("lumiere", "argos", f"Montado: {dur:.1f}s em 1080x1920, legenda estilo {est.get('estilo_legenda', 0) + 1}, "
                       "fades suaves e poeira dourada. Argos, confere?", cid, vid)
        agente = "argos"
        prob = argos.conferir_video(c, vid, arq, dur)
        if prob:
            comum.conversa("argos", "lumiere", "Barrei esse: " + "; ".join(prob) + ". Não vai pro ar assim.", cid, vid)
            raise RuntimeError("Argos barrou: " + "; ".join(prob))
        comum.conversa("argos", "hermes", "Aprovado: duração de Short, 1080x1920, sem tela preta e volume no padrão. Pode subir.", cid, vid)
        quando = hermes.proximo_horario(c) if c.get("horario_aleatorio", True) else None
        if os.environ.get("PUBLICAR_AGORA") == "sim" and hermes.dentro_da_janela(c, margem_min=6):
            quando = None   # pedido do Victor: estamos dentro de uma janela, então vai ao ar já
        agente = "minerva"
        minerva.antes_de_subir(c, vid, quando)
        agente = "hermes"
        yid, st = hermes.publicar(c, vid, arq, publicar_em=quando)
        agente = "minerva"
        minerva.depois_de_subir(c, vid, hermes.youtube(c), yid, quando)
        agente = "hermes"
        try:
            revisao.revisar(cid, vid, arq)      # folha de contato + números para a revisão no chat
        except Exception as ex:
            comum.painel("argos", f"revisão ficou pra depois ({str(ex)[:80]})", cid, vid, "alerta")
        davinci.apagar_lote(vid)          # libera o espaço das imagens/narração
        if quando:
            comum.conversa("hermes", "equipe", f"Subi e agendei “{t}” pra {quando.astimezone(hermes.BRT).strftime('%d/%m às %H:%M')}. "
                           "Bom trabalho, equipe!", cid, vid)
        else:
            comum.conversa("hermes", "equipe", f"“{t}” está no ar! Bom trabalho, equipe!", cid, vid)
        print(f"::notice::Publicado {cid}/{vid}: https://youtu.be/{yid}")
        return yid
    except comum.SemVerba as s:
        comum.painel(agente, f"pausa: {s}", cid, vid, "alerta")
        comum.conversa(agente, "equipe", f"Vou pausar: {s}", cid, vid)
        return PAUSA
    except Exception as ex:
        _erro(agente, c, vid, ex)
    return None


def turno(acao="turno", so_canal=None):
    vitrine.publicar_site()
    comum.turno_status(acao)
    try:
        _turno(acao, so_canal)
    finally:
        comum.turno_status(None)
        try:   # terminado o trabalho, quem está livre vai pra copa trocar ideia
            from . import copa
            for c in comum.canais():
                copa.conversar(c)
        except Exception as ex:
            print("copa:", ex)


def _turno(acao="turno", so_canal=None):
    for c in comum.canais():
        if so_canal and c["id"] != so_canal:
            continue
        if acao in ("turno", "publicar"):
            publicar(c)
        if acao in ("turno", "roteiros"):
            abastecer(c)
    # indicadores de cada canal e estudo de cada vídeo (inclusive o Finanças, que tem produção própria)
    for c in desempenho.canais_medidos():
        if so_canal and c["id"] != so_canal:
            continue
        try:
            desempenho.rotina(c, hermes.youtube(c))
        except Exception as ex:
            comum.painel("minerva", f"indicadores ficaram pra depois ({str(ex)[:100]})", c["id"], None, "alerta")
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
