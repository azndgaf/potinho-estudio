"""Teste da voz do Google (Gemini TTS): gera uma narração curta e salva em amostra_voz.mp3. Não produz vídeo."""
import base64, json, os, subprocess, sys
import requests

TEXTO = sys.argv[1] if len(sys.argv) > 1 else "Você corre sem parar, com uma mensagem na cabeça. Você é um chasqui, mensageiro do Inca."
MODELO = os.environ.get("TTS_MODELO", "gemini-3.8-flash-tts")
VOZ = os.environ.get("TTS_VOZ", "Arlo")

for nome in ("GEMINI_API_KEY2", "GEMINI_API_KEY"):
    chave = os.environ.get(nome, "").strip()
    if not chave:
        print(f"{nome}: vazia"); continue
    corpo = {"contents": [{"parts": [{"text": TEXTO}]}],
             "generationConfig": {"responseModalities": ["AUDIO"],
                                  "speechConfig": {"voiceConfig": {"prebuiltVoiceConfig": {"voiceName": VOZ}}}}}
    r = requests.post(f"https://generativelanguage.googleapis.com/v1beta/models/{MODELO}:generateContent",
                      headers={"x-goog-api-key": chave, "content-type": "application/json"}, json=corpo, timeout=120)
    if r.status_code != 200:
        print(f"{nome}: erro {r.status_code} {r.text[:400]}"); continue
    parte = r.json()["candidates"][0]["content"]["parts"][0]["inlineData"]
    print(f"{nome}: ok, formato {parte.get('mimeType')}")
    open("amostra.pcm", "wb").write(base64.b64decode(parte["data"]))
    taxa = "24000"
    if "rate=" in parte.get("mimeType", ""):
        taxa = parte["mimeType"].split("rate=")[1].split(";")[0]
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-f", "s16le", "-ar", taxa, "-ac", "1", "-i", "amostra.pcm",
                    "-b:a", "128k", "amostra_voz.mp3"], check=True)
    print("duração:", subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0",
                                      "amostra_voz.mp3"], capture_output=True, text=True).stdout.strip())
    print("CHAVE_QUE_FUNCIONA=" + nome)
    sys.exit(0)
sys.exit("nenhuma chave funcionou")
