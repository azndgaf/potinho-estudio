"""Finanças Descomplicadas · vídeo 7 (longo ~9-10 min) + 3 cortes: SAC ou Price no financiamento.
Matemática financeira com números HIPOTÉTICOS (R$ 200 mil, 20 anos, 1% ao mês), contas em código.
Fatos conferidos em 10/12/2026: portabilidade de crédito (inclusive imobiliário) pela Resolução CMN 4.292/2013; na Caixa a parcela do financiamento pode ser de até 30% da renda familiar bruta
(página de financiamento de imóveis da Caixa) e é possível contratar SAC ou Price (perguntas frequentes da Caixa).
Na vida real ainda entram seguros obrigatórios, tarifas e correção (ex.: TR): isso é dito no vídeo."""
import math
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")

V, I, N = 200_000, 0.01, 240
PMT = V * I / (1 - (1 + I) ** -N)
assert round(PMT, 2) == 2202.17
TOT_P = PMT * N
JUR_P = TOT_P - V
assert round(JUR_P) == 328521
AM = V / N
assert round(AM, 2) == 833.33
SAC1 = AM + V * I
assert round(SAC1, 2) == 2833.33
SACN = AM + AM * I
assert round(SACN, 2) == 841.67
JUR_S = I * V * (N + 1) / 2
assert JUR_S == 241000
DIF = JUR_P - JUR_S
assert round(DIF) == 87521
CRUZA = next(k for k in range(1, N + 1) if AM + I * (V - AM * (k - 1)) < PMT)
assert CRUZA == 77
SALDO_S5 = V - AM * 60
SALDO_P5 = PMT * (1 - (1 + I) ** -(N - 60)) / I
assert (round(SALDO_S5), round(SALDO_P5)) == (150000, 183489)
RENDA_S, RENDA_P = SAC1 / 0.3, PMT / 0.3
assert (round(RENDA_S), round(RENDA_P)) == (9444, 7341)
# amortização extra de R$ 10 mil no mês 12 (Price): reduzir prazo x reduzir parcela
s = V
for _ in range(12):
    s = s * (1 + I) - PMT
s -= 10_000
REST = -math.log(1 - s * I / PMT) / math.log(1 + I)
MESES_A_MENOS = (N - 12) - REST
assert round(MESES_A_MENOS) == 37
ECON_PRAZO = MESES_A_MENOS * PMT - 10_000
assert round(ECON_PRAZO, -3) == 71000
NOVA_PARC = s * I / (1 - (1 + I) ** -(N - 12))
ECON_PARC = (PMT - NOVA_PARC) * (N - 12) - 10_000
assert round(ECON_PARC, -3) == 15000


JUR_S_180 = I * 180_000 * (N + 1) / 2
assert JUR_S_180 == 216900
JUR_S_15A = I * V * (180 + 1) / 2
assert JUR_S_15A == 181000
SAC1_15A = V / 180 + V * I
assert round(SAC1_15A, 2) == 3111.11
SERIE_SAC = [round(AM + I * (V - AM * (k - 1))) for k in range(1, N + 1, 24)] + [round(SACN)]


def b(fala, _c=None, **visual):
    d = {"fala": fala, "visual": visual or None}
    if _c:
        d["_c"] = _c if isinstance(_c, (list, tuple)) else [_c]
    return d


def rs(x):
    return "R$ " + f"{x:,.0f}".replace(",", ".")


LONGO = dict(
 vid="20261213-sac-ou-price-financiamento",
 titulo_youtube="SAC ou Price? A escolha que muda dezenas de milhares no seu financiamento",
 descricao=("SAC ou Tabela Price no financiamento: como cada um funciona, por que um paga bem menos juros, por que o outro "
            "começa com parcela menor, o que acontece com o saldo devedor e a dica da amortização extra que pode economizar "
            "dezenas de milhares de reais.\n\nValores, prazo e juros dos exemplos são hipotéticos, só para ilustrar. "
            "Simule sempre no seu banco, com seguros, tarifas e correção. Não é recomendação financeira."),
 hashtags=["#financiamento", "#educacaoFinanceira", "#casaPropria", "#financasPessoais", "#dinheiro"],
 tags=["SAC ou Price", "tabela Price", "tabela SAC", "financiamento imobiliário", "amortização", "amortização extra",
       "saldo devedor", "casa própria", "educação financeira"],
 comentario="Você escolheria SAC ou Price? 👇",
 capitulos=True,
 chave_tema="sac vs price amortization mortgage brazil",
 blocos=[
  b("Na hora de financiar um imóvel, o banco faz uma pergunta que quase ninguém entende: SAC ou Price? E essa escolha, num financiamento comum, pode mudar dezenas de milhares de reais.",
    tipo="titulo", rotulo="Financiamento", texto="SAC ou Price?", destaques=["Price?"]),
  b("Hoje você vai entender como cada sistema funciona, quanto juros cada um cobra, por que um começa mais caro e termina mais barato, e a dica que pode encurtar anos do seu financiamento.",
    tipo="lista", titulo="Neste vídeo", itens=["Como funciona cada um", "Quanto juros cada um cobra", "O saldo devedor", "A amortização extra"]),
  # 1 · parcela = juros + amortização
  b("Primeiro, o básico.",
    tipo="titulo", rotulo="Capítulo 1", texto="O que tem dentro da parcela", destaques=["parcela"]),
  b("Toda parcela de financiamento tem duas partes. Os juros, que são o preço do dinheiro emprestado. E a amortização, que é o pedaço que realmente diminui a sua dívida.",
    tipo="comparar", a={"titulo": "Juros", "valor": "Preço", "linhas": ["do dinheiro emprestado"], "cor": "vermelho"},
    b={"titulo": "Amortização", "valor": "Abate", "linhas": ["a dívida de verdade"], "cor": "verde"}),
  b("E os juros de cada mês são calculados sobre o que você ainda deve, o saldo devedor. Quanto mais rápido o saldo cai, menos juros você paga. Guarda essa frase, porque ela explica tudo.",
    tipo="aviso", texto="Saldo cai mais rápido = menos juros."),
  b("A diferença entre SAC e Price é só esta: como a amortização é distribuída ao longo do tempo.",
    tipo="frase", texto="A diferença: como você amortiza.", destaques=["amortiza."]),
  # 2 · exemplo
  b("Vamos usar um exemplo pra tudo ficar concreto. Duzentos mil reais financiados em vinte anos, com juros de exemplo de um por cento ao mês. Sem seguros e sem correção, só pra comparar os sistemas.",
    tipo="lista", titulo="Exemplo (hipotético)", itens=["R$ 200 mil financiados", "20 anos · 240 parcelas", "1% ao mês de juros", "Sem seguros e correção"]),
  # 3 · price
  b("Começando pela Tabela Price.",
    tipo="titulo", rotulo="Capítulo 2", texto="Tabela Price", destaques=["Price"]),
  b("Na Price, a parcela é igual do começo ao fim. No nosso exemplo, uns dois mil, duzentos e dois reais por mês, durante vinte anos.", 1,
    tipo="numero", valor=round(PMT), prefixo="R$ ", sufixo=" por mês", casas=0, rotulo="a parcela fica igual nas 240 vezes", antes="Tabela Price (exemplo)"),
  b("Parece ótimo pra planejar. Mas tem um detalhe: no começo, quase toda a parcela é juros. Na primeira, são dois mil reais de juros e só uns duzentos de amortização.",
    tipo="comparar", a={"titulo": "Juros", "valor": "R$ 2.000", "linhas": ["na 1ª parcela"], "cor": "vermelho"},
    b={"titulo": "Amortização", "valor": f"R$ {PMT - 2000:,.0f}".replace(",", "."), "linhas": ["na 1ª parcela"], "cor": "verde"}),
  b("Como a dívida cai devagar no começo, os juros ficam altos por muito tempo. No fim dos vinte anos, só de juros, a Price cobra uns trezentos e vinte e oito mil reais.", 1,
    tipo="numero", valor=round(JUR_P), prefixo="R$ ", casas=0, rotulo="só de juros em 20 anos", antes="Tabela Price (exemplo)", cor="vermelho"),
  # 4 · sac
  b("Agora o SAC, o Sistema de Amortização Constante.",
    tipo="titulo", rotulo="Capítulo 3", texto="SAC", destaques=["SAC"]),
  b("No SAC, a amortização é sempre a mesma: os duzentos mil divididos por duzentas e quarenta parcelas, uns oitocentos e trinta e três reais por mês. Os juros vêm por cima.",
    tipo="numero", valor=round(AM), prefixo="R$ ", sufixo=" por mês", casas=0, rotulo="de amortização fixa (R$ 200 mil ÷ 240)", antes="SAC (exemplo)"),
  b("Por isso a primeira parcela é mais alta: uns dois mil, oitocentos e trinta e três reais. Mas, como a dívida cai igual todo mês, os juros diminuem e a parcela vai caindo, até uns oitocentos e quarenta reais no fim.", 1,
    tipo="comparar", a={"titulo": "1ª parcela", "valor": rs(SAC1), "linhas": ["SAC"], "cor": "vermelho"},
    b={"titulo": "Última parcela", "valor": rs(SACN), "linhas": ["SAC"], "cor": "verde"}),
  b("E o total de juros no SAC? Uns duzentos e quarenta e um mil reais. A diferença pra Price passa de oitenta e sete mil reais, no mesmo financiamento.", 1,
    tipo="numero", valor=round(DIF), prefixo="R$ ", casas=0, rotulo="a menos de juros no SAC", antes=f"Price {rs(JUR_P)} × SAC {rs(JUR_S)}", cor="verde"),
  b("Olhando parcela por parcela fica claro. A do SAC começa em uns dois mil e oitocentos e vai descendo, ano após ano, até perto de oitocentos e quarenta. A da Price fica parada nos dois mil e duzentos.",
    tipo="linha", titulo="Parcela do SAC ao longo de 20 anos (exemplo)", valores=SERIE_SAC, eixo=["Início", "10 anos", "20 anos"]),
  # 5 · por que
  b("Por que tanta diferença? Lembra da frase: saldo caindo mais rápido, menos juros.",
    tipo="titulo", rotulo="Capítulo 4", texto="O saldo devedor", destaques=["saldo"]),
  b("Depois de cinco anos, no SAC você deve cento e cinquenta mil. Na Price, ainda deve uns cento e oitenta e três mil. São mais de trinta mil reais de diferença no que falta pagar, sobre os quais os juros continuam correndo.",
    tipo="comparar", a={"titulo": "SAC em 5 anos", "valor": rs(SALDO_S5), "linhas": ["ainda deve"], "cor": "verde"},
    b={"titulo": "Price em 5 anos", "valor": rs(SALDO_P5), "linhas": ["ainda deve"], "cor": "vermelho"}),
  b("E tem um ponto de virada. No nosso exemplo, a partir da parcela setenta e sete, mais ou menos no sétimo ano, a parcela do SAC fica menor que a da Price. E segue caindo até o fim.",
    tipo="numero", valor=CRUZA, prefixo="parcela ", casas=0, rotulo="a partir daqui o SAC fica mais barato que a Price", antes="Ponto de virada (exemplo)"),
  # 6 · por que alguém escolhe price
  b("Então por que alguém escolheria a Price?",
    tipo="titulo", rotulo="Capítulo 5", texto="Quando a Price faz sentido", destaques=["Price"]),
  b("Por causa da primeira parcela. Na Caixa, por exemplo, a parcela pode ser de até trinta por cento da renda familiar bruta. Com a primeira parcela do SAC, de dois mil, oitocentos e trinta e três, a renda precisaria ser de uns nove mil, quatrocentos e quarenta e quatro reais.", 3,
    tipo="comparar", a={"titulo": "Renda pro SAC", "valor": rs(RENDA_S), "linhas": ["1ª parcela ≤ 30%"], "cor": "vermelho"},
    b={"titulo": "Renda pra Price", "valor": rs(RENDA_P), "linhas": ["1ª parcela ≤ 30%"], "cor": "ouro"}),
  b("Já na Price, com a parcela de dois mil, duzentos e dois, bastaria uns sete mil, trezentos e quarenta e um. Ou seja: a Price facilita a aprovação e deixa o orçamento mais folgado no começo.", 3,
    tipo="frase", texto="Price: aprova com renda menor.", destaques=["renda", "menor."]),
  b("Também faz sentido pra quem espera que a renda cresça pouco e quer previsibilidade. Ou pra quem tem certeza de que vai amortizar com força nos primeiros anos. Mas, se a parcela do SAC cabe no seu bolso, ele quase sempre sai mais barato no total.", 3,
    tipo="aviso", texto="Se o SAC cabe no bolso, ele costuma sair mais barato."),
  # 7 · amortização extra
  b("Antes da dica principal, duas alavancas que valem pros dois sistemas.",
    tipo="titulo", rotulo="Capítulo 6", texto="Entrada e prazo", destaques=["Entrada", "prazo"]),
  b("Primeira: a entrada. Cada real a mais de entrada é um real a menos de dívida, rendendo juros por vinte anos. No SAC do exemplo, financiar cento e oitenta mil em vez de duzentos derruba os juros totais em uns vinte e quatro mil reais.",
    tipo="numero", valor=JUR_S - JUR_S_180, prefixo="R$ ", casas=0, rotulo="a menos de juros com R$ 20 mil a mais de entrada", antes="SAC, mesmo prazo e juros (exemplo)", cor="verde"),
  b("Segunda: o prazo. No SAC, se em vez de vinte anos fossem quinze, os juros cairiam de duzentos e quarenta e um mil pra cento e oitenta e um mil. Mas a primeira parcela subiria pra uns três mil, cento e onze reais.",
    tipo="comparar", a={"titulo": "SAC em 20 anos", "valor": rs(JUR_S), "linhas": ["de juros · 1ª parcela " + rs(SAC1)], "cor": "ouro"},
    b={"titulo": "SAC em 15 anos", "valor": rs(JUR_S_15A), "linhas": ["de juros · 1ª parcela " + rs(SAC1_15A)], "cor": "verde"}),
  b("Ou seja, prazo menor economiza muito, mas exige parcela maior. Uma saída comum é contratar um prazo mais longo, com parcela confortável, e ir amortizando por conta própria. Que é justamente a próxima dica.",
    tipo="frase", texto="Prazo longo + amortizar por conta própria.", destaques=["amortizar"]),
  b("E agora a dica mais valiosa do vídeo: a amortização extra.",
    tipo="titulo", rotulo="Capítulo 7", texto="A amortização extra", destaques=["extra"]),
  b("Em quase todo financiamento você pode pagar um valor a mais pra abater o saldo devedor. E aí o banco pergunta: você quer reduzir o prazo ou reduzir a parcela?", 2,
    tipo="comparar", a={"titulo": "Opção 1", "valor": "Reduzir prazo", "linhas": ["mesma parcela, menos meses"], "cor": "verde"},
    b={"titulo": "Opção 2", "valor": "Reduzir parcela", "linhas": ["mesmo prazo, parcela menor"], "cor": "ouro"}),
  b("Vamos ver no exemplo da Price. Você paga dez mil reais a mais no fim do primeiro ano. Se escolher reduzir o prazo, o financiamento acaba uns trinta e sete meses antes. Descontando os dez mil, a economia passa de setenta mil reais.", 2,
    tipo="numero", valor=round(ECON_PRAZO, -3), prefixo="~ R$ ", casas=0, rotulo=f"economizados reduzindo o prazo (~{MESES_A_MENOS:.0f} meses a menos)", antes="R$ 10 mil extras no mês 12 (exemplo)", cor="verde"),
  b("Se escolher reduzir a parcela, ela cai uns cento e onze reais por mês. Também ajuda. Mas a economia total fica em uns quinze mil. Bem menos.", 2,
    tipo="comparar", a={"titulo": "Reduzir prazo", "valor": "~ R$ 71 mil", "linhas": ["economia total"], "cor": "verde"},
    b={"titulo": "Reduzir parcela", "valor": "~ R$ 15 mil", "linhas": ["economia total"], "cor": "ouro"}),
  b("Por quê? Porque reduzindo o prazo, você corta justamente as últimas parcelas, as que iam carregar juros por mais tempo. Então, se o orçamento estiver tranquilo, reduzir o prazo costuma ser o caminho que mais economiza.", 2,
    tipo="aviso", texto="Sobrou dinheiro? Reduzir o prazo economiza mais."),
  b("E a amortização extra pode vir de vários lugares: décimo terceiro, restituição do imposto de renda, um bônus. E em financiamentos habitacionais, em muitos casos dá pra usar o FGTS pra amortizar, seguindo as regras do programa.",
    tipo="lista", titulo="De onde tirar a amortização", itens=["13º salário", "Restituição do IR", "Bônus e PLR", "FGTS (regras próprias)"]),
  b("E como acompanhar isso no seu contrato? Peça ao banco a planilha de evolução do financiamento. Ela mostra, mês a mês, quanto da parcela foi juros, quanto foi amortização e quanto ainda falta.",
    tipo="lista", titulo="Na planilha do banco", itens=["Parcela", "Juros do mês", "Amortização do mês", "Saldo devedor"]),
  b("Olhe principalmente a coluna da amortização. Se, no primeiro ano, ela é bem menor que os juros, você está no começo de uma Price ou de um prazo muito longo. É ali que uma amortização extra rende mais.",
    tipo="frase", texto="Amortização pequena no começo? Amortizar ali rende mais.", destaques=["rende", "mais."]),
  b("E mais uma carta na manga: a portabilidade. Se outro banco oferecer condições melhores, você pode levar o seu financiamento pra lá. A regra do Banco Central garante esse direito, e o banco atual pode fazer uma contraproposta.",
    tipo="frase", texto="Portabilidade: leve o financiamento pra outro banco.", destaques=["Portabilidade:"]),
  b("Vale fazer essa pesquisa de tempos em tempos, principalmente quando os juros da economia caem. Uma taxa menor por muitos anos pode significar uma economia grande, mesmo depois dos custos da troca.",
    tipo="aviso", texto="Juros caíram? Pesquise a portabilidade."),
  # 8 · vida real
  b("Agora, um aviso importante sobre a vida real.",
    tipo="titulo", rotulo="Capítulo 8", texto="O que o exemplo não mostra", destaques=["não", "mostra"]),
  b("No nosso exemplo, a parcela é só juros e amortização. Num financiamento de verdade, entram também os seguros obrigatórios, de morte e invalidez e de danos ao imóvel, tarifas, e muitas vezes uma correção do saldo, como a TR.",
    tipo="lista", titulo="Na parcela real", itens=["Seguros obrigatórios", "Tarifas", "Correção do saldo (ex.: TR)", "Juros e amortização"]),
  b("Por isso, compare sempre o Custo Efetivo Total, o CET, que soma tudo isso. Um banco com juros um pouco menores pode ter um CET maior por causa das outras cobranças.",
    tipo="frase", texto="Compare o CET, não só os juros.", destaques=["CET,"]),
  b("E faça a simulação nos sites dos bancos com o seu valor, o seu prazo e a sua renda. Eles mostram a tabela das duas opções, parcela por parcela.",
    tipo="frase", texto="Simule nos bancos: SAC e Price lado a lado.", destaques=["Simule"]),
  b("E tem uma situação em que o saldo devedor pesa muito: quando você quer vender o imóvel ou quitar antes. Quem está no SAC, depois de alguns anos, deve bem menos do que quem está na Price. E isso faz diferença na hora de negociar.",
    tipo="frase", texto="Vender ou quitar antes? O saldo devedor decide.", destaques=["saldo", "devedor"]),
  b("Pra fechar a parte prática, um checklist antes de assinar.",
    tipo="titulo", rotulo="Checklist", texto="Antes de assinar", destaques=["assinar"]),
  b("Simule SAC e Price no mesmo banco. Compare o CET entre bancos. Veja se a parcela do começo cabe com folga no orçamento. Confira as regras de amortização extra e de uso do FGTS. E não use toda a sua reserva de emergência na entrada.",
    tipo="lista", titulo="Antes de assinar", itens=["Simule SAC e Price", "Compare o CET", "Parcela com folga", "Regras de amortização e FGTS", "Mantenha a reserva"]),
  b("E lembre dos custos da compra que não entram no financiamento, como o imposto de transmissão e as taxas de cartório e registro. Eles variam de cidade pra cidade, então pergunte antes.",
    tipo="aviso", texto="ITBI, cartório e registro: inclua no planejamento."),
  # 9 · mitos
  b("Antes de fechar, dois mitos.",
    tipo="titulo", rotulo="Mitos", texto="2 mitos sobre SAC e Price", destaques=["mitos"]),
  b("Mito um: a Price cobra juros sobre juros e o SAC não. Na verdade, nos dois sistemas os juros de cada mês incidem sobre o saldo devedor. A Price paga mais juros no total porque o saldo cai mais devagar.",
    tipo="frase", texto="Os dois cobram juros sobre o saldo devedor.", destaques=["saldo", "devedor."]),
  b("Mito dois: parcela fixa quer dizer que nunca muda. Se o contrato tem correção, como a TR, ou seguros que mudam com a idade, a parcela real pode variar mesmo na Price.",
    tipo="frase", texto="'Parcela fixa' pode variar com correção e seguros.", destaques=["variar"]),
  # resumo e fim
  b("Resumindo: a Price tem parcela igual e facilita a aprovação, mas cobra mais juros no total. O SAC começa mais caro, cai todo mês e, no nosso exemplo, economiza mais de oitenta e sete mil. E se sobrar dinheiro, amortize reduzindo o prazo.",
    tipo="lista", titulo="Resumo", itens=["Price: parcela igual, mais juros", "SAC: começa alto, cai e economiza", "Compare o CET", "Amortize reduzindo prazo"]),
  b("Lembrando: os números deste vídeo são exemplos. Este canal não recomenda nenhum banco ou produto específico. A ideia é você entender a conta e escolher com consciência.",
    tipo="aviso", texto="Não é recomendação financeira."),
  b("Se esse vídeo te ajudou, se inscreve no canal e ativa o sininho. E me conta aqui embaixo: você escolheria SAC ou Price?",
    tipo="fim", texto="Se inscreva pra descomplicar o seu dinheiro"),
 ],
 fontes=["https://www.caixa.gov.br/voce/habitacao/financiamento-de-imoveis/Paginas/default.aspx",
         "https://www.caixa.gov.br/voce/habitacao/financiamento/perguntas-frequentes/Paginas/default.aspx",
         "https://www.bcb.gov.br/cidadaniafinanceira",
         "https://www.bcb.gov.br/pre/normativos/res/2013/pdf/res_4292_v1_o.pdf"],
)

CORTES = [
 dict(titulo_youtube="SAC ou Price: a diferença de R$ 87 mil no mesmo financiamento 🏠 #shorts",
      descricao="R$ 200 mil em 20 anos a 1% ao mês (exemplo): a Price cobra uns R$ 328 mil de juros, o SAC uns R$ 241 mil. O vídeo completo está no canal.",
      tags=["SAC ou Price", "financiamento imobiliário", "tabela Price", "educação financeira", "shorts"],
      hashtags=["#financiamento", "#casaPropria", "#educacaoFinanceira", "#shorts"],
      comentario="Você já sabia dessa diferença? 👇", cartao="O vídeo completo está no canal"),
 dict(titulo_youtube="Amortizar: reduzir o prazo ou a parcela? A diferença é enorme 🤯 #shorts",
      descricao="R$ 10 mil extras no fim do 1º ano (exemplo): reduzindo o prazo, a economia passa de R$ 70 mil; reduzindo a parcela, uns R$ 15 mil. O vídeo completo está no canal.",
      tags=["amortização extra", "reduzir prazo", "financiamento", "finanças pessoais", "shorts"],
      hashtags=["#financiamento", "#dinheiro", "#financasPessoais", "#shorts"],
      comentario="Você amortiza reduzindo prazo ou parcela? 👇", cartao="O vídeo completo está no canal"),
 dict(titulo_youtube="Por que a Price aprova com renda menor (e quanto isso custa) 💸 #shorts",
      descricao="A parcela costuma ter limite de 30% da renda: no exemplo, o SAC pede uns R$ 9.444 de renda e a Price uns R$ 7.341. O vídeo completo está no canal.",
      tags=["tabela Price", "comprometimento de renda", "financiamento", "casa própria", "shorts"],
      hashtags=["#casaPropria", "#financiamento", "#educacaoFinanceira", "#shorts"],
      comentario="A parcela do SAC caberia no seu orçamento? 👇", cartao="O vídeo completo está no canal"),
]
for k, ct in enumerate(CORTES, 1):
    ct["blocos"] = [i for i, bl in enumerate(LONGO["blocos"]) if k in bl.get("_c", [])]
for bl in LONGO["blocos"]:
    bl.pop("_c", None)
LONGO["cortes"] = CORTES
LONGO["capa"] = {"tipo": "capa", "rotulo": "SAC ou Price?", "de": "Price R$ 328 mil", "para": "SAC R$ 241 mil", "rodape": "Juros no mesmo financiamento."}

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
