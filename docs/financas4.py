"""Finanças Descomplicadas · vídeo 4 (longo ~10 min) + 3 cortes: como sair das dívidas (bola de neve × avalanche).
Simulação feita em código (juros HIPOTÉTICOS, só para ilustrar). Fato conferido na web em 08/12/2026: Lei 14.690/2023
(Desenrola), regulamentada pela Resolução CMN 5.112/2023, em vigor desde 3/1/2024: no rotativo e no parcelamento da
fatura do cartão, juros e encargos somados não podem passar de 100% do valor original da dívida (a dívida no máximo dobra).
Nada de produto ou banco específico (CVM Resolução 20)."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")

DIVIDAS = [dict(nome="Cartão parcelado", saldo=3000, taxa=0.08, min=250),
           dict(nome="Crediário da loja", saldo=800, taxa=0.05, min=100),
           dict(nome="Empréstimo pessoal", saldo=5000, taxa=0.035, min=300)]
TOTAL = sum(d["saldo"] for d in DIVIDAS)
MINIMOS = sum(d["min"] for d in DIVIDAS)
VERBA = 900
assert (TOTAL, MINIMOS) == (8800, 650)


def sim(verba, ordem):
    d = [dict(x) for x in DIVIDAS]; mes = 0; juros = 0.0; quit = {}
    while any(x["saldo"] > 0.005 for x in d):
        mes += 1
        for x in d:
            if x["saldo"] > 0:
                j = x["saldo"] * x["taxa"]; x["saldo"] += j; juros += j
        resto = verba
        for x in d:
            if x["saldo"] > 0:
                p = min(x["min"], x["saldo"]); x["saldo"] -= p; resto -= p
        for x in sorted([x for x in d if x["saldo"] > 0], key=ordem):
            p = min(resto, x["saldo"]); x["saldo"] -= p; resto -= p
            if resto <= 0:
                break
        for x in d:
            if x["saldo"] <= 0.005 and x["nome"] not in quit:
                quit[x["nome"]] = mes
    return mes, round(juros), quit


BOLA = sim(VERBA, lambda x: x["saldo"])
AVAL = sim(VERBA, lambda x: -x["taxa"])
MIN = sim(MINIMOS, lambda x: x["saldo"])
assert BOLA == (14, 3405, {"Crediário da loja": 3, "Cartão parcelado": 10, "Empréstimo pessoal": 14}), BOLA
assert AVAL[:2] == (14, 3244) and AVAL[2]["Cartão parcelado"] == 9, AVAL
assert MIN[:2] == (25, 7275), MIN
ECON_AVAL = BOLA[1] - AVAL[1]
ECON_EXTRA = MIN[1] - AVAL[1]
assert (ECON_AVAL, ECON_EXTRA) == (161, 4031)
JUROS_MES1 = round(3000 * 0.08)
assert JUROS_MES1 == 240
EXTRA = VERBA - MINIMOS
assert EXTRA == 250


def b(fala, _c=None, **visual):
    d = {"fala": fala, "visual": visual or None}
    if _c:
        d["_c"] = _c if isinstance(_c, (list, tuple)) else [_c]
    return d


LONGO = dict(
 vid="20261210-como-sair-das-dividas-bola-de-neve-avalanche",
 titulo_youtube="Como sair das dívidas: bola de neve ou avalanche? (com contas)",
 descricao=("Um plano para sair das dívidas, com simulação: o raio-x das dívidas, como parar de aumentar o buraco, "
            "os métodos bola de neve e avalanche lado a lado, quanto custa pagar só o mínimo, como renegociar e o que "
            "mudou no rotativo do cartão com a Lei 14.690/2023.\n\n"
            "Juros usados na simulação são exemplos hipotéticos, só para ilustrar. Não é recomendação financeira."),
 hashtags=["#dividas", "#educacaoFinanceira", "#financasPessoais", "#dinheiro", "#sairDasDividas"],
 tags=["como sair das dívidas", "bola de neve dívidas", "método avalanche", "educação financeira", "rotativo do cartão",
       "renegociar dívidas", "finanças pessoais", "juros do cartão", "organizar dívidas"],
 comentario="Você prefere a bola de neve ou a avalanche? Me conta o porquê 👇",
 capitulos=True,
 blocos=[
  # 1 · gancho
  b("Você paga, paga, paga, e a dívida parece que não diminui nunca. Se você está nessa, respira. Dá pra sair, e com um plano bem mais simples do que parece.",
    tipo="titulo", rotulo="Dívidas", texto="Como sair das dívidas de vez", destaques=["sair"]),
  b("Hoje você vai ver como fazer o raio-x das suas dívidas, os dois métodos mais usados pra quitar, bola de neve e avalanche, com conta de verdade, e como renegociar.",
    tipo="lista", titulo="Neste vídeo", itens=["O raio-x das dívidas", "Bola de neve × avalanche", "Quanto custa pagar só o mínimo", "Como renegociar"]),
  b("Antes, uma distinção importante. Nem toda dívida é igual. Um financiamento de imóvel com juros mais baixos, pra algo que dura décadas, é bem diferente do rotativo do cartão, pago com juros altíssimos pra um gasto que já passou.",
    tipo="comparar", a={"titulo": "Mais controlada", "valor": "Juros baixos", "linhas": ["algo que dura, prazo longo"], "cor": "ouro"},
    b={"titulo": "A que mais pesa", "valor": "Juros altos", "linhas": ["consumo que já passou"], "cor": "vermelho"}),
  # 2 · raio-x
  b("O primeiro passo é olhar pra elas de frente.",
    tipo="titulo", rotulo="Capítulo 1", texto="O raio-x das dívidas", destaques=["raio-x"]),
  b("Pegue papel ou uma planilha e anote cada dívida, com quatro informações: quanto você ainda deve, os juros ao mês, a parcela mínima e o dia do vencimento.",
    tipo="lista", titulo="Pra cada dívida, anote", itens=["Quanto ainda deve", "Juros ao mês", "Parcela mínima", "Vencimento"]),
  b("Os juros você encontra no contrato, na fatura ou no aplicativo do banco, com o nome de taxa de juros ou custo efetivo total. Se não achar, ligue e pergunte. É seu direito saber.",
    tipo="frase", texto="Não sabe os juros? Pergunte. É seu direito.", destaques=["direito."]),
  b("Esse momento costuma assustar. Mas uma dívida com número é um problema com tamanho. E problema com tamanho dá pra resolver.",
    tipo="frase", texto="Dívida com número é problema com tamanho.", destaques=["tamanho."]),
  b("E aqui você entende por que a dívida não diminui. Num cartão de três mil reais a oito por cento ao mês, só de juros são duzentos e quarenta reais no primeiro mês.",
    tipo="numero", valor=JUROS_MES1, prefixo="R$ ", rotulo="de juros no 1º mês (exemplo)", antes="R$ 3.000 a 8% ao mês", cor="vermelho"),
  b("Se a parcela é de duzentos e cinquenta, só dez reais abatem a dívida de verdade. O resto é juros. É por isso que pagar só o mínimo parece não ter fim.",
    tipo="comparar", a={"titulo": "Vai pros juros", "valor": "R$ 240", "linhas": ["da parcela de R$ 250"], "cor": "vermelho"},
    b={"titulo": "Abate a dívida", "valor": "R$ 10", "linhas": ["no 1º mês"], "cor": "verde"}),
  # 3 · parar de cavar
  b("Segundo passo: pare de cavar o buraco.",
    tipo="titulo", rotulo="Capítulo 2", texto="Pare de cavar o buraco", destaques=["buraco"]),
  b("Enquanto você paga as dívidas antigas, não pode entrar dívida nova. Isso quer dizer: guardar o cartão por um tempo, não parcelar nada novo e não pegar empréstimo pra pagar o dia a dia.",
    tipo="lista", titulo="Enquanto quita", itens=["Cartão guardado por um tempo", "Nada de parcelamento novo", "Sem empréstimo pro dia a dia"]),
  b("E monte uma mini reserva, de uns mil reais ou de um mês de gastos básicos. Assim, se o carro quebrar no meio do caminho, você não volta pro cartão.",
    tipo="frase", texto="Uma mini reserva evita voltar pro cartão.", destaques=["mini", "reserva"]),
  b("E uma ordem de prioridade que pouca gente fala: antes das dívidas, vêm as contas que mantêm a vida funcionando. Moradia, luz, água, comida e transporte pro trabalho.",
    tipo="lista", titulo="Primeiro, o essencial", itens=["Moradia", "Luz e água", "Comida", "Transporte pro trabalho"]),
  b("Entre as dívidas, atenção especial às que têm um bem como garantia, como financiamento de carro ou de imóvel. Atrasar essas pode significar perder o bem.",
    tipo="aviso", texto="Dívida com garantia: atrasar pode custar o bem."),
  # 4 · exemplo
  b("Agora vamos a um exemplo com números. Imagina alguém com três dívidas.",
    tipo="titulo", rotulo="Capítulo 3", texto="O exemplo", destaques=["exemplo"]),
  b("Um cartão parcelado de três mil reais, a oito por cento ao mês. Um crediário de loja de oitocentos reais, a cinco por cento. E um empréstimo pessoal de cinco mil, a três e meio por cento ao mês.", [1, 2],
    tipo="barras", titulo="As 3 dívidas (juros de exemplo)", prefixo="R$ ", casas=0,
    itens=[{"rotulo": "Cartão parcelado · 8% ao mês", "valor": 3000, "cor": "vermelho"},
           {"rotulo": "Crediário · 5% ao mês", "valor": 800, "cor": "ouro"},
           {"rotulo": "Empréstimo · 3,5% ao mês", "valor": 5000, "cor": "ouro"}]),
  b("Somando, são oito mil e oitocentos reais. As parcelas mínimas dão seiscentos e cinquenta por mês. E essa pessoa organizou o orçamento e consegue pôr novecentos por mês nas dívidas.", [1, 2],
    tipo="comparar", a={"titulo": "Mínimos somados", "valor": "R$ 650", "linhas": ["por mês"], "cor": "ouro"},
    b={"titulo": "Cabe no orçamento", "valor": "R$ 900", "linhas": ["por mês"], "cor": "verde"}),
  b("Ou seja: ela paga todos os mínimos e ainda sobram duzentos e cinquenta reais por mês pra atacar uma dívida. A pergunta é: qual?",
    tipo="numero", valor=EXTRA, prefixo="R$ ", rotulo="extra por mês pra atacar uma dívida", antes="Além dos mínimos"),
  # 5 · bola de neve
  b("O primeiro método é a bola de neve.",
    tipo="titulo", rotulo="Capítulo 4", texto="Método bola de neve", destaques=["bola", "de", "neve"]),
  b("Você paga o mínimo de todas e joga o dinheiro extra na dívida de menor valor, não importa os juros. Quando ela acaba, a parcela dela se junta ao extra e vai pra próxima menor. A bola vai crescendo.", 1,
    tipo="lista", titulo="Bola de neve", itens=["Mínimo em todas", "Extra na MENOR dívida", "Quitou? Soma a parcela e vai pra próxima"]),
  b("No exemplo, o crediário de oitocentos reais acaba já no terceiro mês. Depois cai o cartão, no décimo mês, e o empréstimo, no décimo quarto. Total pago em juros: três mil quatrocentos e cinco reais.", 1,
    tipo="numero", valor=BOLA[1], prefixo="R$ ", rotulo="em juros · livre em 14 meses", antes="Bola de neve (exemplo)", cor="ouro"),
  b("Repara no efeito bola de neve: quando o crediário acaba, os cem reais da parcela dele se somam aos duzentos e cinquenta de extra. São trezentos e cinquenta a mais indo pro cartão todo mês.",
    tipo="numero", valor=350, prefixo="R$ ", rotulo="a mais no cartão depois do 3º mês", antes="R$ 250 + R$ 100 do crediário"),
  b("A força desse método é psicológica. Ver uma dívida sumir logo no começo dá ânimo pra continuar. E desistir no meio é o maior risco de qualquer plano.",
    tipo="frase", texto="Uma vitória rápida dá força pra continuar.", destaques=["vitória"]),
  # 6 · avalanche
  b("O segundo método é a avalanche.",
    tipo="titulo", rotulo="Capítulo 5", texto="Método avalanche", destaques=["avalanche"]),
  b("Aqui o extra vai pra dívida com os maiores juros. No exemplo, o cartão, a oito por cento ao mês. Ele acaba no nono mês, o crediário também, e o empréstimo no décimo quarto.", 1,
    tipo="lista", titulo="Avalanche", itens=["Mínimo em todas", "Extra na dívida de MAIOR juro", "Quitou? Soma a parcela e vai pra próxima"]),
  b("Total pago em juros: três mil duzentos e quarenta e quatro reais. Cento e sessenta e um a menos do que na bola de neve.", 1,
    tipo="barras", titulo="Juros pagos no exemplo", prefixo="R$ ", casas=0,
    itens=[{"rotulo": "Bola de neve", "valor": BOLA[1], "cor": "ouro"}, {"rotulo": "Avalanche", "valor": AVAL[1], "cor": "verde"}]),
  b("O preço é a paciência: na avalanche, a primeira dívida só some no nono mês. Se você precisa ver resultado rápido pra não desistir, isso pesa.",
    tipo="frase", texto="Avalanche: a primeira vitória demora mais.", destaques=["demora"]),
  b("Matematicamente, a avalanche sempre empata ou ganha. Quanto maior a diferença entre os juros das dívidas, maior a vantagem dela.",
    tipo="frase", texto="Na matemática, a avalanche empata ou ganha.", destaques=["avalanche"]),
  # 7 · qual escolher + só o mínimo
  b("Então qual escolher?",
    tipo="titulo", rotulo="Capítulo 6", texto="Qual escolher?", destaques=["escolher?"]),
  b("Se você precisa de motivação, e já tentou e desistiu antes, a bola de neve. Se você é disciplinado e quer pagar menos juros, a avalanche. Os dois funcionam. O que não funciona é não ter plano.",
    tipo="comparar", a={"titulo": "Bola de neve", "valor": "Motivação", "linhas": ["vitória rápida"], "cor": "ouro"},
    b={"titulo": "Avalanche", "valor": "Menos juros", "linhas": ["mais disciplina"], "cor": "verde"}),
  b("Porque olha o que acontece se essa pessoa pagar só os mínimos, sem nenhum extra. Ela levaria vinte e cinco meses pra sair, em vez de catorze.", 2,
    tipo="comparar", a={"titulo": "Só o mínimo", "valor": "25 meses", "linhas": ["R$ 650 por mês"], "cor": "vermelho"},
    b={"titulo": "Com R$ 250 extra", "valor": "14 meses", "linhas": ["R$ 900 por mês"], "cor": "verde"}),
  b("E pagaria sete mil duzentos e setenta e cinco reais só de juros. Mais de quatro mil reais a mais do que na avalanche. Tudo isso por causa de duzentos e cinquenta reais por mês.", 2,
    tipo="barras", titulo="Juros pagos no exemplo", prefixo="R$ ", casas=0,
    itens=[{"rotulo": "Só o mínimo", "valor": MIN[1], "cor": "vermelho"}, {"rotulo": "Bola de neve", "valor": BOLA[1], "cor": "ouro"},
           {"rotulo": "Avalanche", "valor": AVAL[1], "cor": "verde"}]),
  b("Cada real extra que você consegue pôr na dívida economiza juros e encurta o caminho. Por isso vale caçar dinheiro no orçamento, como a gente viu no vídeo da regra cinquenta, trinta, vinte.", 2,
    tipo="frase", texto="Cada real extra encurta o caminho.", destaques=["encurta"]),
  b("Lembrando: os juros e os prazos aqui são exemplos hipotéticos. Faça a conta com os números das suas dívidas.",
    tipo="aviso", texto="Juros do exemplo são hipotéticos."),
  b("E onde achar esse dinheiro extra? Algumas ideias: vender coisas paradas em casa, uma renda extra por um tempo, e mandar direto pra dívida dinheiros que chegam de vez em quando, como o décimo terceiro ou a restituição do imposto de renda.",
    tipo="lista", titulo="Dinheiro extra pras dívidas", itens=["Vender o que está parado", "Renda extra temporária", "13º salário", "Restituição do IR"]),
  b("Esses valores de uma vez só podem adiantar meses do plano. Numa dívida a oito por cento ao mês, cada real pago antes deixa de render juros contra você.",
    tipo="frase", texto="Dinheiro de uma vez pode adiantar meses.", destaques=["meses."]),
  # 8 · renegociar
  b("Agora, um atalho que pouca gente usa: renegociar.",
    tipo="titulo", rotulo="Capítulo 7", texto="Renegociar", destaques=["Renegociar"]),
  b("Ligue ou entre no aplicativo e peça condições melhores: desconto pra quitar à vista, juros menores ou mais prazo. Banco prefere receber menos do que não receber.",
    tipo="lista", titulo="O que pedir", itens=["Desconto pra quitar à vista", "Juros menores", "Mais prazo, se a parcela não cabe"]),
  b("Antes de ligar, saiba exatamente quanto cabe no seu bolso por mês. Não aceite uma parcela que não cabe só pra se livrar da ligação. E peça a proposta por escrito, com o custo efetivo total.",
    tipo="lista", titulo="Antes de renegociar", itens=["Saiba quanto cabe por mês", "Não aceite parcela que não cabe", "Proposta por escrito, com o CET"]),
  b("Outra estratégia é trocar dívida cara por dívida mais barata. Por exemplo, usar um empréstimo com juros menores pra quitar o cartão. Mas só faz sentido se os juros forem bem menores e se você não voltar a usar o cartão.",
    tipo="comparar", a={"titulo": "Troca boa", "valor": "Juros menores", "linhas": ["e o cartão guardado"], "cor": "verde"},
    b={"titulo": "Armadilha", "valor": "Duas dívidas", "linhas": ["se voltar a usar o cartão"], "cor": "vermelho"}),
  b("E existe também a portabilidade de crédito: levar a sua dívida pra outra instituição que ofereça juros menores. Vale pesquisar e comparar antes de fechar.",
    tipo="frase", texto="Portabilidade: leve a dívida pra juros menores.", destaques=["Portabilidade:"]),
  # 9 · lei do rotativo
  b("E uma regra que pouca gente conhece sobre o rotativo do cartão.", 3,
    tipo="titulo", rotulo="Seus direitos", texto="A dívida do cartão tem teto", destaques=["teto"]),
  b("Desde janeiro de dois mil e vinte e quatro, pela Lei catorze mil seiscentos e noventa, os juros e encargos do rotativo e do parcelamento da fatura, somados, não podem passar de cem por cento do valor original da dívida.", 3,
    tipo="numero", valor=100, prefixo="", sufixo="%", rotulo="do valor original: o teto dos juros e encargos", antes="Rotativo e parcelamento da fatura"),
  b("Na prática, uma dívida de mil reais no rotativo pode chegar, no máximo, a dois mil. Não é pouco, mas acabou aquela dívida que crescia sem limite.", 3,
    tipo="comparar", a={"titulo": "Dívida original", "valor": "R$ 1.000", "linhas": ["no rotativo"], "cor": "ouro"},
    b={"titulo": "Teto com juros", "valor": "R$ 2.000", "linhas": ["no máximo"], "cor": "vermelho"}),
  b("Mesmo assim, o rotativo continua sendo um dos créditos mais caros que existem. A melhor regra continua sendo: pagou o mínimo da fatura, corra pra resolver o resto.", 3,
    tipo="aviso", texto="O rotativo segue entre os créditos mais caros."),
  b("E se você divide a casa com alguém, coloque essa pessoa no plano. Dívida escondida vira briga. Dívida conversada vira meta em comum, e fica bem mais fácil cortar gastos quando todo mundo sabe o porquê.",
    tipo="frase", texto="Dívida conversada vira meta em comum.", destaques=["meta"]),
  # 10 · golpes
  b("E cuidado com golpes. Desconfie de quem promete limpar o seu nome cobrando antes, de boletos de acordo que chegam por mensagem, e de links que você não pediu. Renegocie pelos canais oficiais do credor.",
    tipo="lista", titulo="Cuidado com golpes", itens=["Taxa antecipada pra limpar nome", "Boleto de acordo por mensagem", "Link que você não pediu"]),
  b("E se o seu nome já está negativado? Pelo Código de Defesa do Consumidor, o registro em cadastro de inadimplentes não pode passar de cinco anos. Mas atenção: o nome sair do cadastro não quer dizer que a dívida sumiu.",
    tipo="comparar", a={"titulo": "Cadastro negativo", "valor": "Até 5 anos", "linhas": ["Código de Defesa do Consumidor"], "cor": "ouro"},
    b={"titulo": "A dívida", "valor": "Continua", "linhas": ["pode ser cobrada e negociada"], "cor": "vermelho"}),
  b("Outra dúvida comum: tenho uma reserva, uso pra quitar? Se a dívida tem juros altos, muitas vezes vale usar parte dela, mas mantenha pelo menos uma mini reserva. Sem nada guardado, o próximo imprevisto volta pro cartão.",
    tipo="frase", texto="Pode usar a reserva, mas guarde uma mini reserva.", destaques=["mini"]),
  b("E quando a última dívida acabar? Não deixe o dinheiro das parcelas se espalhar no dia a dia. Continue guardando o mesmo valor todo mês, agora pra você: primeiro completando a reserva de emergência, depois pros seus objetivos.",
    tipo="titulo", rotulo="Depois", texto="Quitou tudo? Pague você mesmo.", destaques=["você"]),
  b("Novecentos reais por mês que antes iam pro banco agora trabalham a seu favor. É aí que a sua vida financeira vira de verdade.",
    tipo="numero", valor=VERBA, prefixo="R$ ", rotulo="por mês agora trabalhando pra você", antes="Depois das dívidas", cor="verde"),
  # 11 · erros + resumo
  b("Antes de fechar, três erros que mantêm muita gente presa nas dívidas.",
    tipo="titulo", rotulo="Cuidado", texto="3 erros que prendem nas dívidas", destaques=["3", "erros"]),
  b("Erro um: pagar um pouquinho de cada dívida sem estratégia. Espalhar o extra em todas faz nenhuma acabar logo.",
    tipo="frase", texto="Extra espalhado não quita nenhuma.", destaques=["nenhuma."]),
  b("Erro dois: quitar uma dívida e já abrir outra. O espaço que sobrou no orçamento tem que ir pra próxima dívida, não pra compra nova.",
    tipo="frase", texto="Quitou uma? O dinheiro vai pra próxima.", destaques=["próxima."]),
  b("E erro três: esconder o problema. De si mesmo, da família, do banco. Quanto antes você olha pros números e conversa, mais opções você tem.",
    tipo="aviso", texto="Esconder a dívida só reduz as suas opções."),
  b("Resumindo: faça o raio-x, pare de cavar, monte uma mini reserva, escolha bola de neve ou avalanche, coloque todo extra possível e renegocie o que der.",
    tipo="lista", titulo="Resumo", itens=["Raio-x das dívidas", "Pare de cavar", "Mini reserva", "Bola de neve ou avalanche", "Renegocie"]),
  b("Lembrando: este canal não recomenda nenhum produto ou banco específico. A ideia é você entender como funciona e decidir com segurança.",
    tipo="aviso", texto="Não é recomendação financeira."),
  b("Se esse vídeo te ajudou, se inscreve no canal e ativa o sininho. E me conta aqui embaixo: você vai de bola de neve ou de avalanche?",
    tipo="fim", texto="Se inscreva pra descomplicar o seu dinheiro"),
 ],
 fontes=["https://www.planalto.gov.br/ccivil_03/_ato2023-2026/2023/lei/l14690.htm",
         "https://www.bcb.gov.br/cidadaniafinanceira",
         "https://www.bcb.gov.br/meubc/faqs/p/o-que-e-portabilidade-de-credito"],
)

CORTES = [
 dict(titulo_youtube="Bola de neve ou avalanche: qual quita a dívida mais rápido? 🧮 #shorts",
      descricao="Três dívidas, R$ 900 por mês: a bola de neve paga primeiro a menor dívida, a avalanche ataca os maiores juros. A simulação completa está no vídeo do canal. Juros de exemplo, hipotéticos.",
      tags=["bola de neve", "método avalanche", "sair das dívidas", "educação financeira", "shorts"],
      hashtags=["#dividas", "#educacaoFinanceira", "#dinheiro", "#shorts"],
      comentario="Você iria de bola de neve ou de avalanche? 👇"),
 dict(titulo_youtube="Pagar só o mínimo das dívidas custa caro (fiz a conta) 😬 #shorts",
      descricao="Pagando só os mínimos, 25 meses e R$ 7.275 de juros. Com R$ 250 a mais por mês, 14 meses. A conta completa está no vídeo do canal. Juros de exemplo, hipotéticos.",
      tags=["dívidas", "pagar o mínimo", "juros", "educação financeira", "shorts"],
      hashtags=["#dividas", "#juros", "#financasPessoais", "#shorts"],
      comentario="Quanto você consegue pôr a mais por mês nas dívidas? 👇"),
 dict(titulo_youtube="A dívida do cartão não pode mais que dobrar: a lei do rotativo ⚖️ #shorts",
      descricao="Desde 2024, pela Lei 14.690/2023, juros e encargos do rotativo e do parcelamento da fatura não podem passar de 100% do valor original da dívida. O plano pra sair das dívidas está no vídeo do canal.",
      tags=["rotativo do cartão", "lei 14690", "cartão de crédito", "juros", "shorts"],
      hashtags=["#cartaoDeCredito", "#rotativo", "#dividas", "#shorts"],
      comentario="Você sabia dessa regra? 👇"),
]
for k, ct in enumerate(CORTES, 1):
    ct["blocos"] = [i for i, bl in enumerate(LONGO["blocos"]) if k in bl.get("_c", [])]
for bl in LONGO["blocos"]:
    bl.pop("_c", None)
LONGO["cortes"] = CORTES
LONGO["capa"] = {"tipo": "capa", "rotulo": "Sair das dívidas", "de": "R$ 8.800 devendo", "para": "LIVRE EM 14 MESES", "rodape": "Bola de neve ou avalanche?"}

if __name__ == "__main__":
    from escritorio import comum
    cid = "financas"
    x = LONGO
    vid = x["vid"]; r = {k: v for k, v in x.items() if k != "vid"}
    pal = sum(len(b["fala"].split()) for b in r["blocos"])
    print(vid, len(r["blocos"]), "blocos", pal, "palavras", f"~{pal / 3.12 / 60 + len(r['blocos']) * 0.35 / 60:.1f} min")
    for k, ct in enumerate(r["cortes"], 1):
        w = sum(len(r["blocos"][i]["fala"].split()) for i in ct["blocos"])
        print(f"  corte {k}: blocos {ct['blocos']} · {w} palavras · ~{w / 3.12 + 3:.0f}s · {ct['titulo_youtube']}")
    if "--gravar" in sys.argv:
        r["tema"] = r["titulo_youtube"]
        comum.gravar_json(comum.pasta(cid, vid) / "roteiro.json", r)
        comum.mudar_estado(cid, vid, "roteiro", titulo=r["titulo_youtube"]); comum.mudar_estado(cid, vid, "pronto")
