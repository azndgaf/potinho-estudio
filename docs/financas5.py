"""Finanças Descomplicadas · vídeo 5 (longo ~10 min) + 3 cortes: inflação explicada.
Contas em código; inflação e rendimentos dos exemplos são HIPOTÉTICOS. Fatos conferidos na web em 08/12/2026:
meta contínua de inflação de 3,00% ao ano, com tolerância de 1,5 ponto para mais ou para menos (1,5% a 4,5%),
em vigor desde jan/2025 (Resolução CMN 5.141/2024; Relatório de Política Monetária do BC, mar/2026); descumprida se
ficar fora da faixa por 6 meses seguidos; medida pelo IPCA (IBGE). O Banco Central persegue a meta com a Selic."""
import sys, math
sys.path.insert(0, "/home/claude/potinho-estudio")

INF = .05
CARRINHO5 = round(500 * (1 + INF) ** 5)
assert CARRINHO5 == 638
PODER10 = round(10000 / (1 + INF) ** 10)
assert PODER10 == 6139
PERDA10 = 10000 - PODER10
assert PERDA10 == 3861
REAL = (1.10 / 1.05) - 1
assert round(REAL * 100, 2) == 4.76
DOBRA72 = 72 / 5
assert DOBRA72 == 14.4
DOBRA_EXATA = math.log(2) / math.log(1.05)
assert round(DOBRA_EXATA, 1) == 14.2
# salário de R$ 3.000 com reajuste de 3% num ano de inflação de 5%
SAL = 3000
SAL_NOVO = round(SAL * 1.03)
PODER_SAL = round(SAL_NOVO / 1.05)
assert (SAL_NOVO, PODER_SAL) == (3090, 2943)
# rendimento abaixo da inflação: 4% ao ano com inflação de 5%
REAL_NEG = (1.04 / 1.05) - 1
assert round(REAL_NEG * 100, 2) == -0.95
META10 = round(100000 * 1.05 ** 10)
assert META10 == 162889
SERIE = [round(10000 / (1 + INF) ** k) for k in range(0, 11)]


def b(fala, _c=None, **visual):
    d = {"fala": fala, "visual": visual or None}
    if _c:
        d["_c"] = _c if isinstance(_c, (list, tuple)) else [_c]
    return d


LONGO = dict(
 vid="20261211-inflacao-explicada-poder-de-compra",
 titulo_youtube="Inflação explicada: por que o seu dinheiro vale menos todo ano",
 descricao=("Inflação explicada do zero: o que é, como o IPCA mede, por que os preços sobem, o que é a meta de inflação "
            "e a Selic, quanto o dinheiro parado perde, o que é juro real e como proteger o seu poder de compra.\n\n"
            "Inflação e rendimentos usados nos exemplos são hipotéticos, só para ilustrar. Não é recomendação de investimento."),
 hashtags=["#inflacao", "#educacaoFinanceira", "#financasPessoais", "#dinheiro", "#IPCA"],
 tags=["inflação", "o que é inflação", "IPCA", "poder de compra", "juro real", "meta de inflação", "Selic",
       "educação financeira", "finanças pessoais"],
 comentario="Qual preço você mais sentiu subir nos últimos tempos? 👇",
 capitulos=True,
 blocos=[
  # 1 · gancho
  b("Você vai ao mercado com o mesmo dinheiro de sempre e volta com menos coisas no carrinho. Não é impressão. Isso tem nome: inflação. E ela mexe com o seu bolso todo santo dia.",
    tipo="titulo", rotulo="Inflação", texto="Por que o dinheiro vale menos?", destaques=["menos?"]),
  b("Hoje você vai entender o que é inflação, como ela é medida, por que acontece, o que o governo e o Banco Central fazem, e principalmente: como proteger o seu dinheiro.",
    tipo="lista", titulo="Neste vídeo", itens=["O que é inflação", "Como é medida", "Meta, Selic e Banco Central", "Como se proteger"]),
  # 2 · o que é
  b("Começando pelo começo: o que é inflação.",
    tipo="titulo", rotulo="Capítulo 1", texto="O que é inflação", destaques=["inflação"]),
  b("Inflação é o aumento generalizado dos preços ao longo do tempo. Não é um produto específico ficando mais caro. É o conjunto das coisas que a gente compra subindo de preço.",
    tipo="frase", texto="Preços subindo, no geral, ao longo do tempo.", destaques=["no", "geral,"]),
  b("O outro lado da moeda é o poder de compra. Quando os preços sobem, cada real compra menos. Seu dinheiro não sumiu da conta, mas ele vale menos do que antes.",
    tipo="frase", texto="Cada real passa a comprar menos.", destaques=["menos."]),
  b("Um exemplo: um carrinho de mercado de quinhentos reais. Com uma inflação de exemplo de cinco por cento ao ano, o mesmo carrinho custaria uns seiscentos e trinta e oito reais em cinco anos.",
    tipo="numero", valor=CARRINHO5, prefixo="R$ ", rotulo="o mesmo carrinho daqui a 5 anos", antes="R$ 500 hoje, inflação de 5% ao ano (exemplo)", cor="vermelho"),
  b("E repara: são cinco por cento sobre um preço que já subiu no ano anterior. A inflação também tem efeito composto, igual aos juros.",
    tipo="aviso", texto="A inflação também é composta, como os juros."),
  b("E o Brasil conhece isso de perto. No começo dos anos noventa, a inflação passou de dois mil por cento num único ano. Os preços mudavam quase todo dia, e quem recebia o salário corria pro mercado antes que ele perdesse valor.",
    tipo="numero", valor=2000, prefixo="+ de ", sufixo="%", casas=0, rotulo="de inflação num único ano", antes="Brasil, começo dos anos 90", cor="vermelho"),
  b("Foi o Plano Real, em mil novecentos e noventa e quatro, que trouxe a inflação de volta pra níveis controláveis. É por isso que, até hoje, o país leva tão a sério o controle de preços.",
    tipo="frase", texto="1994: o Plano Real domou a hiperinflação.", destaques=["Plano", "Real"]),
  # 3 · como mede
  b("E como se mede a inflação?",
    tipo="titulo", rotulo="Capítulo 2", texto="Como se mede", destaques=["mede"]),
  b("No Brasil, o índice oficial é o IPCA, calculado pelo IBGE. Todo mês, pesquisadores acompanham os preços de uma cesta grande de produtos e serviços, como comida, aluguel, energia, transporte, saúde e educação.",
    tipo="lista", titulo="O que entra no IPCA", itens=["Alimentação", "Habitação e energia", "Transporte", "Saúde", "Educação"]),
  b("Cada item tem um peso, de acordo com o quanto as famílias gastam com ele. Por isso a gasolina ou a comida pesam mais no índice do que um produto que pouca gente compra.",
    tipo="frase", texto="Cada item tem um peso no índice.", destaques=["peso"]),
  b("Alguns itens oscilam mais que outros. Alimentos dependem de clima e safra, então uma seca ou uma chuva forte mexem no preço. E a conta de luz pode mudar com as bandeiras tarifárias, conforme o custo de gerar energia.",
    tipo="lista", titulo="Os que mais oscilam", itens=["Alimentos: clima e safra", "Energia: bandeiras tarifárias", "Combustíveis: petróleo e dólar"]),
  b("Quando você ouve no jornal que a inflação está em tanto por cento, normalmente é o IPCA acumulado nos últimos doze meses.",
    tipo="frase", texto="Inflação do jornal: IPCA dos últimos 12 meses.", destaques=["12", "meses."]),
  # 4 · por que acontece
  b("Mas por que os preços sobem?",
    tipo="titulo", rotulo="Capítulo 3", texto="Por que os preços sobem", destaques=["sobem"]),
  b("Os motivos mais comuns são três. Primeiro, quando as pessoas querem comprar mais do que existe pra vender. Com muita procura, os preços sobem.",
    tipo="lista", titulo="3 motivos comuns", itens=["Muita procura, pouca oferta", "Custos de produção subindo", "Dólar e expectativas"]),
  b("Segundo, quando produzir fica mais caro. Se a energia, o combustível ou a matéria-prima sobem, as empresas repassam isso pro preço final.",
    tipo="frase", texto="Produzir mais caro vira preço mais alto.", destaques=["mais", "alto."]),
  b("E terceiro, o dólar e as expectativas. Muita coisa que a gente consome tem peça ou insumo importado. E se todo mundo espera que os preços vão subir, as empresas já reajustam antes.",
    tipo="frase", texto="Expectativa de alta também vira alta.", destaques=["alta."]),
  # 5 · meta e selic
  b("E quem cuida disso? Aqui entram a meta de inflação e a Selic.",
    tipo="titulo", rotulo="Capítulo 4", texto="A meta e a Selic", destaques=["Selic"]),
  b("Desde dois mil e vinte e cinco, a meta de inflação do Brasil é de três por cento ao ano, com uma tolerância de um ponto e meio pra cima ou pra baixo. Ou seja, o alvo é ficar entre um e meio e quatro e meio por cento.",
    tipo="numero", valor=3, prefixo="", sufixo="%", casas=0, rotulo="ao ano · tolerância de 1,5% a 4,5%", antes="Meta de inflação"),
  b("Quem define a meta é o Conselho Monetário Nacional. E quem tem que fazer a inflação ficar dentro dela é o Banco Central. Se ela ficar fora da faixa por seis meses seguidos, a meta é considerada descumprida, e o Banco Central tem que explicar por quê.",
    tipo="comparar", a={"titulo": "Define a meta", "valor": "CMN", "linhas": ["Conselho Monetário Nacional"], "cor": "ouro"},
    b={"titulo": "Persegue a meta", "valor": "Banco Central", "linhas": ["com a taxa Selic"], "cor": "verde"}),
  b("A principal ferramenta é a Selic, a taxa básica de juros. Quando a inflação sobe demais, o Banco Central sobe a Selic. O crédito fica mais caro, as pessoas e empresas compram menos, e os preços tendem a desacelerar.",
    tipo="lista", titulo="Selic alta, na prática", itens=["Crédito mais caro", "Menos compras e investimentos", "Preços desaceleram"]),
  b("E isso chega no seu bolso de vários jeitos. Com a Selic alta, o cartão, o empréstimo e o financiamento ficam mais caros. Por outro lado, aplicações que acompanham a Selic passam a render mais.",
    tipo="comparar", a={"titulo": "Pra quem deve", "valor": "Pior", "linhas": ["crédito mais caro"], "cor": "vermelho"},
    b={"titulo": "Pra quem guarda", "valor": "Melhor", "linhas": ["renda fixa rende mais"], "cor": "verde"}),
  b("E quando a inflação está controlada, a Selic pode cair, o crédito fica mais barato e a economia ganha fôlego. É um equilíbrio delicado, e é por isso que o mercado acompanha cada reunião do Copom.",
    tipo="frase", texto="Selic sobe pra esfriar. Cai pra aquecer.", destaques=["esfriar."]),
  # 6 · dinheiro parado
  b("Agora a parte que mais importa pra você: o que a inflação faz com o seu dinheiro parado.", 2,
    tipo="titulo", rotulo="Capítulo 5", texto="O custo do dinheiro parado", destaques=["parado"]),
  b("Imagina dez mil reais guardados em casa ou na conta corrente, rendendo zero. Com uma inflação de exemplo de cinco por cento ao ano, em dez anos esse dinheiro compraria o que hoje custa uns seis mil, cento e trinta e nove reais.", 2,
    tipo="linha", titulo="Poder de compra de R$ 10 mil parados (exemplo)", valores=SERIE, eixo=["Hoje", "5 anos", "10 anos"]),
  b("O número na conta continua dez mil. Mas o poder de compra encolheu quase quatro mil reais. Sem você gastar um centavo.", 2,
    tipo="numero", valor=PERDA10, prefixo="– R$ ", rotulo="de poder de compra em 10 anos", antes="R$ 10 mil parados, inflação de 5% (exemplo)", cor="vermelho"),
  b("E tem uma conta rápida pra isso, a regra do setenta e dois. Divida setenta e dois pela inflação anual e você descobre em quantos anos os preços dobram. Com cinco por cento, uns catorze anos.", 2,
    tipo="numero", valor=14, prefixo="~", sufixo=" anos", casas=0, rotulo="pros preços dobrarem com inflação de 5%", antes="72 ÷ 5"),
  # 7 · juro real
  b("E aqui entra um conceito que muda a forma de olhar pra qualquer investimento: o juro real.", 1,
    tipo="titulo", rotulo="Capítulo 6", texto="Juro real", destaques=["real"]),
  b("Juro real é quanto o seu dinheiro rendeu acima da inflação. Se uma aplicação rendeu dez por cento num ano em que a inflação foi de cinco, você não ficou dez por cento mais rico.", 1,
    tipo="comparar", a={"titulo": "Rendeu", "valor": "10%", "linhas": ["no ano (exemplo)"], "cor": "verde"},
    b={"titulo": "Inflação", "valor": "5%", "linhas": ["no mesmo ano"], "cor": "vermelho"}),
  b("O ganho de verdade, o juro real, foi de uns quatro vírgula sete por cento. Não é exatamente dez menos cinco, porque a conta certa divide um pelo outro. Mas pensar em descontar a inflação já te coloca à frente.", 1,
    tipo="numero", valor=REAL * 100, prefixo="", sufixo="%", casas=2, rotulo="de ganho real (1,10 ÷ 1,05 – 1)", antes="Juro real"),
  b("E o contrário também acontece. Se uma aplicação rende quatro por cento num ano de inflação de cinco, o juro real é negativo. Você perdeu poder de compra, mesmo vendo o saldo crescer.", 1,
    tipo="aviso", texto="Render menos que a inflação é perder dinheiro."),
  # 8 · inflação pessoal e salário
  b("Mais dois pontos importantes.",
    tipo="titulo", rotulo="Capítulo 7", texto="A sua inflação", destaques=["sua"]),
  b("Primeiro: a inflação oficial é uma média. A sua pode ser maior ou menor. Se o que mais pesa no seu orçamento é aluguel e comida, e eles subiram acima do IPCA, a sua inflação pessoal foi maior que a do jornal.",
    tipo="frase", texto="A inflação do jornal é uma média.", destaques=["média."]),
  b("Segundo: o salário. Se o seu salário de três mil reais teve três por cento de reajuste num ano de cinco por cento de inflação, ele virou três mil e noventa. Parece aumento, mas em poder de compra vale uns dois mil novecentos e quarenta e três.",
    tipo="comparar", a={"titulo": "No contracheque", "valor": "R$ 3.090", "linhas": ["reajuste de 3%"], "cor": "ouro"},
    b={"titulo": "Em poder de compra", "valor": "R$ 2.943", "linhas": ["com inflação de 5%"], "cor": "vermelho"}),
  b("O mesmo vale pro aluguel. Muitos contratos são reajustados uma vez por ano por um índice de inflação, como o IPCA ou o IGP-M, conforme o que estiver no contrato. Vale saber qual é o seu antes da renovação.",
    tipo="frase", texto="Aluguel: confira o índice de reajuste do contrato.", destaques=["índice"]),
  b("Por isso, na hora de negociar um aumento, vale lembrar: repor a inflação é só ficar no mesmo lugar. Aumento de verdade é o que vem acima dela.",
    tipo="frase", texto="Repor a inflação é só ficar no mesmo lugar.", destaques=["mesmo", "lugar."]),
  b("E a inflação não pesa igual pra todo mundo. Pra quem ganha menos, comida e transporte são uma fatia maior do orçamento. Quando esses itens sobem, o aperto é maior, mesmo com a mesma inflação no jornal.",
    tipo="frase", texto="Quem ganha menos sente mais a inflação.", destaques=["sente", "mais"]),
  b("E fica de olho num truque que aparece muito em época de preços subindo: a reduflação. O preço continua igual, mas a embalagem vem com menos. O biscoito tem menos gramas, o sabão rende menos lavagens.",
    tipo="titulo", rotulo="Atenção", texto="Reduflação: mesmo preço, menos produto", destaques=["menos"]),
  b("A defesa é simples: compare o preço por quilo ou por litro, que muitos mercados mostram na etiqueta da prateleira. É ali que a diferença aparece.",
    tipo="frase", texto="Compare o preço por quilo ou por litro.", destaques=["quilo", "litro."]),
  # 9 · como se proteger
  b("Então, como proteger o seu dinheiro?",
    tipo="titulo", rotulo="Capítulo 8", texto="Como se proteger", destaques=["proteger"]),
  b("Um: não deixe dinheiro parado rendendo zero. Até a reserva de emergência deve ficar num lugar com liquidez diária que renda pelo menos a inflação.",
    tipo="frase", texto="1. Nada de dinheiro rendendo zero.", destaques=["zero."]),
  b("Dois: olhe sempre o juro real. Na hora de comparar aplicações, a pergunta não é só quanto rende, mas quanto rende acima da inflação, já descontando o imposto.",
    tipo="frase", texto="2. Compare pelo juro real.", destaques=["real."]),
  b("Três: conheça as aplicações atreladas à inflação. Existem títulos que pagam a variação do IPCA mais uma taxa. Eles existem justamente pra proteger o poder de compra no longo prazo, mas têm regras próprias, então estude antes.",
    tipo="frase", texto="3. Existem aplicações que pagam IPCA + taxa.", destaques=["IPCA"]),
  b("Quatro: cuidado com dívidas em épocas de juros altos. Quando a Selic sobe pra segurar a inflação, o crédito fica ainda mais caro.",
    tipo="frase", texto="4. Juros altos: fuja de dívida cara.", destaques=["dívida", "cara."]),
  b("E pense nas suas metas em valor de hoje. Se você quer juntar cem mil reais pra daqui a dez anos, lembre que, com uma inflação de exemplo de cinco por cento, vai precisar de uns cento e sessenta e três mil pra comprar a mesma coisa.",
    tipo="numero", valor=META10, prefixo="R$ ", rotulo="daqui a 10 anos = R$ 100 mil de hoje", antes="Inflação de 5% ao ano (exemplo)"),
  b("E cinco: planeje as compras grandes e pesquise preços. Com inflação, a diferença entre lojas e marcas costuma aumentar, e comparar vale mais.",
    tipo="lista", titulo="Como se proteger", itens=["Nada rendendo zero", "Olhe o juro real", "Conheça aplicações IPCA +", "Fuja de dívida cara", "Planeje e compare"]),
  b("E pra acompanhar, o IBGE divulga o IPCA todo mês, e o Banco Central publica as decisões sobre a Selic depois de cada reunião do Copom. Ler a manchete uma vez por mês já te deixa bem informado.",
    tipo="frase", texto="IPCA todo mês. Selic a cada reunião do Copom.", destaques=["IPCA", "Selic"]),
  # 10 · mitos
  b("Antes de fechar, dois mitos sobre inflação que confundem muita gente.", 3,
    tipo="titulo", rotulo="Mitos", texto="2 mitos sobre inflação", destaques=["mitos"]),
  b("Mito um: se a inflação caiu, os preços estão caindo. Não. Inflação menor quer dizer que os preços estão subindo mais devagar. Preço caindo, no geral, tem outro nome: deflação.", 3,
    tipo="comparar", a={"titulo": "Inflação menor", "valor": "Sobe devagar", "linhas": ["os preços continuam subindo"], "cor": "ouro"},
    b={"titulo": "Deflação", "valor": "Preços caem", "linhas": ["no geral"], "cor": "verde"}),
  b("E mito dois: inflação zero seria o ideal. Na verdade, as economias costumam mirar numa inflação baixa e estável, como os três por cento daqui. Deflação por muito tempo também pode ser um problema, porque as pessoas adiam compras esperando preços menores.", 3,
    tipo="frase", texto="O alvo é inflação baixa e estável, não zero.", destaques=["baixa", "e", "estável,"]),
  # 11 · resumo e fim
  b("Resumindo: inflação é a perda do poder de compra. O IPCA mede, o Banco Central persegue a meta com a Selic, e o seu trabalho é não deixar dinheiro parado e olhar sempre o juro real.",
    tipo="lista", titulo="Resumo", itens=["Inflação = poder de compra caindo", "IPCA mede, meta de 3%", "Selic é a ferramenta", "Olhe o juro real"]),
  b("Lembrando: este canal não recomenda nenhum produto específico. A ideia é você entender como funciona e decidir com consciência.",
    tipo="aviso", texto="Não é recomendação de investimento."),
  b("Se esse vídeo te ajudou, se inscreve no canal e ativa o sininho. E me conta aqui embaixo: qual preço você mais sentiu subir?",
    tipo="fim", texto="Se inscreva pra descomplicar o seu dinheiro"),
 ],
 fontes=["https://www.bcb.gov.br/controleinflacao/metainflacao",
         "https://www.ibge.gov.br/explica/inflacao.php",
         "https://www.bcb.gov.br/cidadaniafinanceira"],
)

CORTES = [
 dict(titulo_youtube="Juro real: o número que quase ninguém olha antes de investir 📉 #shorts",
      descricao="Rendeu 10% com inflação de 5%? O ganho de verdade foi de uns 4,76%. E render menos que a inflação é perder dinheiro. Exemplos hipotéticos. O vídeo completo sobre inflação está no canal.",
      tags=["juro real", "inflação", "investimentos", "educação financeira", "shorts"],
      hashtags=["#juroReal", "#inflacao", "#educacaoFinanceira", "#shorts"],
      comentario="Você já olhava o juro real? 👇"),
 dict(titulo_youtube="Quanto R$ 10 mil parados perdem em 10 anos? 😳 #shorts",
      descricao="Com inflação de exemplo de 5% ao ano, R$ 10 mil parados perdem quase R$ 4 mil de poder de compra em 10 anos. E a regra do 72 mostra quando os preços dobram. O vídeo completo está no canal.",
      tags=["inflação", "dinheiro parado", "poder de compra", "regra do 72", "shorts"],
      hashtags=["#inflacao", "#dinheiro", "#financasPessoais", "#shorts"],
      comentario="Você tem dinheiro parado rendendo zero? 👇"),
 dict(titulo_youtube="Inflação caiu = preços caindo? Não! Os 2 maiores mitos 🤯 #shorts",
      descricao="Inflação menor quer dizer preços subindo mais devagar. E inflação zero não é o alvo. O vídeo completo sobre inflação está no canal.",
      tags=["inflação", "deflação", "mitos", "economia", "shorts"],
      hashtags=["#inflacao", "#economia", "#educacaoFinanceira", "#shorts"],
      comentario="Você acreditava em algum desses mitos? 👇"),
]
for k, ct in enumerate(CORTES, 1):
    ct["blocos"] = [i for i, bl in enumerate(LONGO["blocos"]) if k in bl.get("_c", [])]
for bl in LONGO["blocos"]:
    bl.pop("_c", None)
LONGO["cortes"] = CORTES
LONGO["capa"] = {"tipo": "capa", "rotulo": "Inflação", "de": "R$ 10 mil parados", "para": "– R$ 3.861", "rodape": "Por que o dinheiro vale menos."}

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
