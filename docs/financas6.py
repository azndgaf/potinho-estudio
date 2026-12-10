"""Finanças Descomplicadas · vídeo 6 (longo ~9-10 min) + 3 cortes: à vista com desconto ou parcelado sem juros?
Tudo é matemática financeira com números HIPOTÉTICOS (rendimento de 1% ao mês só para ilustrar), contas em código.
Fato conferido: lojas podem cobrar preço diferente à vista e a prazo (Lei 13.455/2017, que permite diferenciar preço
conforme o prazo e o meio de pagamento) e o Código de Defesa do Consumidor exige informar o preço à vista e o total a prazo
(art. 52). Sem afirmações sobre taxas reais de mercado."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")


def pv(p, i, n):
    return p * (1 - (1 + i) ** -n) / i


P, N, I = 3000, 10, 0.01
PARC = P / N
assert PARC == 300
VP = pv(PARC, I, N)
assert round(VP, 2) == 2841.39
DESC_EQ = (1 - VP / P) * 100
assert round(DESC_EQ, 1) == 5.3
REGRA = I * (N + 1) / 2 * 100
assert round(REGRA, 1) == 5.5
AVISTA10 = P * 0.90
assert AVISTA10 == 2700
AVISTA5 = P * 0.95
assert AVISTA5 == 2850


def saldo_final(inicial, i=I, n=N, parc=PARC):
    s = inicial
    for _ in range(n):
        s = s * (1 + i) - parc
    return s


SOBRA5 = saldo_final(AVISTA5)       # guardou os 2.850 do à vista e foi pagando as parcelas
assert round(SOBRA5) == 10           # quase nada a mais que pagar à vista com 5%
FALTA10 = saldo_final(AVISTA10)     # com 2.700 aplicados não dá pra pagar as 10 parcelas
assert round(FALTA10) == -156

# juro embutido quando o à vista tem 10% de desconto
lo, hi = 0.0, 0.1
for _ in range(200):
    m = (lo + hi) / 2
    lo, hi = (m, hi) if pv(PARC, m, N) > AVISTA10 else (lo, m)
EMBUT = m * 100
assert round(EMBUT, 1) == 2.0
EMBUT_ANO = ((1 + m) ** 12 - 1) * 100
assert round(EMBUT_ANO) == 26

# várias parcelas ao mesmo tempo (bola de neve de parcelas): 4 compras de 10x R$ 150
PARCELAS = [150, 150, 150, 150]
assert sum(PARCELAS) == 600


def b(fala, _c=None, **visual):
    d = {"fala": fala, "visual": visual or None}
    if _c:
        d["_c"] = _c if isinstance(_c, (list, tuple)) else [_c]
    return d


LONGO = dict(
 vid="20261212-a-vista-ou-parcelado-sem-juros",
 titulo_youtube="À vista com desconto ou parcelado sem juros? A conta que ninguém faz",
 descricao=("À vista com desconto ou parcelado sem juros: qual compensa? Neste vídeo a gente faz a conta de verdade, "
            "mostra o juro escondido no parcelado, a regra rápida pra decidir na hora da compra e as armadilhas das parcelas.\n\n"
            "Valores e rendimentos dos exemplos são hipotéticos, só para ilustrar. Não é recomendação de investimento."),
 hashtags=["#educacaoFinanceira", "#financasPessoais", "#dinheiro", "#compras", "#parcelamento"],
 tags=["à vista ou parcelado", "parcelado sem juros", "desconto à vista", "juros embutidos", "custo de oportunidade",
       "educação financeira", "finanças pessoais", "cartão de crédito"],
 comentario="Você costuma pedir desconto pra pagar à vista? 👇",
 capitulos=True,
 chave_tema="cash discount vs interest-free installments opportunity cost",
 blocos=[
  # gancho
  b("Pagar à vista com desconto ou parcelar em dez vezes sem juros? Parece questão de gosto, mas não é. Tem uma conta certa, e ela leva menos de um minuto.",
    tipo="titulo", rotulo="À vista ou parcelado?", texto="A conta que ninguém faz", destaques=["conta"]),
  b("Hoje você vai aprender por que o sem juros quase sempre tem juros, como comparar as duas opções de um jeito justo, uma regra rápida pra decidir no caixa, e as armadilhas que fazem as parcelas virarem bola de neve.",
    tipo="lista", titulo="Neste vídeo", itens=["O juro escondido", "A comparação justa", "A regra rápida", "As armadilhas"]),
  # 1 · juro escondido
  b("Começando pelo juro escondido.",
    tipo="titulo", rotulo="Capítulo 1", texto="O juro escondido", destaques=["escondido"]),
  b("Quando uma loja oferece desconto pra pagar à vista, ela está te contando um segredo: o preço parcelado tem um custo embutido. Se não tivesse, ela não teria por que dar o desconto.",
    tipo="frase", texto="Se tem desconto à vista, o parcelado tem custo.", destaques=["custo."]),
  b("Faz sentido do lado da loja. Quando você parcela, ela demora pra receber, paga taxa pra maquininha ou pra antecipar o dinheiro, e ainda corre o risco de calote. Esse custo vai pro preço.",
    tipo="lista", titulo="Por que a loja cobra", itens=["Demora pra receber", "Taxa da maquininha", "Antecipação", "Risco de calote"]),
  b("E isso é permitido. Desde dois mil e dezessete, a lei deixa a loja cobrar preços diferentes conforme o prazo e o meio de pagamento. E o Código de Defesa do Consumidor obriga a informar o preço à vista e o total a prazo.",
    tipo="frase", texto="Loja pode cobrar diferente à vista e a prazo.", destaques=["diferente"]),
  b("Então, na prática, o sem juros quer dizer só que a parcela não aumenta. Mas o preço cheio já pode estar mais alto do que o preço à vista.",
    tipo="aviso", texto="Sem juros = parcela fixa. Não quer dizer preço justo."),
  # 2 · exemplo
  b("Agora, a comparação justa.",
    tipo="titulo", rotulo="Capítulo 2", texto="A comparação justa", destaques=["justa"]),
  b("Vamos pra um exemplo. Um produto de três mil reais. A loja oferece dez por cento de desconto à vista, ou dez vezes de trezentos sem juros.", 1,
    tipo="comparar", a={"titulo": "À vista", "valor": f"R$ {AVISTA10:,.0f}".replace(",", "."), "linhas": ["10% de desconto"], "cor": "verde"},
    b={"titulo": "Parcelado", "valor": "10x R$ 300", "linhas": ["total R$ 3.000"], "cor": "ouro"}),
  b("Muita gente pensa assim: se eu parcelar, o meu dinheiro fica rendendo enquanto eu pago. Isso é verdade. E é exatamente essa conta que a gente vai fazer.",
    tipo="frase", texto="O dinheiro rende enquanto você paga as parcelas.", destaques=["rende"]),
  b("Vamos imaginar uma aplicação de exemplo que rende um por cento ao mês. Pra pagar as dez parcelas de trezentos com o dinheiro aplicado, você precisaria ter hoje uns dois mil, oitocentos e quarenta e um reais.", 1,
    tipo="numero", valor=round(VP), prefixo="R$ ", rotulo="pra pagar as 10 parcelas com o dinheiro rendendo 1% ao mês", antes="Valor presente das parcelas (exemplo)"),
  b("E à vista, com dez por cento de desconto, você paga dois mil e setecentos. Ou seja, à vista sai mais barato. A diferença é de uns cento e quarenta reais.", 1,
    tipo="comparar", a={"titulo": "À vista", "valor": "R$ 2.700", "linhas": ["paga hoje"], "cor": "verde"},
    b={"titulo": "Parcelado", "valor": f"R$ {VP:,.0f}".replace(",", "."), "linhas": ["em dinheiro de hoje"], "cor": "vermelho"}),
  b("Outro jeito de ver: se você aplicasse os dois mil e setecentos e fosse pagando as parcelas, o dinheiro acabaria antes. Ficariam faltando uns cento e cinquenta e seis reais no fim.",
    tipo="numero", valor=abs(round(FALTA10)), prefixo="– R$ ", rotulo="faltando no fim das 10 parcelas", antes="R$ 2.700 aplicados a 1% ao mês (exemplo)", cor="vermelho"),
  b("E dá pra descobrir o juro escondido nesse parcelado. Quem troca dois mil e setecentos hoje por dez parcelas de trezentos está pagando uns dois por cento ao mês. Isso dá mais de vinte e seis por cento ao ano.", 1,
    tipo="numero", valor=EMBUT, prefixo="", sufixo="% ao mês", casas=1, rotulo=f"de juro embutido · ~{EMBUT_ANO:.0f}% ao ano", antes="10x R$ 300 no lugar de R$ 2.700", cor="vermelho"),
  # 3 · quando o desconto é pequeno
  b("Agora muda um detalhe: e se o desconto à vista fosse só de cinco por cento?",
    tipo="titulo", rotulo="Capítulo 3", texto="E se o desconto for pequeno?", destaques=["pequeno?"]),
  b("Aí o à vista sai por dois mil, oitocentos e cinquenta. E o valor de hoje das parcelas, com o rendimento de um por cento, é aqueles dois mil, oitocentos e quarenta e um. Praticamente empate.",
    tipo="comparar", a={"titulo": "À vista", "valor": "R$ 2.850", "linhas": ["5% de desconto"], "cor": "ouro"},
    b={"titulo": "Parcelado", "valor": f"R$ {VP:,.0f}".replace(",", "."), "linhas": ["em dinheiro de hoje"], "cor": "ouro"}),
  b("Se você guardasse os dois mil, oitocentos e cinquenta e fosse pagando as parcelas, no fim sobrariam uns dez reais. Ou seja: com desconto pequeno, parcelar sem juros pode empatar ou até ganhar por pouco.",
    tipo="numero", valor=round(SOBRA5), prefixo="+ R$ ", rotulo="de sobra no fim (exemplo)", antes="R$ 2.850 aplicados a 1% ao mês", cor="verde"),
  b("Mas repara no tamanho da vantagem: dez reais em dez meses. E isso só se você tiver disciplina de não mexer no dinheiro aplicado. Se gastar no meio do caminho, a vantagem some.",
    tipo="aviso", texto="Parcelar só ganha se o dinheiro ficar aplicado."),
  # 4 · regra rápida
  b("E agora a parte mais útil: uma regra rápida pra decidir no caixa, sem calculadora financeira.",
    tipo="titulo", rotulo="Capítulo 4", texto="A regra rápida", destaques=["rápida"]),
  b("Pega o quanto o seu dinheiro rende por mês. Multiplica pelo número de parcelas mais um. E divide por dois. O resultado é o desconto mínimo que faz o à vista valer a pena.", 2,
    tipo="frase", texto="Rendimento ao mês × (parcelas + 1) ÷ 2", destaques=["(parcelas", "+", "1)"]),
  b("No nosso exemplo: um por cento, vezes onze, dividido por dois, dá cinco e meio por cento. A conta exata dá cinco vírgula três. Bem perto.", 2,
    tipo="numero", valor=REGRA, prefixo="", sufixo="%", casas=1, rotulo=f"desconto mínimo pro à vista valer (exato: {DESC_EQ:.1f}%)", antes="1% × (10 + 1) ÷ 2"),
  b("Então, se a loja der mais que isso de desconto, pague à vista. Se der menos, e você tiver o dinheiro aplicado e disciplina, o parcelado sem juros pode compensar.", 2,
    tipo="comparar", a={"titulo": "Desconto maior", "valor": "À vista", "linhas": ["que a regra"], "cor": "verde"},
    b={"titulo": "Desconto menor", "valor": "Parcelado", "linhas": ["se o dinheiro ficar aplicado"], "cor": "ouro"}),
  b("E repara que quanto mais parcelas, maior o desconto que você deveria exigir. Em doze vezes, com o mesmo rendimento de exemplo, a regra dá seis e meio por cento.",
    tipo="numero", valor=I * 13 / 2 * 100, prefixo="", sufixo="%", casas=1, rotulo="desconto mínimo em 12 parcelas (exemplo)", antes="1% × (12 + 1) ÷ 2"),
  b("E o contrário também vale: se o seu dinheiro rende menos, o desconto mínimo cai. Com um rendimento de exemplo de zero vírgula oito por cento ao mês, em dez vezes, a regra dá quatro vírgula quatro por cento.",
    tipo="numero", valor=0.8 * 11 / 2, prefixo="", sufixo="%", casas=1, rotulo="desconto mínimo com 0,8% ao mês (exato: 4,3%)", antes="0,8% × (10 + 1) ÷ 2"),
  b("E se o dinheiro está parado na conta corrente, rendendo zero, aí qualquer desconto à vista já ganha do parcelado. Porque esperar não te dá nada em troca.",
    tipo="frase", texto="Dinheiro rendendo zero? Qualquer desconto ganha.", destaques=["Qualquer", "desconto"]),
  b("Um detalhe técnico: os rendimentos de aplicações costumam ter imposto e variam com o tempo. Então use a regra como bússola, não como conta de centavos.",
    tipo="aviso", texto="A regra é uma bússola, não conta de centavos."),
  b("Vamos ver isso numa situação de verdade. A Ana quer uma geladeira de três mil reais. Ela tem o dinheiro aplicado, rendendo uns zero vírgula oito por cento ao mês. A loja oferece dez vezes sem juros, ou sete por cento de desconto no Pix.",
    tipo="comparar", a={"titulo": "Pix", "valor": "7% off", "linhas": ["R$ 2.790"], "cor": "verde"},
    b={"titulo": "Parcelado", "valor": "10x R$ 300", "linhas": ["sem juros"], "cor": "ouro"}),
  b("A regra rápida da Ana: zero vírgula oito, vezes onze, dividido por dois. Dá quatro vírgula quatro por cento. Como sete é mais que quatro vírgula quatro, o Pix ganha. E ela ainda não ocupa o limite do cartão.",
    tipo="frase", texto="7% de desconto > 4,4% da regra: Pix ganha.", destaques=["Pix", "ganha."]),
  b("Agora, se a loja só desse três por cento no Pix, a conta virava. Três é menos que quatro vírgula quatro. Aí, com o dinheiro aplicado e a parcela cabendo no orçamento, parcelar sem juros seria a melhor escolha.",
    tipo="frase", texto="3% de desconto < 4,4%: parcelado ganha.", destaques=["parcelado", "ganha."]),
  # 5 · quando parcelar faz sentido
  b("Então, quando parcelar faz sentido?",
    tipo="titulo", rotulo="Capítulo 5", texto="Quando parcelar faz sentido", destaques=["faz", "sentido"]),
  b("Primeiro: quando não tem desconto à vista nenhum. Aí, se o preço é o mesmo, dividir sem juros e deixar o dinheiro rendendo é vantagem.",
    tipo="frase", texto="Sem desconto à vista? Parcelar sem juros ganha.", destaques=["ganha."]),
  b("Segundo: quando a compra é necessária e você não quer mexer na sua reserva de emergência. Parcelar sem juros pode ser melhor do que zerar a reserva e ficar desprotegido.",
    tipo="frase", texto="Melhor parcelar sem juros do que zerar a reserva.", destaques=["reserva."]),
  b("E terceiro: quando você já tem o dinheiro separado. O ideal é que cada parcela já esteja guardada. Parcelar o que você ainda não tem é apostar na renda do futuro.",
    tipo="aviso", texto="Parcele o que você já tem, não o que espera ter."),
  # 6 · armadilhas
  b("E no cartão de crédito, tem um detalhe a mais: a data da compra.",
    tipo="titulo", rotulo="Capítulo 6", texto="O melhor dia de compra", destaques=["melhor", "dia"]),
  b("Toda fatura tem um dia de fechamento. O que você compra logo depois do fechamento só entra na fatura seguinte. Na prática, você ganha uns trinta a quarenta dias até pagar a primeira parcela.",
    tipo="frase", texto="Compre logo depois do fechamento da fatura.", destaques=["depois"]),
  b("Esse prazo extra também é dinheiro rendendo. Então, numa compra parcelada sem juros feita no melhor dia, a vantagem do parcelado fica um pouco maior.",
    tipo="frase", texto="Mais prazo, mais rendimento.", destaques=["rendimento."]),
  b("E se o cartão dá cashback ou pontos, isso entra na conta também. Um por cento de cashback numa compra de três mil são trinta reais. Mas atenção: nunca vale a pena pagar juros pra ganhar ponto.",
    tipo="comparar", a={"titulo": "Cashback de 1%", "valor": "+ R$ 30", "linhas": ["numa compra de R$ 3.000"], "cor": "verde"},
    b={"titulo": "Juros do rotativo", "valor": "Muito mais", "linhas": ["nunca compensa"], "cor": "vermelho"}),
  b("Agora, a parte psicológica. Parcela pequena engana o cérebro. Trezentos reais por mês parece muito menos do que três mil de uma vez. Por isso é tão fácil fazer compras que a gente não faria à vista.",
    tipo="frase", texto="Parcela pequena engana o cérebro.", destaques=["engana"]),
  b("Um teste simples antes de parcelar: eu compraria isso se tivesse que pagar o valor inteiro hoje? Se a resposta for não, o problema não é a forma de pagamento. É a compra.",
    tipo="aviso", texto="Você compraria se fosse à vista?"),
  b("Agora, as armadilhas. É aqui que o parcelado sem juros mais machuca.",
    tipo="titulo", rotulo="Capítulo 7", texto="As armadilhas", destaques=["armadilhas"]),
  b("Armadilha um: a bola de neve de parcelas. Uma parcela de cento e cinquenta parece pouca coisa. Mas quatro compras assim, ao mesmo tempo, já são seiscentos reais saindo todo mês, por quase um ano.", 3,
    tipo="numero", valor=sum(PARCELAS), prefixo="R$ ", sufixo=" por mês", casas=0, rotulo="4 compras de 10x R$ 150 ao mesmo tempo", antes="Bola de neve de parcelas", cor="vermelho"),
  b("Armadilha dois: o limite do cartão. Quando você parcela, o valor total da compra prende o limite de uma vez, e ele vai sendo liberado aos poucos, conforme você paga cada fatura.", 3,
    tipo="frase", texto="Parcelado prende o limite inteiro de uma vez.", destaques=["limite", "inteiro"]),
  b("Armadilha três: o parcelado com juros disfarçado. Às vezes o anúncio diz sem juros só até seis vezes. Na sétima, já entra juro. Sempre olhe o valor total a prazo, que a loja é obrigada a informar.",
    tipo="frase", texto="Olhe sempre o valor total a prazo.", destaques=["total"]),
  b("E armadilha quatro: a fatura que não fecha. Se em algum mês você não conseguir pagar a fatura inteira, o rotativo do cartão transforma uma compra sem juros numa das dívidas mais caras que existem.", 3,
    tipo="aviso", texto="Fatura não paga transforma 'sem juros' em dívida cara."),
  b("A defesa contra todas elas é a mesma: anotar. Tenha uma lista com cada parcela ativa, o valor e quantas faltam. Somando tudo, você sabe quanto da sua renda já está comprometida antes de parcelar de novo.",
    tipo="lista", titulo="Lista de parcelas", itens=["O que comprou", "Valor da parcela", "Quantas faltam", "Total por mês"]),
  b("Uma referência que muita gente usa: não deixar as parcelas somadas passarem de uma fatia pequena da renda, pra sobrar espaço pros gastos fixos e pra guardar dinheiro. O número exato depende do seu orçamento.",
    tipo="frase", texto="Some as parcelas antes de parcelar de novo.", destaques=["Some"]),
  # 7 · como negociar
  b("E uma dica que pouca gente usa: pedir desconto à vista mesmo quando ele não está anunciado.",
    tipo="titulo", rotulo="Capítulo 8", texto="Peça o desconto", destaques=["desconto"]),
  b("Como a loja paga taxa na maquininha e na antecipação, pagar no Pix ou no débito costuma sair mais barato pra ela. Muita loja aceita dar alguns por cento de desconto se você perguntar.",
    tipo="frase", texto="Pix ou débito: pergunte o desconto.", destaques=["pergunte"]),
  b("E com a regra rápida no bolso, você já sabe o número mínimo que faz o à vista valer a pena. Pediu, ganhou mais que isso? À vista. Não ganhou? Parcela sem juros, se couber no orçamento.",
    tipo="lista", titulo="No caixa", itens=["Pergunte o desconto à vista", "Faça a regra rápida", "Compare", "Decida sem pressa"]),
  # mitos
  b("Antes de fechar, dois mitos.",
    tipo="titulo", rotulo="Mitos", texto="2 mitos sobre parcelar", destaques=["mitos"]),
  b("Mito um: parcelar sempre é pior. Não. Sem desconto à vista, e com o dinheiro rendendo, parcelar sem juros é vantagem.",
    tipo="frase", texto="Parcelar nem sempre é pior.", destaques=["nem", "sempre"]),
  b("Mito dois: à vista sempre é melhor. Também não. Depende do tamanho do desconto, de quantas parcelas são e de quanto o seu dinheiro rende. É exatamente isso que a regra rápida resolve.",
    tipo="frase", texto="À vista nem sempre é melhor.", destaques=["nem", "sempre"]),
  # resumo e fim
  b("Resumindo: desconto à vista indica juro escondido no parcelado. Compare em dinheiro de hoje. Use a regra: rendimento ao mês vezes parcelas mais um, dividido por dois. E fuja da bola de neve de parcelas.",
    tipo="lista", titulo="Resumo", itens=["Desconto = juro escondido", "Compare em dinheiro de hoje", "Regra: i × (n+1) ÷ 2", "Fuja da bola de neve"]),
  b("Lembrando: os números deste vídeo são exemplos. Este canal não recomenda nenhum produto específico. A ideia é você entender a conta e decidir com consciência.",
    tipo="aviso", texto="Não é recomendação de investimento."),
  b("Se esse vídeo te ajudou, se inscreve no canal e ativa o sininho. E me conta aqui embaixo: você costuma pedir desconto pra pagar à vista?",
    tipo="fim", texto="Se inscreva pra descomplicar o seu dinheiro"),
 ],
 fontes=["https://www.planalto.gov.br/ccivil_03/_ato2015-2018/2017/lei/l13455.htm",
         "https://www.planalto.gov.br/ccivil_03/leis/l8078compilado.htm"],
)

CORTES = [
 dict(titulo_youtube="10% de desconto à vista ou 10x sem juros? Faz a conta 🧮 #shorts",
      descricao="Com rendimento de exemplo de 1% ao mês, as 10 parcelas de R$ 300 valem uns R$ 2.841 hoje. À vista com 10% sai R$ 2.700. O juro escondido passa de 26% ao ano. O vídeo completo está no canal.",
      tags=["à vista ou parcelado", "parcelado sem juros", "juros embutidos", "educação financeira", "shorts"],
      hashtags=["#educacaoFinanceira", "#dinheiro", "#financasPessoais", "#shorts"],
      comentario="Você já sabia que tinha juro escondido? 👇", cartao="O vídeo completo está no canal"),
 dict(titulo_youtube="A regra rápida pra decidir: à vista ou parcelado 🧠 #shorts",
      descricao="Rendimento ao mês × (parcelas + 1) ÷ 2 = desconto mínimo pro à vista valer a pena. Exemplos hipotéticos. O vídeo completo está no canal.",
      tags=["à vista ou parcelado", "regra rápida", "desconto à vista", "finanças pessoais", "shorts"],
      hashtags=["#financasPessoais", "#dinheiro", "#educacaoFinanceira", "#shorts"],
      comentario="Vai usar essa regra na próxima compra? 👇", cartao="O vídeo completo está no canal"),
 dict(titulo_youtube="3 armadilhas do parcelado sem juros ⚠️ #shorts",
      descricao="Bola de neve de parcelas, limite preso e o rotativo do cartão. O vídeo completo está no canal.",
      tags=["parcelado sem juros", "cartão de crédito", "dívidas", "educação financeira", "shorts"],
      hashtags=["#cartaoDeCredito", "#dividas", "#educacaoFinanceira", "#shorts"],
      comentario="Qual dessas já pegou você? 👇", cartao="O vídeo completo está no canal"),
]
for k, ct in enumerate(CORTES, 1):
    ct["blocos"] = [i for i, bl in enumerate(LONGO["blocos"]) if k in bl.get("_c", [])]
for bl in LONGO["blocos"]:
    bl.pop("_c", None)
LONGO["cortes"] = CORTES
LONGO["capa"] = {"tipo": "capa", "rotulo": "À vista ou parcelado?", "de": "10x R$ 300", "para": "R$ 2.700", "rodape": "A conta que ninguém faz."}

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
