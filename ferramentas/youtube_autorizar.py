"""Autorização do YouTube (roda dentro do GitHub Actions).

  link   -> mostra o link de autorização
  trocar -> recebe o endereço (ou código) que o Google devolveu, troca pelo token de longo prazo
            e guarda CRIPTOGRAFADO em segredos/youtube_<canal>.enc (só o Actions consegue abrir)
"""
import argparse, base64, hashlib, json, os, sys, urllib.parse
from pathlib import Path
import requests
from cryptography.fernet import Fernet

RAIZ = Path(__file__).resolve().parent.parent
REDIRECT = "http://localhost"
ESCOPOS = ["https://www.googleapis.com/auth/youtube.upload", "https://www.googleapis.com/auth/youtube.force-ssl"]


def chave():
    seg = os.environ["YT_CLIENT_SECRET"].strip()
    return Fernet(base64.urlsafe_b64encode(hashlib.sha256(("potinho|" + seg).encode()).digest()))


def link():
    p = {"client_id": os.environ["YT_CLIENT_ID"].strip(), "redirect_uri": REDIRECT, "response_type": "code",
         "scope": " ".join(ESCOPOS), "access_type": "offline", "prompt": "consent", "include_granted_scopes": "true"}
    return "https://accounts.google.com/o/oauth2/v2/auth?" + urllib.parse.urlencode(p)


def trocar(canal, entrada):
    entrada = entrada.strip()
    codigo = urllib.parse.parse_qs(urllib.parse.urlparse(entrada).query).get("code", [entrada])[0]
    r = requests.post("https://oauth2.googleapis.com/token", data={
        "code": codigo, "client_id": os.environ["YT_CLIENT_ID"].strip(), "client_secret": os.environ["YT_CLIENT_SECRET"].strip(),
        "redirect_uri": REDIRECT, "grant_type": "authorization_code"}, timeout=60)
    if r.status_code != 200:
        print("Falhou:", r.status_code, r.json().get("error"), r.json().get("error_description"))
        sys.exit(1)
    tok = r.json()
    if not tok.get("refresh_token"):
        print("O Google não devolveu o token de longo prazo. Gere o link de novo e autorize outra vez."); sys.exit(1)
    # confere qual canal foi autorizado (sem mostrar segredo nenhum)
    try:
        canal_yt = requests.get("https://www.googleapis.com/youtube/v3/channels", params={"part": "snippet", "mine": "true"},
                                headers={"Authorization": f"Bearer {tok['access_token']}"}, timeout=60).json()
        nome = (canal_yt.get("items") or [{}])[0].get("snippet", {}).get("title", "?")
        if "error" in canal_yt:
            print("Aviso: a YouTube Data API respondeu:", canal_yt["error"].get("message", "")[:200])
    except Exception as e:
        nome = "?"; print("Aviso: não consegui ler o nome do canal:", e)
    dados = json.dumps({"refresh_token": tok["refresh_token"], "escopos": tok.get("scope", ""), "canal_youtube": nome}).encode()
    destino = RAIZ / "segredos" / f"youtube_{canal}.enc"
    destino.parent.mkdir(exist_ok=True)
    destino.write_bytes(chave().encrypt(dados))
    print(f"OK! Autorizado no canal do YouTube: {nome}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("acao", choices=["link", "trocar"])
    ap.add_argument("--canal", default="potinho")
    ap.add_argument("--entrada", default="")
    a = ap.parse_args()
    if a.acao == "link":
        print("Abra este link e clique em Permitir:\n" + link())
    else:
        trocar(a.canal, a.entrada)
