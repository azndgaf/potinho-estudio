"""Wait, That's Real? · lote 5: originais em inglês (07/12, tarde). Mesma mecânica do ciencia4 (imagens do Gemini direto pro vídeo em inglês).
Conversas no Gemini: "O Sínodo Macabro", "Risada na Aula", "O Ano Sem Verão", e a do Phineas Gage."""
import sys
sys.path.insert(0, "/home/claude/roteiros")
import ciencia4 as base
from ciencia4 import g, a, fim

R = []

R.append(dict(vid="20261208-the-pope-who-put-a-corpse-on-trial",
 pauta={"tema": "The Cadaver Synod of 897", "formato": "weird_history", "rotulo_pote": "ROME 897"},
 r={"titulo_youtube": "The Pope Who Put a Dead Pope on Trial #shorts",
  "descricao": "In January 897, Pope Stephen VI had the corpse of his predecessor Formosus dug up, dressed in papal robes and put on trial. It became known as the Cadaver Synod.",
  "hashtags": ["#history", "#medieval", "#rome", "#weirdhistory", "#didyouknow", "#popes"],
  "comentario": "Strangest trial in history?",
  "trilha": "Dark medieval choral underscore with low organ drones and slow tension",
  "formato": "weird_history", "tema": "The Cadaver Synod of 897",
  "cenas": [
   g("A pope once put a corpse on trial.", ["corpse on trial"], 1, "Interior escuro de basílica medieval em Roma em 897, clérigos assustados olhando para uma figura imóvel em vestes papais num trono, rosto na sombra"),
   a("Rome, January 897. Pope Stephen VI has his predecessor, Formosus, dug up. He had been dead for months.", ["dug up"], "Pope Formosus and Stephen VI Laurens", "painting of the Cadaver Synod by Jean-Paul Laurens"),
   g("His enemies want everything Formosus did as pope declared void. So the body goes to court.", ["goes to court"], 2, "Roma medieval à noite, homens com tochas carregando um caixão de madeira para dentro de uma basílica"),
   g("They dress the corpse in papal robes and prop it up on a throne. A deacon is appointed to answer for the dead man.", ["deacon"], 3, "Uma figura imóvel em vestes papais sentada num trono vista de costas e na penumbra, um jovem diácono em pé ao lado, velas"),
   g("Stephen shouts accusations at it. The corpse, of course, stays silent.", ["stays silent"], 4, "Um papa medieval furioso apontando e gritando num salão iluminado por velas, clérigos constrangidos ao redor"),
   g("The verdict: guilty. They strip his robes, cut off the three fingers he used for blessings, and later throw the body into the Tiber.", ["three fingers"], 5, "Vestes papais rasgadas e uma mitra jogadas no chão de pedra de uma basílica medieval, luz de velas"),
   g("But the body is pulled from the river, and rumors spread that it's working miracles. Rome turns against Stephen.", ["miracles"], 6, "Rio Tibre ao amanhecer com névoa, um monge na margem olhando a água, Roma medieval ao fundo"),
   a("Months later, Stephen the Sixth is thrown in prison and strangled.", ["strangled"], "Pope Stephen VI", "portrait of Pope Stephen VI"),
   fim()],
  "fatos": ["In January 897 Pope Stephen VI had the corpse of Pope Formosus exhumed and tried (the Cadaver Synod).",
   "The corpse was dressed in papal vestments and propped on a throne; a deacon answered for it.",
   "Formosus was found guilty; his vestments were stripped, the three blessing fingers of his right hand cut off, and the body later thrown into the Tiber.",
   "The body was retrieved; rumors of miracles spread; Stephen VI was deposed, imprisoned and strangled in mid-897."],
  "fontes": ["https://en.wikipedia.org/wiki/Cadaver_Synod", "https://www.britannica.com/biography/Formosus",
   "https://www.nationalgeographic.com/history/history-magazine/article/vatican-dead-pope-on-trial",
   "https://daily.jstor.org/the-cadaver-synod-putting-a-dead-pope-on-trial/"]}))

R.append(dict(vid="20261208-the-laughter-epidemic-of-1962",
 pauta={"tema": "The Tanganyika laughter epidemic (1962)", "formato": "science_shock", "rotulo_pote": "1962"},
 r={"titulo_youtube": "The Laughter Epidemic That Closed Schools (1962) #shorts",
  "descricao": "In January 1962, three girls at a boarding school in Kashasha, Tanganyika (now Tanzania) started laughing and couldn't stop. It spread to about 1,000 people and around 14 schools closed. Doctors found no virus or toxin.",
  "hashtags": ["#science", "#history", "#psychology", "#didyouknow", "#tanzania", "#weirdhistory"],
  "comentario": "Have you ever had a laughing fit you couldn't stop?",
  "trilha": "Curious, slightly unsettling underscore with marimba and soft strings",
  "formato": "science_shock", "tema": "The Tanganyika laughter epidemic (1962)",
  "cenas": [
   g("In 1962, laughter spread like a virus.", ["like a virus"], 1, "Uma professora africana adulta, preocupada, em pé numa sala de aula de um internato missionário na Tanzânia rural em 1962, carteiras de madeira vazias, quadro-negro, luz entrando pela janela"),
   g("Tanganyika, January 1962, weeks after independence. At a girls' boarding school in Kashasha, three students start laughing, and can't stop.", ["can't stop"], 2, "Prédio simples de tijolos de um internato missionário com telhado de zinco perto do Lago Vitória em 1962, pátio de terra vermelha vazio, bananeiras, o lago ao fundo, céu nublado"),
   g("It spreads to 95 of the school's 159 girls. The fits last for hours, mixed with crying and restlessness.", ["95"], 3, "Dormitório vazio de um internato nos anos 1960, fileiras de camas de ferro desarrumadas, cortinas brancas balançando, luz forte entrando pela janela, sem pessoas"),
   a("In March, the school is forced to close and the girls are sent home.", ["close"], "Kashasha Tanzania", "Kashasha, Tanzania"),
   g("But the laughter goes home with them, into villages and other schools across the region.", ["goes home"], 4, "Trilha de terra vermelha entre bananeiras levando a uma pequena vila rural na Tanzânia em 1962, duas malas de couro antigas deixadas na beira da trilha, sem pessoas, fim de tarde"),
   g("In the end, about a thousand people are affected, and around 14 schools close.", ["14 schools"], 5, "Adultos de uma vila rural da Tanzânia em 1962 reunidos conversando, com expressões preocupadas, em frente a casas de barro com telhado de palha"),
   g("Doctors find no virus and no toxin. The best explanation is mass psychogenic illness: stress, spreading from person to person.", ["no virus"], 6, "Médico africano adulto dos anos 1960 de jaleco branco examinando amostras num microscópio numa clínica de campo simples na África Oriental, frascos de vidro na mesa"),
   fim()],
  "fatos": ["The outbreak began January 30, 1962 at a mission-run girls' boarding school in Kashasha, Tanganyika, starting with three girls.",
   "It affected 95 of the school's 159 pupils; the school closed on March 18, 1962.",
   "It spread to villages and other schools; about 1,000 people were affected and around 14 schools closed temporarily.",
   "No pathogen or toxin was found; it is considered mass psychogenic illness (mass hysteria)."],
  "fontes": ["https://en.wikipedia.org/wiki/Tanganyika_laughter_epidemic",
   "https://www.mentalfloss.com/history/strange-months-long-laughing-epidemic-1962-no-one-could-stop",
   "https://dash.harvard.edu/entities/publication/73120378-c9c1-6bd4-e053-0100007fdf3b"]}))

R.append(dict(vid="20261208-the-year-without-a-summer",
 pauta={"tema": "1816, the Year Without a Summer", "formato": "science_shock", "rotulo_pote": "1816"},
 r={"titulo_youtube": "The Year It Snowed in June (1816) #shorts",
  "descricao": "In 1816, snow fell in New England in June and crops failed across Europe and North America. The cause: Mount Tambora's 1815 eruption in Indonesia. That gloomy summer, Mary Shelley began writing Frankenstein.",
  "hashtags": ["#science", "#history", "#volcano", "#climate", "#frankenstein", "#didyouknow"],
  "comentario": "Did you know a volcano helped create Frankenstein?",
  "trilha": "Cold, atmospheric orchestral underscore with sparse piano and wind",
  "formato": "science_shock", "tema": "1816, the Year Without a Summer",
  "cenas": [
   g("In 1816, it snowed in June.", ["snowed in June"], 1, "Fazenda da Nova Inglaterra em junho de 1816 com milho verde coberto de neve, fazendeiro incrédulo"),
   a("The cause was on the other side of the planet. In April 1815, Mount Tambora in Indonesia erupted.", ["Mount Tambora"], "Mount Tambora caldera", "Mount Tambora caldera, Indonesia"),
   g("It was the largest eruption in recorded history, far bigger than Krakatoa.", ["largest eruption"], 2, "Erupção vulcânica colossal à noite numa ilha da Indonésia, coluna gigante de cinzas e lava"),
   g("Ash and sulfur rose into the stratosphere and spread around the globe, dimming the sun.", ["dimming the sun"], 3, "Sol pálido e avermelhado atrás de uma névoa cinzenta sobre uma aldeia europeia do início do século XIX"),
   g("In 1816, frost killed crops in New England and Europe. Harvests failed and food prices soared.", ["harvests failed"], 4, "Plantação de trigo congelada e destruída pela geada numa fazenda europeia em 1816, camponeses desolados sob chuva"),
   g("In Switzerland, the endless rain kept a group of writers indoors by Lake Geneva. So they held a contest to write ghost stories.", ["ghost stories"], 5, "Mansão à beira do Lago de Genebra numa noite de tempestade em 1816, janelas iluminadas por velas"),
   a("And 18-year-old Mary Shelley started writing Frankenstein.", ["Frankenstein"], "Frankenstein 1831 frontispiece", "frontispiece of the 1831 edition of Frankenstein"),
   a("So a volcano in Indonesia helped create one of the most famous monsters ever.", ["volcano"], "Frankenstein 1818 title page", "first edition of Frankenstein, 1818"),
   fim()],
  "fatos": ["Mount Tambora (Sumbawa, Indonesia) erupted in April 1815, the largest eruption in recorded history.",
   "Ash and sulfur aerosols spread through the stratosphere and lowered global temperatures.",
   "1816 became the Year Without a Summer: June snow in New England, frosts and failed harvests in North America and Europe.",
   "Cold, rainy weather kept Mary Shelley, Lord Byron and John Polidori indoors near Lake Geneva, where a ghost-story contest led to Frankenstein.",
   "Mary Shelley (born August 1797) was 18 in June 1816."],
  "fontes": ["https://scied.ucar.edu/learning-zone/how-climate-works/mount-tambora-and-year-without-summer",
   "https://www.aaas.org/year-without-summer", "https://en.wikipedia.org/wiki/Year_Without_a_Summer"]}))

R.append(dict(vid="20261208-the-man-who-survived-an-iron-rod-through-his-head",
 pauta={"tema": "Phineas Gage (1848)", "formato": "science_shock", "rotulo_pote": "VERMONT 1848"},
 r={"titulo_youtube": "He Survived an Iron Rod Through His Skull (1848) #shorts",
  "descricao": "On September 13, 1848, near Cavendish, Vermont, railroad foreman Phineas Gage survived a 13-pound tamping iron blasting through his head. His changed personality helped scientists link the frontal lobes to behavior.",
  "hashtags": ["#science", "#history", "#brain", "#neuroscience", "#didyouknow", "#phineasgage"],
  "comentario": "How did he survive this?",
  "trilha": "Tense, curious orchestral underscore with a heartbeat-like pulse",
  "formato": "science_shock", "tema": "Phineas Gage (1848)",
  "cenas": [
   g("He survived an iron rod through his skull.", ["iron rod"], 1, "Operários de ferrovia de 1848 explodindo rochas nas colinas de Vermont, poeira e fumaça"),
   g("Vermont, September 13, 1848. Railroad foreman Phineas Gage is packing gunpowder into a rock with an iron rod.", ["Phineas Gage"], 2, "Capataz de ferrovia dos anos 1840 socando pólvora num buraco de rocha com uma longa barra de ferro"),
   g("A spark sets off the charge. The rod, over three feet long and 13 pounds, shoots through his cheek and out the top of his head.", ["13 pounds"], 3, "Explosão de pólvora num canteiro de pedra em 1848, clarão e poeira, operários se protegendo, sem sangue"),
   g("It lands about 80 feet away. And Gage is still conscious. Within minutes, he's talking.", ["still conscious"], 4, "Uma longa barra de ferro caída na grama ao longe, operários de 1848 olhando atônitos"),
   g("He rides into town sitting up in a cart, where Dr. John Harlow treats him.", ["sitting up"], 5, "Carroça de 1840 numa estrada de terra chegando a uma vila de Vermont, homem sentado ereto com a cabeça enfaixada"),
   a("He recovers, but friends say he's no longer the same man. His personality has changed.", ["no longer"], "Phineas Gage portrait", "cabinet card portrait of Phineas Gage holding the tamping iron"),
   a("His case helped scientists link the frontal lobes to personality. His skull and the rod are still kept at Harvard.", ["Harvard"], "Phineas Gage skull Warren Anatomical Museum", "skull of Phineas Gage"),
   fim()],
  "fatos": ["On September 13, 1848, near Cavendish, Vermont, railroad foreman Phineas Gage was tamping blasting powder with an iron rod.",
   "A spark ignited the charge; the rod (3 ft 7 in, about 13 1/4 lb, 1 1/4 in diameter) entered his left cheek and exited the top of his skull.",
   "It landed about 80 feet away; Gage spoke within minutes and rode upright in a cart to town, treated by Dr. John Harlow.",
   "His personality reportedly changed ('no longer Gage'); the case informed understanding of the frontal lobes.",
   "His skull and tamping iron are at Harvard's Warren Anatomical Museum."],
  "fontes": ["https://en.wikipedia.org/wiki/Phineas_Gage", "https://www.npr.org/sections/health-shots/2017/05/21/528966102/why-brain-scientists-are-still-obsessed-with-the-curious-case-of-phineas-gage",
   "https://uakron.edu/gage/story.dot", "https://news.harvard.edu/gazette/story/2015/10/lessons-of-the-brain-the-phineas-gage-story"]}))

if __name__ == "__main__":
    base.R = R
    sys.argv = [sys.argv[0]] + sys.argv[1:]
    exec(open("/home/claude/roteiros/ciencia4.py").read().split('if __name__ == "__main__":')[1].replace("\n    ", "\n"), {**base.__dict__, "R": R, "__name__": "x"})
