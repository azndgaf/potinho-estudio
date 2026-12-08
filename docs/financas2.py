"""Finanças Descomplicadas · vídeo 2 (longo, 16:9) e Short 2 (9:16, chama para o longo): reserva de emergência.
Contas feitas em código. Taxas são HIPOTÉTICAS (o vídeo é atemporal e não cita a Selic do dia).
Fatos conferidos na web em 07/12/2026: FGC R$ 250 mil por CPF/CNPJ por instituição ou conglomerado, teto de R$ 1 milhão
a cada 4 anos (fgc.org.br); poupança = 0,5% ao mês + TR quando a Selic está acima de 8,5% ao ano, 70% da Selic + TR
quando está igual ou abaixo (regra de 2012); poupança isenta de IR para pessoa física; IR de 17,5% para aplicações de
361 a 720 dias (tabela regressiva) — mesmo número da alíquota única proposta, então o exemplo de 1 ano vale nos dois casos."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")

GASTO = 3000
RES6, RES12 = GASTO * 6, GASTO * 12
assert (RES6, RES12) == (18000, 36000)
APORTE = 500
MESES = RES6 // APORTE
assert MESES == 36

# 1 ano, R$ 18 mil: aplicação de 100% do CDI hipotético de 12% ao ano, IR 17,5% x poupança hipotética de 8% ao ano (isenta)
CDI, POUP, IR = .12, .08, .175
REND_CDB = round(RES6 * CDI * (1 - IR))
REND_POUP = round(RES6 * POUP)
REND_CC = 0
assert (REND_CDB, REND_POUP) == (1782, 1440)
DIF = REND_CDB - REND_POUP
assert DIF == 342

# inflação hipotética de 5% ao ano corroendo R$ 18 mil parados na conta corrente por 1 ano
PERDA = round(RES6 - RES6 / 1.05)
assert PERDA == 857

# 36 meses guardando R$ 500 com rendimento líquido hipotético de 0,8% ao mês (aporte no fim do mês)
i = .008
FV36 = round(APORTE * ((1 + i) ** 36 - 1) / i)
assert FV36 == 20764
# com rendimento, R$ 18 mil chegam antes: primeiro mês em que o saldo passa de R$ 18 mil
saldo, m = 0.0, 0
while saldo < RES6:
    m += 1; saldo = saldo * (1 + i) + APORTE
MESES_COM_JUROS = m
assert MESES_COM_JUROS == 32
# imprevisto de R$ 2.000 no rotativo do cartão, juros HIPOTÉTICOS de 12% ao mês, 6 meses sem pagar
DIVIDA6 = round(2000 * 1.12 ** 6)
assert DIVIDA6 == 3948
# gastos previsíveis do ano divididos por 12
PREVISTO_ANO = 2400
PREVISTO_MES = PREVISTO_ANO // 12
assert PREVISTO_MES == 200
SERIE = []
s = 0.0
for k in range(0, 37):
    SERIE.append(round(s)); s = s * (1 + i) + APORTE


def b(fala, _c=None, **visual):
    """_c = número do corte (Short) em que o bloco entra; a ordem dos blocos no corte é a do vídeo."""
    d = {"fala": fala, "visual": visual or None}
    if _c:
        d["_c"] = _c if isinstance(_c, (list, tuple)) else [_c]
    return d


LONGO = dict(
 vid="20261208-reserva-de-emergencia-quanto-e-onde",
 titulo_youtube="Reserva de emergência: quanto guardar e onde deixar (sem perder dinheiro)",
 descricao=("Reserva de emergência explicada do zero: quanto guardar (a conta dos 6 meses), onde deixar o dinheiro "
            "(liquidez diária, baixo risco e garantia do FGC), por que conta corrente e poupança fazem você perder dinheiro, "
            "onde NÃO colocar a reserva e um plano simples para montar a sua.\n\n"
            "Taxas usadas no vídeo são exemplos hipotéticos, só para ilustrar. Não é recomendação de investimento. "
            "Rentabilidade passada não garante rentabilidade futura."),
 hashtags=["#reservaDeEmergencia", "#educacaoFinanceira", "#financasPessoais", "#dinheiro", "#investimentos"],
 tags=["reserva de emergência", "onde guardar reserva de emergência", "quanto guardar", "educação financeira",
       "finanças pessoais", "liquidez diária", "FGC", "poupança ou CDB", "como guardar dinheiro"],
 comentario="Você já tem reserva de emergência? Quantos meses dela você já montou? 👇",
 capitulos=True,
 blocos=[
  # 1 · gancho
  b("Imagina perder o emprego amanhã. Ou o carro quebrar. Ou um problema de saúde aparecer do nada. Você teria dinheiro pra segurar as contas por seis meses?",
    tipo="titulo", rotulo="Reserva de emergência", texto="Você aguentaria 6 meses sem renda?", destaques=["6", "meses"]),
  b("Se a resposta for não, você não está sozinho. E é exatamente pra isso que existe a reserva de emergência.",
    tipo="frase", texto="É pra isso que existe a reserva de emergência.", destaques=["reserva"]),
  b("Hoje você vai aprender quanto guardar, onde deixar esse dinheiro, onde nunca deixar, e um plano simples pra montar a sua, mesmo ganhando pouco.",
    tipo="lista", titulo="Neste vídeo", itens=["Quanto guardar", "Onde deixar", "Onde NÃO deixar", "Um plano pra montar a sua"]),
  # 2 · o que é
  b("Primeiro, o que é uma reserva de emergência.",
    tipo="titulo", rotulo="Capítulo 1", texto="O que é (e o que não é)", destaques=["é"]),
  b("É um dinheiro separado só pra imprevistos de verdade: demissão, doença, conserto urgente. Ele não é pra viagem, nem pra promoção, nem pra celular novo.",
    tipo="comparar", a={"titulo": "É emergência", "valor": "Sim", "linhas": ["demissão", "doença", "conserto urgente"], "cor": "verde"},
    b={"titulo": "Não é emergência", "valor": "Não", "linhas": ["viagem", "promoção", "celular novo"], "cor": "vermelho"}),
  b("E o objetivo dela não é ficar rico. O objetivo é te dar paz e evitar a pior armadilha de todas: entrar em dívida cara quando a vida aperta.",
    tipo="frase", texto="O objetivo não é render. É te proteger.", destaques=["proteger."]),
  b("Porque sem reserva, o imprevisto vai pro cartão de crédito ou pro cheque especial. E aí os juros compostos começam a trabalhar contra você.",
    tipo="aviso", texto="Sem reserva, o imprevisto vira dívida cara."),
  b("Olha um exemplo. Um conserto de dois mil reais que vai pro rotativo do cartão. Com juros de exemplo de doze por cento ao mês, se você ficar seis meses sem conseguir pagar, essa conta vira quase quatro mil reais.",
    tipo="numero", valor=DIVIDA6, prefixo="R$ ", rotulo="a dívida depois de 6 meses", antes="R$ 2 mil a 12% ao mês (exemplo)", cor="vermelho"),
  b("Com a reserva, o mesmo conserto custa dois mil reais, e ponto. É a mesma emergência, com um final completamente diferente.",
    tipo="comparar", a={"titulo": "Sem reserva", "valor": "R$ 3.948", "linhas": ["rotativo, 6 meses (exemplo)"], "cor": "vermelho"},
    b={"titulo": "Com reserva", "valor": "R$ 2.000", "linhas": ["paga e acabou"], "cor": "verde"}),
  # 3 · quanto
  b("Quanto dinheiro você precisa ter guardado pra emergências?", 1,
    tipo="titulo", rotulo="Capítulo 2", texto="Quanto guardar", destaques=["Quanto"]),
  b("A conta começa pelo seu custo de vida, não pelo seu salário. Some tudo o que você gasta num mês normal: aluguel, comida, contas, transporte.", 1,
    tipo="lista", titulo="Seu custo de vida mensal", itens=["Moradia", "Comida", "Contas da casa", "Transporte", "Saúde"]),
  b("Vamos usar um exemplo: um custo de vida de três mil reais por mês.", 1,
    tipo="numero", valor=GASTO, prefixo="R$ ", rotulo="de custo de vida por mês", antes="Exemplo"),
  b("Quem tem carteira assinada e renda estável costuma mirar em seis meses de custo de vida. No exemplo, dezoito mil reais.", 1,
    tipo="numero", valor=RES6, prefixo="R$ ", rotulo="6 meses de custo de vida", antes="CLT, renda estável"),
  b("Quem é autônomo, freelancer ou tem renda que varia muito, o ideal é uns doze meses. No exemplo, trinta e seis mil.", 1,
    tipo="comparar", a={"titulo": "Renda estável", "valor": "R$ 18 mil", "linhas": ["cerca de 6 meses"], "cor": "verde"},
    b={"titulo": "Renda variável", "valor": "R$ 36 mil", "linhas": ["cerca de 12 meses"], "cor": "ouro"}),
  b("E vale ajustar pra sua realidade. Tem filhos, ou é a única renda da casa? Pende pro lado de mais meses. Tem um emprego muito estável e outra pessoa dividindo as contas? Dá pra ficar mais perto dos seis.", 1,
    tipo="lista", titulo="Pende pra mais meses se...", itens=["Você tem filhos ou dependentes", "É a única renda da casa", "A sua renda varia"]),
  b("Esses números parecem grandes. Mas calma: ninguém monta isso de uma vez. Já já eu te mostro como.",
    tipo="frase", texto="Ninguém monta isso de uma vez.", destaques=["de", "uma", "vez."]),
  b("Mas antes, um detalhe que muda tudo: gasto previsível não é emergência.",
    tipo="titulo", rotulo="Atenção", texto="Gasto previsível não é emergência", destaques=["previsível"]),
  b("IPVA, IPTU, material escolar, presentes de fim de ano, a revisão do carro. Tudo isso chega todo ano, quase com data marcada. Não é imprevisto. É gasto previsto.",
    tipo="lista", titulo="Chegam todo ano", itens=["IPVA e IPTU", "Material escolar", "Presentes de fim de ano", "Revisão do carro"]),
  b("Pra esses, o ideal é uma caixinha separada. Some quanto eles custam no ano e divida por doze. Se dá dois mil e quatrocentos reais no ano, são duzentos por mês. Assim eles não comem a sua reserva.",
    tipo="numero", valor=PREVISTO_MES, prefixo="R$ ", rotulo="por mês na caixinha dos gastos previstos", antes="R$ 2.400 no ano ÷ 12"),
  # 4 · as 3 regras de onde
  b("Agora a parte que mais gente erra: onde deixar esse dinheiro.",
    tipo="titulo", rotulo="Capítulo 3", texto="Onde deixar a reserva", destaques=["Onde"]),
  b("O lugar da reserva precisa ter três coisas. Primeiro, liquidez diária: você tem que conseguir sacar rápido, em qualquer dia útil.",
    tipo="lista", titulo="As 3 regras da reserva", itens=["Liquidez diária", "Baixo risco", "Render pelo menos a inflação"]),
  b("Segundo, baixo risco: esse dinheiro não pode cair de valor justo no mês em que você precisar dele.",
    tipo="frase", texto="Não pode cair justo quando você precisar.", destaques=["precisar."]),
  b("E terceiro, render pelo menos a inflação. Porque dinheiro parado perde valor todo ano, mesmo que você não veja.",
    tipo="numero", valor=PERDA, prefixo="– R$ ", rotulo="de poder de compra em 1 ano", antes="R$ 18 mil parados, inflação de 5%", cor="vermelho"),
  b("Por isso, conta corrente não serve. Ali o dinheiro rende zero, e a inflação vai comendo um pedaço dele todo ano.",
    tipo="aviso", texto="Conta corrente rende zero. A inflação come o resto."),
  # 5 · poupança x 100% do CDI
  b("Poupança é um bom lugar pra reserva de emergência? Ela tem liquidez e é segura, mas costuma render pouco.", 2,
    tipo="titulo", rotulo="Capítulo 4", texto="Poupança ou 100% do CDI?", destaques=["CDI?"]),
  b("Quando a taxa Selic está acima de oito e meio por cento ao ano, a poupança rende meio por cento ao mês mais a TR. Abaixo disso, setenta por cento da Selic mais a TR.",
    tipo="comparar", a={"titulo": "Selic acima de 8,5%", "valor": "0,5% ao mês", "linhas": ["+ TR"], "cor": "ouro"},
    b={"titulo": "Selic até 8,5%", "valor": "70% da Selic", "linhas": ["+ TR"], "cor": "ouro"}),
  b("Antes, uma palavra que vai aparecer muito: CDI. É uma taxa que os bancos usam entre si e que anda praticamente colada na Selic. Quando alguém diz que uma aplicação paga cem por cento do CDI, quer dizer que ela acompanha essa taxa.",
    tipo="frase", texto="CDI: a taxa que anda colada na Selic.", destaques=["CDI:"]),
  b("Já aplicações que pagam cem por cento do CDI, como alguns CDBs de liquidez diária e o Tesouro Selic, acompanham de perto a taxa básica de juros.",
    tipo="lista", titulo="Exemplos com liquidez diária", itens=["CDB de liquidez diária (100% do CDI)", "Tesouro Selic", "Conta remunerada (confira o %)"]),
  b("Vamos comparar com números de exemplo. Dezoito mil reais por um ano. Na poupança, rendendo oito por cento, seriam mil quatrocentos e quarenta reais. E sem imposto.", 2,
    tipo="numero", valor=REND_POUP, prefixo="+ R$ ", rotulo="na poupança, em 1 ano", antes="exemplo: 8% ao ano, isento de IR", cor="ouro"),
  b("Numa aplicação de cem por cento do CDI, com o CDI a doze por cento, e já descontando o imposto de renda, que nesse prazo é de dezessete e meio por cento, seriam mil setecentos e oitenta e dois.", 2,
    tipo="numero", valor=REND_CDB, prefixo="+ R$ ", rotulo="com 100% do CDI, já sem o IR", antes="exemplo: CDI de 12%, IR de 17,5%", cor="verde"),
  b("São trezentos e quarenta e dois reais a mais, no mesmo ano, com o mesmo dinheiro e com liquidez parecida.", 2,
    tipo="barras", titulo="R$ 18 mil por 1 ano (exemplo)", prefixo="R$ ", casas=0,
    itens=[{"rotulo": "Conta corrente", "valor": REND_CC, "cor": "vermelho"}, {"rotulo": "Poupança", "valor": REND_POUP, "cor": "ouro"},
           {"rotulo": "100% do CDI (líquido)", "valor": REND_CDB, "cor": "verde"}]),
  b("Os números mudam com o tempo, porque a Selic sobe e desce. Mas a lógica costuma se repetir: com juros altos, a poupança tende a ficar pra trás.", 2,
    tipo="aviso", texto="Taxas do exemplo são hipotéticas. A lógica é o que importa."),
  # 6 · segurança: FGC
  b("E a segurança? Aqui entra uma sigla que todo mundo devia conhecer: FGC, o Fundo Garantidor de Créditos.",
    tipo="titulo", rotulo="Capítulo 5", texto="FGC: a rede de proteção", destaques=["FGC:"]),
  b("Se um banco quebrar, o FGC devolve até duzentos e cinquenta mil reais por CPF, em cada instituição ou conglomerado financeiro. Isso vale pra poupança, CDB e conta corrente, entre outros.",
    tipo="numero", valor=250000, prefixo="R$ ", rotulo="por CPF, por instituição ou conglomerado", antes="Garantia do FGC"),
  b("Existe também um teto total de um milhão de reais por pessoa, a cada quatro anos.",
    tipo="frase", texto="Teto total: R$ 1 milhão a cada 4 anos.", destaques=["R$", "1", "milhão"]),
  b("Já o Tesouro Selic não tem FGC porque é um título público: quem garante é o próprio governo federal.",
    tipo="comparar", a={"titulo": "CDB / poupança", "valor": "FGC", "linhas": ["até R$ 250 mil por instituição"], "cor": "verde"},
    b={"titulo": "Tesouro Selic", "valor": "Governo", "linhas": ["título público federal"], "cor": "verde"}),
  b("Uma dica: na reserva, prefira bancos grandes e sólidos e fique dentro do limite do FGC. Taxa muito acima da média geralmente vem com risco maior.",
    tipo="aviso", texto="Taxa alta demais costuma vir com risco maior."),
  # 6b · checklist na hora de escolher
  b("Então, na hora de escolher onde deixar a sua reserva, faça quatro perguntas. Essa checagem leva poucos minutos e evita muita dor de cabeça.",
    tipo="titulo", rotulo="Checklist", texto="4 perguntas antes de escolher", destaques=["4", "perguntas"]),
  b("Primeira: consigo sacar em qualquer dia útil, sem perder rendimento? Procure a expressão liquidez diária. Desconfie de prazos de carência.",
    tipo="frase", texto="1. Tem liquidez diária, sem carência?", destaques=["liquidez", "diária,"]),
  b("Segunda: quanto rende? Compare sempre em porcentagem do CDI. Cem por cento do CDI é uma boa referência pra reserva.",
    tipo="frase", texto="2. Rende pelo menos 100% do CDI?", destaques=["100%", "CDI?"]),
  b("Terceira: tem garantia? Se for CDB ou conta remunerada, confira se o banco é coberto pelo FGC. Se for Tesouro Selic, a garantia é do governo.",
    tipo="frase", texto="3. Tem FGC ou é título público?", destaques=["FGC"]),
  b("E quarta: o banco ou a corretora é sólido? Pesquise o nome, veja se é autorizado pelo Banco Central e não se deixe levar só pela taxa mais alta da propaganda.",
    tipo="lista", titulo="Checklist da reserva", itens=["Liquidez diária, sem carência", "100% do CDI ou perto disso", "FGC ou título público", "Instituição sólida e autorizada"]),
  # 7 · onde NÃO deixar
  b("E onde a reserva nunca deve ficar?",
    tipo="titulo", rotulo="Capítulo 6", texto="Onde NÃO deixar a reserva", destaques=["NÃO"]),
  b("Em ações e criptomoedas, porque o preço pode despencar justo quando você precisar sacar. Em previdência privada e em aplicações com prazo de carência, porque o dinheiro pode ficar preso. E emprestado pra alguém, porque emergência não espera.",
    tipo="lista", titulo="Fora da reserva", itens=["Ações e criptomoedas", "Previdência e aplicações com carência", "Emprestado pra alguém"]),
  b("Esses investimentos podem fazer sentido pra objetivos de longo prazo. Mas a reserva vem antes. Ela é a fundação da casa.",
    tipo="frase", texto="A reserva é a fundação da casa.", destaques=["fundação"]),
  b("E fica de olho numa palavra: carência. É o prazo em que o dinheiro fica preso, sem poder sacar, ou em que o saque antecipado te faz perder rendimento. Pra reserva, carência nenhuma.",
    tipo="aviso", texto="Carência = dinheiro preso. Na reserva, nenhuma."),
  # 7b · erros comuns
  b("Cinco erros que destroem a reserva de emergência. Veja se você não está caindo em algum.", 3,
    tipo="titulo", rotulo="Capítulo 7", texto="5 erros que destroem a reserva", destaques=["5", "erros"]),
  b("Erro um: calcular a reserva pelo salário, e não pelo gasto. Se você ganha cinco mil e gasta três, a sua reserva é de seis meses de três mil, não de cinco.", 3,
    tipo="comparar", a={"titulo": "Pelo salário", "valor": "R$ 30 mil", "linhas": ["6 × R$ 5.000"], "cor": "vermelho"},
    b={"titulo": "Pelo gasto", "valor": "R$ 18 mil", "linhas": ["6 × R$ 3.000"], "cor": "verde"}),
  b("Erro dois: misturar a reserva com o dinheiro do dia a dia. O que está à vista acaba sendo gasto. Reserva boa é reserva que você nem vê.", 3,
    tipo="frase", texto="Reserva boa é reserva que você nem vê.", destaques=["nem", "vê."]),
  b("Erro três: correr atrás da maior taxa possível e esquecer da liquidez e do risco. Pra reserva, segurança vem antes de rendimento.", 3,
    tipo="frase", texto="Na reserva, segurança vem antes de rendimento.", destaques=["segurança"]),
  b("Erro quatro: tratar desejo como emergência. A promoção imperdível não é emergência. A Black Friday não é emergência.", 3,
    tipo="aviso", texto="Promoção não é emergência."),
  b("E erro cinco: nunca atualizar o valor. Se o seu custo de vida subiu, a sua reserva também precisa subir. Vale revisar pelo menos uma vez por ano.", 3,
    tipo="lista", titulo="Os 5 erros", itens=["Calcular pelo salário", "Misturar com o dia a dia", "Só olhar a taxa", "Desejo virar emergência", "Nunca atualizar o valor"]),
  # 8 · plano
  b("Agora, o plano pra montar a sua, mesmo começando do zero.",
    tipo="titulo", rotulo="Na prática", texto="Como montar a sua", destaques=["montar"]),
  b("Vamos pensar numa pessoa com custo de vida de três mil reais, que hoje não tem nada guardado e consegue separar quinhentos por mês. Parece pouco perto de dezoito mil, né? Mas olha o que acontece.",
    tipo="comparar", a={"titulo": "Guarda por mês", "valor": "R$ 500", "linhas": ["no começo do mês"], "cor": "ouro"},
    b={"titulo": "Meta da reserva", "valor": "R$ 18 mil", "linhas": ["6 meses de gasto"], "cor": "verde"}),
  b("Em seis meses, ela já tem um mês inteiro de custo de vida guardado. Em um ano, dois meses. Cada marco desses já é uma proteção real.",
    tipo="barras", titulo="Meses de proteção (sem contar rendimento)", prefixo="", casas=0,
    itens=[{"rotulo": "6 meses guardando", "valor": 1, "cor": "ouro"}, {"rotulo": "1 ano", "valor": 2, "cor": "ouro"},
           {"rotulo": "2 anos", "valor": 4, "cor": "verde"}, {"rotulo": "3 anos", "valor": 6, "cor": "verde"}]),
  b("Guardando quinhentos reais por mês, sem contar rendimento, você chega aos dezoito mil em trinta e seis meses. Com um rendimento de exemplo de zero vírgula oito por cento ao mês, chega em uns trinta e dois.",
    tipo="linha", titulo="R$ 500 por mês rumo a R$ 18 mil (exemplo)", valores=SERIE, eixo=["Hoje", "1 ano", "2 anos", "3 anos"]),
  b("O segredo está em três hábitos. Um: guarde no começo do mês, não o que sobra no fim. Dois: deixe a reserva numa conta separada, longe da conta do dia a dia. Três: automatize, com transferência programada no dia do pagamento.",
    tipo="lista", titulo="3 hábitos", itens=["Guarde no começo do mês", "Use uma conta separada", "Automatize no dia do pagamento"]),
  b("E se você tem dívidas caras, como rotativo do cartão ou cheque especial? Monte primeiro uma mini reserva, de um mês de custo de vida, e depois ataque essas dívidas. Assim um imprevisto não te joga de volta no buraco.",
    tipo="lista", titulo="Tem dívida cara?", itens=["1. Mini reserva de 1 mês", "2. Quite as dívidas caras", "3. Complete a reserva"]),
  b("E se usar a reserva, sem culpa: foi pra isso que ela existiu. Só lembre de repor assim que der.",
    tipo="frase", texto="Usou? Sem culpa. Depois, reponha.", destaques=["reponha."]),
  b("E quando você bater a meta? Essa é a hora de olhar pra objetivos de médio e longo prazo, como a aposentadoria ou a compra de um imóvel.",
    tipo="titulo", rotulo="Reserva completa", texto="E depois que bater a meta?", destaques=["meta?"]),
  b("Aí sim faz sentido estudar outros investimentos, com mais prazo e, às vezes, mais risco. Mas a reserva continua lá, intacta, protegendo todo o resto.",
    tipo="frase", texto="A reserva fica intacta, protegendo o resto.", destaques=["intacta,"]),
  # 8b · dúvidas comuns
  b("Antes de fechar, quatro dúvidas que sempre aparecem nos comentários.",
    tipo="titulo", rotulo="Dúvidas", texto="4 perguntas que todo mundo faz", destaques=["4", "perguntas"]),
  b("Primeira: posso deixar um pouco na conta corrente? Pode, um valor pequeno pro dia a dia. O problema é deixar a reserva inteira parada lá, rendendo zero.",
    tipo="frase", texto="Um pouco na conta, sim. A reserva inteira, não.", destaques=["reserva", "inteira,", "não."]),
  b("Segunda: a reserva rende pouco, vale mesmo a pena? Vale. Ela não existe pra render muito. Ela existe pra você nunca precisar vender um investimento no pior momento, nem pegar empréstimo caro.",
    tipo="frase", texto="A reserva não é pra render. É pra te proteger.", destaques=["proteger."]),
  b("Terceira: posso dividir a reserva em mais de um lugar? Pode, e às vezes até ajuda. Duas instituições diferentes te deixam com acesso ao dinheiro mesmo se um aplicativo sair do ar num dia de emergência. Só confira se cada parte continua com liquidez diária.",
    tipo="comparar", a={"titulo": "Parte 1", "valor": "Banco A", "linhas": ["liquidez diária"], "cor": "verde"},
    b={"titulo": "Parte 2", "valor": "Banco B", "linhas": ["liquidez diária"], "cor": "verde"}),
  b("E quarta: já tenho investimentos, ainda preciso de reserva? Precisa. Investimento de longo prazo pode estar em baixa justo no dia da emergência. A reserva é o que deixa o resto do seu dinheiro trabalhar em paz.",
    tipo="aviso", texto="Sem reserva, qualquer imprevisto mexe nos seus investimentos."),
  b("Lembrando: este canal não recomenda nenhum produto ou banco específico. A ideia é você entender as regras do jogo e decidir com consciência.",
    tipo="aviso", texto="Não é recomendação de investimento."),
  b("Resumindo tudo: calcule pelo gasto, não pelo salário. Deixe num lugar com liquidez diária, baixo risco e garantia. Mantenha longe de ações, cripto e aplicações com carência. E guarde no começo do mês, de forma automática.",
    tipo="lista", titulo="Resumo", itens=["Calcule pelo gasto: 6 a 12 meses", "Liquidez diária, baixo risco, FGC", "Longe de ações, cripto e carência", "Guarde no começo do mês, no automático"]),
  # 9 · fim
  b("Se esse vídeo te ajudou, se inscreve no canal e ativa o sininho. E me conta aqui embaixo: quantos meses de reserva você já tem?",
    tipo="fim", texto="Se inscreva pra descomplicar o seu dinheiro"),
 ],
 fontes=["https://www.fgc.org.br/garantia-fgc/sobre-a-garantia-fgc",
         "https://www.bcb.gov.br/cidadaniafinanceira",
         "https://www.tesourodireto.com.br/titulos/tipos-de-tesouro.htm",
         "https://www.planalto.gov.br/ccivil_03/_ato2011-2014/2012/lei/l12703.htm"],
)

SHORT = dict(
 vid="20261208-short-reserva-de-emergencia",
 titulo_youtube="Quanto de reserva de emergência você precisa? Faz essa conta 👇 #shorts",
 descricao="A conta da reserva de emergência em 30 segundos. Onde deixar esse dinheiro, onde NÃO deixar e como montar a sua estão no vídeo completo do canal. Não é recomendação de investimento.",
 hashtags=["#reservaDeEmergencia", "#educacaoFinanceira", "#dinheiro", "#financas"],
 tags=["reserva de emergência", "educação financeira", "dinheiro", "shorts"],
 comentario="Quantos meses de reserva você já tem? 👇 O vídeo completo está no canal.",
 blocos=[
  b("Quanto dinheiro você precisa ter guardado pra emergências? Faz essa conta comigo.",
    tipo="titulo", rotulo="Reserva de emergência", texto="Quanto você precisa guardar?", destaques=["guardar?"]),
  b("Passo um: some o seu custo de vida do mês. Não o salário, o gasto. Exemplo: três mil reais.",
    tipo="numero", valor=GASTO, prefixo="R$ ", rotulo="de custo de vida por mês", antes="Passo 1"),
  b("Passo dois: multiplique por seis, se a sua renda é estável. Dá dezoito mil.",
    tipo="numero", valor=RES6, prefixo="R$ ", rotulo="6 meses de custo de vida", antes="Passo 2"),
  b("Se você é autônomo ou a renda varia, multiplique por doze.",
    tipo="numero", valor=RES12, prefixo="R$ ", rotulo="12 meses, para renda variável", antes="Autônomo?", cor="ouro"),
  b("E não deixe na conta corrente. Onde guardar, e onde nunca guardar, está no vídeo completo do canal.",
    tipo="fim", texto="O vídeo completo está no canal"),
 ],
)

CORTES = [
 dict(titulo_youtube="Quanto guardar de reserva de emergência? Faz essa conta 👇 #shorts",
      descricao="A conta da reserva de emergência: custo de vida × 6 (renda estável) ou × 12 (renda variável). Onde deixar esse dinheiro e onde NÃO deixar estão no vídeo completo do canal. Não é recomendação de investimento.",
      tags=["reserva de emergência", "quanto guardar", "educação financeira", "dinheiro", "shorts"],
      hashtags=["#reservaDeEmergencia", "#educacaoFinanceira", "#dinheiro", "#shorts"],
      comentario="Quantos meses de reserva você já tem? 👇"),
 dict(titulo_youtube="Poupança ou 100% do CDI pra reserva de emergência? 👀 #shorts",
      descricao="R$ 18 mil por 1 ano: poupança × aplicação de 100% do CDI, com taxas de exemplo (hipotéticas). A explicação completa, com FGC e onde não deixar a reserva, está no vídeo do canal. Não é recomendação de investimento.",
      tags=["poupança", "CDI", "reserva de emergência", "educação financeira", "shorts"],
      hashtags=["#poupanca", "#CDI", "#educacaoFinanceira", "#shorts"],
      comentario="Sua reserva está na poupança ou em outro lugar? 👇"),
 dict(titulo_youtube="5 erros que destroem a sua reserva de emergência ❌ #shorts",
      descricao="Os 5 erros mais comuns de quem tenta montar uma reserva de emergência. O passo a passo completo está no vídeo do canal. Não é recomendação de investimento.",
      tags=["reserva de emergência", "erros financeiros", "educação financeira", "dinheiro", "shorts"],
      hashtags=["#reservaDeEmergencia", "#financasPessoais", "#dinheiro", "#shorts"],
      comentario="Qual desses erros você já cometeu? 👇"),
]
for k, ct in enumerate(CORTES, 1):
    ct["blocos"] = [i for i, bl in enumerate(LONGO["blocos"]) if k in bl.get("_c", [])]
for bl in LONGO["blocos"]:
    bl.pop("_c", None)
LONGO["cortes"] = CORTES

LONGO["capa"] = {"tipo": "capa", "rotulo": "Reserva de emergência", "de": "R$ 3 mil/mês", "para": "R$ 18 MIL", "rodape": "Quanto guardar e onde deixar."}

if __name__ == "__main__":
    from escritorio import comum
    cid = "financas"
    for x in (LONGO,):
        vid = x["vid"]; r = {k: v for k, v in x.items() if k != "vid"}
        pal = sum(len(b["fala"].split()) for b in r["blocos"])
        print(vid, len(r["blocos"]), "blocos", pal, "palavras", f"~{pal / 3.12 / 60 + len(r['blocos']) * 0.35 / 60:.1f} min")
        for k, ct in enumerate(r.get("cortes", []), 1):
            w = sum(len(r["blocos"][i]["fala"].split()) for i in ct["blocos"])
            print(f"  corte {k}: blocos {ct['blocos']} · {w} palavras · ~{w / 3.12 + 3:.0f}s · {ct['titulo_youtube']}")
        if "--gravar" in sys.argv:
            r["tema"] = r["titulo_youtube"]
            comum.gravar_json(comum.pasta(cid, vid) / "roteiro.json", r)
            comum.mudar_estado(cid, vid, "roteiro", titulo=r["titulo_youtube"]); comum.mudar_estado(cid, vid, "pronto")
