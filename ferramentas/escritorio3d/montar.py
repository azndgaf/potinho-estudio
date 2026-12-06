"""Monta o escritório 3D: copia só os modelos usados para painel_site/3d/, gera o pacote JS e a página 3d.html."""
import re, shutil, subprocess, sys, json, time
from pathlib import Path

ESC = Path("/home/claude/esc3d")
REPO = Path("/home/claude/potinho-estudio")
SITE = REPO / "painel_site"
ATIVOS = REPO / "ativos3d"
PIXEL = Path("/home/claude/pixel")
PACOTES = {"moveis": "furniturebits_texture.png", "cozinha": "restaurantbits_texture.png", "masmorra": "dungeon_texture.png",
           "halloween": "halloweenbits_texture.png", "cidade": "citybits_texture.png", "prototipo": "prototypebits_texture.png", "medieval": "hexagons_medieval.png"}
destino = sys.argv[1] if len(sys.argv) > 1 else "3d.html"

palco = (ESC / "src/palco3d.js").read_text()
nomes = sorted(set(re.findall(r'"((?:%s)/[A-Za-z0-9_]+)"' % "|".join(PACOTES), palco)))
# nomes montados com variação ("moveis/pictureframe_small_"+k)
nomes += [f"moveis/pictureframe_small_{k}" for k in "ABC"]
nomes = sorted(set(n for n in nomes if not n.endswith("_")))

manif, faltam = {}, []
saida = SITE / "3d"
if saida.exists():
    shutil.rmtree(saida)
for n in nomes:
    pac, nome = n.split("/")
    pasta = ATIVOS / f"kaykit_{pac}"
    achou = None
    for cand in (f"{nome}.gltf.glb", f"{nome}.glb", f"{nome}.gltf"):
        if (pasta / cand).exists():
            achou = cand
            break
    if not achou:
        faltam.append(n)
        continue
    (saida / pac).mkdir(parents=True, exist_ok=True)
    shutil.copy(pasta / achou, saida / pac / achou)
    if achou.endswith(".gltf"):
        d = json.loads((pasta / achou).read_text())
        for b in d.get("buffers", []):
            shutil.copy(pasta / b["uri"], saida / pac / b["uri"])
        for im in d.get("images", []):
            if "uri" in im:
                shutil.copy(pasta / im["uri"], saida / pac / im["uri"])
    manif[n] = f"{pac}/{achou}"
for pac, tx in PACOTES.items():
    if (saida / pac).exists():
        shutil.copy(ATIVOS / f"kaykit_{pac}" / tx, saida / pac / tx)
        shutil.copy(ATIVOS / f"kaykit_{pac}" / "LICENSE.txt", saida / pac / "LICENSE.txt")
if faltam:
    print("FALTAM:", faltam)

# script: lógica do painel + palco 3D + listas/engrenagem
s = (PIXEL / "novo_script.js").read_text().split("\n")
i_ag = next(i for i, l in enumerate(s) if l.startswith("const AG={}"))
i_fala = next(i for i, l in enumerate(s) if l.startswith("function falaAtual(){"))
# o bloco 2D vai de "/* ================= onde cada um está" (logo antes de AG) até antes de falaAtual
logica = "\n".join(s[:i_ag])
resto = "\n".join(s[i_fala:])
resto = resto.replace('for(const a in CFG.agentes){img(CFG.agentes[a].sprite);img(CFG.agentes[a].sprite+"_anda");img(CFG.agentes[a].sprite+"_trab")}',
                      'for(const a in CFG.agentes)img(CFG.agentes[a].sprite);')
assert 'img(CFG.agentes[a].sprite);' in resto
entrada = ("import * as THREE from 'three';\nimport {MapControls} from 'three/addons/controls/MapControls.js';\n"
           "import {GLTFLoader} from 'three/addons/loaders/GLTFLoader.js';\n"
           f"window.MODELOS_3D={json.dumps(manif)};\n" + logica + "\n" + palco + "\n" + resto + "\n")
(ESC / "build").mkdir(exist_ok=True)
(ESC / "build/entrada.js").write_text(entrada)
r = subprocess.run([str(ESC / "node_modules/.bin/esbuild"), str(ESC / "build/entrada.js"), "--bundle", "--minify", "--format=esm",
                    "--target=es2020", f"--outfile={SITE / 'escritorio3d.js'}", "--legal-comments=none"], capture_output=True, text=True, cwd=ESC)
print(r.stdout, r.stderr)
if r.returncode:
    sys.exit(1)

antigo = (SITE / "antigo.html").read_text().split("\n")
topo = (PIXEL / "novo_topo.html").read_text()
css3d = """<style>
.rolaPredio.palco3d{position:relative;overflow:hidden;height:min(78vh,780px);min-height:420px;border-radius:18px;border:4px solid #0a0e15;box-shadow:0 12px 0 #0a0e15,0 30px 60px #0008;background:linear-gradient(180deg,#6fb7e6,#cfe9f7);container-type:inline-size;touch-action:none;user-select:none}
.palco3d canvas{position:absolute;inset:0;width:100%;height:100%;display:block;cursor:grab}
.palco3d canvas:active{cursor:grabbing}
.palco3d #sobre2,.palco3d #nomes2{position:absolute;inset:0;pointer-events:none;overflow:hidden}
.palco3d .placa2.chao{transform:translate(-50%,-50%)}
.palco3d .info2.chao{transform:translate(-50%,-50%)}
.dica3d{position:absolute;left:12px;bottom:10px;font:600 11.5px "Manrope",sans-serif;color:#fff;text-shadow:0 1px 2px #000;opacity:.85;pointer-events:none}
@media(max-width:640px){.rolaPredio.palco3d{height:66vh;min-height:360px}.dica3d{font-size:10px}}
</style>
"""
v = time.strftime("%Y%m%d%H%M")
html = "\n".join(antigo[:23]) + "\n" + topo + "\n" + css3d + "\n".join(antigo[63:157]) + \
       f'\n<script type="module" src="escritorio3d.js?v={v}"></script>\n</body></html>\n'
(SITE / destino).write_text(html)
print("ok", destino, len(manif), "modelos", (SITE / "escritorio3d.js").stat().st_size // 1024, "KB")
