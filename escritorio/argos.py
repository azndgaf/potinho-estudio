"""Argos · controle de qualidade. Escolhe imagens do acervo e confere o vídeo final antes de publicar."""
import json, re, subprocess
from . import comum, apis


def escolher_imagem(c, fala, descricao, caminhos, cid=None, vid=None):
    """Mostra as candidatas (pequenas, barato) e escolhe a que combina com a cena. None se nenhuma servir."""
    if not caminhos:
        return None
    conteudo = []
    for i, p in enumerate(caminhos):
        conteudo += [{"type": "text", "text": f"Imagem {i}:"}, apis.imagem_bloco(p, 512)]
    conteudo.append({"type": "text", "text": (
        f"Cena de um vídeo de história. Fala: \"{fala}\". Imagem ideal: {descricao}\n"
        "Qual imagem combina melhor com a cena e serve para um vídeo vertical? Recuse imagens com texto grande, "
        "mapas ilegíveis, páginas de livro, fotos modernas fora de contexto, nudez ou violência gráfica. "
        "Responda só com JSON: {\"escolha\": número ou -1, \"motivo\": \"curto\"}")})
    try:
        v = apis.claude_json(c, "leve", "Você é Argos, editor de imagens rigoroso de um canal de história.",
                             [{"role": "user", "content": conteudo}], max_tokens=300, temperatura=0)
        e = int(v.get("escolha", -1))
    except Exception as ex:
        comum.painel("argos", f"não consegui avaliar imagens: {ex}", cid, vid, "alerta")
        return None
    return e if 0 <= e < len(caminhos) else None


def _sonda(arq):
    r = subprocess.run(["ffprobe", "-v", "error", "-show_entries", "format=duration:stream=codec_type,width,height",
                        "-of", "json", arq], capture_output=True, text=True)
    return json.loads(r.stdout or "{}")


def conferir_video(c, vid, arq, duracao_alvo):
    """Checagens objetivas (de graça): duração, tamanho, telas pretas, volume. Devolve lista de problemas."""
    cid = c["id"]
    comum.painel("argos", "conferindo o vídeo final", cid, vid)
    prob = []
    s = _sonda(arq)
    dur = float(s.get("format", {}).get("duration", 0))
    tipos = {x["codec_type"] for x in s.get("streams", [])}
    v = next((x for x in s.get("streams", []) if x["codec_type"] == "video"), {})
    if not (15 <= dur <= 120):   # ideal ~1 min; pode passar um pouco (Shorts aceitam até 3 min)
        prob.append(f"duração {dur:.1f}s fora do limite de Shorts")
    if abs(dur - duracao_alvo) > 1.5:
        prob.append(f"duração {dur:.1f}s diferente do esperado {duracao_alvo:.1f}s")
    if tipos != {"video", "audio"}:
        prob.append(f"faixas: {tipos}")
    if (v.get("width"), v.get("height")) != (1080, 1920):
        prob.append(f"resolução {v.get('width')}x{v.get('height')}")
    out = subprocess.run(["ffmpeg", "-v", "info", "-i", arq, "-vf", "blackdetect=d=0.6:pix_th=0.06",
                          "-af", "ebur128", "-f", "null", "-"], capture_output=True, text=True).stderr
    pretos = re.findall(r"black_start:([0-9.]+) black_end:([0-9.]+)", out)
    pretos = [(float(a), float(b)) for a, b in pretos if float(a) > 1.5 and float(b) < dur - 0.5]
    if pretos:
        prob.append(f"tela preta em {pretos[:3]}")
    lufs = re.findall(r"I:\s+(-?[0-9.]+) LUFS", out)
    if lufs and not (-18 <= float(lufs[-1]) <= -11):
        prob.append(f"volume {lufs[-1]} LUFS")
    comum.painel("argos", "vídeo aprovado ✔" if not prob else f"problemas: {'; '.join(prob)}", cid, vid,
                 "info" if not prob else "alerta")
    return prob
