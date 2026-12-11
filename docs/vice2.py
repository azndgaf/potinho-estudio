"""Segredos de Vice · lote 2 (11/12/2026): 6 Shorts de GTA 6 de volta ao visual 3D próprio (Palco Vice, Three.js),
o estilo dos vídeos de 02-04/12 que passaram de mil views. Temas fora de tudo que o canal já tem (lote 1 + os 10 antigos).
Só segredos e mistérios, cada fato com 2+ fontes da imprensa de games; teoria dita como teoria.
Cada cena 3D guarda em "cena3d" o nome da cena e os parâmetros (ferramentas/vice3d/cenas.js). pote = foto da cena 1."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")
from escritorio import comum, davinci

DESC_FIM = " Canal de fãs, sem ligação com a Rockstar Games."


def t(fala, dest, nome, desc, **P):
    return {"fala": fala, "destaques": dest, "imagem": desc, "acervo": "", "fonte": "3d", "som": "", "cena3d": {"nome": nome, "P": P}}


def fim(palavra, resto):
    return {"fala": f"Comenta {palavra} {resto}, curte e se inscreve pro próximo segredo de Vice.", "destaques": [palavra],
            "cta": True, "imagem": "", "acervo": "", "fonte": "3d", "som": ""}


R = []

R.append(dict(vid="20261212-gta6-palhaco-do-elevador",
 pauta={"tema": "O palhaço do elevador do Haymarket em GTA 6 (referência a It)", "formato": "segredo"},
 r={"titulo_youtube": "O PALHAÇO escondido no elevador de GTA 6 🎈", "titulo_tela": "NÃO PEGUE ESSE ELEVADOR",
  "chave_tema": "gta6 pennywise clown elevator haymarket ocean beach",
  "descricao": "No prédio Haymarket, em Ocean Beach, entre 22h e 2h: um elevador com placa de fora de serviço e um balão vermelho. Pegue o do lado." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#easteregg", "#pennywise", "#segredosdevice"],
  "comentario": "Você teria coragem de pegar esse elevador?",
  "formato": "segredo", "tema": "O palhaço do elevador do Haymarket em GTA 6",
  "cenas": [
   t("Nunca pegue esse elevador em GTA 6.", ["elevador"], "hotel_praia", "Prédio antigo de hotel na orla à noite, palmeiras e letreiro neon"),
   t("Ele fica no prédio Haymarket, em Ocean Beach, de frente pra Starfish Island. Mas só funciona entre dez da noite e duas da manhã.", ["dez da noite"], "relogio_neon", "Relógio digital neon marcando 22:00 e depois 02:00"),
   t("No saguão, o elevador da esquerda tem uma placa de fora de serviço e um balão vermelho do lado.", ["balão vermelho"], "saguao_elevador", "Saguão com dois elevadores, placa de fora de serviço e balão vermelho"),
   t("Você pega o elevador do lado. Ele vai enchendo de balões, eles estouram um por um e a luz apaga.", ["a luz apaga"], "elevador_baloes", "Interior de elevador cheio de balões coloridos, luz piscando até apagar"),
   t("Aí um palhaço te ataca, igualzinho ao Pennywise de It: A Coisa. E o prêmio por sobreviver é um cupom de cueca limpa grátis.", ["cueca limpa grátis"], "cupom_chao", "Cupom rosa de parque de diversões caído no chão do corredor"),
   fim("BALÃO", "se você teria coragem de entrar")],
  "fatos": ["Easter egg no prédio Haymarket, em (West) Ocean Beach, Vice Beach, de frente para Starfish Island, entre 22h e 2h do jogo.",
   "O elevador da esquerda tem placa 'Sorry Out of Order' e um balão vermelho; pega-se o elevador ao lado.",
   "Balões enchem o elevador, estouram, a luz apaga e um palhaço no estilo Pennywise (It, de Stephen King) ataca.",
   "Depois, no chão do lado de fora, há um Carnival Ticket que anuncia um par de cuecas limpas grátis."],
  "fontes": ["https://www.vice.com/en/article/gta-6-pennywise-it-easter-egg/",
   "https://www.dexerto.com/wikis/gta-6/easter-eggs/pennywise-killer-clown-easter-egg/",
   "https://theloadout.com/gta-6-easter-eggs-23-secrets-players-have-found-in-leonida",
   "https://www.theclick.gg/?p=133966", "https://www.noobfeed.com/articles/gta-6-pennywise-easter-egg"]}))

R.append(dict(vid="20261212-gta6-mensagem-na-radio",
 pauta={"tema": "A mensagem sinistra escondida numa rádio de GTA 6 e os faróis", "formato": "misterio"},
 r={"titulo_youtube": "A mensagem SINISTRA escondida na rádio de GTA 6 📻", "titulo_tela": "TEM UMA VOZ NA RÁDIO",
  "chave_tema": "gta6 radio hidden message lighthouse circoloco mystery",
  "descricao": "No meio de uma música da CircoLoco Records Radio entra uma mensagem de quase um minuto sobre um farol que aparece e some. Ninguém resolveu ainda." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#misterio", "#segredosdevice"],
  "comentario": "O que você acha que tem nesse farol?",
  "formato": "misterio", "tema": "A mensagem sinistra escondida numa rádio de GTA 6",
  "cenas": [
   t("A rádio de GTA 6 esconde uma voz.", ["esconde uma voz"], "radio_carro", "Rádio de carro brilhando no painel à noite"),
   t("Na CircoLoco Records Radio, no meio de uma música, entra uma mensagem de quase um minuto.", ["quase um minuto"], "onda_sonora", "Onda sonora neon atravessando a tela"),
   t("A voz fala de um farol que aparece longe da costa e depois some.", ["farol"], "farol_mar", "Farol no mar à noite que acende e apaga"),
   t("E os jogadores acharam: um farol perto da base aérea pisca e apaga, e outro perto de Key Lento às vezes pisca vermelho.", ["pisca vermelho"], "farol_mar", "Farol piscando vermelho perto de ilhas", vermelho=1),
   t("A mensagem ainda fala de uma cidade debaixo da grama e de runas. Ninguém resolveu, e a Rockstar não disse nada.", ["Ninguém resolveu"], "runas_grama", "Campo de grama à noite com runas brilhando no chão"),
   fim("FAROL", "se você acha que isso leva a algum lugar")],
  "fatos": ["A mensagem toca no meio de uma música na estação CircoLoco Records Radio e dura cerca de um minuto.",
   "Ela fala de um farol que aparece longe da costa e some, de uma voz no rádio, de uma cidade sob a grama e de runas.",
   "Jogadores notaram um farol a nordeste da base aérea que às vezes pisca e apaga, e outro perto de Key Lento que às vezes pisca vermelho.",
   "O mistério não foi resolvido e a Rockstar não comentou (Forbes, 09/12/2026; GameByte, 11/12/2026)."],
  "fontes": ["https://www.forbes.com/sites/paultassi/2026/12/09/listen-to-the-gta-6-creepy-radio-message-and-new-unsolved-mystery/",
   "https://www.gamebyte.com/gta-6-hidden-message/"]}))

R.append(dict(vid="20261212-gta6-tartarugas-no-esgoto",
 pauta={"tema": "As Tartarugas Ninja escondidas no esgoto de GTA 6", "formato": "segredo"},
 r={"titulo_youtube": "GTA 6 escondeu as TARTARUGAS Ninja no esgoto 🍕", "titulo_tela": "QUEM MORA NESSE ESGOTO?",
  "chave_tema": "gta6 teenage mutant ninja turtles sewer tallaloko pizza",
  "descricao": "No esgoto ao sul do Lago Tallaloko, no condado de Lummox: de dia, caixas de pizza vazias; depois das 22h, quatro tartarugas e um rato dividindo uma pizza." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#easteregg", "#tartarugasninja", "#segredosdevice"],
  "comentario": "Qual era a sua tartaruga favorita?",
  "formato": "segredo", "tema": "As Tartarugas Ninja escondidas no esgoto de GTA 6",
  "cenas": [
   t("GTA 6 tem tartarugas morando no esgoto.", ["tartarugas"], "lago_represa", "Lago com represa ao entardecer"),
   t("É um esgoto ao sul do Lago Tallaloko, no condado de Lummox, perto de Millport.", ["Lago Tallaloko"], "boca_esgoto", "Boca de esgoto de concreto entre pedras, com água escorrendo"),
   t("De dia, só tem umas caixas de pizza vazias. Parece lixo.", ["caixas de pizza"], "boca_esgoto", "Caixas de pizza vazias na boca do esgoto, de dia", perto=1),
   t("Mas volte depois das dez da noite. Tem uma gosma verde brilhando na água...", ["gosma verde"], "gosma_verde", "Água com gosma verde brilhante e fumaça à noite"),
   t("...e quatro tartarugas e um rato dividindo uma pizza. É a turma das Tartarugas Ninja com o Mestre Splinter.", ["Mestre Splinter"], "tartarugas_pizza", "Quatro tartarugas e um rato em volta de uma pizza, à noite"),
   fim("PIZZA", "se você já sabia desse")],
  "fatos": ["Fica num esgoto ao sul do Lago Tallaloko, em East Lummox County, ao norte de Millport.",
   "De dia há só caixas de pizza vazias; à noite (depois das 22h do jogo) aparecem quatro tartarugas e um rato dividindo pizza.",
   "A gosma verde brilhante é uma referência ao mutagênico que criou as Tartarugas Ninja e o Mestre Splinter."],
  "fontes": ["https://www.vice.com/en/article/gta-6-tmnt-easter-egg-location/",
   "https://games.gg/grand-theft-auto-vi/guides/where-to-find-teenage-mutant-ninja-turtles-easter-egg/",
   "https://www.noobfeed.com/articles/gta-6-teenage-mutant-ninja-turtles-easter-egg",
   "https://www.dexerto.com/wikis/gta-6/easter-eggs/teenage-mutant-ninja-turtles/"]}))

R.append(dict(vid="20261212-gta6-caranguejo-gigante",
 pauta={"tema": "O caranguejo gigante Karkinos escondido no pântano de GTA 6", "formato": "segredo"},
 r={"titulo_youtube": "O CARANGUEJO gigante escondido em GTA 6 🦀", "titulo_tela": "UM CARANGUEJO GIGANTE",
  "chave_tema": "gta6 giant crab karkinos pelican valley gullet marsh",
  "descricao": "Numa base de pesquisa abandonada em Gullet Marsh: religue a energia, use a senha CLEAVES no computador e cuidado com o teto." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#easteregg", "#segredosdevice"],
  "comentario": "Você lembra do meme do caranguejo gigante?",
  "formato": "segredo", "tema": "O caranguejo gigante Karkinos escondido em GTA 6",
  "cenas": [
   t("Tem um caranguejo gigante escondido em GTA 6.", ["caranguejo gigante"], "pantano_base", "Base de pesquisa abandonada no meio do pântano"),
   t("Ele fica numa base de pesquisa abandonada no pântano de Gullet Marsh, cercada de jacarés.", ["jacarés"], "pantano_base", "Olhos de jacaré na água do pântano à noite", jacares=1),
   t("Religue a energia no disjuntor e digite a senha CLEAVES no computador do laboratório.", ["CLEAVES"], "computador_senha", "Tela de computador antigo com a senha CLEAVES"),
   t("Quando você termina de ler o diário da pesquisa, o caranguejo cai do teto e te prende no chão.", ["cai do teto"], "caranguejo_cai", "Caranguejo gigante caindo do teto do laboratório"),
   t("O nome dele é Karkinos, o caranguejo da mitologia grega, e é uma piada com o meme do caranguejo gigante da E3 de 2006. E os códigos da base rendem mais de dez mil dólares.", ["dez mil dólares"], "cofre_dinheiro", "Cofre aberto com maços de dinheiro"),
   fim("CARANGUEJO", "se você já tinha visto ele")],
  "fatos": ["Fica no Pelican Valley Outpost, base de pesquisa abandonada em Gullet Marsh (sudoeste de Pelican Valley, norte das Leonida Keys); o pântano tem jacarés.",
   "É preciso religar a energia no disjuntor; a senha do computador é CLEAVES; ao sair do diário, o caranguejo cai e prende o personagem.",
   "O caranguejo se chama Karkinos (mitologia grega) e é referência ao meme 'giant enemy crab' da E3 2006 (Genji 2).",
   "Os códigos da base liberam mais de US$ 10 mil e a submetralhadora Crabshack VF5."],
  "fontes": ["https://www.dexerto.com/wikis/gta-6/easter-eggs/giant-crab-easter-egg/",
   "https://mobalytics.gg/gamebase/guides/grand-theft-auto-6-giant-crab-easter-egg",
   "https://www.keengamer.com/articles/guides/gta-6-giant-crab-location-and-safe-code/",
   "https://www.theclick.gg/?p=134216", "https://journalarta.com/en/2026/11/21/gta-6-giant-enemy-crab-meme/",
   "https://www.gfinityesports.com/article/gta-6-how-to-find-the-giant-mutant-crab"]}))

R.append(dict(vid="20261212-gta6-apartamento-do-dexter",
 pauta={"tema": "O apartamento do Dexter escondido em Vice City (GTA 6)", "formato": "segredo"},
 r={"titulo_youtube": "O apartamento do DEXTER está em GTA 6 🚤", "titulo_tela": "O DEXTER MORA AQUI",
  "chave_tema": "gta6 dexter morgan apartment trinity washington island",
  "descricao": "Em Washington Island, Vice City: o prédio azul-claro Trinity Apartments, o apartamento de canto do segundo andar, o telhado e o barco no cais." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#dexter", "#easteregg", "#segredosdevice"],
  "comentario": "Qual temporada de Dexter é a melhor?",
  "formato": "segredo", "tema": "O apartamento do Dexter em GTA 6",
  "cenas": [
   t("O Dexter mora em Vice City.", ["Dexter"], "predio_dexter", "Prédio azul-claro de dois andares de frente para um canal, à noite"),
   t("Em Washington Island tem um prédio azul-claro de frente pra água chamado Trinity Apartments.", ["Trinity Apartments"], "predio_dexter", "Vista aérea do prédio azul-claro e do canal", aereo=1),
   t("Trinity é o vilão da quarta temporada da série. E o apartamento de canto do segundo andar é igualzinho ao do Dexter.", ["segundo andar"], "predio_dexter", "Janela e porta azul do apartamento de canto", perto=1),
   t("No telhado tem uma caixa com as ferramentas dele, e no cais, um barco igual ao do Dexter.", ["barco"], "barco_cais", "Lancha parada num cais ao pôr do sol"),
   t("A Rockstar nunca confirmou oficialmente. Mas a semelhança é tanta que virou um dos segredos favoritos dos fãs.", ["nunca confirmou"], "predio_dexter", "Prédio azul-claro à noite visto do canal", final=1),
   fim("DEXTER", "se você assistia a série")],
  "fatos": ["Trinity Apartments, prédio azul-claro de frente para a água em Washington Island, Vice Beach (Vice City).",
   "O nome é referência ao Trinity Killer, vilão da 4ª temporada de Dexter; o apartamento de canto do 2º andar replica o do personagem.",
   "No telhado há um 'kit' de ferramentas e no cais próximo há um barco que lembra o Slice of Life do Dexter.",
   "A Rockstar não identificou oficialmente o local como a casa do Dexter (Dexerto, via kami-labs)."],
  "fontes": ["https://www.dexerto.com/wikis/gta-6/easter-eggs/dexter-easter-eggs/",
   "https://www.keengamer.com/articles/guides/gta-6-dexter-easter-egg-apartment-location-and-clues/",
   "https://www.comicbasics.com/?p=204379", "https://gmtreks.com/gta6/page/01M7WCKXGERR64ASJH4ACH7B1V",
   "https://kami-labs.fr/en/grand-theft-auto-6/gta-6-appartement-dexter-trinity-apartments/"]}))

R.append(dict(vid="20261212-gta6-casa-da-interrogacao",
 pauta={"tema": "A casa com um ponto de interrogação gigante em Capri e o mistério da aranha de RDR2", "formato": "misterio"},
 r={"titulo_youtube": "O MISTÉRIO da casa com um ? gigante em GTA 6 ❓", "titulo_tela": "UM ? GIGANTE NO JARDIM",
  "chave_tema": "gta6 capri house hedge question mark spider dream rdr2",
  "descricao": "Em Capri, uma casa com um ponto de interrogação de arbustos, um violão apontando o caminho e uma placa sobre aranhas. Os fãs ligam tudo ao mistério do sonho da aranha de Red Dead Redemption 2." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#misterio", "#rdr2", "#segredosdevice"],
  "comentario": "Você acha que a Rockstar está ligando os dois jogos?",
  "formato": "misterio", "tema": "A casa com um ponto de interrogação gigante em GTA 6",
  "cenas": [
   t("Essa casa de GTA 6 esconde um mistério.", ["mistério"], "casa_interrogacao", "Casa com um ponto de interrogação gigante de arbustos no jardim, vista de cima"),
   t("Em Capri, tem uma casa com um ponto de interrogação gigante feito de arbustos no jardim.", ["ponto de interrogação"], "casa_interrogacao", "Ponto de interrogação de arbustos visto de perto", perto=1),
   t("Ali perto, um violão aponta pra um poste. Seguindo a direção dele, você chega numa festa com tema de OVNI.", ["festa com tema de OVNI"], "violao_poste", "Violão no chão apontando para um poste, disco voador ao fundo"),
   t("E num depósito do mapa, outro violão aponta pra uma placa: o problema da infestação de aranhas está quase resolvido.", ["infestação de aranhas"], "teia_lua", "Placa e teias de aranha brilhando no depósito"),
   t("Os fãs acham que é a volta do mistério do sonho da aranha, de Red Dead Redemption 2. Mas a Rockstar não confirmou nada.", ["sonho da aranha"], "teia_lua", "Teia de aranha gigante contra a lua", lua=1),
   fim("ARANHA", "se você acha que os jogos estão ligados")],
  "fatos": ["Em 6/12/2026 o caçador de easter eggs xGarbett mostrou uma casa em Capri com um grande ponto de interrogação de sebes no jardim.",
   "Perto dela um violão aponta para um poste; seguindo a direção chega-se a uma festa com tema de OVNI.",
   "Em outro local (o depósito de Brian), uma placa diz que 'o problema da infestação de aranhas está quase resolvido', com um violão apontando para ela.",
   "Fãs ligam isso ao Spider Dream Mystery de Red Dead Redemption 2; é especulação, sem confirmação da Rockstar."],
  "fontes": ["https://www.dexerto.com/gta/red-dead-redemption-2s-biggest-mystery-continues-in-gta-6-as-new-clues-discovered-3434473/",
   "https://en.kocpc.com.tw/archives/28999"]}))


def palavras(c):
    return len(c["fala"].split())


if __name__ == "__main__":
    cid = "vice"
    so = [x for x in sys.argv[1:] if not x.startswith("--")]
    for x in R:
        vid, r = x["vid"], x["r"]
        assert len(r["titulo_youtube"]) <= 50 and "#" not in r["titulo_youtube"] and len(r["titulo_tela"]) <= 32, (vid, len(r["titulo_youtube"]))
        for c in r["cenas"]:
            for d in c["destaques"]:
                assert d.lower() in c["fala"].lower(), (vid, d)
        assert len(r["cenas"][0]["fala"].split()) <= 8, vid
        pal = sum(palavras(c) for c in r["cenas"])
        print(vid, pal, "palavras", f"~{pal / 2.6:.0f}s", len(r["cenas"]) - 1, "cenas")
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
