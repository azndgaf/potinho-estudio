"""Vitrine · publica o estado do escritório no site público (azndgaf.github.io) para o painel ao vivo.

O painel (painel_site/index.html → azndgaf.github.io/escritorio/) lê o arquivo painel.json do ramo "dados"
do repositório do site. Precisa do segredo PAINEL_TOKEN (chave que só escreve no repositório do site).
Sem a chave, tudo aqui vira silêncio: o escritório trabalha normalmente.
"""
import base64, json, os, time
from datetime import datetime, timezone, timedelta
import requests
from . import comum

REPO_SITE = os.environ.get("PAINEL_REPO", "azndgaf/azndgaf.github.io")
RAMO = "dados"
API = "https://api.github.com"
_estado = {"ultimo": 0.0, "sha": {}, "lotes": (0.0, set()), "ramo_ok": False}
PAPEIS = {"herodoto": "pautas", "sherazade": "roteiro", "tome": "checagem de fatos", "davinci": "imagens",
          "orfeu": "voz, sons e trilha", "lumiere": "edição", "argos": "controle de qualidade", "hermes": "publicação",
          "minerva": "gerência", "iris": "comunidade"}


def ativo():
    return bool(os.environ.get("PAINEL_TOKEN", "").strip())


def _h():
    return {"Authorization": f"Bearer {os.environ['PAINEL_TOKEN'].strip()}", "Accept": "application/vnd.github+json",
            "X-GitHub-Api-Version": "2022-11-28"}


def _garantir_ramo():
    if _estado["ramo_ok"]:
        return
    r = requests.get(f"{API}/repos/{REPO_SITE}/git/ref/heads/{RAMO}", headers=_h(), timeout=20)
    if r.status_code != 200:
        repo = requests.get(f"{API}/repos/{REPO_SITE}", headers=_h(), timeout=20).json()
        base = requests.get(f"{API}/repos/{REPO_SITE}/git/ref/heads/{repo.get('default_branch', 'main')}",
                            headers=_h(), timeout=20).json()
        requests.post(f"{API}/repos/{REPO_SITE}/git/refs", headers=_h(), timeout=20,
                      json={"ref": f"refs/heads/{RAMO}", "sha": base["object"]["sha"]}).raise_for_status()
    _estado["ramo_ok"] = True


def _put(caminho, dados: bytes, ramo, msg):
    chave = (ramo, caminho)
    for tentativa in range(2):
        if chave not in _estado["sha"] or tentativa:
            r = requests.get(f"{API}/repos/{REPO_SITE}/contents/{caminho}", params={"ref": ramo}, headers=_h(), timeout=20)
            if r.status_code == 200:
                _estado["sha"][chave] = r.json()["sha"]
                if base64.b64decode(r.json().get("content", "")) == dados:
                    return False
            else:
                _estado["sha"][chave] = None
        corpo = {"message": msg, "content": base64.b64encode(dados).decode(), "branch": ramo,
                 "committer": {"name": "Escritório Potinho", "email": "escritorio@users.noreply.github.com"}}
        if _estado["sha"].get(chave):
            corpo["sha"] = _estado["sha"][chave]
        r = requests.put(f"{API}/repos/{REPO_SITE}/contents/{caminho}", headers=_h(), json=corpo, timeout=30)
        if r.status_code in (200, 201):
            _estado["sha"][chave] = r.json()["content"]["sha"]
            return True
        if r.status_code not in (409, 422):
            r.raise_for_status()
    return False


def _lotes():
    t, s = _estado["lotes"]
    if time.time() - t > 90:
        try:
            from . import davinci
            s = davinci.lotes_disponiveis()
        except Exception:
            s = set()
        _estado["lotes"] = (time.time(), s)
    return _estado["lotes"][1]


def proximo_turno(agora):
    t = agora.replace(minute=37, second=0, microsecond=0)
    while t <= agora or t.hour % 4:
        t += timedelta(hours=1)
    return t


def resumo():
    """Tudo o que o painel mostra. Sem valores em dinheiro (o painel é público)."""
    from . import davinci
    agora = datetime.now(timezone.utc)
    st = comum.ler_json(comum.PAINEL / "status.json", {"agentes": {}, "eventos": []})
    lig = comum.RAIZ / "LIGADO"
    out = {"gerado": agora.isoformat(timespec="seconds"),
           "ligado": lig.exists() and lig.read_text().strip() == "sim",
           "turno": st.get("turno"), "proximo_turno": proximo_turno(agora).isoformat(timespec="seconds"),
           "agentes": {}, "eventos": st.get("eventos", [])[:30], "conversa": st.get("conversa", [])[:60],
           "licoes": comum.ler_json(comum.PAINEL / "licoes.json", {"itens": []}).get("itens", [])[:20],
           "canais": []}
    for a, nome in comum.AGENTES.items():
        s = st.get("agentes", {}).get(a, {})
        out["agentes"][a] = {"nome": nome.split(" · ")[0], "papel": PAPEIS.get(a, ""), "acao": s.get("acao", "descansando"),
                             "quando": s.get("quando"), "nivel": s.get("nivel", "folga")}
    lotes = _lotes()
    for c in comum.canais():
        cid = c["id"]
        fila, pub, ag = [], [], []
        for e in comum.videos(cid):
            r = comum.ler_json(comum.pasta(cid, e["id"]) / "roteiro.json", {})
            item = {"titulo": (r.get("titulo_youtube") or e.get("titulo") or e.get("tema", "")).replace(" #shorts", ""),
                    "pote": r.get("rotulo_pote", ""), "formato": e.get("formato"), "estado": e["estado"]}
            if e["estado"] == "publicado":
                pub.append(dict(item, youtube=e.get("youtube_id"), quando=e.get("publicado_em"),
                                views=(e.get("m72") or e.get("m24") or {}).get("views")))
            elif e["estado"] == "agendado":
                ag.append(dict(item, youtube=e.get("youtube_id"), quando=e.get("publicar_em")))
            elif e["estado"] != "descartado":
                fila.append(dict(item, imagens=davinci.tag(e["id"]) in lotes))
        pub.sort(key=lambda x: x["quando"] or "", reverse=True)
        ag.sort(key=lambda x: x["quando"] or "")
        out["canais"].append({"id": cid, "nome": c.get("nome", cid), "fila": fila, "publicados": pub[:10], "agendados": ag})
    # indicadores e estudo de cada vídeo (escritorio/desempenho.py); só números públicos do YouTube, nada de dinheiro
    out["desempenho"] = []
    for f in sorted((comum.PAINEL / "desempenho").glob("*.json")):
        d = comum.ler_json(f, {})
        if not d.get("kpis"):
            continue
        vids = [{k: v.get(k) for k in ("titulo", "youtube", "publicado_em", "nota", "formato", "duracao", "faixa", "leitura")}
                | {"views": ((v.get("atual") or {}).get("views"))} for v in d.get("videos", [])[:30]]
        out["desempenho"].append({"id": d.get("canal"), "nome": d.get("nome"), "atualizado": d.get("atualizado"),
                                  "kpis": d["kpis"], "historico": d.get("historico", [])[-30:],
                                  "licoes": d.get("licoes", []), "videos": vids})
    return out


def publicar(forcar=False):
    """Manda o resumo para o site. No máximo a cada 6 s (a não ser que forçado)."""
    if not ativo():
        return
    if not forcar and time.time() - _estado["ultimo"] < 6:
        return
    try:
        _garantir_ramo()
        dados = json.dumps(resumo(), ensure_ascii=False, separators=(",", ":")).encode()
        _put("painel.json", dados, RAMO, "painel ao vivo")
        _estado["ultimo"] = time.time()
    except Exception as e:
        print(f"[vitrine] não consegui atualizar o painel: {str(e)[:160]}", flush=True)


def _blob_sha(dados: bytes):
    import hashlib
    return hashlib.sha1(b"blob %d\0" % len(dados) + dados).hexdigest()


def publicar_site():
    """Leva as páginas do painel e as imagens/modelos para azndgaf.github.io/escritorio/ num commit só
    (só os arquivos que mudaram; um commit por arquivo enfileirava dezenas de builds do Pages)."""
    if not ativo():
        return
    base = comum.RAIZ / "painel_site"
    try:
        ramo = requests.get(f"{API}/repos/{REPO_SITE}", headers=_h(), timeout=20).json().get("default_branch", "main")
        ref = requests.get(f"{API}/repos/{REPO_SITE}/git/ref/heads/{ramo}", headers=_h(), timeout=20).json()["object"]["sha"]
        arvore = requests.get(f"{API}/repos/{REPO_SITE}/git/commits/{ref}", headers=_h(), timeout=20).json()["tree"]["sha"]
        atual = requests.get(f"{API}/repos/{REPO_SITE}/git/trees/{arvore}", params={"recursive": "1"}, headers=_h(), timeout=60).json()
        existentes = {x["path"]: x["sha"] for x in atual.get("tree", []) if x["type"] == "blob"}
    except Exception as e:
        print(f"[vitrine] não consegui abrir o site: {str(e)[:160]}", flush=True); return
    novos = []
    for arq in sorted(base.rglob("*")):
        if not arq.is_file() or arq.name.startswith("."):
            continue
        rel = "escritorio/" + arq.relative_to(base).as_posix()
        dados = arq.read_bytes()
        if existentes.get(rel) == _blob_sha(dados):
            continue
        try:
            r = requests.post(f"{API}/repos/{REPO_SITE}/git/blobs", headers=_h(), timeout=60,
                              json={"content": base64.b64encode(dados).decode(), "encoding": "base64"})
            r.raise_for_status()
            novos.append({"path": rel, "mode": "100644", "type": "blob", "sha": r.json()["sha"]})
        except Exception as e:
            print(f"[vitrine] não consegui subir {rel}: {str(e)[:160]}", flush=True)
    if not novos:
        print("[vitrine] site já está em dia", flush=True); return
    try:
        t = requests.post(f"{API}/repos/{REPO_SITE}/git/trees", headers=_h(), timeout=60, json={"base_tree": arvore, "tree": novos})
        t.raise_for_status()
        c = requests.post(f"{API}/repos/{REPO_SITE}/git/commits", headers=_h(), timeout=30,
                          json={"message": f"Painel do escritório: {len(novos)} arquivo(s)", "tree": t.json()["sha"], "parents": [ref],
                                "committer": {"name": "Escritório Potinho", "email": "escritorio@users.noreply.github.com"}})
        c.raise_for_status()
        u = requests.patch(f"{API}/repos/{REPO_SITE}/git/refs/heads/{ramo}", headers=_h(), timeout=30, json={"sha": c.json()["sha"]})
        u.raise_for_status()
        print(f"[vitrine] site atualizado: {len(novos)} arquivo(s) num commit só", flush=True)
    except Exception as e:
        print(f"[vitrine] não consegui gravar o commit do site: {str(e)[:200]}", flush=True)
