"""Finanças Descomplicadas · vídeo 8 (longo ~9 min) + 3 cortes: quanto custa DE VERDADE ter um carro.
Contas em código; preços, km e taxas dos exemplos são HIPOTÉTICOS. Fato conferido em 10/12/2026: IPVA 2026 de
automóvel de passeio é 4% do valor venal em SP (também 4% em MG e RJ; 1,9% no PR; varia por estado e combustível)."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")

CARRO = 80_000
IPVA = CARRO * 0.04
assert IPVA == 3200
SEGURO = 3200            # exemplo
KM_ANO = 12_000
KM_L, LITRO = 12, 6.0    # exemplo
COMB = KM_ANO / KM_L * LITRO
assert COMB == 6000
MANUT = 2400             # revisões, pneus, peças (exemplo)
ESTAC = 200 * 12         # estacionamento, pedágio, lavagem (exemplo)
assert ESTAC == 2400
DEPREC = CARRO * 0.10    # 10% no ano (exemplo)
assert DEPREC == 8000
REND = 1.008 ** 12 - 1   # 0,8% ao mês (exemplo)
OPORT = CARRO * REND
assert round(OPORT, -2) == 8000
TOTAL = IPVA + SEGURO + COMB + MANUT + ESTAC + DEPREC + OPORT
assert round(TOTAL, -2) == 33200
MES = TOTAL / 12
assert round(MES, -1) == 2770
POR_KM = TOTAL / KM_ANO
assert round(POR_KM, 2) == 2.77
DIA = TOTAL / 365
FIN, IFIN, NFIN = 60_000, 0.015, 48                     # financiamento de exemplo
PFIN = FIN * IFIN / (1 - (1 + IFIN) ** -NFIN)
assert round(PFIN, 2) == 1762.50
JFIN = PFIN * NFIN - FIN
assert round(JFIN, -2) == 24600
FIXOS = IPVA + SEGURO + DEPREC + OPORT + ESTAC
KM6 = (FIXOS + COMB / 2 + MANUT / 2) / 6000
assert round(KM6, 2) == 4.84
C40 = 40_000 * 0.04 + 2000 + 40_000 * 0.10 + 40_000 * REND + COMB + 2000 + ESTAC
assert round(C40 / 12, -1) == 1830
RESERVA = (IPVA + SEGURO + MANUT) / 12
assert round(RESERVA) == 733
assert round(DIA) == 91
VISIVEL = COMB / 12
assert VISIVEL == 500
INVIS = DEPREC + OPORT
assert round(INVIS, -2) == 16000


def b(fala, _c=None, **visual):
    d = {"fala": fala, "visual": visual or None}
    if _c:
        d["_c"] = _c if isinstance(_c, (list, tuple)) else [_c]
    return d


def rs(x):
    return "R$ " + f"{x:,.0f}".replace(",", ".")


LONGO = dict(
 vid="20261214-quanto-custa-ter-um-carro",
 titulo_youtube="Quanto custa ter um carro de verdade? A conta que vai te assustar",
 descricao=("Quanto custa ter um carro de verdade, além da gasolina: IPVA, seguro, manutenção, estacionamento, depreciação e o "
            "custo do dinheiro parado no carro. Fazemos a conta completa, o custo por quilômetro e comparamos com outras opções.\n\n"
            "Valores dos exemplos são hipotéticos, só para ilustrar. Não é recomendação financeira."),
 hashtags=["#carro", "#educacaoFinanceira", "#financasPessoais", "#dinheiro", "#IPVA"],
 tags=["quanto custa ter um carro", "custo de um carro", "IPVA", "depreciação", "custo por km", "carro ou aplicativo",
       "educação financeira", "finanças pessoais"],
 comentario="Quanto você acha que o seu carro custa por mês? 👇",
 capitulos=True,
 chave_tema="true cost of owning a car depreciation ipva",
 blocos=[
  b("Pergunta rápida: quanto custa o seu carro por mês? Se você pensou na gasolina, ou na parcela, provavelmente está errando por muito. Hoje a gente faz a conta completa.",
    tipo="titulo", rotulo="Carro", texto="Quanto custa de verdade?", destaques=["verdade?"]),
  b("Vamos ver os custos que todo mundo vê, os que ninguém vê, o custo por quilômetro, e como comparar com aplicativo, transporte público ou um carro mais barato.",
    tipo="lista", titulo="Neste vídeo", itens=["Os custos que você vê", "Os custos invisíveis", "O custo por km", "Como comparar"]),
  b("Nosso exemplo: um carro de oitenta mil reais, rodando doze mil quilômetros por ano. Todos os valores são exemplos, então no fim você refaz a conta com os seus números.",
    tipo="lista", titulo="Exemplo (hipotético)", itens=["Carro de R$ 80 mil", "12 mil km por ano", "Fazendo 12 km por litro", "Gasolina a R$ 6"]),
  # 1 · visíveis
  b("Começando pelos custos que você vê.",
    tipo="titulo", rotulo="Capítulo 1", texto="Os custos que você vê", destaques=["vê"]),
  b("Combustível. Doze mil quilômetros, fazendo doze por litro, são mil litros por ano. Com a gasolina de exemplo a seis reais, são seis mil reais. Quinhentos por mês.", 1,
    tipo="numero", valor=COMB, prefixo="R$ ", sufixo=" por ano", casas=0, rotulo="de combustível (R$ 500 por mês)", antes="12 mil km ÷ 12 km/l × R$ 6"),
  b("IPVA. Em São Paulo, Minas e Rio, o imposto do carro de passeio é de quatro por cento do valor venal. No nosso carro, três mil e duzentos reais por ano. Em outros estados a alíquota é menor, como no Paraná, com um vírgula nove.",
    tipo="numero", valor=IPVA, prefixo="R$ ", sufixo=" por ano", casas=0, rotulo="de IPVA (4% de R$ 80 mil)", antes="IPVA em SP, MG e RJ"),
  b("Seguro. Depende muito do carro, da cidade e do motorista. No nosso exemplo, vamos usar três mil e duzentos por ano.",
    tipo="numero", valor=SEGURO, prefixo="R$ ", sufixo=" por ano", casas=0, rotulo="de seguro (exemplo)", antes="Seguro"),
  b("Manutenção: revisões, pneus, freios, bateria. Uns dois mil e quatrocentos por ano no exemplo. E os gastos do dia a dia, estacionamento, pedágio, lavagem: duzentos por mês, mais dois mil e quatrocentos no ano.",
    tipo="comparar", a={"titulo": "Manutenção", "valor": rs(MANUT), "linhas": ["por ano (exemplo)"], "cor": "ouro"},
    b={"titulo": "Estacionamento e cia.", "valor": rs(ESTAC), "linhas": ["por ano (exemplo)"], "cor": "ouro"}),
  b("Somando os visíveis: uns dezessete mil reais por ano. Já é bem mais que só a gasolina. Mas a gente ainda nem chegou na parte mais cara.",
    tipo="numero", valor=COMB + IPVA + SEGURO + MANUT + ESTAC, prefixo="R$ ", sufixo=" por ano", casas=0, rotulo="só nos custos que você vê", antes="Combustível + IPVA + seguro + manutenção + dia a dia"),
  # 2 · invisíveis
  b("Agora os custos invisíveis. Eles não aparecem em nenhum boleto, mas são reais.", 2,
    tipo="titulo", rotulo="Capítulo 2", texto="Os custos invisíveis", destaques=["invisíveis"]),
  b("O primeiro é a depreciação. Todo carro perde valor com o tempo. Se o nosso carro perder dez por cento no ano, são oito mil reais que somem do seu patrimônio, sem você perceber.", 2,
    tipo="numero", valor=DEPREC, prefixo="– R$ ", sufixo=" por ano", casas=0, rotulo="de depreciação (10% no ano, exemplo)", antes="O carro perdendo valor", cor="vermelho"),
  b("Carro zero costuma perder mais nos primeiros anos. E a depreciação varia muito de modelo pra modelo. Mas ela sempre existe, e é dinheiro seu.", 2,
    tipo="aviso", texto="Depreciação é dinheiro seu indo embora."),
  b("O segundo é o custo de oportunidade. Os oitenta mil que estão no carro poderiam estar aplicados. Com um rendimento de exemplo de zero vírgula oito por cento ao mês, isso daria uns oito mil reais no ano.", 2,
    tipo="numero", valor=round(OPORT, -2), prefixo="R$ ", sufixo=" por ano", casas=0, rotulo="que o dinheiro renderia aplicado (0,8% ao mês, exemplo)", antes="Custo de oportunidade"),
  b("Juntos, os invisíveis dão uns dezesseis mil reais por ano. Quase o mesmo que todos os custos visíveis somados.", 2,
    tipo="comparar", a={"titulo": "Visíveis", "valor": rs(COMB + IPVA + SEGURO + MANUT + ESTAC), "linhas": ["por ano"], "cor": "ouro"},
    b={"titulo": "Invisíveis", "valor": rs(INVIS), "linhas": ["por ano"], "cor": "vermelho"}),
  # 3 · total
  b("Então vamos ao total.",
    tipo="titulo", rotulo="Capítulo 3", texto="A conta completa", destaques=["completa"]),
  b("Somando tudo, o nosso carro de oitenta mil custa uns trinta e três mil reais por ano. Isso dá uns dois mil, setecentos e setenta por mês. Ou noventa e um reais por dia, todos os dias, andando ou parado.", 1,
    tipo="numero", valor=round(MES, -1), prefixo="R$ ", sufixo=" por mês", casas=0, rotulo=f"≈ {rs(TOTAL)} por ano · {rs(DIA)} por dia", antes="Custo total do carro (exemplo)", cor="vermelho"),
  b("Lembra dos quinhentos reais de gasolina? Eles são menos de um quinto do custo de verdade.", 1,
    tipo="comparar", a={"titulo": "O que parece", "valor": "R$ 500", "linhas": ["por mês, de gasolina"], "cor": "ouro"},
    b={"titulo": "O que é", "valor": rs(round(MES, -1)), "linhas": ["por mês, tudo somado"], "cor": "vermelho"}),
  b("E se o carro for financiado, ainda entram os juros do financiamento. Aí a conta sobe mais.",
    tipo="aviso", texto="Financiado? Some também os juros."),
  b("Fazendo a conta com um financiamento de exemplo: sessenta mil reais em quarenta e oito parcelas, com juros de um e meio por cento ao mês. A parcela fica em uns mil, setecentos e sessenta e dois, e os juros somam uns vinte e quatro mil e seiscentos reais.",
    tipo="numero", valor=round(JFIN, -2), prefixo="R$ ", casas=0, rotulo=f"só de juros em 48 parcelas de {rs(PFIN)}", antes="R$ 60 mil a 1,5% ao mês (exemplo)", cor="vermelho"),
  b("Isso dá mais de seis mil reais por ano de juros, enquanto durar o financiamento, em cima de todo o resto. É por isso que, pra carro, juntar uma entrada maior faz tanta diferença.",
    tipo="frase", texto="Entrada maior = menos juros por anos.", destaques=["Entrada", "maior"]),
  # 4 · custo por km
  b("Agora um número muito útil: o custo por quilômetro.", 3,
    tipo="titulo", rotulo="Capítulo 4", texto="O custo por quilômetro", destaques=["quilômetro"]),
  b("Divida o custo total do ano pelos quilômetros rodados. No exemplo, trinta e três mil por doze mil quilômetros: uns dois reais e setenta e sete centavos por quilômetro.", 3,
    tipo="numero", valor=POR_KM, prefixo="R$ ", sufixo=" por km", casas=2, rotulo=f"{rs(TOTAL)} ÷ 12 mil km", antes="Custo por quilômetro (exemplo)"),
  b("Com esse número, dá pra comparar de igual pra igual. Uma corrida de dez quilômetros de carro próprio, na conta completa, custa uns vinte e oito reais. Não só os cinco de gasolina.", 3,
    tipo="comparar", a={"titulo": "Só gasolina", "valor": "R$ 5", "linhas": ["em 10 km"], "cor": "ouro"},
    b={"titulo": "Conta completa", "valor": f"R$ {POR_KM * 10:.0f}", "linhas": ["em 10 km"], "cor": "vermelho"}),
  b("E repara num detalhe importante: quanto menos você roda, mais caro fica cada quilômetro. Porque IPVA, seguro, depreciação e custo de oportunidade quase não mudam se o carro ficar parado na garagem.", 3,
    tipo="aviso", texto="Rodou pouco? Cada km fica mais caro."),
  b("Por exemplo: se o mesmo carro rodasse só seis mil quilômetros por ano, metade, o custo por quilômetro não cairia pela metade. Subiria pra uns quatro reais e oitenta e quatro centavos.",
    tipo="comparar", a={"titulo": "12 mil km/ano", "valor": f"R$ {POR_KM:.2f}".replace(".", ","), "linhas": ["por km"], "cor": "ouro"},
    b={"titulo": "6 mil km/ano", "valor": f"R$ {KM6:.2f}".replace(".", ","), "linhas": ["por km"], "cor": "vermelho"}),
  # 5 · comparar
  b("E então: vale a pena ter carro?",
    tipo="titulo", rotulo="Capítulo 5", texto="Carro, app ou ônibus?", destaques=["app"]),
  b("Depende da sua rotina. Se você roda muito, leva criança na escola, mora longe do transporte público ou usa o carro pra trabalhar, ele pode valer cada centavo.",
    tipo="lista", titulo="Carro faz sentido quando", itens=["Você roda muito", "Rotina com filhos", "Pouco transporte público", "Usa pra trabalhar"]),
  b("Mas se você roda pouco, mora numa cidade com bom transporte e usa o carro só no fim de semana, vale fazer a conta: transporte público no dia a dia, aplicativo quando precisar e até aluguel de carro pra viagem podem sair bem mais baratos.",
    tipo="frase", texto="Roda pouco? Faça a conta do app + transporte.", destaques=["Faça", "a", "conta"]),
  b("Uma forma simples: anote por um mês quanto você gastaria com aplicativo e transporte nos trajetos que faz de carro. Compare com os dois mil, setecentos e setenta por mês do exemplo, ou com o seu número.",
    tipo="frase", texto="Teste: um mês de trajetos no app × custo do carro.", destaques=["Teste:"]),
  b("Vamos ver um caso de exemplo. A Bia mora perto do metrô e usa o carro de oitenta mil só nos fins de semana, uns cinco mil quilômetros por ano. Mesmo rodando pouco, o carro custa pra ela mais de dois mil reais por mês, porque os custos fixos não param.",
    tipo="numero", valor=round((FIXOS + COMB * 5 / 12 + MANUT / 2) / 12, -1), prefixo="R$ ", sufixo=" por mês", casas=0, rotulo="rodando só 5 mil km por ano", antes="Carro da Bia (exemplo)", cor="vermelho"),
  b("Ela anotou um mês de trajetos: aplicativo nos fins de semana e um carro alugado em duas viagens no ano. A conta deu bem menos que isso. Pra rotina da Bia, vender o carro e aplicar o dinheiro fez mais sentido.",
    tipo="frase", texto="Pra rotina dela, vender o carro fez sentido.", destaques=["vender"]),
  b("Mas repara: é a conta da Bia. Pra quem roda muito ou depende do carro todo dia, a conclusão pode ser a oposta. O importante é decidir com os números, e não no impulso.",
    tipo="aviso", texto="Cada rotina tem a sua conta."),
  b("E hoje existem outras opções no meio do caminho, como a assinatura de carro, em que você paga uma mensalidade que já inclui IPVA, seguro e manutenção. Ela também entra na comparação: some a mensalidade e o combustível e compare com o seu custo total.",
    tipo="frase", texto="Assinatura também entra na comparação.", destaques=["Assinatura"]),
  # 6 · como gastar menos
  b("E se você precisa do carro, dá pra gastar bem menos.",
    tipo="titulo", rotulo="Capítulo 6", texto="Como gastar menos", destaques=["menos"]),
  b("Um: considere um seminovo. Quem compra um carro com alguns anos de uso deixa a parte mais forte da depreciação pro primeiro dono.",
    tipo="frase", texto="1. Seminovo: a maior depreciação já passou.", destaques=["Seminovo:"]),
  b("Dois: compare o seguro todo ano. Cotar em várias seguradoras na renovação costuma render um bom desconto.",
    tipo="frase", texto="2. Cote o seguro todo ano.", destaques=["Cote"]),
  b("Três: pague o IPVA com desconto, se o seu estado oferecer desconto no pagamento à vista. Em São Paulo, por exemplo, quem paga a cota única em janeiro tem desconto.",
    tipo="frase", texto="3. IPVA à vista com desconto.", destaques=["desconto."]),
  b("Quatro: faça as revisões em dia. Manutenção preventiva é mais barata que conserto. E calibrar os pneus e dirigir com suavidade também economizam combustível.",
    tipo="frase", texto="4. Manutenção preventiva sai mais barato.", destaques=["preventiva"]),
  b("E dá pra dividir custos: carona com colegas de trabalho ou vizinhos que fazem o mesmo trajeto. Dividir o combustível e o estacionamento já alivia o mês.",
    tipo="frase", texto="Carona divide combustível e estacionamento.", destaques=["Carona"]),
  b("E cinco: na troca, pense no custo total, não só na parcela. Um carro mais barato tem IPVA, seguro, depreciação e custo de oportunidade menores. Tudo junto.",
    tipo="lista", titulo="Pra gastar menos", itens=["Seminovo", "Cote o seguro", "IPVA com desconto", "Manutenção em dia", "Custo total na troca"]),
  b("Só pra ter uma ideia do efeito do valor do carro: com os mesmos hábitos, um carro de quarenta mil reais custaria uns mil, oitocentos e trinta por mês. Quase mil reais a menos, todo mês.",
    tipo="comparar", a={"titulo": "Carro de R$ 80 mil", "valor": rs(round(MES, -1)), "linhas": ["por mês (exemplo)"], "cor": "vermelho"},
    b={"titulo": "Carro de R$ 40 mil", "valor": rs(round(C40 / 12, -1)), "linhas": ["por mês (exemplo)"], "cor": "verde"}),
  b("E uma dica de organização que evita sufoco: crie uma reserva só pro carro. IPVA, seguro e manutenção somam, no exemplo, uns oito mil e oitocentos por ano. Guardando uns setecentos e trinta e três por mês, janeiro não te pega de surpresa.",
    tipo="numero", valor=round(RESERVA), prefixo="R$ ", sufixo=" por mês", casas=0, rotulo="pra pagar IPVA, seguro e manutenção sem sufoco", antes="Reserva do carro (exemplo)", cor="verde"),
  b("Deixe esse dinheiro numa aplicação com liquidez diária, separado da reserva de emergência. Quando o boleto chegar, ele já está lá.",
    tipo="frase", texto="Reserva do carro separada da de emergência.", destaques=["separada"]),
  # 7 · faça a sua conta
  b("Agora faça a sua conta. Anote: valor do carro, quilômetros por ano, consumo, preço do combustível, IPVA do seu estado, seguro, manutenção e gastos do dia a dia.",
    tipo="lista", titulo="Sua conta", itens=["Valor do carro", "Km por ano e consumo", "IPVA do seu estado", "Seguro e manutenção", "Dia a dia"]),
  b("Depois some a depreciação, uns dez por cento do valor do carro por ano é um bom começo pra estimar, e o quanto esse dinheiro renderia aplicado. Divida tudo por doze, e você tem o custo mensal de verdade.",
    tipo="frase", texto="Some tudo e divida por 12.", destaques=["divida", "por", "12."]),
  # mitos
  b("Antes de fechar, dois mitos.",
    tipo="titulo", rotulo="Mitos", texto="2 mitos sobre carro", destaques=["mitos"]),
  b("Mito um: carro é investimento. Na grande maioria dos casos, não. Ele perde valor todo ano e ainda gera custos. É um bem de consumo, que pode ser muito útil, mas não um investimento.",
    tipo="frase", texto="Carro não é investimento.", destaques=["não"]),
  b("Mito dois: carro quitado não custa nada. Mesmo sem parcela, ele continua custando IPVA, seguro, manutenção, depreciação e o dinheiro que ficou parado nele.",
    tipo="frase", texto="Carro quitado continua custando.", destaques=["continua"]),
  # resumo e fim
  b("Resumindo: o carro custa muito mais que a gasolina. No exemplo, uns dois mil, setecentos e setenta por mês, ou dois e setenta e sete por quilômetro. Use esse número pra comparar com as alternativas e decidir com calma.",
    tipo="lista", titulo="Resumo", itens=["Visíveis + invisíveis", "≈ R$ 2.770 por mês (exemplo)", "≈ R$ 2,77 por km", "Compare antes de decidir"]),
  b("Lembrando: os números deste vídeo são exemplos. Este canal não recomenda nenhum produto específico. A ideia é você entender a conta e decidir com consciência.",
    tipo="aviso", texto="Não é recomendação financeira."),
  b("Se esse vídeo te ajudou, se inscreve no canal e ativa o sininho. E me conta aqui embaixo: quanto você acha que o seu carro custa por mês?",
    tipo="fim", texto="Se inscreva pra descomplicar o seu dinheiro"),
 ],
 fontes=["https://portal.fazenda.sp.gov.br/servicos/ipva", "https://valorfinal.com.br/tabela-fipe/ipva"],
)

CORTES = [
 dict(titulo_youtube="Seu carro custa muito mais que a gasolina 😳 #shorts",
      descricao="Carro de R$ 80 mil (exemplo): IPVA, seguro, manutenção, depreciação e custo de oportunidade somam uns R$ 2.770 por mês. O vídeo completo está no canal.",
      tags=["custo de um carro", "quanto custa ter carro", "IPVA", "finanças pessoais", "shorts"],
      hashtags=["#carro", "#dinheiro", "#financasPessoais", "#shorts"],
      comentario="Você já tinha feito essa conta? 👇", cartao="O vídeo completo está no canal"),
 dict(titulo_youtube="Os 2 custos invisíveis do seu carro 👻 #shorts",
      descricao="Depreciação e custo de oportunidade: no exemplo, uns R$ 16 mil por ano que não aparecem em nenhum boleto. O vídeo completo está no canal.",
      tags=["depreciação", "custo de oportunidade", "carro", "educação financeira", "shorts"],
      hashtags=["#carro", "#educacaoFinanceira", "#dinheiro", "#shorts"],
      comentario="Qual desses você nunca tinha contado? 👇", cartao="O vídeo completo está no canal"),
 dict(titulo_youtube="Quanto custa cada km do seu carro? 🚗 #shorts",
      descricao="Custo total do ano ÷ km rodados. No exemplo, uns R$ 2,77 por km: 10 km custam uns R$ 28, não R$ 5. O vídeo completo está no canal.",
      tags=["custo por km", "carro ou aplicativo", "carro", "finanças pessoais", "shorts"],
      hashtags=["#carro", "#financasPessoais", "#dinheiro", "#shorts"],
      comentario="Carro próprio ou aplicativo? 👇", cartao="O vídeo completo está no canal"),
]
for k, ct in enumerate(CORTES, 1):
    ct["blocos"] = [i for i, bl in enumerate(LONGO["blocos"]) if k in bl.get("_c", [])]
for bl in LONGO["blocos"]:
    bl.pop("_c", None)
LONGO["cortes"] = CORTES
LONGO["capa"] = {"tipo": "capa", "rotulo": "Quanto custa um carro?", "de": "Gasolina R$ 500", "para": "Total R$ 2.770", "rodape": "Por mês, na conta completa."}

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
