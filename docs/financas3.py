"""Finanças Descomplicadas · vídeo 3 (longo ~10 min, 16:9) + 3 cortes: a regra 50-30-20 para organizar o salário.
Contas feitas em código. Taxas de rendimento são HIPOTÉTICAS. Regra 50-30-20: popularizada por Elizabeth Warren e
Amelia Warren Tyagi no livro "All Your Worth" (2005). Nada de produto específico (CVM Resolução 20)."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")

SAL = 3500                                     # salário líquido do exemplo
NEC, DES, OBJ = SAL * 50 // 100, SAL * 30 // 100, SAL * 20 // 100
assert (NEC, DES, OBJ) == (1750, 1050, 700) and NEC + DES + OBJ == SAL
# versão apertada 70-20-10 para quem ganha menos (exemplo R$ 2.000)
SAL2 = 2000
N2, D2, O2 = SAL2 * 70 // 100, SAL2 * 20 // 100, SAL2 * 10 // 100
assert (N2, D2, O2) == (1400, 400, 200)
# assinaturas esquecidas: 3 de R$ 40
ASS_MES = 3 * 40
ASS_ANO = ASS_MES * 12
assert (ASS_MES, ASS_ANO) == (120, 1440)
# R$ 700 por mês por 10 anos, rendimento líquido HIPOTÉTICO de 0,7% ao mês (aporte no fim do mês)
i = .007
FV10 = round(OBJ * ((1 + i) ** 120 - 1) / i)
APORTADO10 = OBJ * 120
assert APORTADO10 == 84000
assert FV10 == 130960, FV10
SERIE = []
s = 0.0
for k in range(0, 121):
    if k % 12 == 0:
        SERIE.append(round(s))
    s = s * (1 + i) + OBJ
assert len(SERIE) == 11
# exemplo do mês da Júlia (salário R$ 3.500): antes e depois de 4 ajustes
J_NEC = 1100 + 600 + 250 + 150 + 120          # aluguel, mercado, transporte, internet+celular, luz/água
J_DES = 1150
J_OBJ = SAL - J_NEC - J_DES
assert (J_NEC, J_DES, J_OBJ) == (2220, 1150, 130)
assert round(100 * J_NEC / SAL) == 63 and round(100 * J_DES / SAL) == 33 and round(100 * J_OBJ / SAL) == 4
AJ = {"plano de celular e internet renegociado": 60, "mercado com lista": 120, "2 assinaturas canceladas": 80, "delivery 2x por semana a menos": 240}
J_NEC2 = J_NEC - 60 - 120
J_DES2 = J_DES - 80 - 240
J_OBJ2 = SAL - J_NEC2 - J_DES2
assert (J_NEC2, J_DES2, J_OBJ2) == (2040, 830, 630)
assert sum(AJ.values()) == 500
assert round(100 * J_NEC2 / SAL) == 58 and round(100 * J_DES2 / SAL) == 24 and round(100 * J_OBJ2 / SAL) == 18
# gasto que "some": R$ 25 por dia útil em lanche/delivery (22 dias úteis)
LANCHE_MES = 25 * 22
assert LANCHE_MES == 550


def b(fala, _c=None, **visual):
    d = {"fala": fala, "visual": visual or None}
    if _c:
        d["_c"] = _c if isinstance(_c, (list, tuple)) else [_c]
    return d


LONGO = dict(
 vid="20261209-regra-50-30-20-organizar-salario",
 titulo_youtube="Regra 50-30-20: como organizar o salário e sobrar dinheiro todo mês",
 descricao=("A regra 50-30-20 explicada do zero, com contas: quanto do salário vai para necessidades, desejos e objetivos, "
            "como adaptar se você ganha pouco (70-20-10), onde o dinheiro some sem você perceber, os erros mais comuns "
            "e um passo a passo para começar este mês.\n\n"
            "Rendimentos usados no vídeo são exemplos hipotéticos, só para ilustrar. Não é recomendação de investimento."),
 hashtags=["#educacaoFinanceira", "#orcamento", "#financasPessoais", "#dinheiro", "#regra503020"],
 tags=["regra 50 30 20", "como organizar o salário", "orçamento pessoal", "educação financeira", "finanças pessoais",
       "como economizar dinheiro", "planejamento financeiro", "controle de gastos", "sobrar dinheiro"],
 comentario="Você sabe hoje quanto do seu salário vai pra cada parte? Conta aqui 👇",
 capitulos=True,
 blocos=[
  # 1 · gancho
  b("O salário cai, e em poucos dias parece que ele evaporou. Você não comprou nada de mais, mas no fim do mês não sobra nada. Se isso acontece com você, o problema quase nunca é só o quanto você ganha. É a falta de um plano.",
    tipo="titulo", rotulo="Orçamento", texto="Pra onde vai o seu salário?", destaques=["salário?"]),
  b("Hoje eu vou te mostrar um dos jeitos mais simples de organizar o dinheiro: a regra cinquenta, trinta, vinte.",
    tipo="frase", texto="A regra 50-30-20", destaques=["50-30-20"]),
  b("Você vai ver como ela funciona, como adaptar se você ganha pouco, onde o dinheiro some sem você perceber, e um passo a passo pra começar ainda este mês.",
    tipo="lista", titulo="Neste vídeo", itens=["Como a regra funciona", "Como adaptar ao seu salário", "Onde o dinheiro some", "Passo a passo pra começar"]),
  # 2 · a regra
  b("A regra cinquenta, trinta, vinte divide o seu salário em três partes, e cabe em uma frase só.", 1,
    tipo="titulo", rotulo="Capítulo 1", texto="A regra em uma frase", destaques=["frase"]),
  b("Cinquenta por cento pras necessidades. Trinta por cento pros desejos. E vinte por cento pros seus objetivos.", 1,
    tipo="lista", titulo="50-30-20", itens=["50% necessidades", "30% desejos", "20% objetivos"]),
  b("Ela ficou famosa nos Estados Unidos com um livro da senadora Elizabeth Warren e da filha dela, Amelia, lançado em dois mil e cinco. E pegou justamente por ser fácil de lembrar.",
    tipo="frase", texto="Simples de lembrar. Fácil de aplicar.", destaques=["Simples"]),
  b("Um detalhe importante: a conta é sobre o salário líquido, o que cai de verdade na sua conta, já sem os descontos.", 1,
    tipo="aviso", texto="A conta é sobre o salário líquido."),
  b("Vamos usar um exemplo: um salário líquido de três mil e quinhentos reais.", 1,
    tipo="numero", valor=SAL, prefixo="R$ ", rotulo="de salário líquido", antes="Exemplo"),
  b("Metade, mil setecentos e cinquenta, vai pras necessidades. Trinta por cento, mil e cinquenta, pros desejos. E vinte por cento, setecentos reais, pros objetivos.", 1,
    tipo="barras", titulo="R$ 3.500 na regra 50-30-20", prefixo="R$ ", casas=0,
    itens=[{"rotulo": "Necessidades (50%)", "valor": NEC, "cor": "ouro"}, {"rotulo": "Desejos (30%)", "valor": DES, "cor": "verde"},
           {"rotulo": "Objetivos (20%)", "valor": OBJ, "cor": "verde"}]),
  b("Por que dividir em porcentagem funciona tão bem? Porque tira a decisão do impulso. Em vez de se perguntar a cada compra se pode gastar, você já sabe o limite de cada parte antes do mês começar.",
    tipo="frase", texto="O limite vem antes da compra.", destaques=["antes"]),
  b("E porcentagem acompanha a sua vida. Se o salário sobe, cada parte sobe junto. A regra continua valendo, ganhando três mil ou dez mil.",
    tipo="frase", texto="O salário muda. A proporção continua.", destaques=["proporção"]),
  # 3 · necessidades
  b("Agora, o que entra em cada parte. Começando pelas necessidades.",
    tipo="titulo", rotulo="Capítulo 2", texto="50%: necessidades", destaques=["50%:"]),
  b("Necessidade é o que você precisa pagar pra viver e trabalhar, mesmo se quisesse cortar. Moradia, contas da casa, comida do mercado, transporte, saúde e o mínimo das dívidas.",
    tipo="lista", titulo="Necessidades", itens=["Aluguel ou prestação da casa", "Luz, água, gás, internet", "Mercado", "Transporte", "Saúde e remédios"]),
  b("Um teste rápido: se você deixasse de pagar isso, sua vida pararia ou alguém te cobraria? Então é necessidade.",
    tipo="frase", texto="Se parar de pagar, a vida trava? É necessidade.", destaques=["necessidade."]),
  b("No exemplo, são mil setecentos e cinquenta reais pra tudo isso. Se as suas necessidades passam muito da metade, não é falha sua. É o sinal de onde o trabalho começa.",
    tipo="numero", valor=NEC, prefixo="R$ ", rotulo="para as necessidades (50%)", antes="No exemplo", cor="ouro"),
  b("Quando as necessidades passam da metade, quase sempre o peso maior está na moradia e no transporte. São os gastos mais difíceis de mexer, mas também os que mais liberam dinheiro: renegociar o aluguel na renovação, dividir a casa ou repensar o carro.",
    tipo="lista", titulo="Necessidades acima de 50%?", itens=["Renegociar na renovação do aluguel", "Dividir moradia", "Repensar o transporte"]),
  # 4 · desejos
  b("Depois vêm os desejos, os trinta por cento.",
    tipo="titulo", rotulo="Capítulo 3", texto="30%: desejos", destaques=["30%:"]),
  b("Desejo é o que deixa a vida mais gostosa, mas que você poderia viver sem. Restaurante, delivery, streaming, roupas além do básico, viagens, aquele hobby.",
    tipo="lista", titulo="Desejos", itens=["Restaurante e delivery", "Streaming e assinaturas", "Roupas além do básico", "Viagens e passeios", "Hobbies"]),
  b("E isso não é vilão. A regra reserva um espaço pra você aproveitar sem culpa. O problema é quando o desejo começa a invadir o espaço dos objetivos.",
    tipo="frase", texto="Desejo não é vilão. Só tem que caber.", destaques=["caber."]),
  b("Uma dica: a mesma coisa pode ser necessidade ou desejo. Ter internet é necessidade. O plano mais caro, com velocidade que você nem usa, é desejo.",
    tipo="comparar", a={"titulo": "Necessidade", "valor": "Internet", "linhas": ["o plano que dá conta"], "cor": "ouro"},
    b={"titulo": "Desejo", "valor": "Upgrade", "linhas": ["o plano mais caro"], "cor": "verde"}),
  b("Um truque que ajuda muito nos desejos: a regra das quarenta e oito horas. Viu algo que quer comprar e não estava nos planos? Espere dois dias. Se ainda fizer sentido, compre sem culpa. Muitas vezes, a vontade passa.",
    tipo="frase", texto="Quer comprar? Espere 48 horas.", destaques=["48", "horas."]),
  # 5 · objetivos
  b("E por fim, a parte que muda a sua vida: os vinte por cento dos objetivos.",
    tipo="titulo", rotulo="Capítulo 4", texto="20%: objetivos", destaques=["20%:"]),
  b("Aqui entram a reserva de emergência, quitar dívidas acima do mínimo, investir pro futuro e juntar pra um objetivo grande, como um carro ou a entrada de um imóvel.",
    tipo="lista", titulo="Objetivos", itens=["Reserva de emergência", "Quitar dívidas mais rápido", "Investir pro futuro", "Metas grandes"]),
  b("E por que pagar os objetivos primeiro, logo que o salário cai? Porque o gasto tende a crescer até ocupar todo o dinheiro disponível. Se a parte dos objetivos sai antes, o resto do mês se ajusta ao que ficou.",
    tipo="frase", texto="O gasto cresce até ocupar o que sobra.", destaques=["sobra."]),
  b("A ordem que costuma fazer mais sentido: primeiro uma reserva de emergência, depois atacar dívidas caras, e só então investir pro longo prazo.",
    tipo="lista", titulo="A ordem", itens=["1. Reserva de emergência", "2. Dívidas caras", "3. Longo prazo"]),
  b("E olha o tamanho disso no tempo. Setecentos reais por mês, durante dez anos, são oitenta e quatro mil reais saindo do seu bolso.",
    tipo="numero", valor=APORTADO10, prefixo="R$ ", rotulo="guardados em 10 anos", antes="R$ 700 por mês"),
  b("Com um rendimento de exemplo de zero vírgula sete por cento ao mês, isso vira uns cento e trinta e um mil reais. É a diferença entre viver no aperto e ter tranquilidade.",
    tipo="linha", titulo="R$ 700 por mês durante 10 anos (exemplo)", valores=SERIE, eixo=["Hoje", "5 anos", "10 anos"]),
  b("Lembrando: esse rendimento é hipotético, só pra mostrar a lógica. Rentabilidade passada não garante rentabilidade futura.",
    tipo="aviso", texto="Rendimento do exemplo é hipotético."),
  # 6 · ganha pouco
  b("Agora, a pergunta que muita gente faz: e se eu ganho pouco, e só as contas já comem quase tudo?", 3,
    tipo="titulo", rotulo="Capítulo 5", texto="E se eu ganho pouco?", destaques=["pouco?"]),
  b("Aí a regra se adapta. Uma versão bem comum é a setenta, vinte, dez. Setenta por cento pras necessidades, vinte pros desejos e dez pros objetivos.", 3,
    tipo="lista", titulo="Versão apertada: 70-20-10", itens=["70% necessidades", "20% desejos", "10% objetivos"]),
  b("Num salário de dois mil reais, são mil e quatrocentos pras necessidades, quatrocentos pros desejos e duzentos pros objetivos.", 3,
    tipo="barras", titulo="R$ 2.000 na regra 70-20-10", prefixo="R$ ", casas=0,
    itens=[{"rotulo": "Necessidades (70%)", "valor": N2, "cor": "ouro"}, {"rotulo": "Desejos (20%)", "valor": D2, "cor": "verde"},
           {"rotulo": "Objetivos (10%)", "valor": O2, "cor": "verde"}]),
  b("O número exato importa menos do que o hábito. Começar guardando dez por cento todo mês já te coloca na frente de muita gente. Depois, a cada aumento, você sobe essa fatia.", 3,
    tipo="frase", texto="Comece com 10%. Suba a cada aumento.", destaques=["10%."]),
  b("Se nem os dez por cento cabem, comece com qualquer valor, até cinquenta reais. O que vale é criar o hábito e ir aumentando.",
    tipo="frase", texto="Qualquer valor conta. O hábito vem primeiro.", destaques=["hábito"]),
  # 6b · exemplo
  b("Vamos ver a regra num mês de verdade. Pensa na Júlia, uma pessoa de exemplo, com o mesmo salário de três mil e quinhentos.",
    tipo="titulo", rotulo="Exemplo", texto="O mês da Júlia", destaques=["Júlia"]),
  b("Ela anotou tudo. Aluguel, mercado, transporte, contas da casa e celular somaram dois mil, duzentos e vinte reais. Isso é sessenta e três por cento do salário só em necessidades.",
    tipo="numero", valor=J_NEC, prefixo="R$ ", rotulo="em necessidades: 63% do salário", antes="Necessidades da Júlia", cor="ouro"),
  b("Os desejos, somando restaurante, delivery, assinaturas e compras, deram mil cento e cinquenta. E pros objetivos sobraram só cento e trinta reais. Quatro por cento.",
    tipo="barras", titulo="Júlia antes (R$ 3.500)", prefixo="R$ ", casas=0,
    itens=[{"rotulo": "Necessidades (63%)", "valor": J_NEC, "cor": "ouro"}, {"rotulo": "Desejos (33%)", "valor": J_DES, "cor": "vermelho"},
           {"rotulo": "Objetivos (4%)", "valor": J_OBJ, "cor": "vermelho"}]),
  b("Ela não cortou a vida pela metade. Fez quatro ajustes. Renegociou o plano de celular e internet, sessenta reais a menos. Passou a ir ao mercado com lista, cento e vinte a menos.",
    tipo="lista", titulo="4 ajustes da Júlia", itens=["Celular e internet: – R$ 60", "Mercado com lista: – R$ 120", "2 assinaturas: – R$ 80", "Delivery: – R$ 240"]),
  b("Cancelou duas assinaturas que quase não usava, oitenta reais. E pediu delivery duas vezes a menos por semana, duzentos e quarenta reais. No total, quinhentos reais por mês.",
    tipo="numero", valor=sum(AJ.values()), prefixo="R$ ", rotulo="por mês, sem ganhar nada a mais", antes="4 ajustes"),
  b("Resultado: os objetivos saltaram de cento e trinta pra seiscentos e trinta reais por mês. Dezoito por cento. Quase a regra perfeita, com a mesma renda.",
    tipo="barras", titulo="Júlia depois (R$ 3.500)", prefixo="R$ ", casas=0,
    itens=[{"rotulo": "Necessidades (58%)", "valor": J_NEC2, "cor": "ouro"}, {"rotulo": "Desejos (24%)", "valor": J_DES2, "cor": "verde"},
           {"rotulo": "Objetivos (18%)", "valor": J_OBJ2, "cor": "verde"}]),
  b("E repara: ela continuou pedindo delivery e continuou com assinatura. Só escolheu melhor. É assim que um orçamento dura.",
    tipo="frase", texto="Não é cortar tudo. É escolher melhor.", destaques=["escolher"]),
  # 7 · onde o dinheiro some
  b("E onde o dinheiro some sem você perceber? Aqui estão os ralos mais comuns.", 2,
    tipo="titulo", rotulo="Capítulo 6", texto="Onde o seu dinheiro some", destaques=["some"]),
  b("Ralo número um: assinaturas esquecidas. Três assinaturas de quarenta reais que você quase não usa são cento e vinte por mês. Em um ano, mil quatrocentos e quarenta reais.", 2,
    tipo="numero", valor=ASS_ANO, prefixo="R$ ", rotulo="por ano em 3 assinaturas de R$ 40", antes="Assinaturas esquecidas", cor="vermelho"),
  b("Ralo número dois: os gastos pequenos do dia a dia. Um lanche ou um delivery de vinte e cinco reais por dia útil parece pouco, mas no mês passa de quinhentos reais.", 2,
    tipo="numero", valor=LANCHE_MES, prefixo="R$ ", rotulo="por mês em R$ 25 por dia útil", antes="Gastinhos do dia a dia", cor="vermelho"),
  b("Ralo número três: compras parceladas. Cada parcela parece pequena, mas várias juntas comem o seu salário antes de ele chegar.", 2,
    tipo="aviso", texto="Várias parcelas pequenas viram uma conta grande."),
  b("E ralo número quatro: tarifas e juros. Pacote de banco que você não usa, juros por atraso, e o pior de todos, o rotativo do cartão.", 2,
    tipo="lista", titulo="Os 4 ralos", itens=["Assinaturas esquecidas", "Gastinhos do dia a dia", "Parcelas acumuladas", "Tarifas e juros"]),
  b("Achou algum desses no seu extrato? Ótimo. Cada ralo fechado vira dinheiro pros seus objetivos, sem você ganhar um real a mais.", 2,
    tipo="frase", texto="Cada ralo fechado vira dinheiro pros seus objetivos.", destaques=["objetivos."]),
  # 8 · passo a passo
  b("Agora, o passo a passo pra colocar isso em prática ainda este mês.",
    tipo="titulo", rotulo="Na prática", texto="5 passos pra começar", destaques=["5", "passos"]),
  b("Passo um: descubra pra onde o dinheiro vai. Abra o extrato e a fatura dos últimos dois meses e anote tudo. Sem julgamento, só olhando.",
    tipo="frase", texto="1. Descubra pra onde o dinheiro vai.", destaques=["1."]),
  b("Passo dois: separe cada gasto em necessidade, desejo ou objetivo. Muita gente se assusta aqui, porque descobre que os desejos estavam bem maiores do que imaginava.",
    tipo="frase", texto="2. Separe: necessidade, desejo ou objetivo.", destaques=["2."]),
  b("Passo três: compare com a regra e escolha um ajuste pequeno pra este mês. Não tente mudar tudo de uma vez. Uma assinatura cancelada já é um começo.",
    tipo="frase", texto="3. Um ajuste pequeno por mês.", destaques=["3."]),
  b("Passo quatro: pague primeiro os seus objetivos. No dia em que o salário cair, transfira a parte dos objetivos pra uma conta separada, antes de gastar com qualquer outra coisa.",
    tipo="frase", texto="4. Pague primeiro os seus objetivos.", destaques=["4."]),
  b("E passo cinco: revise uma vez por mês. Quinze minutos pra ver o que funcionou e o que precisa mudar. É isso que transforma a regra em hábito.",
    tipo="lista", titulo="5 passos", itens=["Descubra pra onde vai", "Separe em 3 partes", "Um ajuste por mês", "Pague primeiro os objetivos", "Revise todo mês"]),
  b("Uma ferramenta que ajuda muito: contas separadas. Uma pro dia a dia e outra pros objetivos. O dinheiro que você não vê é o dinheiro que você não gasta.",
    tipo="comparar", a={"titulo": "Conta do dia a dia", "valor": "80%", "linhas": ["necessidades e desejos"], "cor": "ouro"},
    b={"titulo": "Conta dos objetivos", "valor": "20%", "linhas": ["longe do cartão"], "cor": "verde"}),
  b("E se a sua renda varia, como de autônomo ou comissão? Faça a conta em cima de um mês fraco, não de um mês bom. Ou defina um salário fixo pra você mesmo, e o que entrar a mais vai direto pros objetivos.",
    tipo="comparar", a={"titulo": "Renda variável", "valor": "Mês fraco", "linhas": ["base da conta"], "cor": "ouro"},
    b={"titulo": "Mês bom", "valor": "Extra", "linhas": ["vai pros objetivos"], "cor": "verde"}),
  b("E as dívidas, entram onde? A parcela mínima entra nas necessidades, porque atrasar sai caro. Tudo o que você pagar a mais pra quitar mais rápido conta como objetivo.",
    tipo="comparar", a={"titulo": "Parcela mínima", "valor": "Necessidade", "linhas": ["não pode atrasar"], "cor": "ouro"},
    b={"titulo": "Pagar a mais", "valor": "Objetivo", "linhas": ["quitar mais rápido"], "cor": "verde"}),
  b("E pra casal? Dá pra aplicar a regra na renda somada da casa, com uma parte de desejos pra cada um decidir sozinho. Isso evita muita briga por dinheiro.",
    tipo="frase", texto="Casal: regra na renda da casa, desejo de cada um.", destaques=["casa,"]),
  b("E pra acompanhar, use o que você vai conseguir manter. Pode ser uma planilha simples, as categorias do aplicativo do seu banco, ou até um caderno. A melhor ferramenta é a que você abre todo mês.",
    tipo="lista", titulo="Pra acompanhar", itens=["Planilha simples", "Categorias do app do banco", "Caderno"]),
  # 9 · erros
  b("Antes de fechar, três erros que fazem muita gente desistir da regra.",
    tipo="titulo", rotulo="Cuidado", texto="3 erros que fazem desistir", destaques=["3", "erros"]),
  b("Erro um: ser rígido demais. Se num mês a regra não fechou, tudo bem. Ela é um guia, não uma prova. O importante é a direção.",
    tipo="frase", texto="É um guia, não uma prova.", destaques=["guia,"]),
  b("Erro dois: guardar só o que sobra. Quase nunca sobra. Por isso os objetivos vêm primeiro, no começo do mês.",
    tipo="frase", texto="Guardar o que sobra = não guardar.", destaques=["não", "guardar."]),
  b("E erro três: cortar todos os desejos. Orçamento sem nenhum prazer não dura três meses. Melhor um desejo planejado do que uma compra por impulso depois.",
    tipo="aviso", texto="Orçamento sem prazer nenhum não dura."),
  # 10 · resumo e fim
  b("Resumindo: cinquenta por cento pras necessidades, trinta pros desejos, vinte pros objetivos. Se não couber, comece com setenta, vinte, dez. Feche os ralos, pague os seus objetivos primeiro e revise todo mês.",
    tipo="lista", titulo="Resumo", itens=["50-30-20 (ou 70-20-10)", "Feche os ralos", "Objetivos primeiro", "Revise todo mês"]),
  b("Lembrando: este canal não recomenda nenhum produto ou banco específico. A ideia é você entender como o dinheiro funciona e decidir com consciência.",
    tipo="aviso", texto="Não é recomendação de investimento."),
  b("Se esse vídeo te ajudou, se inscreve no canal e ativa o sininho. E me conta aqui embaixo: qual ralo você vai fechar primeiro?",
    tipo="fim", texto="Se inscreva pra descomplicar o seu dinheiro"),
 ],
 fontes=["https://www.bcb.gov.br/cidadaniafinanceira", "https://www.gov.br/investidor/pt-br/educacional"],
)

CORTES = [
 dict(titulo_youtube="A regra 50-30-20 em 40 segundos: organize o seu salário 💸 #shorts",
      descricao="Necessidades, desejos e objetivos: como dividir o salário líquido com a regra 50-30-20, com um exemplo de R$ 3.500. O passo a passo completo está no vídeo do canal.",
      tags=["regra 50 30 20", "orçamento", "educação financeira", "salário", "shorts"],
      hashtags=["#regra503020", "#educacaoFinanceira", "#dinheiro", "#shorts"],
      comentario="Quanto do seu salário vai pros objetivos hoje? 👇"),
 dict(titulo_youtube="4 ralos que comem o seu salário sem você perceber 🕳️ #shorts",
      descricao="Assinaturas esquecidas, gastinhos do dia a dia, parcelas acumuladas e tarifas: onde o dinheiro some. O vídeo completo, com a regra 50-30-20, está no canal.",
      tags=["economizar dinheiro", "controle de gastos", "educação financeira", "assinaturas", "shorts"],
      hashtags=["#economizar", "#financasPessoais", "#dinheiro", "#shorts"],
      comentario="Qual desses ralos está no seu extrato? 👇"),
 dict(titulo_youtube="Ganha pouco? Use a regra 70-20-10 no lugar da 50-30-20 👇 #shorts",
      descricao="Quando as contas comem quase todo o salário, a regra se adapta: 70% necessidades, 20% desejos, 10% objetivos. Exemplo com R$ 2.000. O vídeo completo está no canal.",
      tags=["regra 70 20 10", "orçamento", "ganhar pouco", "educação financeira", "shorts"],
      hashtags=["#orcamento", "#educacaoFinanceira", "#dinheiro", "#shorts"],
      comentario="Qual porcentagem você consegue guardar hoje? 👇"),
]
for k, ct in enumerate(CORTES, 1):
    ct["blocos"] = [i for i, bl in enumerate(LONGO["blocos"]) if k in bl.get("_c", [])]
for bl in LONGO["blocos"]:
    bl.pop("_c", None)
LONGO["cortes"] = CORTES
LONGO["capa"] = {"tipo": "capa", "rotulo": "Regra 50-30-20", "de": "Salário some?", "para": "50 · 30 · 20", "rodape": "Como organizar e sobrar dinheiro."}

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
