"""Wait, That's Real? · lote 6 (10/12/2026): 5 Shorts ORIGINAIS em inglês, temas conferidos contra TODOS os canais
(chave_tema). Cada cena do Gemini guarda em "gemini" o número da imagem na conversa; abertura rápida: pote = imagem 1.
Sem rostos de pessoas reais; nada gráfico (Lake Nyos: sem corpos)."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")
from escritorio import comum, davinci

CTA = "Comment what surprised you, like, subscribe, and hit the bell so you never miss the next one."
SUF = ". Imagem vertical 9:16, fotográfica, cinematográfica e realista. Sem nenhum texto na imagem."


def g(fala, dest, n, pedido, som=""):
    return {"fala": fala, "destaques": dest, "imagem": pedido + SUF, "acervo": "", "fonte": "gemini", "som": som, "gemini": n}


def a(fala, dest, busca, descricao, som=""):
    return {"fala": fala, "destaques": dest, "imagem": descricao, "acervo": busca, "fonte": "acervo", "som": som}


def fim(cta=None, palavra=None):
    return {"fala": cta or CTA, "destaques": [palavra] if palavra else ["bell"], "cta": True, "imagem": "", "acervo": "", "fonte": "gemini", "som": ""}


def nomes_lote(r):
    return ",".join(f"c{i:02d}:{c['gemini']}" for i, c in enumerate(r["cenas"][:-1], 1) if c["fonte"] == "gemini")


R = []

R.append(dict(vid="20261210-the-day-siberia-exploded",
 pauta={"tema": "The Tunguska event of 1908", "formato": "weird_science", "rotulo_pote": "TUNGUSKA 1908"},
 r={"titulo_youtube": "The Day SIBERIA Exploded", "titulo_tela": "SIBERIA EXPLODED IN 1908",
  "descricao": "On the morning of June 30, 1908, something exploded several kilometers above the Siberian taiga near the Podkamennaya Tunguska River. About 80 million trees were flattened over roughly 2,150 square kilometers. When Leonid Kulik's expedition finally reached the site in 1927, there was no crater. The most accepted explanation: a small asteroid or comet that burst in the air.",
  "hashtags": ["#science", "#space", "#tunguska", "#asteroid", "#history", "#didyouknow"],
  "comentario": "Asteroid or comet: what's your bet?",
  "trilha": "Ominous cinematic underscore with deep rumbling bass, distant wind and a slow-building orchestral swell",
  "formato": "weird_science", "tema": "The Tunguska event of 1908", "chave_tema": "tunguska event 1908 siberia airburst",
  "cenas": [
   g("In 1908, the sky over Siberia exploded.", ["exploded"], 1, "Clarão gigantesco e ofuscante no céu sobre uma floresta de pinheiros da Sibéria ao amanhecer, bola de fogo riscando o céu, árvores em silhueta, clima apocalíptico"),
   g("June 30, a little after seven in the morning. Locals see a ball of fire cross the sky, then a blast that knocks people off their feet.", ["ball of fire"], 2, "Cabana de madeira rústica siberiana de 1908 com janelas estouradas e telhado danificado, poeira no ar, floresta ao fundo, luz forte e estranha, sem pessoas"),
   a("The blast flattens around 80 million trees across about 2,150 square kilometers. That's bigger than the city of London.", ["80 million trees"], "Tunguska event fallen trees", "trees knocked down by the 1908 Tunguska explosion"),
   g("Bright nights glow over Europe for days. In London, people can read outside near midnight.", ["near midnight"], 3, "Rua de Londres de 1908 à meia-noite com o céu estranhamente claro e brilhante, lampiões a gás acesos, sem pessoas, atmosfera surreal"),
   g("But nobody reaches the site until 1927. When Leonid Kulik's expedition finally arrives, they find the trees all pointing away from one spot. And no crater.", ["no crater"], 4, "Expedição de 1927 com cavalos e mochilas de lona atravessando uma floresta destruída com troncos caídos todos na mesma direção, vista de longe, céu cinza"),
   g("The best explanation today: a space rock, maybe 50 meters wide, exploded in the air several kilometers up. Big enough to erase a forest, without ever touching the ground.", ["exploded in the air"], 5, "Asteroide em chamas se desfazendo na atmosfera alta sobre a Terra, vista do alto com a floresta siberiana lá embaixo, estilo cinematográfico realista"),
   fim("If this blew your mind, comment BOOM.", "BOOM")],
  "fatos": ["The Tunguska event happened on the morning of June 30, 1908 (around 7:14 local time) near the Podkamennaya Tunguska River in Siberia.",
   "It flattened an estimated 80 million trees over about 2,150 square km (London's Greater London area is ~1,572 square km).",
   "Bright nights were observed over western Eurasia for days afterwards.",
   "Leonid Kulik's expedition reached the epicentre in 1927 and found radially felled trees and no crater.",
   "It is thought to be the air burst of a small asteroid or comet, about 50-60 m, exploding 5-10 km up."],
  "fontes": ["https://en.wikipedia.org/wiki/Tunguska_event", "https://www.britannica.com/event/Tunguska-event",
   "https://aps.org/apsnews/2018/06/tunguska-event"]}))

R.append(dict(vid="20261210-the-scientist-who-drank-cholera",
 pauta={"tema": "Max von Pettenkofer drinks cholera in 1892", "formato": "weird_science", "rotulo_pote": "MUNICH 1892"},
 r={"titulo_youtube": "He Drank CHOLERA to Win an Argument", "titulo_tela": "HE DRANK CHOLERA ON PURPOSE",
  "descricao": "On October 7, 1892, the Munich hygienist Max von Pettenkofer swallowed a culture of cholera bacteria in front of witnesses, to prove Robert Koch wrong. He only got diarrhea. He was wrong about cholera, but his fight for clean water and sewers helped make Munich one of the healthiest cities in Europe.",
  "hashtags": ["#science", "#history", "#medicine", "#cholera", "#weirdhistory", "#didyouknow"],
  "comentario": "Would you drink it to prove a point?",
  "trilha": "Quirky Victorian-era laboratory underscore with pizzicato strings, clarinet and a tense ticking clock",
  "formato": "weird_science", "tema": "Max von Pettenkofer drinks cholera in 1892", "chave_tema": "pettenkofer cholera self-experiment 1892 koch",
  "cenas": [
   g("This scientist drank cholera on purpose.", ["on purpose"], 1, "Copo de vidro com um líquido turvo amarelado sobre uma bancada de laboratório do século XIX, tubos de ensaio e um microscópio de latão ao lado, luz dramática de janela"),
   g("1892. A cholera epidemic is killing thousands in Hamburg, Germany. And two scientists are fighting about what causes it.", ["Hamburg"], 2, "Rua de Hamburgo de 1892 vazia e sombria, prédios antigos, cartazes ilegíveis nas paredes, neblina, clima de epidemia, sem pessoas"),
   a("Robert Koch says it's a bacterium. Max von Pettenkofer, Munich's famous hygienist, says germs alone can't do it.", ["Max von Pettenkofer"], "Max von Pettenkofer", "portrait of Max von Pettenkofer"),
   g("So on October 7, Pettenkofer asks for a culture of cholera from Koch's lab. And in front of witnesses, he drinks it.", ["he drinks it"], 3, "Mão de um homem idoso com punho de camisa do século XIX segurando um frasco de vidro com líquido turvo diante de outros homens de terno desfocados ao fundo, sem rostos visíveis"),
   g("He gets diarrhea for about a week. And that's it. He survives and claims victory.", ["claims victory"], 4, "Diário de laboratório antigo aberto numa mesa de madeira com anotações à mão ilegíveis, pena e tinteiro, luz de vela, sem pessoas"),
   g("But Koch was right. Today we think Pettenkofer just got lucky, maybe with some immunity. Still, his push for clean water and sewers helped save Munich from cholera.", ["Koch was right"], 5, "Galeria de esgoto subterrânea de tijolos do século XIX bem construída, água corrente limpa, iluminação de lampiões, perspectiva profunda, sem pessoas"),
   fim("Would you have done it? Comment NOPE.", "NOPE")],
  "fatos": ["In 1892 a cholera epidemic hit Hamburg, killing over 8,000 people.",
   "Robert Koch held that Vibrio cholerae causes cholera; Pettenkofer argued germs alone were not enough (soil/groundwater theory).",
   "On October 7, 1892, Pettenkofer swallowed a cholera culture obtained from Koch's lab, in front of witnesses.",
   "He suffered diarrhea for about a week and survived; the modern view is that he had a mild case, possibly with prior immunity.",
   "His sanitation work (clean water, sewers) helped end Munich's recurrent epidemics."],
  "fontes": ["https://en.wikipedia.org/wiki/Max_Joseph_von_Pettenkofer",
   "https://www.lmu.de/en/about-lmu/structure/central-university-administration/communications-and-media-relations/press-room/press-release/the-father-of-hygiene.html",
   "https://www.srf.ch/wissen/forschung-nobelpreise/beruehmter-selbstversuch-es-waere-kein-selbstmord-ich-stuerbe-im-dienste-der-wissenschaft"]}))

R.append(dict(vid="20261210-the-lake-that-breathed-out-death",
 pauta={"tema": "The Lake Nyos disaster of 1986", "formato": "weird_science", "rotulo_pote": "NYOS 1986"},
 r={"titulo_youtube": "The Lake That Breathed Out DEATH", "titulo_tela": "THIS LAKE KILLED A VALLEY",
  "descricao": "On the night of August 21, 1986, Lake Nyos in Cameroon suddenly released a huge cloud of carbon dioxide from its depths. The gas, heavier than air, flowed down the valleys and killed 1,746 people and about 3,500 animals. Today pipes vent the gas from the bottom of the lake so it can't build up again.",
  "hashtags": ["#science", "#geology", "#lakenyos", "#nature", "#history", "#didyouknow"],
  "comentario": "Had you ever heard of a limnic eruption?",
  "trilha": "Quiet, eerie documentary underscore with soft drones, night insects and a slow, sorrowful cello",
  "formato": "weird_science", "tema": "The Lake Nyos disaster of 1986", "chave_tema": "lake nyos carbon dioxide disaster cameroon 1986",
  "cenas": [
   g("This peaceful lake once killed a whole valley.", ["whole valley"], 1, "Lago de cratera vulcânica cercado de colinas verdes na África ao entardecer, água parada e escura, névoa baixa, clima calmo e inquietante, sem pessoas"),
   g("Lake Nyos, in Cameroon, sits in an old volcanic crater. For years, carbon dioxide from below quietly dissolved into its deep water.", ["carbon dioxide"], 2, "Corte ilustrado realista de um lago profundo em cratera vulcânica mostrando bolhas de gás presas na água escura do fundo, camadas de água, estilo documentário"),
   g("August 21, 1986, around nine thirty at night. Something disturbs the lake, and the gas erupts all at once, like opening a shaken soda.", ["shaken soda"], 3, "Superfície de um lago à noite explodindo numa enorme coluna de água e espuma sob a lua, colinas escuras ao redor, cena dramática, sem pessoas"),
   g("Carbon dioxide is heavier than air. So the invisible cloud flows down the hills, into the villages, while people sleep.", ["heavier than air"], 4, "Névoa baixa e fantasmagórica descendo por um vale verde até um vilarejo de casas simples com telhado de zinco à noite, luar, nenhuma pessoa visível"),
   g("1,746 people and around 3,500 animals die. Today, pipes pump gas up from the bottom of the lake, so it can never build up like that again.", ["pipes"], 5, "Balsa com uma tubulação vertical no meio de um lago de cratera soltando um jato fino de água e gás, colinas verdes ao redor, dia claro, sem pessoas"),
   fim("Comment WOW if you had never heard of this.", "WOW")],
  "fatos": ["Lake Nyos is a crater lake in northwestern Cameroon, in a volcanic area; CO2 from magma below dissolved into its deep water.",
   "On August 21, 1986 (around 9:30 p.m.), a limnic eruption released a large cloud of CO2.",
   "CO2 is about 1.5 times denser than air; the cloud flowed down valleys into villages.",
   "1,746 people and about 3,500 livestock died.",
   "A degassing pipe was installed in 2001 and two more in 2011."],
  "fontes": ["https://en.wikipedia.org/wiki/Lake_Nyos_disaster", "https://www.britannica.com/event/Lake-Nyos-disaster",
   "https://blogs.scientificamerican.com/history-of-geology/august-21-1986-the-lake-nyos-catastrophe/"]}))

R.append(dict(vid="20261210-the-solar-storm-that-set-telegraphs-on-fire",
 pauta={"tema": "The Carrington Event of 1859", "formato": "weird_science", "rotulo_pote": "CARRINGTON 1859"},
 r={"titulo_youtube": "The Day the SUN Set Telegraphs on Fire", "titulo_tela": "THE SUN SET TELEGRAPHS ON FIRE",
  "descricao": "On September 1, 1859, astronomer Richard Carrington saw a blinding flash on the Sun: the first solar flare ever recorded. Within a day, the strongest geomagnetic storm on record hit Earth. Telegraph operators got shocks, some telegraph paper caught fire, and auroras lit up the sky as far south as Cuba.",
  "hashtags": ["#science", "#space", "#sun", "#solarstorm", "#history", "#didyouknow"],
  "comentario": "What would you do if the internet went down for weeks?",
  "trilha": "Electric, suspenseful underscore with crackling static textures, pulsing synths and a bright orchestral rise",
  "formato": "weird_science", "tema": "The Carrington Event of 1859", "chave_tema": "carrington event 1859 solar storm telegraph aurora",
  "cenas": [
   g("In 1859, the Sun set telegraphs on fire.", ["on fire"], 1, "Aparelho de telégrafo de latão do século XIX soltando faíscas e uma pequena chama sobre papel numa mesa de madeira, estação de telégrafo escura, luz dramática"),
   a("September 1. English astronomer Richard Carrington is sketching sunspots when two blinding white flashes erupt on the Sun.", ["Richard Carrington"], "Carrington sunspots 1859 drawing", "Richard Carrington's drawing of the sunspots, September 1, 1859"),
   g("It's the first solar flare anyone ever recorded. And it's about to hit Earth.", ["first solar flare"], 2, "Erupção solar gigante na superfície do Sol, filamentos de plasma laranja e branco explodindo no espaço, visão realista de telescópio"),
   g("Less than a day later, the strongest geomagnetic storm on record arrives. Telegraph operators get electric shocks, and some telegraph paper catches fire.", ["electric shocks"], 3, "Operador de telégrafo do século XIX de costas recuando da mesa enquanto o aparelho solta faíscas azuis, estação antiga com fios no teto, rosto não visível"),
   g("Auroras light up the sky as far south as Cuba. Some people even wake up thinking it's already morning.", ["as far south as Cuba"], 4, "Aurora vermelha e verde intensa no céu noturno sobre uma praça colonial tropical com palmeiras em 1859, casas antigas, sem pessoas, cena surreal"),
   g("Back then, it was mostly telegraphs. If a storm that big hit today, power grids and satellites could be in serious trouble.", ["satellites"], 5, "Satélite moderno em órbita sobre a Terra com uma tempestade solar brilhante ao fundo, auroras sobre o planeta, estilo realista"),
   fim("Comment SUN if you think it will happen again.", "SUN")],
  "fatos": ["On September 1, 1859, Richard Carrington (and independently Richard Hodgson) recorded the first observed solar flare.",
   "The Carrington Event peaked September 1-2, 1859, the most intense geomagnetic storm on record.",
   "Telegraph operators received shocks and some telegraph paper caught fire.",
   "Auroras were seen at low latitudes including Cuba; some people thought it was morning.",
   "A comparable storm today could seriously disrupt power grids and satellites."],
  "fontes": ["https://en.wikipedia.org/wiki/Carrington_Event", "https://www.britannica.com/event/geomagnetic-storm-of-1859",
   "https://www.history.com/articles/a-perfect-solar-superstorm-the-1859-carrington-event"]}))

R.append(dict(vid="20261210-the-day-oregon-blew-up-a-whale",
 pauta={"tema": "The exploding whale of Florence, Oregon, 1970", "formato": "weird_history", "rotulo_pote": "OREGON 1970"},
 r={"titulo_youtube": "Oregon Blew Up a WHALE With Dynamite", "titulo_tela": "OREGON BLEW UP A WHALE",
  "descricao": "In November 1970, a 45-foot, 8-ton sperm whale washed up near Florence, Oregon. The state highway division decided to blow it up with half a ton of dynamite and let the seagulls eat the pieces. Instead, chunks of blubber rained down on the crowd and one crushed a brand-new car. Today, Oregon buries beached whales.",
  "hashtags": ["#history", "#weirdhistory", "#oregon", "#whale", "#funny", "#didyouknow"],
  "comentario": "Who approved this plan?",
  "trilha": "Comedic 1970s local-news style underscore with funky bass, bongos and a dramatic brass sting",
  "formato": "weird_history", "tema": "The exploding whale of Florence, Oregon, 1970", "chave_tema": "exploding whale florence oregon 1970 dynamite",
  "cenas": [
   g("In 1970, Oregon blew up a whale.", ["blew up"], 1, "Baleia cachalote enorme encalhada numa praia nublada do Oregon nos anos 1970, ondas cinzentas, dunas ao fundo, clima melancólico e estranho"),
   g("November 1970. A 45 foot, 8 ton sperm whale washes up dead on a beach near Florence, Oregon. And it starts to smell.", ["smell"], 2, "Praia do Oregon nos anos 1970 com uma baleia morta na areia vista de longe, gaivotas voando, céu cinza, carros antigos estacionados ao longe"),
   g("The state highway division has a plan: treat it like a boulder. Half a ton of dynamite. The seagulls will eat the small pieces.", ["half a ton"], 3, "Caixas de madeira antigas de dinamite empilhadas na areia de uma praia nublada dos anos 1970, carretel de fio de detonação, sem pessoas"),
   g("A crowd gathers about a quarter mile away. Boom. Sand and whale shoot a hundred feet into the air.", ["a hundred feet"], 4, "Coluna gigante de areia e água subindo de uma praia numa explosão, vista de longe, espectadores dos anos 1970 de costas, céu nublado, sem sangue"),
   g("Then chunks of blubber start raining down on everyone. One huge piece flattens a brand-new car. And most of the whale is still on the beach.", ["brand-new car"], 5, "Carro sedã americano do início dos anos 1970 com o teto amassado numa praia nublada, pedaços cinzentos espalhados na areia, sem pessoas, tom cômico"),
   fim("Comment WHALE if you would have stood that close.", "WHALE")],
  "fatos": ["A 45-foot, 8-ton sperm whale washed ashore near Florence, Oregon, on November 9, 1970.",
   "The Oregon State Highway Division blew it up on November 12, 1970 with about half a ton (20 cases) of dynamite.",
   "Spectators were about a quarter mile away; sand and whale rose in a column about 100 feet high.",
   "Falling blubber crushed a car (newly bought by Walter Umenhofer); much of the whale remained on the beach.",
   "Oregon's current policy is to bury dead beached whales."],
  "fontes": ["https://oregonencyclopedia.org/articles/florence_whale_explosion/",
   "https://katu.com/news/local/exploding-whale-turns-50-should-a-whale-ever-was-ashore-in-lane-county-again",
   "https://www.mentalfloss.com/history/florence-oregon-exploding-whale-1970"]}))


if __name__ == "__main__":
    cid = "ciencia"
    so = [x for x in sys.argv[1:] if not x.startswith("--")]
    for x in R:
        vid, r = x["vid"], x["r"]
        assert len(r["titulo_youtube"]) <= 50 and "#" not in r["titulo_youtube"] and len(r["titulo_tela"]) <= 32, (vid, len(r["titulo_youtube"]))
        for c in r["cenas"]:
            for d in c["destaques"]:
                assert d.lower() in c["fala"].lower(), (vid, d)
        assert len(r["cenas"][0]["fala"].split()) <= 8, vid
        pal = sum(len(c["fala"].split()) for c in r["cenas"])
        print(vid, pal, "palavras", len(r["cenas"]) - 1, "cenas | lote:", nomes_lote(r) + ",pote:1")
        if "--gravar" not in sys.argv or (so and not any(s in vid for s in so)):
            continue
        if comum.pasta(cid, vid).joinpath("roteiro.json").exists():
            print("  já registrado"); continue
        if vid not in comum.ler_json(davinci.CONFERIDOS, {}):
            print("  lote ainda não conferido; não registro"); continue
        p = dict(x["pauta"], id=vid, chave_tema=r["chave_tema"]); comum.gravar_json(comum.pasta(cid, vid) / "pauta.json", p)
        h = comum.ler_json(comum.FILA / cid / "_historico.json", []); h.append({"id": vid, "tema": p["tema"], "formato": p["formato"], "quando": comum.agora()})
        comum.gravar_json(comum.FILA / cid / "_historico.json", h)
        comum.mudar_estado(cid, vid, "pauta", tema=p["tema"], formato=p["formato"])
        comum.gravar_json(comum.pasta(cid, vid) / "roteiro.json", r)
        comum.gravar_json(comum.pasta(cid, vid) / "checagem.json", {"aprovado": True, "problemas": [], "fontes": r["fontes"], "checado_por": "chat (fontes conferidas na web)"})
        comum.mudar_estado(cid, vid, "roteiro", titulo=r["titulo_youtube"]); comum.mudar_estado(cid, vid, "pronto_para_imagens")
        print("  registrado")
