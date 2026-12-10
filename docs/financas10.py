"""Finanças Descomplicadas · vídeo 10 (longo ~9 min) + 3 cortes: Tesouro Direto para iniciantes.
Fatos conferidos em 10/12/2026: taxa de custódia da B3 de 0,20% ao ano (desde 1/1/2022), com isenção no Tesouro Selic
para até R$ 10 mil por CPF (cobra só sobre o excedente) [B3, Tesouro Direto]; IR pela tabela regressiva de renda fixa
(22,5% até 180 dias, 20% até 360, 17,5% até 720, 15% acima) e IOF só nos primeiros 30 dias; investimento mínimo a partir
de uns R$ 30 (1% do título); Tesouro Reserva lançado em 11/05/2026, atrelado à Selic, a partir de R$ 1 e 24x7 [B3].
Taxas de rendimento dos exemplos são HIPOTÉTICAS; contas em código."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")

SELIC = 0.12
BRUTO = 1000 * (1 + SELIC) ** 2
assert round(BRUTO, 2) == 1254.40
IR15 = (BRUTO - 1000) * 0.15
LIQ = BRUTO - IR15
assert round(LIQ, 2) == 1216.24
IR_6M = 0.225
G6 = 1000 * (1 + SELIC) ** 0.5 - 1000
assert round(G6, 2) == 58.30
L6 = 1000 + G6 * (1 - IR_6M)
IPCA_EX = 1.04 * 1.06 - 1
assert round(IPCA_EX * 100, 2) == 10.24
POUP = 1.005 ** 12 - 1                     # 0,5% ao mês + TR (TR ignorada no exemplo)
assert round(POUP * 100, 2) == 6.17
SELIC_LIQ = SELIC * (1 - 0.15)
assert round(SELIC_LIQ * 100, 1) == 10.2
assert round(L6, 2) == 1045.18
PRE = 0.13
VENC3 = 1000 * (1 + PRE) ** 3
assert round(VENC3, 2) == 1442.90
PRECO_1A_15 = VENC3 / 1.15 ** 2            # se os juros do mercado forem a 15% depois de 1 ano
assert round(PRECO_1A_15, 2) == 1091.04
ESPERADO_1A = 1000 * (1 + PRE)
assert ESPERADO_1A == 1130.0
CUST_15MIL = (15_000 - 10_000) * 0.002
assert CUST_15MIL == 10.0


def b(fala, _c=None, **visual):
    d = {"fala": fala, "visual": visual or None}
    if _c:
        d["_c"] = _c if isinstance(_c, (list, tuple)) else [_c]
    return d


LONGO = dict(
 vid="20261216-tesouro-direto-para-iniciantes",
 titulo_youtube="Tesouro Direto para iniciantes: como funciona, quanto rende e os cuidados",
 descricao=("Tesouro Direto do zero: o que é, os tipos de título (Selic, Prefixado e IPCA+), quanto custa, como funciona o "
            "imposto, o que é a marcação a mercado e o novo Tesouro Reserva, a partir de R$ 1.\n\n"
            "Taxas dos exemplos são hipotéticas, só para ilustrar. Não é recomendação de investimento."),
 hashtags=["#tesouroDireto", "#educacaoFinanceira", "#investimentos", "#rendaFixa", "#financasPessoais"],
 tags=["tesouro direto", "tesouro selic", "tesouro prefixado", "tesouro IPCA", "tesouro reserva", "renda fixa",
       "como investir", "educação financeira", "investimentos para iniciantes"],
 comentario="Você já investe no Tesouro Direto? 👇",
 capitulos=True,
 chave_tema="tesouro direto brazil treasury bonds beginners selic ipca",
 blocos=[
  b("Emprestar dinheiro pro governo e receber juros por isso. Parece complicado, mas é uma das formas mais simples e seguras de começar a investir no Brasil. É o Tesouro Direto.",
    tipo="titulo", rotulo="Tesouro Direto", texto="Do zero, sem complicação", destaques=["zero,"]),
  b("Hoje você vai entender o que é, os três tipos principais de título, quanto custa, como funciona o imposto, o cuidado que pega muito iniciante e a novidade de dois mil e vinte e seis: o Tesouro Reserva.",
    tipo="lista", titulo="Neste vídeo", itens=["O que é", "Os tipos de título", "Custos e imposto", "Marcação a mercado", "Tesouro Reserva"]),
  # 1 · o que é
  b("Começando pelo básico.", 1,
    tipo="titulo", rotulo="Capítulo 1", texto="O que é o Tesouro Direto", destaques=["Tesouro"]),
  b("O governo precisa de dinheiro pra pagar as contas públicas. Uma das formas de conseguir é vendendo títulos. Quando você compra um título, está emprestando dinheiro pro governo, que te devolve com juros.", 1,
    tipo="frase", texto="Você empresta, o governo devolve com juros.", destaques=["com", "juros."]),
  b("O Tesouro Direto é o programa que permite que qualquer pessoa compre esses títulos pela internet, por um banco ou corretora. E dá pra começar com pouco: uns trinta reais na maioria dos títulos.", 1,
    tipo="numero", valor=30, prefixo="a partir de ~R$ ", casas=0, rotulo="1% do valor do título, na maioria deles", antes="Investimento mínimo"),
  b("E por que é considerado tão seguro? Porque quem paga é o governo federal. Na renda fixa brasileira, é a referência de segurança.", 1,
    tipo="aviso", texto="Quem paga é o governo federal."),
  # 2 · tipos
  b("Agora, os três tipos principais de título.",
    tipo="titulo", rotulo="Capítulo 2", texto="Os 3 tipos de título", destaques=["3", "tipos"]),
  b("O Tesouro Selic rende de acordo com a taxa Selic, a taxa básica de juros. Ele varia pouco no dia a dia, e por isso é o preferido pra reserva de emergência e pra objetivos de curto prazo.",
    tipo="comparar", a={"titulo": "Tesouro Selic", "valor": "Selic", "linhas": ["varia pouco · curto prazo"], "cor": "verde"},
    b={"titulo": "Ideal pra", "valor": "Reserva", "linhas": ["e metas próximas"], "cor": "ouro"}),
  b("O Tesouro Prefixado tem a taxa definida na compra. Por exemplo, treze por cento ao ano. Se você levar até o vencimento, sabe exatamente quanto vai receber.",
    tipo="frase", texto="Prefixado: a taxa é fixa desde a compra.", destaques=["fixa"]),
  b("E o Tesouro IPCA mais paga a inflação, medida pelo IPCA, mais uma taxa fixa. Ele protege o seu poder de compra e costuma ser usado pra objetivos de longo prazo, como a aposentadoria.",
    tipo="frase", texto="IPCA+: inflação + taxa. Protege o poder de compra.", destaques=["inflação", "+", "taxa."]),
  b("Existem também títulos com propósitos específicos, como o Educa mais, pra educação, e o Renda mais, pra aposentadoria. Mas os três principais já resolvem a maior parte dos objetivos.",
    tipo="lista", titulo="Os principais", itens=["Selic: reserva e curto prazo", "Prefixado: taxa travada", "IPCA+: longo prazo", "Educa+ e Renda+: objetivos específicos"]),
  # 3 · custos
  b("Quanto custa investir?", 3,
    tipo="titulo", rotulo="Capítulo 3", texto="Custos e imposto", destaques=["Custos"]),
  b("Primeiro, a taxa de custódia da B3, de zero vírgula vinte por cento ao ano sobre o valor investido. No Tesouro Selic, ela não é cobrada nos primeiros dez mil reais por CPF. Acima disso, só sobre o que passar.", 3,
    tipo="numero", valor=0.20, prefixo="", sufixo="% ao ano", casas=2, rotulo="isento no Tesouro Selic até R$ 10 mil por CPF", antes="Taxa de custódia da B3"),
  b("Ou seja: quem tem quinze mil no Tesouro Selic paga custódia só sobre cinco mil. Isso dá uns dez reais por ano.", 3,
    tipo="numero", valor=CUST_15MIL, prefixo="R$ ", sufixo=" por ano", casas=0, rotulo="de custódia com R$ 15 mil no Tesouro Selic", antes="0,20% sobre os R$ 5 mil que passam de R$ 10 mil"),
  b("Segundo, o imposto de renda, que só incide sobre o rendimento, nunca sobre o valor que você investiu. E segue a tabela regressiva: quanto mais tempo o dinheiro fica, menor o imposto.", 3,
    tipo="lista", titulo="Imposto de renda (tabela regressiva)", itens=["Até 180 dias: 22,5%", "181 a 360 dias: 20%", "361 a 720 dias: 17,5%", "Acima de 720 dias: 15%"]),
  b("Por isso, o prazo importa. Os mesmos mil reais, com a mesma Selic de exemplo, resgatados em seis meses, rendem uns cinquenta e oito reais brutos. Com vinte e dois e meio por cento de imposto, sobram uns quarenta e cinco.",
    tipo="numero", valor=L6 - 1000, prefixo="+ R$ ", casas=2, rotulo="líquido em 6 meses (22,5% de IR sobre R$ 58,30)", antes="R$ 1.000 a 12% ao ano (exemplo)"),
  b("E se você resgatar nos primeiros trinta dias, ainda tem IOF sobre o rendimento. Depois de trinta dias, o IOF some.",
    tipo="aviso", texto="IOF só nos primeiros 30 dias."),
  b("Vamos a um exemplo com uma Selic de exemplo de doze por cento ao ano. Mil reais no Tesouro Selic por dois anos viram uns mil, duzentos e cinquenta e quatro brutos. Tirando quinze por cento de imposto sobre o rendimento, sobram uns mil, duzentos e dezesseis.",
    tipo="comparar", a={"titulo": "Bruto", "valor": f"R$ {BRUTO:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), "linhas": ["em 2 anos (exemplo)"], "cor": "ouro"},
    b={"titulo": "Líquido", "valor": f"R$ {LIQ:,.2f}".replace(",", "X").replace(".", ",").replace("X", "."), "linhas": ["depois de 15% de IR"], "cor": "verde"}),
  b("E o IPCA mais? Funciona assim: se a inflação do ano foi de quatro por cento e a taxa do título é seis, o rendimento fica em uns dez vírgula vinte e quatro por cento. Não é só somar, porque um rende em cima do outro.",
    tipo="numero", valor=IPCA_EX * 100, prefixo="", sufixo="%", casas=2, rotulo="(1,04 × 1,06 – 1)", antes="IPCA de 4% + taxa de 6% (exemplo)"),
  b("E vale comparar com a poupança. Pela regra atual, com a Selic acima de oito e meio por cento, a poupança rende meio por cento ao mês mais a TR, uns seis vírgula dezessete por cento ao ano sem a TR, e sem imposto.",
    tipo="comparar", a={"titulo": "Poupança", "valor": f"~{POUP * 100:.1f}%".replace(".", ","), "linhas": ["ao ano + TR, sem IR"], "cor": "ouro"},
    b={"titulo": "Tesouro Selic", "valor": f"~{SELIC_LIQ * 100:.1f}%".replace(".", ","), "linhas": ["com Selic de 12% e 15% de IR"], "cor": "verde"}),
  b("Com uma Selic de exemplo de doze por cento, o Tesouro Selic, mesmo descontando quinze por cento de imposto, renderia uns dez vírgula dois por cento. Bem mais que a poupança. Por isso tanta gente usa ele no lugar dela.",
    tipo="frase", texto="Com Selic alta, o Tesouro Selic rende mais que a poupança.", destaques=["mais"]),
  # 4 · marcação a mercado
  b("Agora, o cuidado que mais pega iniciante: a marcação a mercado.", 2,
    tipo="titulo", rotulo="Capítulo 4", texto="Marcação a mercado", destaques=["mercado"]),
  b("Os títulos têm preço todo dia. No Prefixado e no IPCA mais, esse preço sobe e desce conforme os juros do mercado. Se você levar até o vencimento, recebe a taxa combinada. Mas, se vender antes, recebe o preço daquele dia.", 2,
    tipo="frase", texto="Vendeu antes? Recebe o preço do dia.", destaques=["preço", "do", "dia."]),
  b("Um exemplo. Você compra um Prefixado de três anos a treze por cento ao ano. Depois de um ano, os juros do mercado sobem pra quinze. Se vender nesse momento, receberia uns mil e noventa e um, por cada mil investidos, em vez dos mil, cento e trinta que a taxa prometia até ali.", 2,
    tipo="comparar", a={"titulo": "Esperado em 1 ano", "valor": "R$ 1.130", "linhas": ["a 13% ao ano"], "cor": "ouro"},
    b={"titulo": "Vendendo antes", "valor": f"R$ {PRECO_1A_15:,.0f}".replace(",", "."), "linhas": ["se os juros forem a 15%"], "cor": "vermelho"}),
  b("E o contrário também acontece: se os juros caírem, o título se valoriza e dá pra vender com lucro maior. Mas a regra de ouro é: Prefixado e IPCA mais são pra levar até o vencimento, ou pelo menos pra não precisar do dinheiro antes.", 2,
    tipo="aviso", texto="Prefixado e IPCA+: pense no vencimento."),
  b("Por isso a reserva de emergência fica no Tesouro Selic, que quase não sofre com isso. Dinheiro que pode ser preciso a qualquer momento não deve ficar num título que oscila.",
    tipo="frase", texto="Reserva de emergência: Tesouro Selic.", destaques=["Tesouro", "Selic."]),
  # 5 · tesouro reserva
  b("E agora a novidade de dois mil e vinte e seis: o Tesouro Reserva.",
    tipo="titulo", rotulo="Capítulo 5", texto="O Tesouro Reserva", destaques=["Reserva"]),
  b("Lançado em maio de dois mil e vinte e seis, ele é atrelado à Selic, aceita aplicações a partir de um real, e funciona vinte e quatro horas por dia, sete dias por semana.",
    tipo="lista", titulo="Tesouro Reserva", itens=["Atrelado à Selic", "A partir de R$ 1", "24 horas, 7 dias", "Lançado em maio de 2026"]),
  b("As regras de custo seguem as do Tesouro Direto: custódia de zero vinte por cento ao ano com isenção até dez mil, imposto pela tabela regressiva e IOF só nos primeiros trinta dias.",
    tipo="frase", texto="Mesmas regras de custódia e imposto.", destaques=["Mesmas", "regras"]),
  b("A ideia é justamente facilitar guardar dinheiro de pouco em pouco, como uma reserva. Vale conferir onde ele está disponível na sua instituição.",
    tipo="frase", texto="Feito pra guardar de pouco em pouco.", destaques=["pouco", "em", "pouco."]),
  b("E um detalhe sobre os títulos: alguns pagam juros semestrais. Em vez de receber tudo no fim, você recebe uma parte a cada seis meses, e o imposto é descontado em cada pagamento. É útil pra quem quer renda, mas menos eficiente pra quem só quer acumular.",
    tipo="frase", texto="Juros semestrais: renda no caminho, imposto a cada pagamento.", destaques=["semestrais:"]),
  # 6 · como começar
  b("E como começar?",
    tipo="titulo", rotulo="Capítulo 6", texto="Como começar", destaques=["começar"]),
  b("Você precisa de uma conta num banco ou corretora habilitada no Tesouro Direto. Muitas não cobram taxa própria, mas vale conferir a lista no site oficial do Tesouro. Depois, é só escolher o título e o valor.",
    tipo="lista", titulo="Passo a passo", itens=["Abra conta em instituição habilitada", "Confira se cobra taxa", "Escolha o título", "Defina o valor"]),
  b("E uma dica: escolha o título pelo objetivo, não pela taxa mais alta. A pergunta certa é: quando eu vou precisar desse dinheiro?",
    tipo="comparar", a={"titulo": "Preciso logo ou não sei", "valor": "Selic", "linhas": ["reserva e curto prazo"], "cor": "verde"},
    b={"titulo": "Daqui a muitos anos", "valor": "IPCA+", "linhas": ["ou Prefixado até o vencimento"], "cor": "ouro"}),
  b("Um exemplo de meta. A Júlia quer fazer uma viagem daqui a três anos. Como sabe a data, ela pode escolher um Prefixado que vence perto disso. Levando até o vencimento, ela sabe exatamente quanto vai ter, e a marcação a mercado no meio do caminho não importa.",
    tipo="frase", texto="Meta com data? Título que vence perto dela.", destaques=["vence"]),
  b("Já a reserva de emergência da Júlia fica no Tesouro Selic, porque ela pode precisar dela a qualquer momento. Cada dinheiro no lugar certo, conforme o prazo.",
    tipo="aviso", texto="Cada dinheiro no lugar certo, conforme o prazo."),
  b("E pra acompanhar, o próprio Tesouro Direto tem site e aplicativo oficiais, onde você vê os títulos disponíveis, as taxas do dia e simula quanto vai receber.",
    tipo="frase", texto="Simule no site ou app oficial do Tesouro.", destaques=["Simule"]),
  b("E dá pra automatizar: muitas instituições permitem programar uma aplicação todo mês. Investir um pouco, sempre, costuma funcionar melhor do que tentar acertar o momento.",
    tipo="frase", texto="Pouco e sempre funciona melhor.", destaques=["Pouco", "e", "sempre"]),
  b("Agora, os erros mais comuns de quem começa. Colocar a reserva de emergência num IPCA mais de longo prazo. Vender no susto quando o título cai. E escolher só pela maior taxa, sem pensar no prazo.",
    tipo="lista", titulo="Erros comuns", itens=["Reserva em título longo", "Vender no susto", "Escolher só pela taxa", "Esquecer do prazo"]),
  b("Uma forma simples de organizar: primeiro a reserva de emergência no Tesouro Selic ou no Tesouro Reserva. Depois, as metas com data, como uma viagem ou um curso, com títulos que vencem perto dessa data. E, por fim, o longo prazo, como a aposentadoria.",
    tipo="lista", titulo="Uma ordem possível", itens=["1. Reserva: Selic ou Reserva", "2. Metas com data", "3. Longo prazo"]),
  # mitos
  b("Antes de fechar, dois mitos.",
    tipo="titulo", rotulo="Mitos", texto="2 mitos do Tesouro", destaques=["mitos"]),
  b("Mito um: Tesouro Direto nunca perde dinheiro. O Tesouro Selic quase não oscila. Mas Prefixado e IPCA mais podem render menos que o esperado, ou até ter perda, se você vender antes do vencimento numa hora ruim.",
    tipo="frase", texto="Vender antes pode dar perda no Prefixado e IPCA+.", destaques=["perda"]),
  b("Mito dois: precisa de muito dinheiro pra começar. Não. Uns trinta reais na maioria dos títulos, e um real no Tesouro Reserva.",
    tipo="frase", texto="Dá pra começar com pouco.", destaques=["pouco."]),
  # resumo e fim
  b("Resumindo: Tesouro Direto é emprestar pro governo e receber juros. Selic pra reserva e curto prazo, Prefixado e IPCA mais pra levar até o vencimento. Custódia de zero vinte com isenção no Selic até dez mil. E imposto que cai com o tempo.",
    tipo="lista", titulo="Resumo", itens=["Empresta pro governo", "Selic: reserva", "Prefixado e IPCA+: até o vencimento", "IR cai com o tempo"]),
  b("Lembrando: os números deste vídeo são exemplos. Este canal não recomenda nenhum produto específico. A ideia é você entender como funciona e decidir com consciência.",
    tipo="aviso", texto="Não é recomendação de investimento."),
  b("Se esse vídeo te ajudou, se inscreve no canal e ativa o sininho. E me conta aqui embaixo: você já investe no Tesouro Direto?",
    tipo="fim", texto="Se inscreva pra descomplicar o seu dinheiro"),
 ],
 fontes=["https://b3.com.br/pt_br/produtos-e-servicos/tarifas/tarifas-de-tesouro-direto/",
         "https://www.tesourodireto.com.br/b/entenda-a-nova-taxa-de-custodia",
         "https://www.b3.com.br/pt_br/noticias/secretaria-do-tesouro-nacional-e-b3-lancam-tesouro-reserva-com-operacao-24h-nos-7-dias-da-semana-24x7-em-parceria-com-banco-do-brasil.htm"],
)

CORTES = [
 dict(titulo_youtube="Tesouro Direto em 40 segundos: o que é e quanto precisa 💰 #shorts",
      descricao="Comprar um título é emprestar dinheiro pro governo, que devolve com juros. Dá pra começar com uns R$ 30. O vídeo completo está no canal.",
      tags=["tesouro direto", "como investir", "renda fixa", "educação financeira", "shorts"],
      hashtags=["#tesouroDireto", "#investimentos", "#educacaoFinanceira", "#shorts"],
      comentario="Você já sabia que dava pra começar com pouco? 👇", cartao="O vídeo completo está no canal"),
 dict(titulo_youtube="O perigo de vender o Prefixado antes da hora ⚠️ #shorts",
      descricao="Marcação a mercado: se os juros sobem e você vende antes, recebe o preço do dia. Exemplo hipotético. O vídeo completo está no canal.",
      tags=["marcação a mercado", "tesouro prefixado", "tesouro IPCA", "investimentos", "shorts"],
      hashtags=["#tesouroDireto", "#rendaFixa", "#investimentos", "#shorts"],
      comentario="Você já tinha ouvido falar em marcação a mercado? 👇", cartao="O vídeo completo está no canal"),
 dict(titulo_youtube="Quanto custa investir no Tesouro Direto? 🧾 #shorts",
      descricao="Custódia de 0,20% ao ano (isenta até R$ 10 mil no Tesouro Selic) e IR de 22,5% a 15%, que cai com o tempo. O vídeo completo está no canal.",
      tags=["taxa de custódia", "imposto tesouro direto", "tesouro selic", "renda fixa", "shorts"],
      hashtags=["#tesouroDireto", "#impostoDeRenda", "#educacaoFinanceira", "#shorts"],
      comentario="Sabia que o Tesouro Selic é isento de custódia até R$ 10 mil? 👇", cartao="O vídeo completo está no canal"),
]
for k, ct in enumerate(CORTES, 1):
    ct["blocos"] = [i for i, bl in enumerate(LONGO["blocos"]) if k in bl.get("_c", [])]
for bl in LONGO["blocos"]:
    bl.pop("_c", None)
LONGO["cortes"] = CORTES
LONGO["capa"] = {"tipo": "capa", "rotulo": "Tesouro Direto", "de": "R$ 30", "para": "Investindo", "rodape": "Do zero, sem complicação."}

if __name__ == "__main__":
    from escritorio import comum
    cid = "financas"
    x = LONGO
    vid = x["vid"]; r = {k: v for k, v in x.items() if k != "vid"}
    pal = sum(len(b["fala"].split()) for b in r["blocos"])
    print(vid, len(r["blocos"]), "blocos", pal, "palavras", f"~{pal / 3.12 / 60 + len(r['blocos']) * 0.35 / 60 + 0.25:.1f} min")
    for k, ct in enumerate(r["cortes"], 1):
        w = sum(len(r["blocos"][i]["fala"].split()) for i in ct["blocos"])
        print(f"  corte {k}: blocos {ct['blocos']} · {w} palavras · ~{w / 3.12 + 3:.0f}s · {ct['titulo_youtube']}")
    if "--gravar" in sys.argv:
        r["tema"] = r["titulo_youtube"]
        comum.gravar_json(comum.pasta(cid, vid) / "roteiro.json", r)
        comum.mudar_estado(cid, vid, "roteiro", titulo=r["titulo_youtube"]); comum.mudar_estado(cid, vid, "pronto")
