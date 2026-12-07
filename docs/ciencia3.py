"""Wait, That's Real? · lote 3: gêmeos em inglês dos roteiros novos do Potinho (07/12).
Mesmas cenas na mesma ordem. Cenas do Gemini vêm do lote do Potinho; cenas de acervo (Wikimedia) o Da Vinci busca sozinho.
Só registra um vídeo quando o lote do Potinho já tem TODAS as cenas do Gemini (senão sairia só com acervo)."""
import sys, subprocess, tempfile, shutil
from pathlib import Path
sys.path.insert(0, "/home/claude/roteiros"); sys.path.insert(0, "/home/claude/potinho-estudio")
from escritorio import comum, davinci
import novos4

CTA = "Comment what surprised you, like, subscribe, and hit the bell so you never miss the next one."


def fim():
    return {"fala": CTA, "destaques": ["bell"], "cta": True, "imagem": "", "acervo": "", "fonte": "gemini", "som": ""}


ORIG = {x["vid"]: x for x in novos4.R}


def montar(origem, falas):
    """falas: lista (texto, [destaques]) na mesma ordem das cenas do roteiro em português."""
    pt = [c for c in ORIG[origem]["r"]["cenas"] if not c.get("cta")]
    assert len(pt) == len(falas), (origem, len(pt), len(falas))
    out = []
    for c, (f, d) in zip(pt, falas):
        out.append({"fala": f, "destaques": d, "imagem": c.get("imagem", ""), "acervo": c.get("acervo", ""),
                    "fonte": c.get("fonte", "gemini"), "som": c.get("som", "")})
    return out + [fim()]


R = []

R.append(dict(vid="20261207-the-con-man-who-sold-the-eiffel-tower", origem="20261207-o-homem-que-vendeu-a-torre-eiffel",
 pauta={"tema": "Victor Lustig sells the Eiffel Tower (1925)", "formato": "weird_history", "rotulo_pote": "PARIS 1925"},
 r={"titulo_youtube": "The Con Man Who Sold the Eiffel Tower #shorts",
  "descricao": "In 1925, con artist Victor Lustig posed as a French government official and 'sold' the Eiffel Tower for scrap to dealer André Poisson, who was too embarrassed to go to the police.",
  "hashtags": ["#history", "#eiffeltower", "#paris", "#conman", "#didyouknow", "#weirdhistory"],
  "comentario": "Would you have fallen for it?",
  "trilha": "Playful 1920s heist jazz underscore with pizzicato strings and a sly clarinet",
  "formato": "weird_history", "tema": "Victor Lustig sells the Eiffel Tower (1925)",
  "cenas": montar("20261207-o-homem-que-vendeu-a-torre-eiffel", [
   ("A con man sold the Eiffel Tower.", ["Eiffel Tower"]),
   ("Paris, 1925. The tower was only meant to last 20 years, and upkeep was expensive.", ["20 years"]),
   ("Con artist Victor Lustig read about it in the newspaper and had an idea.", ["Victor Lustig"]),
   ("Posing as a government official, he invited scrap metal dealers to a meeting at a luxury hotel.", ["government official"]),
   ("He told them the tower would be torn down and sold for scrap. And that it was all top secret.", ["top secret"]),
   ("One dealer, André Poisson, took the bait. He paid for the tower and even slipped Lustig a bribe.", ["bribe"]),
   ("Lustig fled to Vienna. And Poisson was so embarrassed, he never went to the police.", ["embarrassed"]),
   ("Then, the story goes, Lustig came back to Paris to try the same scam again. This time the victim called the police, but he got away.", ["got away"])]),
  "fatos": ["In 1925 Victor Lustig posed as a senior official of France's Ministry of Posts and Telegraphs.",
   "The Eiffel Tower was built for the 1889 Exposition and was meant to stand for 20 years; maintenance was costly.",
   "Lustig met scrap dealers at the Hôtel de Crillon and said the tower would be sold for scrap, secretly.",
   "André Poisson paid for the tower and a bribe; Lustig fled to Vienna and Poisson did not report it.",
   "Accounts say Lustig returned to try again; that victim went to the police and Lustig escaped."],
  "fontes": ORIG["20261207-o-homem-que-vendeu-a-torre-eiffel"]["r"]["fontes"]}))

R.append(dict(vid="20261207-the-biggest-blast-before-the-atomic-bomb", origem="20261207-a-explosao-de-halifax-1917",
 pauta={"tema": "The Halifax Explosion, 1917", "formato": "forgotten_hero", "rotulo_pote": "HALIFAX 1917"},
 r={"titulo_youtube": "The Biggest Blast Before the Atomic Bomb #shorts",
  "descricao": "On December 6, 1917, the French ship Mont-Blanc, loaded with explosives, collided with the Imo in Halifax Harbour and exploded. Train dispatcher Vince Coleman stayed at his post to stop an incoming train.",
  "hashtags": ["#history", "#halifax", "#canada", "#ww1", "#didyouknow", "#hero"],
  "comentario": "Would you have stayed at the telegraph like Vince Coleman?",
  "trilha": "Somber cinematic orchestral underscore with low strings and piano, tension building to a powerful emotional finale",
  "formato": "forgotten_hero", "tema": "The Halifax Explosion, 1917",
  "cenas": montar("20261207-a-explosao-de-halifax-1917", [
   ("The biggest blast before the atomic bomb.", ["atomic bomb"]),
   ("Halifax, Canada. December 6, 1917, in the middle of World War One.", ["1917"]),
   ("The French ship Mont-Blanc, packed with explosives, collides with the Norwegian ship Imo.", ["Mont-Blanc"]),
   ("The Mont-Blanc catches fire. The crew abandons ship, and it drifts toward a pier in town.", ["drifts"]),
   ("At the train station, dispatcher Vince Coleman could have run. Instead he stayed at his telegraph and warned: hold the train.", ["Vince Coleman"]),
   ("Just after 9 in the morning, the ship explodes. Nearly 2,000 dead and about 9,000 injured.", ["2,000"]),
   ("A whole neighborhood was flattened. Part of the ship's anchor landed more than 2 miles away.", ["2 miles"]),
   ("Coleman died, but the train stopped in time. And every year, Nova Scotia still sends Boston a Christmas tree, to say thank you for its help.", ["Christmas tree"])]),
  "fatos": ["On December 6, 1917, SS Mont-Blanc, carrying explosives, collided with SS Imo in Halifax Harbour.",
   "Mont-Blanc caught fire, was abandoned and drifted to Pier 6.",
   "It exploded at about 9:05 am, the largest man-made explosion before atomic weapons.",
   "About 2,000 killed and 9,000 injured; the Richmond district was destroyed.",
   "Part of the anchor shaft landed over 3 km (about 2 miles) away.",
   "Dispatcher Vince Coleman stayed to warn an incoming train, which stopped; he was killed.",
   "Nova Scotia sends Boston a Christmas tree each year to thank it for its relief help."],
  "fontes": ORIG["20261207-a-explosao-de-halifax-1917"]["r"]["fontes"]}))

R.append(dict(vid="20261207-the-loudest-sound-in-recorded-history", origem="20261207-krakatoa-o-som-mais-alto-da-historia",
 pauta={"tema": "Krakatoa 1883, the loudest sound in recorded history", "formato": "science_shock", "rotulo_pote": "KRAKATOA 1883"},
 r={"titulo_youtube": "The Loudest Sound in Recorded History #shorts",
  "descricao": "On August 27, 1883, Krakatoa erupted in what is now Indonesia. The blast was heard about 3,000 miles away on Rodrigues Island, and its pressure wave circled the Earth more than three times.",
  "hashtags": ["#science", "#history", "#krakatoa", "#volcano", "#didyouknow", "#facts"],
  "comentario": "Can you imagine hearing a volcano 3,000 miles away?",
  "trilha": "Epic dark orchestral underscore with deep drums and rumbling bass, awe and dread",
  "formato": "science_shock", "tema": "Krakatoa 1883, the loudest sound in recorded history",
  "cenas": montar("20261207-krakatoa-o-som-mais-alto-da-historia", [
   ("This sound was heard 3,000 miles away.", ["3,000 miles"]),
   ("Indonesia, August 27, 1883. The volcano Krakatoa explodes.", ["Krakatoa"]),
   ("On Rodrigues Island, near Mauritius, people thought it was distant cannon fire.", ["cannon fire"]),
   ("Its pressure wave circled the Earth more than three times, picked up by barometers all over the world.", ["three times"]),
   ("More than two thirds of the island simply vanished into the sea.", ["vanished"]),
   ("Tsunamis wiped out hundreds of coastal villages. More than 36,000 people died.", ["36,000"]),
   ("The ash turned sunsets red around the world, and the planet cooled for years.", ["sunsets red"]),
   ("And in 1927, a new volcano rose in the same spot: Anak Krakatau, the child of Krakatoa. It's still active.", ["child of Krakatoa"])]),
  "fatos": ["Krakatoa's main eruption was on August 27, 1883, in the Sunda Strait (Indonesia).",
   "It was heard on Rodrigues Island near Mauritius, about 4,800 km (3,000 miles) away, mistaken for cannon fire.",
   "The pressure wave circled the globe more than three times, recorded by barographs.",
   "More than 70% of the island was destroyed.",
   "At least 36,417 deaths, mostly from tsunamis.",
   "Volcanic aerosols produced vivid red sunsets worldwide and lowered global temperatures.",
   "Anak Krakatau emerged in 1927 and remains active."],
  "fontes": ORIG["20261207-krakatoa-o-som-mais-alto-da-historia"]["r"]["fontes"]}))

R.append(dict(vid="20261207-the-king-who-crashed-the-price-of-gold", origem="20261207-mansa-musa-o-rei-que-derrubou-o-ouro",
 pauta={"tema": "Mansa Musa crashes the price of gold in Cairo (1324)", "formato": "weird_history", "rotulo_pote": "MALI 1324"},
 r={"titulo_youtube": "The King Who Crashed the Price of Gold #shorts",
  "descricao": "In 1324, Mansa Musa of the Mali Empire passed through Cairo on his pilgrimage to Mecca and handed out so much gold that its value fell in Egypt for years, according to the historian al-Umari.",
  "hashtags": ["#history", "#mansamusa", "#mali", "#africa", "#gold", "#didyouknow"],
  "comentario": "What would you do with that much gold?",
  "trilha": "Majestic West African inspired orchestral underscore with kora, warm percussion and strings",
  "formato": "weird_history", "tema": "Mansa Musa crashes the price of gold in Cairo (1324)",
  "cenas": montar("20261207-mansa-musa-o-rei-que-derrubou-o-ouro", [
   ("This king crashed the price of gold.", ["price of gold"]),
   ("Mansa Musa ruled the Mali Empire in the 1300s, a land full of gold.", ["Mansa Musa"]),
   ("In 1324, he set out on a pilgrimage to Mecca with a huge caravan loaded with gold.", ["1324"]),
   ("Passing through Cairo, according to the historian al-Umari, he left no court official without a gift of gold.", ["gift of gold"]),
   ("With so much gold pouring in, it lost value in Egypt, and it was still cheap more than ten years later.", ["ten years later"]),
   ("On his way home, he brought back an architect and built the great Djinguereber Mosque in Timbuktu.", ["Timbuktu"]),
   ("And decades later, a European map from 1375 showed him on a throne, holding a gold nugget.", ["gold nugget"])]),
  "fatos": ["Mansa Musa ruled the Mali Empire in the 14th century, a gold-rich region.",
   "In 1324 he made the pilgrimage to Mecca with a large retinue and much gold, passing through Cairo.",
   "Al-Umari wrote that he left no emir or court official without a gift of gold.",
   "Gold lost value in Egypt and was still depressed when al-Umari wrote about 12 years later.",
   "He brought an architect back and the Djinguereber Mosque in Timbuktu is attributed to his reign.",
   "The 1375 Catalan Atlas depicts him enthroned holding a gold nugget."],
  "fontes": ORIG["20261207-mansa-musa-o-rei-que-derrubou-o-ouro"]["r"]["fontes"]}))

R.append(dict(vid="20261207-the-theft-that-made-the-mona-lisa-famous", origem="20261207-o-roubo-da-mona-lisa-1911",
 pauta={"tema": "The 1911 theft of the Mona Lisa", "formato": "weird_history", "rotulo_pote": "LOUVRE 1911"},
 r={"titulo_youtube": "The Theft That Made the Mona Lisa Famous #shorts",
  "descricao": "On August 21, 1911, former Louvre worker Vincenzo Peruggia walked out with the Mona Lisa under his clothes. It stayed hidden for over two years, and the theft turned it into the most famous painting in the world.",
  "hashtags": ["#history", "#monalisa", "#louvre", "#heist", "#art", "#didyouknow"],
  "comentario": "Did you know the Mona Lisa was once stolen?",
  "trilha": "Suspenseful early 20th-century heist underscore with pizzicato strings and a ticking clock feel",
  "formato": "weird_history", "tema": "The 1911 theft of the Mona Lisa",
  "cenas": montar("20261207-o-roubo-da-mona-lisa-1911", [
   ("The Mona Lisa got famous by being stolen.", ["stolen"]),
   ("Paris, August 21, 1911. A Monday, the day the Louvre was closed.", ["Monday"]),
   ("A former employee, Italian Vincenzo Peruggia, blends in wearing the white smock of museum workers.", ["Vincenzo Peruggia"]),
   ("He lifts the painting off the wall, leaves the frame in a stairwell, and walks out with it under his clothes.", ["under his clothes"], ),
   ("Nobody notices until the next day.", ["next day"]),
   ("The museum shuts for a week. When it reopens, crowds line up just to stare at the empty spot on the wall.", ["empty spot"]),
   ("The painting spends more than two years hidden in a trunk in Peruggia's room.", ["two years"]),
   ("In 1913, he tries to sell it to an art dealer in Florence, who calls the police. And the Mona Lisa returns to the Louvre more famous than ever.", ["more famous than ever"])]),
  "fatos": ["The Mona Lisa was stolen on Monday, August 21, 1911, when the Louvre was closed.",
   "Thief Vincenzo Peruggia, an Italian who had worked at the Louvre, wore a white worker's smock.",
   "He removed the painting, left the frame in a stairwell and left with it hidden under his clothing.",
   "The theft was noticed the next day; the Louvre closed for a week and crowds came to see the empty space.",
   "He kept it in a trunk in his Paris room for over two years.",
   "In 1913 he tried to sell it to Florence dealer Alfredo Geri, who alerted police; it returned to the Louvre."],
  "fontes": ORIG["20261207-o-roubo-da-mona-lisa-1911"]["r"]["fontes"]}))

R.append(dict(vid="20261207-when-one-tulip-cost-more-than-a-house", origem="20261207-tulipomania-a-febre-das-tulipas-1637",
 pauta={"tema": "Tulip mania, 1637", "formato": "weird_history", "rotulo_pote": "TULIPS 1637"},
 r={"titulo_youtube": "When One Tulip Cost More Than a House #shorts",
  "descricao": "In the winter of 1636 to 1637, Dutch tulip bulbs sold for fortunes. A single Semper Augustus bulb was priced at 10,000 guilders, the cost of a canal house in Amsterdam. Then, in February 1637, buyers vanished.",
  "hashtags": ["#history", "#tulipmania", "#economics", "#bubble", "#didyouknow", "#money"],
  "comentario": "What's today's tulip mania?",
  "trilha": "Elegant baroque harpsichord and strings underscore that slowly turns tense and collapses",
  "formato": "weird_history", "tema": "Tulip mania, 1637",
  "cenas": montar("20261207-tulipomania-a-febre-das-tulipas-1637", [
   ("One flower once cost more than a house.", ["more than a house"]),
   ("Holland, the 1630s. Tulips, brought from the Ottoman Empire, become the ultimate luxury.", ["ultimate luxury"]),
   ("The most prized ones had flame-like stripes. Today we know they were caused by a virus.", ["virus"]),
   ("The star was the Semper Augustus. Just before the crash, sellers asked 10,000 guilders for a single bulb.", ["10,000 guilders"]),
   ("That was the price of a mansion on an Amsterdam canal.", ["mansion"]),
   ("In the winter of 1636 to 1637, ordinary people traded bulb contracts in taverns without ever seeing a flower.", ["taverns"]),
   ("In February 1637, at an auction in Haarlem, the buyers simply didn't show up. And prices collapsed.", ["collapsed"]),
   ("The twist? Historians say the damage was smaller than the legend. But tulip mania still means bubble today.", ["bubble"])]),
  "fatos": ["Tulip mania peaked in the winter of 1636-1637 in the Dutch Republic.",
   "Tulips reached Europe from the Ottoman Empire.",
   "Striped ('broken') tulips were caused by a virus.",
   "The Semper Augustus was the most expensive; shortly before the collapse 10,000 guilders was asked for a bulb, the price of an Amsterdam canal house.",
   "Bulb contracts were traded in taverns.",
   "In February 1637 buyers failed to appear at a Haarlem auction and prices collapsed.",
   "Modern historians argue the economic damage was smaller than the legend."],
  "fontes": ORIG["20261207-tulipomania-a-febre-das-tulipas-1637"]["r"]["fontes"]}))


def lote_potinho(origem):
    """Baixa o lote do Potinho; devolve a pasta, ou None se não existir."""
    if f"lote/{origem}" not in davinci.lotes_no_github():
        return None
    src = Path(tempfile.mkdtemp())
    subprocess.run(["git", "fetch", "-q", "--depth", "1", "origin", f"refs/heads/lote/{origem}"], check=True,
                   cwd="/home/claude/potinho-estudio")
    subprocess.run(f"git archive FETCH_HEAD | tar -x -C {src}", shell=True, check=True, cwd="/home/claude/potinho-estudio")
    return src


if __name__ == "__main__":
    cid = "ciencia"
    so = [a for a in sys.argv[1:] if not a.startswith("--")]
    for x in R:
        vid, r = x["vid"], x["r"]
        assert len(r["titulo_youtube"]) <= 100 and "#shorts" in r["titulo_youtube"]
        for c in r["cenas"]:
            for d in c["destaques"]:
                assert d.lower() in c["fala"].lower(), (vid, d)
        gancho = len(r["cenas"][0]["fala"].split())
        pal = sum(len(c["fala"].split()) for c in r["cenas"])
        print(vid, pal, "palavras", len(r["cenas"]) - 1, "cenas, gancho", gancho)
        assert gancho <= 8, vid
        if "--gravar" not in sys.argv or (so and not any(s in vid for s in so)):
            continue
        if comum.pasta(cid, vid).joinpath("roteiro.json").exists():
            print("  já registrado"); continue
        precisa = [f"c{i:02d}" for i, c in enumerate(r["cenas"][:-1], 1) if c["fonte"] != "acervo"]
        src = lote_potinho(x["origem"])
        tem = sorted(p.stem for p in src.glob("c*.jpg")) if src else []
        if not src or not set(precisa) <= set(tem):
            print("  lote do Potinho incompleto, falta", sorted(set(precisa) - set(tem))); continue
        p = dict(x["pauta"], id=vid); comum.gravar_json(comum.pasta(cid, vid) / "pauta.json", p)
        h = comum.ler_json(comum.FILA / cid / "_historico.json", []); h.append({"id": vid, "tema": p["tema"], "formato": p["formato"], "quando": comum.agora()})
        comum.gravar_json(comum.FILA / cid / "_historico.json", h)
        comum.mudar_estado(cid, vid, "pauta", tema=p["tema"], formato=p["formato"])
        comum.gravar_json(comum.pasta(cid, vid) / "roteiro.json", r)
        comum.gravar_json(comum.pasta(cid, vid) / "checagem.json", {"aprovado": True, "problemas": [], "fontes": r["fontes"], "checado_por": "chat (mesmos fatos do roteiro do Potinho, fontes conferidas na web)"})
        comum.mudar_estado(cid, vid, "roteiro", titulo=r["titulo_youtube"])
        arqs = [str(src / f"{k}.jpg") for k in precisa]
        shutil.copy(src / "c01.jpg", src / "pote.jpg")
        ok = davinci.guardar_no_lote(vid, *arqs, str(src / "pote.jpg"))
        sha = davinci.lotes_no_github()[f"lote/{vid}"]
        conf = comum.ler_json(davinci.CONFERIDOS, {})
        conf[vid] = {"commit": sha, "por": "chat (Claude; mesmas imagens já conferidas no lote do Potinho)", "quando": comum.agora()}
        comum.gravar_json(davinci.CONFERIDOS, conf)
        comum.mudar_estado(cid, vid, "pronto_para_imagens")
        print("  registrado; lote", ok, sha[:8])
