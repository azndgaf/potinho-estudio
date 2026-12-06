"""Peças comuns do escritório: caminhos, configuração dos canais, fila, painel e controle de gasto."""
import json, os, re, time, unicodedata, datetime as dt
from pathlib import Path
import yaml

RAIZ = Path(__file__).resolve().parent.parent
FILA = RAIZ / "fila"
PAINEL = RAIZ / "painel"
BIBLIO = RAIZ / "biblioteca"
ASSETS = RAIZ / "assets"
TRAB = Path(os.environ.get("POTINHO_TRAB", "/tmp/potinho"))   # arquivos pesados: nunca vão pro repositório

AGENTES = {
    "herodoto": "Heródoto · pautas",
    "sherazade": "Sherazade · roteiro",
    "tome": "Tomé · checagem de fatos",
    "davinci": "Da Vinci · imagens",
    "argos": "Argos · controle de qualidade",
    "orfeu": "Orfeu · voz, sons e trilha",
    "lumiere": "Lumière · edição",
    "hermes": "Hermes · publicação",
    "minerva": "Minerva · gerência",
    "iris": "Íris · comunidade",
}


def agora():
    return dt.datetime.now(dt.timezone.utc).isoformat(timespec="seconds")


def mes():
    return dt.datetime.now(dt.timezone.utc).strftime("%Y-%m")


def slug(s, n=48):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode()
    return re.sub(r"[^a-z0-9]+", "-", s.lower()).strip("-")[:n] or "x"


def ler_json(p, padrao=None):
    p = Path(p)
    if not p.exists():
        return padrao
    return json.loads(p.read_text(encoding="utf-8"))


def gravar_json(p, dados):
    p = Path(p); p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_suffix(p.suffix + ".tmp")
    tmp.write_text(json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")
    tmp.replace(p)


# ---------- canais ----------
def canais(so_ativos=True):
    out = []
    for f in sorted((RAIZ / "canais").glob("*.yaml")):
        c = yaml.safe_load(f.read_text(encoding="utf-8"))
        if c.get("ativo", True) or not so_ativos:
            out.append(c)
    return out


def canal(cid):
    return yaml.safe_load((RAIZ / "canais" / f"{cid}.yaml").read_text(encoding="utf-8"))


# ---------- fila de vídeos ----------
# Cada vídeo é uma pasta fila/<canal>/<id>/ com estado.json (+ pauta, roteiro, checagem...).
# Estados: pauta -> roteiro -> checado -> pronto_para_imagens -> imagens_ok -> voz_ok -> renderizado -> publicado
#          (ou descartado)
ORDEM = ["pauta", "roteiro", "checado", "pronto_para_imagens", "imagens_ok", "voz_ok", "renderizado", "publicado"]


def pasta(cid, vid):
    return FILA / cid / vid


def videos(cid, estado=None):
    base = FILA / cid
    out = []
    if not base.exists():
        return out
    for d in sorted(base.iterdir()):
        e = ler_json(d / "estado.json")
        if e and (estado is None or e["estado"] in ([estado] if isinstance(estado, str) else estado)):
            out.append(e)
    out.sort(key=lambda e: e.get("criado", ""))
    return out


def estado(cid, vid):
    return ler_json(pasta(cid, vid) / "estado.json")


def mudar_estado(cid, vid, novo, **extra):
    e = estado(cid, vid) or {"id": vid, "canal": cid, "criado": agora(), "historico": []}
    e["estado"] = novo
    e.update(extra)
    e.setdefault("historico", []).append([agora(), novo])
    gravar_json(pasta(cid, vid) / "estado.json", e)
    return e


def anotar(cid, vid, **extra):
    """Guarda detalhes no estado do vídeo sem mudar a etapa (ex.: voz usada, estilo de legenda)."""
    e = estado(cid, vid)
    if e:
        e.update(extra)
        gravar_json(pasta(cid, vid) / "estado.json", e)


# ---------- painel ao vivo ----------
def painel(agente, acao, cid=None, vid=None, nivel="info"):
    """Registra o que cada agente está fazendo. O painel ao vivo lê painel/status.json."""
    print(f"[{AGENTES.get(agente, agente)}] {acao}", flush=True)
    st = ler_json(PAINEL / "status.json", {"agentes": {}, "eventos": []})
    st["agentes"][agente] = {"acao": acao, "canal": cid, "video": vid, "quando": agora(), "nivel": nivel}
    st["eventos"] = ([{"agente": agente, "acao": acao, "canal": cid, "video": vid, "quando": agora(), "nivel": nivel}]
                     + st["eventos"])[:80]
    st["atualizado"] = agora()
    gravar_json(PAINEL / "status.json", st)
    _vitrine()


def _vitrine(forcar=False):
    try:
        from . import vitrine
        vitrine.publicar(forcar)
    except Exception as e:
        print(f"[vitrine] {str(e)[:120]}", flush=True)


def conversa(de, para, texto, cid=None, vid=None, lugar=None):
    """Um agente fala com outro (ou com a "equipe"). Aparece no chat do painel ao vivo. lugar="copa" = papo na copa."""
    print(f"[{de} → {para}] {texto}", flush=True)
    st = ler_json(PAINEL / "status.json", {"agentes": {}, "eventos": []})
    item = {"de": de, "para": para, "texto": texto, "canal": cid, "video": vid, "quando": agora()}
    if lugar:
        item["lugar"] = lugar
    st["conversa"] = ([item]
                      + st.get("conversa", []))[:120]
    gravar_json(PAINEL / "status.json", st)
    _vitrine()


def turno_status(acao=None):
    """Marca no painel que um turno está rodando (acao) ou que terminou (None)."""
    st = ler_json(PAINEL / "status.json", {"agentes": {}, "eventos": []})
    st["turno"] = {"desde": agora(), "acao": acao} if acao else None
    gravar_json(PAINEL / "status.json", st)
    _vitrine(forcar=True)


def descansar(agente):
    st = ler_json(PAINEL / "status.json", {"agentes": {}, "eventos": []})
    a = st["agentes"].get(agente, {})
    a.update({"acao": "descansando", "quando": agora(), "nivel": "folga"})
    st["agentes"][agente] = a
    gravar_json(PAINEL / "status.json", st)


# ---------- gastos ----------
def gastos():
    g = ler_json(PAINEL / "gastos.json", {})
    m = mes()
    if g.get("mes") != m:
        g = {"mes": m, "claude_usd": 0.0, "eleven_creditos": 0, "buscas": 0, "por_canal": {}}
    return g


def somar_gasto(cid, claude_usd=0.0, eleven=0, buscas=0):
    g = gastos()
    g["claude_usd"] = round(g["claude_usd"] + claude_usd, 4)
    g["eleven_creditos"] += int(eleven)
    g["buscas"] += buscas
    pc = g["por_canal"].setdefault(cid or "-", {"claude_usd": 0.0, "eleven_creditos": 0})
    pc["claude_usd"] = round(pc["claude_usd"] + claude_usd, 4)
    pc["eleven_creditos"] += int(eleven)
    gravar_json(PAINEL / "gastos.json", g)


def pode_gastar_claude(c):
    usado = gastos()["por_canal"].get(c["id"], {}).get("claude_usd", 0.0)
    return usado < float(c.get("limite_claude_usd_mes", 15))


class SemVerba(Exception):
    pass


def esperar(seg):
    time.sleep(seg)
