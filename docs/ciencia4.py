"""Wait, That's Real? · lote 4: roteiros ORIGINAIS em inglês (07/12). Imagens do Gemini geradas direto para o vídeo em inglês.
Conversas no Gemini (conta do Victor): "1904 Olympic Marathon", "Adotar o Urso Wojtek", "Cidade Abandonada na Pensilvânia",
"Fazendeiro Espantado em 1945". Cada cena do Gemini guarda em "gemini" o número da imagem na conversa e em "imagem" o pedido.
Só registra quando o lote do vídeo tem todas as cenas do Gemini (lote-gemini com nomes cNN:numero) e foi conferido."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")
from escritorio import comum, davinci

CTA = "Comment what surprised you, like, subscribe, and hit the bell so you never miss the next one."
SUF = " Imagem vertical 9:16, fotográfica, cinematográfica e realista. Sem nenhum texto na imagem."


def g(fala, dest, n, pedido, som=""):
    return {"fala": fala, "destaques": dest, "imagem": pedido + SUF, "acervo": "", "fonte": "gemini", "som": som, "gemini": n}


def a(fala, dest, busca, descricao, som=""):
    return {"fala": fala, "destaques": dest, "imagem": descricao, "acervo": busca, "fonte": "acervo", "som": som}


def fim():
    return {"fala": CTA, "destaques": ["bell"], "cta": True, "imagem": "", "acervo": "", "fonte": "gemini", "som": ""}


R = []

R.append(dict(vid="20261208-the-strangest-olympic-marathon-ever",
 pauta={"tema": "The 1904 Olympic marathon in St. Louis", "formato": "weird_history", "rotulo_pote": "ST. LOUIS 1904"},
 r={"titulo_youtube": "The Strangest Olympic Marathon Ever (1904) #shorts",
  "descricao": "St. Louis, August 30, 1904: one runner rode in a car, the winner was fed strychnine, egg whites and brandy, another napped after eating rotten apples, and one was chased off course by dogs. Only 14 of 32 finished.",
  "hashtags": ["#history", "#olympics", "#marathon", "#weirdhistory", "#didyouknow", "#running"],
  "comentario": "Which runner had the worst day?",
  "trilha": "Playful ragtime piano underscore with a slightly chaotic, comedic energy",
  "formato": "weird_history", "tema": "The 1904 Olympic marathon in St. Louis",
  "cenas": [
   g("The 1904 Olympic marathon was pure chaos.", ["pure chaos"], 1, "Maratona olímpica de 1904 numa estrada de terra no interior dos EUA, corredores com roupas do início do século XX, carros antigos levantando poeira, sol forte"),
   a("St. Louis, August 30, 1904. 32 runners start in brutal heat, on dusty dirt roads.", ["32 runners"], "1904 Summer Olympics marathon", "start of the 1904 Olympic marathon, runners in a stadium"),
   g("Cars ride ahead and kick up dust the whole way. And there's just one water stop: a well, 12 miles in.", ["one water stop"], 2, "Velho poço de pedra com balde à beira de estrada de terra em 1904, corredor exausto ao fundo, calor"),
   g("Fred Lorz quits with cramps around mile 9 and hitches a ride in a car. For about 11 miles.", ["hitches a ride"], 3, "Carro aberto do início dos anos 1900 numa estrada de terra, corredor sentado no banco do passageiro acenando, outro corredor ficando para trás"),
   a("Then he jogs into the stadium first, and almost gets the gold medal. When the truth comes out, he's banned.", ["banned"], "Fred Lorz", "portrait of marathon runner Fred Lorz, 1904"),
   g("The real winner, Thomas Hicks, is kept going by his trainers with egg whites, brandy, and strychnine. Yes, rat poison.", ["rat poison"], 4, "Corredor exausto de 1904 amparado por dois homens de terno e chapéu-coco, um segurando um frasquinho de vidro, estrada poeirenta"),
   g("Cuban runner Félix Carvajal stops to eat some apples. They're rotten, so he lies down for a nap. He still finishes fourth.", ["fourth"], 5, "Corredor cubano de calça comprida cortada e camisa social, deitado à sombra de uma macieira num pomar em 1904, maçãs no chão"),
   g("And Len Taunyane, from South Africa, is chased a mile off course by wild dogs.", ["wild dogs"], 6, "Cães selvagens correndo atrás de um corredor de maratona por um milharal no meio-oeste americano em 1904"),
   a("Hicks wins in 3 hours and 28 minutes, the slowest Olympic marathon ever. Only 14 of the 32 runners finish.", ["slowest"], "Thomas Hicks 1904", "Thomas Hicks, winner of the 1904 Olympic marathon"),
   fim()],
  "fatos": ["The marathon was held August 30, 1904 in St. Louis with 32 starters; 14 finished.",
   "Hot weather and dusty roads, with cars kicking up dust; one water source (a well) at about mile 12.",
   "Fred Lorz dropped out around mile 9, rode in a car about 11 miles, re-entered and crossed first; he was banned (later reinstated).",
   "Thomas Hicks was given strychnine, egg whites and brandy by his trainers and won in 3:28:53, the slowest Olympic marathon time.",
   "Félix Carvajal ate rotten apples, napped, and finished fourth.",
   "Len Taunyane was chased about a mile off course by dogs and finished ninth."],
  "fontes": ["https://en.wikipedia.org/wiki/Athletics_at_the_1904_Summer_Olympics_%E2%80%93_Men%27s_marathon",
   "https://www.smithsonianmag.com/history/the-1904-olympic-marathon-may-have-been-the-strangest-ever-14910747/",
   "https://www.olympics.com/ioc/news/the-strange-case-of-the-st-louis-1904-marathon"]}))

R.append(dict(vid="20261208-the-bear-who-joined-the-army",
 pauta={"tema": "Wojtek, the bear who served in the Polish army", "formato": "weird_history", "rotulo_pote": "WOJTEK"},
 r={"titulo_youtube": "The Bear Who Joined the Army (and Drank Beer) #shorts",
  "descricao": "Wojtek was a Syrian brown bear adopted by Polish soldiers in Iran in 1942. He was enlisted as a private, drank beer, and is said to have carried artillery shells at Monte Cassino in 1944.",
  "hashtags": ["#history", "#ww2", "#wojtek", "#bear", "#didyouknow", "#animals"],
  "comentario": "Would you trust a bear to carry your ammo?",
  "trilha": "Warm, adventurous 1940s military march underscore with a playful tuba line",
  "formato": "weird_history", "tema": "Wojtek, the bear who served in the Polish army",
  "cenas": [
   g("This soldier was a bear. Literally.", ["bear"], 3, "Urso-pardo enorme em pé carregando uma caixa de munição de artilharia numa encosta rochosa da Itália em 1944, fumaça ao fundo, soldados poloneses"),
   g("Iran, 1942. Polish soldiers adopt a tiny brown bear cub and feed him milk from a bottle. They name him Wojtek.", ["Wojtek"], 1, "Filhote de urso-pardo alimentado com mamadeira por soldados poloneses de uniforme britânico num acampamento no deserto do Irã em 1942"),
   a("To get him onto a British ship that banned mascots, they enlist him as a private, with his own pay book.", ["private"], "Wojtek bear", "photo of Wojtek the bear with Polish soldiers"),
   g("He drinks beer, eats cigarettes, and wrestles with his fellow soldiers.", ["drinks beer"], 2, "O mesmo urso adulto num acampamento da Segunda Guerra segurando uma garrafa de cerveja, soldados poloneses rindo em volta"),
   g("In 1944, at the Battle of Monte Cassino, he's said to have carried heavy crates of artillery shells.", ["Monte Cassino"], 4, "O mesmo urso sentado perto de canhões de artilharia enquanto soldados poloneses carregam projéteis, montanha com fumaça ao fundo, Itália 1944"),
   a("His company even made its emblem a bear carrying a shell.", ["emblem"], "22nd Artillery Supply Company Wojtek emblem", "emblem of a bear carrying an artillery shell"),
   g("After the war, he retired to the Edinburgh Zoo, where his old comrades came to visit.", ["Edinburgh Zoo"], 5, "Urso-pardo num recinto de zoológico antigo em Edimburgo nos anos 1950, um ex-soldado de casaco acenando do lado de fora"),
   a("Wojtek died in 1963, as a corporal. Today he has statues in Edinburgh and in Poland.", ["corporal"], "Wojtek statue", "bronze statue of Wojtek the bear"),
   fim()],
  "fatos": ["Wojtek was a Syrian brown bear taken in by Polish soldiers in Iran in 1942 (Polish II Corps, 22nd Artillery Supply Company).",
   "He was officially enlisted as a private so he could travel on a British ship that banned mascots; he had a pay book and was later a corporal.",
   "He drank beer, ate or smoked cigarettes and wrestled with soldiers.",
   "At Monte Cassino (1944) he is said to have carried crates of artillery shells; historians debate the story.",
   "The company adopted a bear carrying a shell as its emblem.",
   "He went to Edinburgh Zoo in 1947 and died on 2 December 1963."],
  "fontes": ["https://en.wikipedia.org/wiki/Wojtek_(bear)", "https://www.wojtekmemorialtrust.com/"]}))

R.append(dict(vid="20261208-the-town-thats-been-burning-since-1962",
 pauta={"tema": "Centralia, Pennsylvania, the town on fire since 1962", "formato": "science_shock", "rotulo_pote": "CENTRALIA"},
 r={"titulo_youtube": "This Town Has Been on Fire Since 1962 #shorts",
  "descricao": "A coal-seam fire has burned under Centralia, Pennsylvania since May 1962. The town was relocated, lost its ZIP code in 2002, and the fire could burn for another 250 years.",
  "hashtags": ["#science", "#history", "#centralia", "#ghosttown", "#didyouknow", "#pennsylvania"],
  "comentario": "Would you visit Centralia?",
  "trilha": "Eerie ambient underscore with low drones, distant wind and a slow, unsettling piano",
  "formato": "science_shock", "tema": "Centralia, Pennsylvania, the town on fire since 1962",
  "cenas": [
   g("This town has been on fire since 1962.", ["since 1962"], 1, "Rua de cidade pequena abandonada na Pensilvânia com vapor saindo de rachaduras no asfalto, árvores sem folhas, inverno"),
   a("Centralia, Pennsylvania. A coal mining town of over a thousand people.", ["Centralia"], "Centralia Pennsylvania", "historic photo of Centralia, Pennsylvania"),
   g("In May 1962, the town burns trash at its dump, inside an old strip mine pit. The fire slips into the coal mines below.", ["coal mines"], 2, "Bombeiros voluntários de 1962 jogando água num lixão em chamas dentro de um antigo buraco de mineração, fumaça escura"),
   g("For years, it smolders underground. Snow melts on the sidewalks, and toxic gas seeps into homes.", ["toxic gas"], 3, "Quintal de uma casa de madeira dos anos 1970 com fumaça e vapor saindo de rachaduras no chão, árvores mortas, neve derretendo"),
   g("In 1981, the ground opens under 12-year-old Todd Domboski in his grandmother's backyard. He clings to a tree root until he's pulled out.", ["tree root"], 4, "Buraco fumegante aberto no chão de um quintal nos anos 1980, raízes de árvore expostas na borda, casa ao fundo, sem pessoas"),
   g("Congress spends 42 million dollars to move people out. Almost every house is torn down.", ["42 million"], 5, "Escavadeira demolindo uma casa geminada de tijolos numa pequena cidade da Pensilvânia nos anos 1980, terrenos vazios ao lado"),
   a("In 2002, the town even loses its ZIP code.", ["ZIP code"], "Centralia Pennsylvania Route 61", "cracked road in Centralia with smoke"),
   g("Today, only a handful of people live there. And the fire could keep burning for another 250 years.", ["250 years"], 6, "Vista aérea de um quarteirão vazio tomado por árvores e mato, só ruas antigas e poucas casas, outono, fumaça leve saindo do chão"),
   fim()],
  "fatos": ["A coal-seam fire has burned beneath Centralia since at least May 27, 1962.",
   "The leading theory: burning trash at the landfill in an old strip-mine pit ignited the coal.",
   "On February 14, 1981, 12-year-old Todd Domboski fell into a sinkhole in his grandmother's backyard and was pulled out.",
   "Congress appropriated $42 million in 1983 to relocate residents; most buildings were demolished.",
   "The Postal Service discontinued Centralia's ZIP code in 2002; population was 5 in 2020.",
   "There is enough coal for the fire to burn for up to about 250 years."],
  "fontes": ["https://en.wikipedia.org/wiki/Centralia,_Pennsylvania", "https://en.wikipedia.org/wiki/Centralia_mine_fire",
   "https://www.britannica.com/video/187023/coal-mine-fire-Pennsylvania-Centralia",
   "https://www.history.com/.amp/news/mine-fire-burning-more-50-years-ghost-town"]}))

R.append(dict(vid="20261208-the-chicken-that-lived-without-a-head",
 pauta={"tema": "Mike the Headless Chicken (1945-1947)", "formato": "science_shock", "rotulo_pote": "FRUITA 1945"},
 r={"titulo_youtube": "The Chicken That Lived 18 Months Without a Head #shorts",
  "descricao": "On September 10, 1945, in Fruita, Colorado, farmer Lloyd Olsen's rooster survived a beheading. The ax missed the jugular vein and left most of the brain stem, and Mike lived 18 more months, fed with an eyedropper.",
  "hashtags": ["#science", "#history", "#weirdhistory", "#didyouknow", "#colorado", "#animals"],
  "comentario": "Did you know this was real?",
  "trilha": "Quirky 1940s Americana underscore with banjo and whimsical woodwinds",
  "formato": "science_shock", "tema": "Mike the Headless Chicken (1945-1947)",
  "cenas": [
   g("This chicken lived 18 months without a head.", ["18 months"], 1, "Fazendeiro de macacão numa fazenda do Colorado em 1945 olhando espantado para algo fora do quadro, galinhas ao redor, celeiro ao fundo"),
   g("Fruita, Colorado, September 10, 1945. Farmer Lloyd Olsen picks a rooster for dinner.", ["1945"], 3, "Machado cravado num toco de madeira num terreiro de fazenda dos anos 1940, galinhas ciscando em volta, fim de tarde"),
   a("But the ax misses the jugular vein and leaves most of the brain stem. The rooster gets up and walks around.", ["brain stem"], "Wyandotte chicken", "a Wyandotte rooster"),
   g("Olsen names him Mike and feeds him with an eyedropper, straight into his throat.", ["eyedropper"], 2, "Mãos do fazendeiro segurando um conta-gotas sobre um potinho com água e grãos de milho, mesa de cozinha de fazenda dos anos 1940"),
   g("Scientists at the University of Utah examine him. A blood clot stopped him from bleeding out, and his brain stem kept him alive.", ["blood clot"], 4, "Cientistas de jaleco dos anos 1940 num laboratório de universidade examinando uma galinha comum em cima de uma mesa, microscópios"),
   g("Mike goes on tour across America. People pay 25 cents to see the Miracle Chicken.", ["25 cents"], 5, "Tenda de espetáculos de feira itinerante dos anos 1940 com fila de pessoas curiosas na porta, luzes de feira ao entardecer"),
   g("In March 1947, at a motel in Phoenix, Mike chokes in the night. The tool to clear his throat had been left behind.", ["Phoenix"], 6, "Quarto simples de motel dos anos 1940 à noite, abajur fraco aceso, mala aberta, gaiola de madeira vazia no chão"),
   a("Today, Fruita celebrates him every year with Mike the Headless Chicken Day.", ["Headless Chicken Day"], "Mike the Headless Chicken Fruita", "Mike the Headless Chicken statue in Fruita, Colorado"),
   fim()],
  "fatos": ["On September 10, 1945, Lloyd Olsen of Fruita, Colorado beheaded a Wyandotte rooster that survived.",
   "The ax missed the jugular vein and left most of the brain stem; a blood clot prevented him from bleeding to death.",
   "Olsen fed him grain and water with an eyedropper.",
   "University of Utah scientists examined him.",
   "Mike toured as a sideshow; people paid 25 cents to see him.",
   "He choked to death in a Phoenix, Arizona motel in March 1947; the syringe used to clear his throat had been left behind.",
   "Fruita holds an annual Mike the Headless Chicken festival."],
  "fontes": ["https://www.britannica.com/story/how-mike-the-chicken-survived-without-a-head",
   "https://www.guinnessworldrecords.com/world-records/74471-longest-surviving-headless-chicken",
   "https://en.wikipedia.org/wiki/Mike_the_Headless_Chicken"]}))


def nomes_lote(r):
    """nomes para o workflow lote-gemini: cNN:número_da_imagem_na_conversa."""
    return ",".join(f"c{i:02d}:{c['gemini']}" for i, c in enumerate(r["cenas"][:-1], 1) if c["fonte"] == "gemini")


if __name__ == "__main__":
    cid = "ciencia"
    so = [x for x in sys.argv[1:] if not x.startswith("--")]
    for x in R:
        vid, r = x["vid"], x["r"]
        assert len(r["titulo_youtube"]) <= 100 and "#shorts" in r["titulo_youtube"]
        for c in r["cenas"]:
            for d in c["destaques"]:
                assert d.lower() in c["fala"].lower(), (vid, d)
        gancho = len(r["cenas"][0]["fala"].split()); assert gancho <= 8, vid
        pal = sum(len(c["fala"].split()) for c in r["cenas"])
        print(vid, pal, "palavras", len(r["cenas"]) - 1, "cenas | lote:", nomes_lote(r))
        if "--gravar" not in sys.argv or (so and not any(s in vid for s in so)):
            continue
        if comum.pasta(cid, vid).joinpath("roteiro.json").exists():
            print("  já registrado"); continue
        if vid not in comum.ler_json(davinci.CONFERIDOS, {}):
            print("  lote ainda não conferido; não registro"); continue
        p = dict(x["pauta"], id=vid); comum.gravar_json(comum.pasta(cid, vid) / "pauta.json", p)
        h = comum.ler_json(comum.FILA / cid / "_historico.json", []); h.append({"id": vid, "tema": p["tema"], "formato": p["formato"], "quando": comum.agora()})
        comum.gravar_json(comum.FILA / cid / "_historico.json", h)
        comum.mudar_estado(cid, vid, "pauta", tema=p["tema"], formato=p["formato"])
        comum.gravar_json(comum.pasta(cid, vid) / "roteiro.json", r)
        comum.gravar_json(comum.pasta(cid, vid) / "checagem.json", {"aprovado": True, "problemas": [], "fontes": r["fontes"], "checado_por": "chat (fontes conferidas na web)"})
        comum.mudar_estado(cid, vid, "roteiro", titulo=r["titulo_youtube"]); comum.mudar_estado(cid, vid, "pronto_para_imagens")
        print("  registrado")
