"""Segredos de Vice · lote 1 (08/12/2026): 7 Shorts de GTA 6 (o jogo saiu em 19/11/2026). Temas fora dos 10 que o
canal já tem (cachorro do jet ski, aliens/pé-grande, ovo literal, Paul Walker, portal 2002, estátua, 3 protagonistas,
controles, quarto sinistro, pista com spoiler). Fatos de easter eggs com 2+ fontes de imprensa de games; o que é só
relato de jogador é dito como "jogadores encontraram". Imagens: arte original no clima de Vice City, sem personagens
oficiais, sem logos, sem rosto de pessoa real (regras do canal em canais/vice.yaml).
Cada cena do Gemini guarda em "gemini" o número da imagem na conversa; pote = imagem 1 (abertura rápida)."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")
from escritorio import comum, davinci

CTA = "Comenta se você já sabia, curte e se inscreve pra descobrir o próximo segredo de Vice."
SUF = (". Imagem vertical 9:16, cinematográfica e realista, cores de Miami à noite (neon rosa, roxo e azul-ciano, ou pôr do sol"
       " laranja). Sem nenhum texto, sem logotipos e sem personagens de videogame conhecidos.")


def g(fala, dest, n, pedido):
    return {"fala": fala, "destaques": dest, "imagem": pedido + SUF, "acervo": "", "fonte": "gemini", "som": "", "gemini": n}


def fim():
    return {"fala": CTA, "destaques": ["segredo"], "cta": True, "imagem": "", "acervo": "", "fonte": "gemini", "som": ""}


def nomes_lote(r):
    return ",".join(f"c{i:02d}:{c['gemini']}" for i, c in enumerate(r["cenas"][:-1], 1) if c["fonte"] == "gemini")


DESC_FIM = " Canal de fãs, sem ligação com a Rockstar Games."
R = []

R.append(dict(vid="20261209-gta6-easter-egg-do-super-mario",
 pauta={"tema": "O easter egg do Super Mario em GTA 6", "formato": "segredo"},
 r={"titulo_youtube": "GTA 6 tem um easter egg do SUPER MARIO 🍄 #shorts",
  "descricao": "Numa ruína de fábrica em Moreau, no condado de Lummox, tem um bloco invisível: bata nele por baixo, como o Mario, e caem dois bonés com J e L, de Jason e Lucia." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#easteregg", "#supermario", "#segredosdevice", "#games"],
  "comentario": "Qual outro jogo você queria ver escondido em GTA 6?",
  "formato": "segredo", "tema": "O easter egg do Super Mario em GTA 6",
  "cenas": [
   g("GTA 6 escondeu o Super Mario.", ["Super Mario"], 1, "Ruína de uma fábrica antiga de tijolos no meio de uma floresta úmida, ao entardecer, e um cubo dourado brilhante flutuando no ar acima da ruína"),
   g("No norte do mapa, no condado de Lummox, tem uma fábrica de papel abandonada perto de Moreau.", ["fábrica de papel"], 2, "Fábrica de papel abandonada de tijolos vermelhos às margens de um rio, cercada de mata fechada, roda d'água velha, luz de fim de tarde"),
   g("Lá no meio das ruínas, flutuando no ar, tem um bloco que você quase não enxerga.", ["bloco"], 3, "Close de um cubo dourado translúcido flutuando entre pilares de tijolo em ruínas, partículas de luz no ar, floresta ao fundo"),
   g("Faça igual ao Mario: acerte o bloco por baixo.", ["por baixo"], 4, "Silhueta genérica de uma pessoa pulando sob um cubo dourado brilhante numa ruína, faíscas de luz saindo do cubo, vista de baixo"),
   g("E caem dois bonés, um com a letra J e outro com L. De Jason e Lucia, mas no estilo Mario e Luigi.", ["Mario e Luigi"], 5, "Dois bonés de beisebol caindo no chão de terra de uma ruína, um vermelho e um verde-água, iluminados por um feixe de luz dourada"),
   fim()],
  "fatos": ["Bloco invisível no estilo Super Mario nas ruínas da Lawton Co. Paper Mill, em Moreau, condado de Lummox (norte de Leonida).",
   "Ao acertar o bloco por baixo, caem dois bonés: um com J (Jason) e um com L (Lucia), no estilo Mario e Luigi."],
  "fontes": ["https://kotaku.com/gta-6-includes-a-mario-and-luigi-easter-egg-2000759536",
   "https://www.dexerto.com/wikis/gta-6/easter-eggs/super-mario-bros/",
   "https://www.tweaktown.com/news/114843/gta-6-has-a-hidden-mario-and-luigi-easter-egg-that-lets-jason-and-lucia-dress-like-nintendos-iconic-plumbers/index.html"]}))

R.append(dict(vid="20261209-gta6-fantasma-la-llorona",
 pauta={"tema": "A mulher fantasma de GTA 6 (La Llorona)", "formato": "segredo"},
 r={"titulo_youtube": "A MULHER FANTASMA de GTA 6 que assombra o seu carro 👻 #shorts",
  "descricao": "De madrugada, dirigindo sozinho por uma estrada do condado de Lummox, o motor morre, vem a névoa e aparece uma mulher pálida. Os jogadores chamam ela de La Llorona." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#fantasma", "#lallorona", "#segredosdevice", "#terror"],
  "comentario": "Você teria coragem de passar nessa estrada de madrugada?",
  "formato": "segredo", "tema": "A mulher fantasma de GTA 6 (La Llorona)",
  "cenas": [
   g("Não dirija sozinho de madrugada em GTA 6.", ["de madrugada"], 1, "Estrada de terra escura no meio de uma floresta à noite, névoa verde e densa, faróis de um carro iluminando a pista, clima de filme de terror"),
   g("Numa estrada do condado de Lummox, de madrugada, o motor do carro morre do nada e chega uma névoa verde.", ["motor"], 2, "Painel de um carro antigo à noite com as luzes piscando e apagando, para-brisa embaçado com névoa verde lá fora, floresta escura"),
   g("Debaixo de um poste aparece uma mulher pálida, de cabelo preto comprido. E ela começa a rastejar até o seu carro.", ["rastejar"], 3, "Silhueta de uma mulher pálida de cabelos pretos compridos e vestido branco sob a luz fraca de um poste numa estrada com névoa, vista de dentro do carro, sem sangue"),
   g("Ela some. E quando você volta pro volante, ela aparece sentada no banco do passageiro.", ["banco do passageiro"], 4, "Interior escuro de um carro à noite, banco do passageiro vazio com uma leve névoa branca em forma de pessoa, luz azulada, clima de suspense, sem sangue"),
   g("Os jogadores chamam ela de La Llorona, a mulher que chora, uma lenda do folclore latino-americano. E dizem que o carro fica assombrado.", ["La Llorona"], 5, "Carro velho abandonado no acostamento de uma estrada na floresta ao amanhecer, névoa baixa, clima sombrio e misterioso"),
   fim()],
  "fatos": ["Encontro noturno numa estrada do condado de Lummox (perto do marcador Killtelligence Provisions, do Bret), de madrugada, dirigindo sozinho.",
   "O motor morre, aparece névoa, uma mulher pálida de cabelo preto rasteja até o carro, some e reaparece no banco do passageiro; o carro fica 'assombrado'.",
   "A Rockstar não deu nome a ela; os jogadores chamam de La Llorona (lenda latino-americana da mulher que chora). Não há recompensa."],
  "fontes": ["https://gameboost.com/blog/how-to-find-ghost-lady-gta-6",
   "https://holdtoreset.com/where-to-find-the-la-llorona-ghost-in-gta-6/",
   "https://www.gamepro.de/artikel/wie-ihr-die-geisterfrau-in-gta-6-findet,3464351.html",
   "https://criticalhits.com.br/dicas/gta-6-como-encontrar-a-mulher-fantasma-la-llorona/"]}))

R.append(dict(vid="20261209-gta6-passageiro-de-colateral",
 pauta={"tema": "O passageiro de GTA 6 inspirado no filme Colateral", "formato": "segredo"},
 r={"titulo_youtube": "Esse PASSAGEIRO de GTA 6 é do filme Colateral 🎬 #shorts",
  "descricao": "Fazendo corrida de táxi, um homem de terno e óculos escuros entra armado no banco de trás e te obriga a dirigir. É uma homenagem a Colateral (2004), com Tom Cruise e Jamie Foxx." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#colateral", "#tomcruise", "#segredosdevice", "#easteregg"],
  "comentario": "Qual filme você acha que a Rockstar homenageou mais em GTA 6?",
  "formato": "segredo", "tema": "O passageiro de GTA 6 inspirado no filme Colateral",
  "cenas": [
   g("Cuidado com esse passageiro em GTA 6.", ["passageiro"], 1, "Silhueta de um homem de terno escuro e óculos escuros no banco de trás de um táxi à noite, visto pelo retrovisor, luzes de neon da cidade refletidas, rosto na sombra"),
   g("Fazendo corrida de táxi, um homem de terno, barba e óculos escuros entra no banco de trás. Armado.", ["Armado"], 2, "Táxi amarelo parado numa avenida de praia estilo Miami à noite, letreiros de neon rosa, porta de trás aberta, um homem de terno de costas entrando"),
   g("Ele diz que vai pegar você emprestado e te obriga a dirigir, até furar sinal vermelho.", ["sinal vermelho"], 3, "Táxi atravessando um cruzamento com sinal vermelho à noite numa cidade neon, rastros de luz, chuva fina no asfalto"),
   g("É uma homenagem ao filme Colateral, de dois mil e quatro, em que um matador vivido por Tom Cruise obriga um taxista a levar ele de alvo em alvo pela noite.", ["Colateral"], 4, "Rua de cidade grande à noite vista de dentro de um táxi, para-brisa com reflexos de luzes de neon, clima de filme policial dos anos 2000"),
   g("O vídeo do primeiro jogador que achou isso passou de um milhão de visualizações.", ["um milhão"], 5, "Pessoa de costas num quarto escuro jogando videogame numa TV grande, luz azul e rosa da tela iluminando o ambiente, sem mostrar a tela"),
   fim()],
  "fatos": ["Encontro aleatório durante corridas de táxi: um passageiro de terno, barba e óculos escuros entra armado e obriga Jason/Lucia a dirigir (inclusive furar sinal vermelho).",
   "Referência a Colateral (2004), de Michael Mann: Vincent (Tom Cruise), matador de aluguel, obriga o taxista Max (Jamie Foxx) a levá-lo de alvo em alvo.",
   "O clipe de @Testyment, postado no dia do lançamento, passou de 1 milhão de visualizações."],
  "fontes": ["https://www.omelete.com.br/gta-6/gta-6-npc-personagem-tom-cruise-colateral",
   "https://fandomwire.com/gta-6-how-to-find-tom-cruise-collateral-npc/",
   "https://ingamenews.com/gaming-news/grand-theft-auto-6-easter-egg-references-tom-cruise-thriller-collateral/"]}))

R.append(dict(vid="20261209-gta6-chapeu-do-arthur-morgan",
 pauta={"tema": "O chapéu do Arthur Morgan e as referências a Red Dead em GTA 6", "formato": "tres_coisas"},
 r={"titulo_youtube": "Dá pra comprar o chapéu do ARTHUR MORGAN em GTA 6 🤠 #shorts",
  "descricao": "Numa venda de garagem ao sul de Port Gellhorn, um 'chapéu de cowboy legítimo' por 5 dólares. E tem mais Red Dead escondido: placas de New Austin e presidentes de Red Dead nas notas de dinheiro." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#reddeadredemption2", "#arthurmorgan", "#segredosdevice", "#easteregg"],
  "comentario": "Você acha que GTA e Red Dead se passam no mesmo universo?",
  "formato": "tres_coisas", "tema": "O chapéu do Arthur Morgan e as referências a Red Dead em GTA 6",
  "cenas": [
   g("Red Dead está escondido dentro de GTA 6.", ["Red Dead"], 1, "Chapéu de cowboy marrom gasto, com uma corda enrolada na copa, sobre o estojo de um violão num sofá velho de uma venda de garagem, entardecer na Flórida"),
   g("Numa venda de garagem ao sul de Port Gellhorn tem um chapéu de cowboy legítimo, por cinco dólares.", ["cinco dólares"], 2, "Venda de garagem no quintal de uma casa simples da Flórida ao entardecer, mesas com objetos usados, palmeiras, luz dourada"),
   g("Repara na corda em volta dele. É o chapéu do Arthur Morgan, de Red Dead Redemption 2. E dá pra usar.", ["Arthur Morgan"], 3, "Close de um chapéu de cowboy marrom desgastado com uma corda enrolada na copa, sobre madeira velha, luz quente"),
   g("E não para por aí: tem carro rodando por Leonida com placa de New Austin, a região do faroeste de Red Dead.", ["New Austin"], 4, "Traseira de uma picape velha empoeirada numa estrada da Flórida ao pôr do sol, placa sem letras legíveis, poeira no ar"),
   g("E até as notas de dinheiro trazem presidentes que apareciam no dinheiro de Red Dead. Os fãs juram: é tudo o mesmo universo.", ["mesmo universo"], 5, "Maço de notas de dinheiro fictícias espalhadas numa mesa de madeira, desenho antigo de um rosto em estilo gravura, luz de abajur, sem texto legível"),
   fim()],
  "fatos": ["O chapéu de Arthur Morgan (item 'Genuine Cowboy Hat') é vendido por US$ 5 numa venda de garagem na Orchard Avenue, ao sul de Port Gellhorn; dá para usar.",
   "Veículos em Leonida aparecem com placas de New Austin, região de Red Dead Redemption 1 e 2.",
   "As notas de dinheiro de GTA 6 trazem presidentes que aparecem no dinheiro de Red Dead Redemption."],
  "fontes": ["https://www.playnews.gg/en/guides/arthur-morgan-hat-gta-6-where-to-find-the-true-cowboy-hat",
   "https://www.pcgamer.com/uk/games/grand-theft-auto/arthur-morgan-hat-location-rdr2/",
   "https://fandomwire.com/best-red-dead-redemption-easter-eggs-in-gta-6-ranked/",
   "https://brobible.com/culture/article/grand-theft-auto-vi-red-dead-redemption-easter-eggs/"]}))

R.append(dict(vid="20261209-gta6-barco-do-michael",
 pauta={"tema": "O barco do Michael de GTA 5 em GTA 6", "formato": "segredo"},
 r={"titulo_youtube": "O BARCO roubado do Michael de GTA 5 apareceu em GTA 6 ⛵ #shorts",
  "descricao": "Logo no começo do jogo, um barco Marquis igual ao do Michael está parado perto do esconderijo do Jason. E o GPS do barco ainda mostra o mapa de Los Santos." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#gta5", "#michael", "#segredosdevice", "#easteregg"],
  "comentario": "Você lembra dessa missão de GTA 5?",
  "formato": "segredo", "tema": "O barco do Michael de GTA 5 em GTA 6",
  "cenas": [
   g("Lembra do barco roubado do Michael?", ["barco roubado"], 1, "Veleiro branco de médio porte com faixa azul no casco, num reboque no quintal de uma casa simples da Flórida, à noite, luz de poste"),
   g("Em GTA 5, o filho do Michael tenta vender o barco dele, e na perseguição pela estrada o barco é levado e some pra sempre.", ["some pra sempre"], 2, "Veleiro num reboque sendo puxado por uma picape em alta velocidade numa rodovia ao pôr do sol, poeira e rastros de luz"),
   g("Pois logo no começo de GTA 6, perto do esconderijo do Jason, tem um barco do mesmo modelo, um Marquis.", ["Marquis"], 3, "Quintal bagunçado de uma casa simples à beira de um canal na Flórida, um veleiro branco com faixa azul parado ao fundo, palmeiras, entardecer"),
   g("E o detalhe que entrega tudo: o GPS do barco ainda mostra o mapa de Los Santos.", ["Los Santos"], 4, "Tela de GPS antiga e acesa no painel de um barco, mostrando um mapa genérico de litoral, sem nomes legíveis, luz azul à noite"),
   g("Ou seja: o barco que sumiu em GTA 5 foi parar do outro lado do país, em Leonida.", ["Leonida"], 5, "Veleiro branco navegando num canal de águas calmas da Flórida ao pôr do sol, mangues e palmeiras nas margens"),
   fim()],
  "fatos": ["Em GTA 5, Jimmy tenta vender o barco de Michael; na perseguição o barco é levado e não volta.",
   "No início de GTA 6, um barco Marquis igual ao de Michael fica perto do esconderijo de Jason.",
   "O GPS do barco mostra o mapa de Los Santos, e não o de Leonida."],
  "fontes": ["https://comicbook.com/gaming/news/gta-6-michaels-boat-gta-5-easter-egg",
   "https://www.techjuice.pk/?p=263435",
   "https://gmtreks.com/gta6/page/01M7WCTWWFNW545JTYSE4JB6ZP"]}))

R.append(dict(vid="20261209-gta6-leonida-e-a-florida",
 pauta={"tema": "Os lugares reais da Flórida por trás de Leonida", "formato": "vida_real"},
 r={"titulo_youtube": "Os lugares REAIS da Flórida por trás do mapa de GTA 6 🌴 #shorts",
  "descricao": "Leonida é a Flórida: Vice City é Miami, Grassrivers são os Everglades e as Leonida Keys são as Florida Keys. E o jogo ainda zoa a cultura dos anos 2020, do influencer ao meme do Florida Man." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#florida", "#miami", "#segredosdevice", "#vicecity"],
  "comentario": "Qual lugar real você queria visitar depois de jogar?",
  "formato": "vida_real", "tema": "Os lugares reais da Flórida por trás de Leonida",
  "cenas": [
   g("O mapa de GTA 6 existe de verdade.", ["existe de verdade"], 1, "Vista aérea de Miami Beach ao pôr do sol, prédios art déco, mar azul-turquesa e palmeiras, céu laranja e rosa"),
   g("Leonida, o estado do jogo, é a Flórida. E Vice City é inspirada em Miami.", ["Miami"], 2, "Avenida à beira-mar de Miami à noite com prédios art déco iluminados por neon rosa e azul, carros esportivos genéricos passando"),
   g("Grassrivers, o pântano cheio de jacaré, vem dos Everglades.", ["Everglades"], 3, "Pântano dos Everglades com capim alto, um barco de hélice cortando a água e um jacaré na margem, céu de fim de tarde"),
   g("E as Leonida Keys são as Florida Keys, aquela fileira de ilhas ligadas por pontes no meio do mar.", ["Florida Keys"], 4, "Ponte longa e reta sobre o mar azul-turquesa ligando pequenas ilhas da Flórida, vista aérea ao pôr do sol"),
   g("E o jogo ainda zoa a vida real dos anos dois mil e vinte: redes sociais, influencer, câmera de polícia, e até o meme do Florida Man.", ["Florida Man"], 5, "Celular na mão de alguém gravando uma cena caótica numa rua de praia da Flórida à noite, luzes de neon, tela do celular sem texto"),
   fim()],
  "fatos": ["Leonida é um estado fictício baseado na Flórida; Vice City é baseada em Miami.",
   "Grassrivers é baseada nos Everglades e as Leonida Keys nas Florida Keys.",
   "O jogo satiriza a cultura dos EUA dos anos 2020: redes sociais e influencers, câmeras corporais da polícia e o meme 'Florida Man'."],
  "fontes": ["https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI", "https://www.rockstargames.com/VI"]}))

R.append(dict(vid="20261209-gta6-os-numeros-absurdos",
 pauta={"tema": "Os números absurdos de GTA 6: trailers e lançamento", "formato": "tres_coisas"},
 r={"titulo_youtube": "Os números ABSURDOS de GTA 6 (bilhões em 1 dia) 🤯 #shorts",
  "descricao": "Trailer 1: 93 milhões de views em 24 horas. Trailer 2: mais de 475 milhões. Dois adiamentos. E no lançamento, mais de 2,3 bilhões de dólares em menos de 24 horas, segundo a Sensor Tower." + DESC_FIM,
  "hashtags": ["#gta6", "#gtavi", "#recorde", "#rockstar", "#segredosdevice", "#games"],
  "comentario": "Você comprou no lançamento ou ainda tá esperando?",
  "formato": "tres_coisas", "tema": "Os números absurdos de GTA 6: trailers e lançamento",
  "cenas": [
   g("GTA 6 quebrou a internet. Literalmente.", ["quebrou a internet"], 1, "Telão gigante de LED numa praça lotada à noite numa metrópole, multidão olhando para cima, luzes de neon rosa e roxo, tela sem texto"),
   g("O primeiro trailer, em dezembro de dois mil e vinte e três, teve noventa e três milhões de visualizações em vinte e quatro horas.", ["noventa e três milhões"], 2, "Quarto escuro iluminado só pela tela de um computador, várias pessoas reunidas em volta assistindo, rostos iluminados de azul, tela sem texto"),
   g("O segundo, em maio de dois mil e vinte e cinco, passou de quatrocentos e setenta e cinco milhões no primeiro dia.", ["quatrocentos e setenta e cinco milhões"], 3, "Muitas telas de celular acesas numa multidão à noite, todas viradas para a mesma direção, brilho azul e rosa, sem texto"),
   g("Depois vieram dois adiamentos. Primeiro pra maio de dois mil e vinte e seis, e depois pra dezenove de novembro.", ["dois adiamentos"], 4, "Calendário de parede antigo com páginas voando ao vento num quarto com luz de neon, clima de espera"),
   g("E quando finalmente saiu, faturou mais de dois bilhões e trezentos milhões de dólares em menos de vinte e quatro horas, segundo a Sensor Tower.", ["dois bilhões"], 5, "Fila enorme de pessoas na frente de uma loja de games iluminada à meia-noite numa cidade tropical, letreiros de neon sem texto legível"),
   fim()],
  "fatos": ["Trailer 1 (5/12/2023): 93 milhões de visualizações em 24 horas.",
   "Trailer 2 (6/5/2025): mais de 475 milhões de visualizações em 24 horas.",
   "Adiado de 2025 para 26/5/2026 e depois para 19/11/2026 (anúncio em novembro de 2025).",
   "Segundo a Sensor Tower (via Deadline), GTA VI fez mais de US$ 2,36 bilhões em menos de 24 horas após o lançamento."],
  "fontes": ["https://en.wikipedia.org/wiki/Grand_Theft_Auto_VI",
   "https://deadline.com/2026/11/gta-6-sales-launch-day-surge-videogame-1237229514/"]}))


if __name__ == "__main__":
    cid = "vice"
    so = [x for x in sys.argv[1:] if not x.startswith("--")]
    for x in R:
        vid, r = x["vid"], x["r"]
        assert len(r["titulo_youtube"]) <= 100 and "#shorts" in r["titulo_youtube"]
        for c in r["cenas"]:
            for d in c["destaques"]:
                assert d.lower() in c["fala"].lower(), (vid, d)
        gancho = len(r["cenas"][0]["fala"].split()); assert gancho <= 8, vid
        pal = sum(len(c["fala"].split()) for c in r["cenas"])
        print(vid, pal, "palavras", f"~{pal / 2.7:.0f}s", len(r["cenas"]) - 1, "cenas | lote:", nomes_lote(r))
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
