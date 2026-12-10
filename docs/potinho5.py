"""Um Potinho de Curiosidades · lote 5 (10/12/2026): 5 Shorts com temas conferidos contra TODOS os canais (chave_tema).
Com as vinhetas novas o narrador já fala "Um Potinho de Curiosidades. Episódio de hoje: <episodio>." antes da cena 1,
e a imagem que aparece depois da nuvem é a "pote" do lote: aqui é a imagem 1 da conversa (a mesma do gancho).
Pessoas reais (Onoda, Yamaguchi) nunca de rosto: silhueta, de costas ou só objetos. Foto histórica pública via acervo."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")
from escritorio import comum, davinci

CTA = "Comenta o que você achou, curte, se inscreve e ativa o sininho pra abrir o próximo potinho."
SUF = ". Imagem vertical 9:16, fotográfica, cinematográfica e realista. Sem nenhum texto na imagem."


def g(fala, dest, n, pedido, som=""):
    return {"fala": fala, "destaques": dest, "imagem": pedido + SUF, "acervo": "", "fonte": "gemini", "som": som, "gemini": n}


def a(fala, dest, busca, descricao, som=""):
    return {"fala": fala, "destaques": dest, "imagem": descricao, "acervo": busca, "fonte": "acervo", "som": som}


def fim(cta=None, palavra=None):
    return {"fala": cta or CTA, "destaques": [palavra] if palavra else ["próximo potinho"], "cta": True, "imagem": "", "acervo": "", "fonte": "gemini", "som": ""}


def nomes_lote(r):
    return ",".join(f"c{i:02d}:{c['gemini']}" for i, c in enumerate(r["cenas"][:-1], 1) if c["fonte"] == "gemini")


VOZ = "Voz masculina grave e envolvente, com ritmo de quem conta uma história curiosa para um amigo."
R = []

R.append(dict(vid="20261210-o-soldado-que-lutou-29-anos-depois-da-guerra",
 pauta={"tema": "Hiroo Onoda, o soldado japonês que lutou 29 anos depois da guerra", "formato": "personagem_esquecido",
        "rotulo_pote": "LUBANG 1974", "epoca_local": "Ilha de Lubang, Filipinas, 1944-1974"},
 r={"titulo_youtube": "Ele lutou 29 ANOS numa guerra que já tinha acabado", "titulo_tela": "LUTOU 29 ANOS SEM SABER",
  "descricao": "Hiroo Onoda chegou à ilha de Lubang, nas Filipinas, em dezembro de 1944 com uma ordem: não se render. A Segunda Guerra acabou em 1945, mas ele só largou as armas em março de 1974, quando o seu antigo comandante, o major Yoshimi Taniguchi, foi até a ilha e leu a ordem de cessar fogo.",
  "hashtags": ["#historia", "#segundaguerra", "#curiosidades", "#japao", "#onoda", "#historiamundial"],
  "comentario": "Você teria acreditado nos panfletos ou ficaria na selva também?",
  "rotulo_pote": "LUBANG 1974", "episodio": "O soldado que não sabia que a guerra tinha acabado",
  "trilha": "Tense jungle documentary underscore with low taiko drums and a lonely bamboo flute",
  "voz": VOZ, "formato": "personagem_esquecido", "tema": "Hiroo Onoda, o soldado japonês que lutou 29 anos depois da guerra",
  "chave_tema": "hiroo onoda japanese holdout lubang 1974",
  "cenas": [
   g("Ele lutou numa guerra que já tinha acabado.", ["já tinha acabado"], 1, "Silhueta de costas de um soldado japonês da Segunda Guerra com uniforme gasto e rifle, parado no meio de uma selva densa nas Filipinas, névoa e raios de sol entre as árvores, rosto não visível"),
   g("Dezembro de 1944. O tenente Hiroo Onoda chega à ilha de Lubang, nas Filipinas, com uma ordem: não se render, nunca.", ["não se render"], 2, "Praia de uma ilha tropical das Filipinas em 1944 vista de longe, mar calmo, montanhas cobertas de selva ao fundo, céu nublado dramático, sem pessoas"),
   g("A guerra acaba em 1945. Panfletos são jogados na selva avisando. Ele acha que é truque do inimigo e continua escondido.", ["truque do inimigo"], 3, "Panfletos de papel antigos espalhados no chão de uma selva úmida, folhas e lama, luz filtrada entre as copas, nenhum texto legível"),
   g("Os anos passam. Os companheiros dele se rendem ou morrem. E Onoda segue sozinho na selva, limpando o rifle e esperando ordens.", ["sozinho"], 4, "Acampamento improvisado e escondido na selva, um rifle antigo encostado numa árvore, um uniforme militar remendado secando num galho, chuva fina, sem pessoas"),
   g("Em 1974, um jovem aventureiro japonês o encontra. Mesmo assim, ele só aceita sair com uma ordem do próprio comandante.", ["próprio comandante"], 5, "Duas silhuetas de costas frente a frente numa clareira da selva ao entardecer, uma de uniforme militar antigo, outra de mochila de viajante dos anos 70, rostos não visíveis"),
   a("Então o seu antigo major, que já trabalhava vendendo livros, voa até a ilha e lê a ordem. Em março de 1974, quase 29 anos depois do fim da guerra, Onoda finalmente se rende.", ["vendendo livros"], "Lubang Island Philippines", "Lubang Island, Philippines"),
   fim("Comenta SELVA se você também ia desconfiar dos panfletos.", "SELVA")],
  "fatos": ["Onoda foi enviado a Lubang em dezembro de 1944 e recebeu ordens de não se render.",
   "Ele considerou os panfletos e avisos sobre o fim da guerra como truque do inimigo.",
   "Os companheiros: um se rendeu em 1950 e dois morreram, em 1954 e 1972.",
   "Em fevereiro de 1974 o japonês Norio Suzuki o encontrou; Onoda exigiu ordem do comandante.",
   "O major Yoshimi Taniguchi, que tinha virado livreiro, foi a Lubang e o dispensou em 9 de março de 1974; a rendição formal foi em 10 de março."],
  "fontes": ["https://en.wikipedia.org/wiki/Hiroo_Onoda", "https://www.nippon.com/en/japan-topics/today03120/",
   "https://news.usni.org/2014/01/17/japanese-soldier-surrendered-29-years-world-war-ii-dies-91"]}))

R.append(dict(vid="20261210-o-homem-que-sobreviveu-as-duas-bombas-atomicas",
 pauta={"tema": "Tsutomu Yamaguchi, o homem que sobreviveu a Hiroshima e Nagasaki", "formato": "personagem_esquecido",
        "rotulo_pote": "1945", "epoca_local": "Hiroshima e Nagasaki, agosto de 1945"},
 r={"titulo_youtube": "Ele sobreviveu às DUAS bombas atômicas", "titulo_tela": "SOBREVIVEU ÀS DUAS BOMBAS",
  "descricao": "Tsutomu Yamaguchi, engenheiro da Mitsubishi, estava em Hiroshima a trabalho em 6 de agosto de 1945. Voltou para casa, em Nagasaki, e três dias depois sobreviveu à segunda bomba. Em 2009 o Japão o reconheceu oficialmente como sobrevivente das duas. Ele viveu até os 93 anos e passou a defender o fim das armas nucleares.",
  "hashtags": ["#historia", "#segundaguerra", "#curiosidades", "#japao", "#hiroshima", "#historiamundial"],
  "comentario": "Você já conhecia a história do Yamaguchi?",
  "rotulo_pote": "1945", "episodio": "O homem que sobreviveu duas vezes",
  "trilha": "Somber, restrained documentary underscore with soft piano and low strings, respectful tone",
  "voz": VOZ, "formato": "personagem_esquecido", "tema": "Tsutomu Yamaguchi, o homem que sobreviveu a Hiroshima e Nagasaki",
  "chave_tema": "tsutomu yamaguchi hiroshima nagasaki survivor 1945",
  "cenas": [
   g("Ele sobreviveu a duas bombas atômicas.", ["duas bombas"], 1, "Silhueta de costas de um homem japonês de terno e chapéu dos anos 1940 parado numa estação de trem vazia ao amanhecer, mala de couro na mão, luz dourada difusa, rosto não visível"),
   g("Agosto de 1945. Tsutomu Yamaguchi, engenheiro de navios, está em Hiroshima a trabalho. É o último dia da viagem.", ["Hiroshima"], 2, "Prancheta de desenho técnico antiga com plantas de navio, régua T e lápis, num escritório japonês dos anos 1940, luz suave da manhã pela janela, sem pessoas"),
   a("Às oito e quinze da manhã, a bomba explode a uns três quilômetros dele. Ele fica com queimaduras e os tímpanos estourados, mas sobrevive.", ["oito e quinze"], "Hiroshima atomic bomb cloud 1945", "mushroom cloud over Hiroshima, August 6, 1945"),
   g("No dia seguinte, enfaixado, ele pega o trem de volta pra casa. E a casa dele fica em Nagasaki.", ["Nagasaki"], 3, "Trem a vapor japonês dos anos 1940 atravessando o campo ao entardecer, fumaça no ar, vista de longe, clima melancólico"),
   g("Três dias depois, ele está no escritório contando ao chefe sobre a bomba de Hiroshima, quando a sala fica toda branca. Era a segunda bomba.", ["segunda bomba"], 4, "Janela de um escritório japonês dos anos 1940 tomada por um clarão branco intenso, papéis voando no ar, mesa de madeira, sem pessoas, sem ferimentos"),
   g("Ele sobrevive de novo. Em 2009, o Japão o reconhece oficialmente como sobrevivente das duas bombas. Ele viveu até os 93 anos e passou a lutar contra as armas nucleares.", ["93 anos"], 5, "Grou de papel branco de origami sobre uma mesa de madeira perto de uma janela, luz suave do fim da tarde, clima de paz e memória, sem pessoas"),
   fim("Se você não conhecia essa história, comenta DUAS.", "DUAS")],
  "fatos": ["Yamaguchi, engenheiro naval da Mitsubishi Heavy Industries, estava em Hiroshima a trabalho em 6/8/1945 (último dia de uma viagem de três meses).",
   "A bomba explodiu às 8h15, a cerca de 3 km dele; teve queimaduras e tímpanos rompidos.",
   "Voltou a Nagasaki no dia seguinte e, em 9/8/1945, contava ao chefe sobre Hiroshima quando a segunda bomba explodiu.",
   "Em 24 de março de 2009 foi oficialmente reconhecido como sobrevivente das duas bombas; morreu em 2010, aos 93 anos, e se tornou ativista contra armas nucleares."],
  "fontes": ["https://en.wikipedia.org/wiki/Tsutomu_Yamaguchi", "https://www.history.com/articles/the-man-who-survived-two-atomic-bombs",
   "https://www.npr.org/2010/01/09/122394498/survivor-of-two-atom-bombings-dies"]}))

R.append(dict(vid="20261210-o-cavalo-que-sabia-fazer-contas",
 pauta={"tema": "Hans Esperto, o cavalo que parecia saber matemática", "formato": "misterio",
        "rotulo_pote": "BERLIM 1904", "epoca_local": "Berlim, 1904-1907"},
 r={"titulo_youtube": "O cavalo que \"sabia\" MATEMÁTICA", "titulo_tela": "O CAVALO QUE SABIA CONTAR",
  "descricao": "Em Berlim, no começo do século XX, o cavalo Hans respondia contas batendo o casco no chão e virou sensação. Uma comissão não achou truque. Em 1907, o psicólogo Oskar Pfungst descobriu o segredo: Hans lia, sem ninguém perceber, os sinais do corpo de quem fazia a pergunta. Isso hoje se chama efeito Hans Esperto.",
  "hashtags": ["#curiosidades", "#historia", "#psicologia", "#cavalo", "#ciencia", "#voceSabia"],
  "comentario": "Você acha que o seu pet também lê os seus sinais?",
  "rotulo_pote": "BERLIM 1904", "episodio": "O cavalo que sabia fazer contas",
  "trilha": "Playful early 1900s German music-box and pizzicato strings underscore with a mysterious twist",
  "voz": VOZ, "formato": "misterio", "tema": "Hans Esperto, o cavalo que parecia saber matemática",
  "chave_tema": "clever hans horse counting berlin pfungst 1907",
  "cenas": [
   g("Esse cavalo resolvia contas de matemática.", ["contas"], 1, "Cavalo trotador escuro num pátio de pedra em Berlim no início do século XX, um quadro-negro de giz ao lado com rabiscos ilegíveis, plateia de chapéus ao fundo desfocada, luz de fim de tarde"),
   a("Berlim, começo do século vinte. O cavalo Hans responde contas batendo o casco no chão, uma batida pra cada número.", ["batendo o casco"], "Clever Hans", "Clever Hans the horse with Wilhelm von Osten, Berlin"),
   g("Quanto é dois mais três? Cinco batidas. Ele parecia acertar até frações e datas. Virou sensação na Alemanha.", ["sensação"], 2, "Close do casco de um cavalo batendo no chão de pedra de um pátio antigo, poeira levantando, luz dourada, sem pessoas"),
   g("Uma comissão de especialistas investigou e não achou nenhum truque. O dono, um professor de matemática, nem cobrava pra mostrar.", ["nenhum truque"], 3, "Grupo de homens de terno e chapéu-coco do início do século XX observando um cavalo num pátio, vistos de costas, cadernos nas mãos, rostos não visíveis"),
   g("Até que o psicólogo Oskar Pfungst testou o cavalo com antolhos, e com perguntas que quem perguntava não sabia a resposta. Hans errava tudo.", ["errava tudo"], 4, "Cavalo com grandes antolhos de couro num pátio antigo, expressão confusa, luz suave, fundo desfocado"),
   g("O segredo: quando o número certo chegava, a pessoa relaxava sem perceber, e Hans parava. Ele não sabia contar. Ele sabia ler gente. Até hoje isso se chama efeito Hans Esperto.", ["ler gente"], 5, "Close do olho grande e atento de um cavalo refletindo a silhueta de uma pessoa, luz dramática, profundidade de campo rasa"),
   fim("Comenta CAVALO se o seu pet também lê você.", "CAVALO")],
  "fatos": ["Hans era um cavalo de Wilhelm von Osten, professor de matemática, exibido em Berlim no início do século XX; respondia batendo o casco.",
   "Uma comissão concluiu em setembro de 1904 que não havia truque; von Osten não cobrava pelas exibições.",
   "Em 1907, Oskar Pfungst mostrou que Hans errava quando não via o questionador (antolhos) ou quando o questionador não sabia a resposta.",
   "Hans reagia a sinais involuntários de quem perguntava; o fenômeno é chamado de efeito Hans Esperto (Clever Hans effect)."],
  "fontes": ["https://en.wikipedia.org/wiki/Clever_Hans", "https://www.britannica.com/topic/Clever-Hans",
   "https://www.gutenberg.org/ebooks/33936"]}))

R.append(dict(vid="20261210-a-ilha-das-cobras-de-sao-paulo",
 pauta={"tema": "Queimada Grande, a ilha das cobras do litoral de São Paulo", "formato": "lugar_proibido",
        "rotulo_pote": "QUEIMADA GRANDE", "epoca_local": "Litoral sul de São Paulo"},
 r={"titulo_youtube": "A ilha do Brasil onde é PROIBIDO pisar", "titulo_tela": "A ILHA PROIBIDA DO BRASIL",
  "descricao": "A Ilha da Queimada Grande fica a uns 35 km do litoral sul de São Paulo, entre Itanhaém e Peruíbe. É o único lugar do mundo onde vive a jararaca-ilhoa, uma serpente criticamente ameaçada. O desembarque é proibido para visitantes e só pesquisadores autorizados pelo ICMBio podem entrar.",
  "hashtags": ["#curiosidades", "#brasil", "#ilhadascobras", "#natureza", "#saopaulo", "#voceSabia"],
  "comentario": "Você teria coragem de ir com os pesquisadores?",
  "rotulo_pote": "QUEIMADA GRANDE", "episodio": "A ilha das cobras",
  "trilha": "Suspenseful nature documentary underscore with ocean waves, soft tribal percussion and rising strings",
  "voz": VOZ, "formato": "lugar_proibido", "tema": "Queimada Grande, a ilha das cobras do litoral de São Paulo",
  "chave_tema": "queimada grande snake island golden lancehead brazil",
  "cenas": [
   g("No Brasil existe uma ilha proibida.", ["ilha proibida"], 1, "Ilha rochosa coberta de mata atlântica no meio do oceano, vista de um barco ao longe, mar agitado, céu nublado dramático, clima de mistério"),
   g("É a Ilha da Queimada Grande, a uns trinta e cinco quilômetros do litoral sul de São Paulo, entre Itanhaém e Peruíbe.", ["Queimada Grande"], 2, "Vista aérea de uma ilha verde e rochosa isolada no oceano azul, ondas quebrando nas pedras, sem construções, luz do fim da tarde"),
   g("Lá vive uma serpente que não existe em nenhum outro lugar do mundo: a jararaca-ilhoa.", ["jararaca-ilhoa"], 3, "Close de uma serpente jararaca amarelada enrolada num galho de árvore na mata úmida, folhas verdes, gotas de chuva, foco nítido"),
   g("Isolada no mar há milhares de anos, ela aprendeu a caçar pássaros nas árvores. E o veneno dela é considerado muito potente.", ["caçar pássaros"], 4, "Serpente jararaca amarelada esticada num galho alto entre folhas, um pássaro pequeno pousado ao longe, luz filtrada pela mata, foco dramático"),
   g("Por isso, o desembarque é proibido. Só pesquisadores com autorização do ICMBio podem entrar. A espécie está criticamente ameaçada.", ["criticamente ameaçada"], 5, "Pesquisadores de costas com perneiras grossas e luvas caminhando por uma trilha estreita na mata densa de uma ilha, rostos não visíveis, luz suave"),
   fim("Comenta ILHA se você teria coragem de ir com os pesquisadores.", "ILHA")],
  "fatos": ["A Ilha da Queimada Grande fica a cerca de 35 km do litoral sul de SP, entre Itanhaém e Peruíbe.",
   "É o único habitat da jararaca-ilhoa (Bothrops insularis), espécie endêmica classificada como criticamente ameaçada.",
   "Faz parte da ARIE Ilhas da Queimada Pequena e Queimada Grande, gerida pelo ICMBio; o desembarque é restrito a pesquisadores autorizados.",
   "A espécie se alimenta principalmente de aves, que caça nas árvores; o veneno é considerado potente (o número 'X vezes mais' não é usado por ser incerto)."],
  "fontes": ["https://www.nationalgeographicbrasil.com/animais/2024/07/ilha-das-cobras-onde-fica-a-ilha-tomada-por-serpentes",
   "https://www.cnnbrasil.com.br/nacional/sudeste/sp/ilha-das-cobras-como-e-a-regiao-proibida-em-sp-onde-lancha-desapareceu/",
   "https://en.wikipedia.org/wiki/Ilha_da_Queimada_Grande"]}))

R.append(dict(vid="20261210-a-pedra-que-decifrou-os-hieroglifos",
 pauta={"tema": "A Pedra de Roseta e a decifração dos hieróglifos", "formato": "misterio",
        "rotulo_pote": "ROSETA 1799", "epoca_local": "Egito, 1799 · Paris, 1822"},
 r={"titulo_youtube": "A pedra que DESTRAVOU os hieróglifos", "titulo_tela": "A PEDRA QUE DECIFROU O EGITO",
  "descricao": "Em julho de 1799, soldados franceses de Napoleão derrubavam um muro perto de Roseta, no Egito, e acharam uma pedra com o mesmo decreto escrito três vezes: em hieróglifos, em demótico e em grego antigo. Em 1822, Jean-François Champollion anunciou a decifração dos hieróglifos. A pedra hoje está no Museu Britânico.",
  "hashtags": ["#historia", "#egito", "#curiosidades", "#pedraderoseta", "#arqueologia", "#voceSabia"],
  "comentario": "Qual língua antiga você queria saber ler?",
  "rotulo_pote": "ROSETA 1799", "episodio": "A pedra que decifrou os hieróglifos",
  "trilha": "Mysterious Egyptian-inspired documentary underscore with oud, frame drum and airy choir",
  "voz": VOZ, "formato": "misterio", "tema": "A Pedra de Roseta e a decifração dos hieróglifos",
  "chave_tema": "rosetta stone champollion hieroglyphs 1822",
  "cenas": [
   g("Uma pedra achada num muro mudou a história.", ["num muro"], 1, "Laje de pedra escura e pesada meio enterrada nos escombros de um muro antigo derrubado no Egito, poeira no ar, luz forte do deserto, inscrições gastas e ilegíveis"),
   g("Durante mais de mil anos, ninguém sabia ler os hieróglifos do Egito antigo. Eram só desenhos misteriosos.", ["ninguém sabia ler"], 2, "Parede de templo egípcio antigo coberta de hieróglifos entalhados em relevo, luz lateral dourada do fim de tarde, poeira, sem pessoas"),
   g("Julho de 1799. Soldados de Napoleão derrubam um muro perto da cidade de Roseta, no Egito, e acham uma pedra escura cheia de inscrições.", ["Napoleão"], 3, "Soldados franceses de 1799 com casacas azuis e chapéus bicornes, vistos de costas, removendo blocos de um muro antigo no Egito, poeira e sol forte, rostos não visíveis"),
   a("O segredo: era o mesmo texto escrito três vezes. Em hieróglifos, em demótico e em grego antigo. E grego, os estudiosos sabiam ler.", ["três vezes"], "Rosetta Stone", "The Rosetta Stone, British Museum"),
   g("Mesmo assim, levou mais de vinte anos. Em 1822, o francês Jean-François Champollion anunciou: tinha decifrado os hieróglifos.", ["decifrado"], 4, "Mesa de estudioso do século XIX à luz de vela, papéis com desenhos de hieróglifos copiados à mão, pena e tinteiro, livros empilhados, sem pessoas, nenhuma letra legível"),
   g("A descoberta abriu milhares de anos de história egípcia. E a pedra hoje está no Museu Britânico, em Londres.", ["Museu Britânico"], 5, "Salão de museu clássico com uma laje de pedra escura dentro de uma vitrine de vidro, iluminação dramática de museu, visitantes desfocados de costas"),
   fim("Comenta EGITO se você queria saber ler hieróglifos.", "EGITO")],
  "fatos": ["A pedra foi achada em julho de 1799 por soldados franceses durante a campanha de Napoleão no Egito, perto de Roseta (Rashid), ao demolir um muro.",
   "Traz o mesmo decreto (de 196 a.C.) em hieróglifos, demótico e grego antigo.",
   "Champollion anunciou a decifração em 1822 (carta de 27/9/1822 à Academia), com contribuições anteriores de Thomas Young.",
   "A pedra está no Museu Britânico, em Londres."],
  "fontes": ["https://en.wikipedia.org/wiki/Rosetta_Stone", "https://www.britannica.com/topic/hieroglyphic-writing/Discovery-of-the-Rosetta-Stone",
   "https://www.smithsonianmag.com/history/rosetta-stone-hieroglyphs-champollion-decipherment-egypt-180980834/"]}))


if __name__ == "__main__":
    cid = "potinho"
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
