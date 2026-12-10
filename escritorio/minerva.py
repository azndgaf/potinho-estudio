"""Minerva · gerência. Confere cada entrega antes da próxima etapa. Se algo não bate, ela barra
(antes de gastar crédito ou de publicar) e diz exatamente o que precisa ser corrigido."""
import subprocess
from datetime import datetime, timezone, timedelta
from pathlib import Path
from . import comum


class Barrado(Exception):
    pass


def _dur(arq):
    out = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", str(arq)],
                         capture_output=True, text=True).stdout.strip()
    return float(out or 0)


def _ok(para, texto, cid, vid):
    comum.painel("minerva", texto, cid, vid)
    comum.conversa("minerva", para, texto, cid, vid)


def _barra(para, problemas, cid, vid):
    txt = "Parei aqui: " + "; ".join(problemas) + "."
    comum.painel("minerva", txt, cid, vid, "alerta")
    comum.conversa("minerva", para, txt, cid, vid)
    raise Barrado("; ".join(problemas))


def _avisa(problemas, cid, vid):
    """Depois do envio não adianta barrar (o vídeo já subiu e não pode subir de novo): avisa o Victor no painel."""
    txt = "Atenção, Victor: " + "; ".join(problemas) + ". O vídeo já subiu, então não reenvio; vale olhar no YouTube Studio."
    comum.painel("minerva", txt, cid, vid, "alerta")
    comum.conversa("minerva", "equipe", txt, cid, vid)


def roteiro_e_imagens(c, vid, imgs):
    """Antes da voz: roteiro válido e uma imagem pra cada cena, com o pote na abertura."""
    cid = c["id"]
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json", {})
    cenas = [x for x in r.get("cenas", []) if not x.get("cta")]
    prob = []
    if not r.get("titulo_youtube"):
        prob.append("o roteiro está sem título")
    if not (5 <= len(cenas) <= 13):
        prob.append(f"o roteiro tem {len(cenas)} cenas (esperado 5 a 13)")
    if not any(x.get("cta") for x in r.get("cenas", [])):
        prob.append("falta a cena final de chamada (CTA)")
    mapa = (imgs or {}).get("imagens", {})
    faltam = [f"c{i:02d}" for i in range(1, len(cenas) + 1) if not Path(str(mapa.get(f"c{i:02d}", ""))).exists()]
    if faltam:
        prob.append("faltam imagens para " + ", ".join(faltam))
    pote = str(mapa.get("pote", ""))
    if not Path(pote).exists():
        prob.append("falta a imagem da abertura")
    elif pote.endswith("marca.jpg"):
        prob.append("a abertura do tema não veio no lote (só a da marca não serve)")
    from . import repetidos
    iguais = repetidos.checar(cid, vid)
    if iguais:
        comum.mudar_estado(cid, vid, "repetido", motivo="tema já existe: “" + iguais[0]["titulo"] + "”", parecidos=iguais[:5])
        prob.append("esse tema já existe no canal (“" + str(iguais[0]["titulo"]) + "”); regra: nunca repetir")
    if prob:
        _barra("davinci", prob, cid, vid)
    repetidas = len(cenas) - len({mapa.get(f"c{i:02d}") for i in range(1, len(cenas) + 1)})
    extra = f" ({repetidas} cena(s) reaproveitam a imagem vizinha)" if repetidas else ""
    _ok("orfeu", f"Conferi: roteiro com {len(cenas)} cenas, uma imagem para cada{extra} e a abertura do tema pronta. Pode gravar, Orfeu.", cid, vid)


def _ouvir(c, vid, arq, t):
    """07/12/2026: confere a voz ouvindo de verdade (Whisper, grátis no Actions) antes de subir, também nas vozes
    do ElevenLabs (as do Gemini já passam por isso no Orfeu). Barra fala que não está no roteiro (ex.: a voz lendo
    uma instrução) ou trechos que não foram falados. Se o Whisper em si falhar, só avisa: não trava a produção."""
    from . import orfeu
    cid = c["id"]
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json", {})
    cenas = [dict(x) for x in r.get("cenas", [])]
    if not cenas:
        return []
    if t.get("episodio"):
        cenas[0]["fala"] = orfeu.prefixo_fala(c, t["episodio"]) + " " + cenas[0]["fala"].strip()
    try:
        _, _, taxa = orfeu._tempos_whisper(arq, cenas, c.get("idioma", "pt"))
    except RuntimeError as e:
        if "fala fora do roteiro" in str(e):
            return [f"ouvi a narração e tem {e}"]
        comum.painel("minerva", f"não consegui ouvir a narração agora ({str(e)[:80]}); sigo com a conferência normal", cid, vid, "alerta")
        return []
    except Exception as e:
        comum.painel("minerva", f"não consegui ouvir a narração agora ({str(e)[:80]}); sigo com a conferência normal", cid, vid, "alerta")
        return []
    comum.painel("minerva", f"ouvi a narração inteira: {taxa:.0%} das palavras do roteiro batem", cid, vid)
    if taxa < 0.8:
        return [f"ouvi a narração e só {taxa:.0%} das palavras batem com o roteiro (pulou ou trocou trechos)"]
    return []


def narracao(c, vid):
    """Depois da voz: o áudio é o mesmo dos tempos (legenda sincronizada) e a duração cabe num Short."""
    cid = c["id"]
    t = comum.ler_json(comum.pasta(cid, vid) / "tempos.json", {})
    arq = comum.TRAB / cid / vid / "narracao.mp3"
    prob = []
    if not arq.exists():
        prob.append("não encontrei o arquivo da narração")
    else:
        d = _dur(arq)
        if abs(d - t.get("duracao", 0)) > 0.08:
            prob.append(f"o áudio tem {d:.2f}s e os tempos dizem {t.get('duracao', 0):.2f}s (legenda sairia fora de sincronia)")
        if not (12 <= d <= 115):
            prob.append(f"a narração tem {d:.1f}s (o vídeo precisa ficar entre 15s e 2 min)")
    lim = t.get("cenas") or []
    if any(b < a for a, b in zip(lim, lim[1:])):
        prob.append("os tempos das cenas estão fora de ordem")
    if not t.get("palavras"):
        prob.append("faltam os tempos das palavras (sem isso não há legenda)")
    if t.get("alinhamento") == "proporcional":   # regra do Victor: legenda tem que bater palavra por palavra
        prob.append("a legenda não foi alinhada com a voz (tempos estimados); não vai ao ar assim")
    if not prob and arq.exists() and t.get("alinhamento") == "elevenlabs":
        prob += _ouvir(c, vid, arq, t)
    if prob:
        _barra("orfeu", prob, cid, vid)
    _ok("lumiere", f"Conferi a narração: {t['duracao']:.1f}s, legenda alinhada com a voz ({t.get('alinhamento', '?')}). Lumière, segue.", cid, vid)


def video(c, vid, arq, dur):
    cid = c["id"]
    p = Path(arq)
    prob = []
    if not p.exists() or p.stat().st_size < 2_000_000:
        prob.append("o arquivo final está faltando ou pequeno demais")
    else:
        d = _dur(p)
        if not (15 <= d <= 120):
            prob.append(f"o vídeo tem {d:.1f}s (limite 15s a 2 min)")
    if prob:
        _barra("lumiere", prob, cid, vid)


def antes_de_subir(c, vid, quando):
    cid = c["id"]
    r = comum.ler_json(comum.pasta(cid, vid) / "roteiro.json", {})
    prob = []
    t = r.get("titulo_youtube", "")
    if c.get("seo") == "feed":
        # formato do feed de Shorts: título curto, sem hashtag nenhuma (nem #shorts)
        import re
        t2 = re.sub(r"\s*#\S+", "", t).strip()
        if not t2 or len(t2) > 100:
            prob.append("o título precisa ter até 100 caracteres (as hashtags saem no envio)")
    elif not t or len(t) > 100 or "#shorts" not in t.lower():
        prob.append("o título precisa ter até 100 caracteres e #shorts")
    if not r.get("descricao"):
        prob.append("falta a descrição")
    if quando:
        agora = datetime.now(timezone.utc)
        if quando < agora + timedelta(minutes=25):
            prob.append("o horário agendado está perto demais (o YouTube precisa de folga)")
        h = quando.astimezone(timezone(timedelta(hours=-3)))
        hm = h.hour * 60 + h.minute
        janelas = []
        for j in c.get("janelas", ["06:00-07:00", "12:00-13:00", "17:00-18:00"]):
            a, b = j.split("-"); janelas.append((int(a[:2]) * 60 + int(a[3:]), int(b[:2]) * 60 + int(b[3:])))
        if janelas and not any(a <= hm < b for a, b in janelas):
            prob.append(f"o horário {h:%H:%M} está fora das janelas combinadas")
    if prob:
        _barra("hermes", prob, cid, vid)
    quando_txt = f" para {quando.astimezone(timezone(timedelta(hours=-3))):%d/%m às %H:%M}" if quando else ""
    _ok("hermes", f"Título, descrição e horário conferidos{quando_txt}. Pode subir, Hermes.", cid, vid)


def depois_de_subir(c, vid, yt, yid, quando):
    """Confere no próprio YouTube se o vídeo ficou como deveria (agendado no horário certo, ou público)."""
    cid = c["id"]
    try:
        it = yt.videos().list(part="status,processingDetails", id=yid).execute().get("items", [])
    except Exception as e:
        comum.painel("minerva", f"não consegui conferir no YouTube agora ({str(e)[:80]}); confiro no próximo turno", cid, vid, "alerta")
        return
    if not it:
        _avisa([f"o YouTube ainda não mostra o vídeo {yid}"], cid, vid)
        return
    st = it[0]["status"]
    prob = []
    if st.get("uploadStatus") in ("rejected", "failed", "deleted"):
        prob.append(f"o YouTube marcou o envio como {st.get('uploadStatus')}")
    if quando:
        pa = st.get("publishAt")
        if not pa or abs((datetime.fromisoformat(pa.replace("Z", "+00:00")) - quando).total_seconds()) > 60:
            prob.append("o agendamento no YouTube não ficou no horário combinado")
    if prob:
        _avisa(prob, cid, vid)
        return
    _ok("equipe", "Conferi direto no YouTube: tudo certo." + (" Agendado no horário combinado." if quando else ""), cid, vid)
