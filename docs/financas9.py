"""Finanças Descomplicadas · vídeo 9 (longo ~9 min) + 3 cortes: score de crédito, como funciona e como melhorar.
Fatos conferidos em 10/12/2026 nas páginas da Serasa: o Serasa Score vai de 0 a 1.000 e indica a chance de pagar as
contas em dia nos próximos 6 meses; faixas 0-300, 301-500, 501-700 e 701-1.000; seis pilares, com pagamentos (29%),
experiência no mercado (24%) e dívidas (21%) entre os de maior peso; Cadastro Positivo pesa no cálculo. O Cadastro
Positivo passou a ser automático (com opção de saída) pela Lei Complementar 166/2019. Cada empresa decide o crédito.
CDC art. 43: comunicação por escrito antes da abertura de cadastro (§2º), informação negativa por até 5 anos (§1º),
direito de exigir correção (§3º)."""
import sys
sys.path.insert(0, "/home/claude/potinho-estudio")


def b(fala, _c=None, **visual):
    d = {"fala": fala, "visual": visual or None}
    if _c:
        d["_c"] = _c if isinstance(_c, (list, tuple)) else [_c]
    return d


LONGO = dict(
 vid="20261215-score-de-credito-como-funciona",
 titulo_youtube="Score de crédito: como funciona de verdade e o que faz ele subir",
 descricao=("Score de crédito explicado: o que é, como a pontuação de 0 a 1.000 é calculada, o que pesa mais, o Cadastro "
            "Positivo, os mitos mais comuns e um plano prático pra melhorar a sua pontuação.\n\n"
            "Este vídeo é educativo. Cada empresa tem os próprios critérios para aprovar crédito."),
 hashtags=["#score", "#educacaoFinanceira", "#credito", "#financasPessoais", "#dinheiro"],
 tags=["score de crédito", "como aumentar o score", "Serasa Score", "cadastro positivo", "nome limpo",
       "educação financeira", "finanças pessoais", "crédito"],
 comentario="Qual dúvida você tinha sobre o score? 👇",
 capitulos=True,
 chave_tema="credit score brazil serasa positive registry how it works",
 blocos=[
  b("Você paga as contas, nunca ficou com o nome sujo, e mesmo assim o cartão ou o empréstimo foi negado. O motivo pode estar num número de zero a mil que quase ninguém entende: o score de crédito.",
    tipo="titulo", rotulo="Score", texto="O número que decide o seu crédito", destaques=["crédito"]),
  b("Hoje você vai entender o que é o score, como ele é calculado, o que pesa mais, os mitos que todo mundo repete, e um plano prático pra melhorar a sua pontuação.",
    tipo="lista", titulo="Neste vídeo", itens=["O que é o score", "O que pesa no cálculo", "Os mitos", "O plano pra melhorar"]),
  # 1 · o que é
  b("Começando pelo começo.",
    tipo="titulo", rotulo="Capítulo 1", texto="O que é o score", destaques=["score"]),
  b("O score é uma pontuação que tenta prever se você vai pagar as suas contas em dia. No caso do Serasa Score, ela vai de zero a mil e indica a chance de você pagar em dia nos próximos seis meses.", 1,
    tipo="numero", valor=1000, prefixo="0 a ", casas=0, rotulo="a chance de pagar em dia nos próximos 6 meses", antes="Serasa Score"),
  b("A Serasa divide a pontuação em quatro faixas. De zero a trezentos, de trezentos e um a quinhentos, de quinhentos e um a setecentos, e de setecentos e um a mil. Quanto mais alto, menor o risco que você representa pra quem empresta.", 1,
    tipo="lista", titulo="As faixas do Serasa Score", itens=["0 a 300", "301 a 500", "501 a 700", "701 a 1.000"]),
  b("E tem um detalhe importante: o score não aprova nem nega nada sozinho. Quem decide é cada banco ou loja, com os seus próprios critérios. O score é só uma das informações que eles olham.", 1,
    tipo="aviso", texto="Quem decide o crédito é a empresa, não o score."),
  b("Existem também outros birôs de crédito, como Boa Vista, SPC e Quod, cada um com o próprio score. As regras são parecidas, mas os números podem ser diferentes de um pra outro.",
    tipo="frase", texto="Cada birô tem o seu score.", destaques=["seu", "score."]),
  b("E consultar é de graça. Nos sites e aplicativos oficiais dos birôs, você cria uma conta com o seu CPF e vê a sua pontuação, o que está pesando nela e se há alguma dívida registrada no seu nome.",
    tipo="lista", titulo="Pra consultar", itens=["Site ou app oficial do birô", "Conta com o seu CPF", "Veja pontuação e dívidas", "De graça"]),
  # 2 · o que pesa
  b("Agora, o mais importante: o que faz a pontuação subir ou cair.",
    tipo="titulo", rotulo="Capítulo 2", texto="O que pesa no cálculo", destaques=["pesa"]),
  b("No Serasa Score, são seis pilares. Os três que mais pesam: o seu histórico de pagamentos, com uns vinte e nove por cento. A sua experiência com o mercado de crédito, com uns vinte e quatro. E as dívidas, com uns vinte e um.", 2,
    tipo="lista", titulo="Os pilares que mais pesam", itens=["Pagamentos · ~29%", "Experiência no mercado · ~24%", "Dívidas · ~21%", "Busca por crédito, cadastro e contratos"]),
  b("Pagamentos é simples: pagar em dia faz subir, atrasar faz cair. E aqui entram contas de cartão, empréstimos, financiamentos e até contas de consumo, como luz e telefone, quando estão no Cadastro Positivo.", 2,
    tipo="frase", texto="Pagar em dia é o que mais pesa.", destaques=["mais", "pesa."]),
  b("Experiência no mercado é o seu tempo de relacionamento com crédito. Quem nunca teve cartão nem conta de nada tem pouca informação pra ser avaliado. Por isso, às vezes, quem nunca deveu também tem score baixo.", 2,
    tipo="frase", texto="Sem histórico, o score não sabe quem você é.", destaques=["histórico,"]),
  b("Dívidas é o que você deve, principalmente o que está atrasado ou negativado. E a busca por crédito considera quantas vezes você pediu crédito em pouco tempo. Muitos pedidos seguidos podem passar a imagem de aperto financeiro.", 2,
    tipo="comparar", a={"titulo": "Derruba", "valor": "Atrasos", "linhas": ["e dívidas negativadas"], "cor": "vermelho"},
    b={"titulo": "Também pesa", "valor": "Muitos pedidos", "linhas": ["de crédito em pouco tempo"], "cor": "ouro"}),
  # 3 · cadastro positivo
  b("E aí entra uma peça que muita gente ignora: o Cadastro Positivo.",
    tipo="titulo", rotulo="Capítulo 3", texto="O Cadastro Positivo", destaques=["Positivo"]),
  b("Antigamente, o mercado só sabia das suas dívidas atrasadas. O Cadastro Positivo é o contrário: ele registra as contas que você paga em dia. Desde dois mil e dezenove, a inclusão é automática, e quem não quiser participar pode pedir pra sair.",
    tipo="frase", texto="Cadastro Positivo: registra o que você paga em dia.", destaques=["em", "dia."]),
  b("Na prática, ele é o que transforma o bom pagador em pontuação. Se você paga tudo certinho, mas o seu Cadastro Positivo está desativado, o seu score pode estar mais baixo do que deveria.",
    tipo="aviso", texto="Cadastro Positivo desativado pode segurar o seu score."),
  b("Dá pra conferir se ele está ativo e ver quais contas aparecem lá nos sites e aplicativos dos birôs de crédito, de graça.",
    tipo="frase", texto="Confira se o seu está ativo, de graça.", destaques=["de", "graça."]),
  b("E tem uma diferença que confunde muita gente: score baixo não é o mesmo que nome sujo.",
    tipo="titulo", rotulo="Capítulo 4", texto="Score baixo × nome sujo", destaques=["nome", "sujo"]),
  b("Nome sujo, ou negativado, é quando uma dívida atrasada é registrada nos birôs de crédito. Já o score é a nota. A negativação derruba muito o score, mas dá pra ter score baixo sem estar negativado, por exemplo, por falta de histórico.",
    tipo="comparar", a={"titulo": "Nome sujo", "valor": "Dívida registrada", "linhas": ["em atraso"], "cor": "vermelho"},
    b={"titulo": "Score baixo", "valor": "Nota baixa", "linhas": ["pode ser só falta de histórico"], "cor": "ouro"}),
  b("E o Código de Defesa do Consumidor tem duas regras importantes aqui. Você tem que ser avisado por escrito antes de ser negativado. E a informação negativa não pode ficar registrada por mais de cinco anos.",
    tipo="lista", titulo="Pelo Código do Consumidor", itens=["Aviso por escrito antes", "Máximo de 5 anos registrado", "Direito de corrigir dados errados"]),
  b("Se encontrar uma dívida que não é sua, ou com valor errado, você tem o direito de pedir a correção. E cuidado com golpes: sites e mensagens falsas prometendo limpar o nome ou aumentar o score. Use sempre os canais oficiais.",
    tipo="aviso", texto="Golpe: ninguém limpa o seu nome por fora."),
  # 4 · mitos
  b("Agora, os mitos. Tem muita informação errada sobre score por aí.",
    tipo="titulo", rotulo="Capítulo 5", texto="Os mitos", destaques=["mitos"]),
  b("Mito um: consultar o próprio score faz ele cair. Não faz. Você pode olhar quantas vezes quiser. O que pode pesar são muitos pedidos de crédito feitos por você a empresas em pouco tempo.", 3,
    tipo="frase", texto="Consultar o próprio score não derruba.", destaques=["não", "derruba."]),
  b("Mito dois: pagou a dívida, o score volta na hora. Pagar e limpar o nome ajuda muito, mas a recuperação costuma ser gradual. O score olha o seu comportamento ao longo do tempo.", 3,
    tipo="frase", texto="Limpar o nome ajuda, mas a melhora é gradual.", destaques=["gradual."]),
  b("Mito três: existe serviço que aumenta o score na hora. Desconfie. Ninguém consegue mudar a sua pontuação por fora. Ela só muda com o seu comportamento de pagamento.", 3,
    tipo="aviso", texto="Desconfie de quem promete aumentar o score."),
  b("E mito quatro: ganhar mais aumenta o score automaticamente. Renda alta não garante pontuação alta. Quem ganha muito e atrasa as contas pode ter score baixo. Quem ganha pouco e paga tudo em dia pode ter score alto.",
    tipo="comparar", a={"titulo": "Renda alta", "valor": "Não garante", "linhas": ["score alto"], "cor": "ouro"},
    b={"titulo": "Pagar em dia", "valor": "É o que conta", "linhas": ["mais que a renda"], "cor": "verde"}),
  b("E já que estamos falando de erros, os que mais derrubam o score na prática: atrasar a fatura do cartão, deixar conta de consumo vencer, pedir crédito em vários lugares ao mesmo tempo e deixar uma dívida pequena virar negativação por esquecimento.",
    tipo="lista", titulo="O que mais derruba", itens=["Atrasar a fatura", "Conta de consumo vencida", "Muitos pedidos de crédito", "Dívida pequena esquecida"]),
  # 5 · plano
  b("Então, como melhorar o score de verdade? Um plano em cinco passos.",
    tipo="titulo", rotulo="Capítulo 6", texto="O plano pra melhorar", destaques=["melhorar"]),
  b("Passo um: resolva o que está atrasado. Se tem dívida negativada, negocie. Muitas vezes os credores oferecem descontos grandes pra quitar à vista ou parcelar.",
    tipo="frase", texto="1. Negocie o que está atrasado.", destaques=["Negocie"]),
  b("Passo dois: pague tudo em dia daqui pra frente. Coloque as contas no débito automático, ou crie lembretes, pra não atrasar por esquecimento. Atraso de poucos dias também pode aparecer.",
    tipo="frase", texto="2. Débito automático ou lembrete em tudo.", destaques=["automático"]),
  b("Passo três: ative e confira o seu Cadastro Positivo. É ele que mostra pro mercado que você paga em dia.",
    tipo="frase", texto="3. Ative o Cadastro Positivo.", destaques=["Cadastro", "Positivo."]),
  b("Passo quatro: mantenha os seus dados atualizados nos birôs, como endereço e telefone. Cadastro incompleto ou desatualizado também conta.",
    tipo="frase", texto="4. Dados atualizados.", destaques=["atualizados."]),
  b("E passo cinco: peça crédito com calma. Evite pedir cartão em várias lojas e bancos na mesma semana. Escolha bem onde pedir.",
    tipo="lista", titulo="O plano", itens=["Negocie atrasos", "Pague tudo em dia", "Ative o Cadastro Positivo", "Dados atualizados", "Peça crédito com calma"]),
  b("E use o cartão a seu favor: usar uma parte do limite e pagar a fatura inteira, sempre em dia, ajuda a construir histórico. Não precisa gastar mais pra isso. Pode ser o mercado do mês.",
    tipo="frase", texto="Use o cartão e pague a fatura inteira.", destaques=["fatura", "inteira."]),
  b("E se você está começando agora, sem histórico nenhum? Tem um caminho. Abra uma conta num banco, peça um cartão com limite baixo e use pouco, pagando a fatura inteira todo mês.",
    tipo="frase", texto="Sem histórico? Comece pequeno.", destaques=["Comece", "pequeno."]),
  b("E coloque contas no seu nome, como internet, celular ou luz. Pagando em dia, elas entram no Cadastro Positivo e começam a contar a seu favor.",
    tipo="frase", texto="Contas no seu nome, pagas em dia, contam.", destaques=["contam."]),
  # 6 · tempo
  b("Quanto tempo demora pra melhorar?",
    tipo="titulo", rotulo="Capítulo 7", texto="Quanto tempo demora", destaques=["tempo"]),
  b("Não existe um prazo fixo. Depende de onde você está e do que muda no seu comportamento. Mas o padrão é este: a melhora vem com meses de pagamentos em dia, não com um truque.",
    tipo="frase", texto="Meses de pagamento em dia. Sem atalho.", destaques=["Sem", "atalho."]),
  b("Um exemplo de caminho. A Carla tinha uma conta de cartão atrasada e o nome negativado. Ela negociou a dívida, colocou as contas no débito automático e conferiu o Cadastro Positivo. Nos meses seguintes, com tudo em dia, a pontuação foi subindo aos poucos.",
    tipo="lista", titulo="O caminho da Carla (exemplo)", itens=["Negociou a dívida", "Débito automático", "Cadastro Positivo ativo", "Meses em dia"]),
  b("E acompanhe de tempos em tempos, mas sem ansiedade. Pequenas variações de um mês pro outro são normais. O que importa é a tendência e estar nas faixas mais altas.",
    tipo="aviso", texto="Olhe a tendência, não a variação do mês."),
  # 7 · por que importa
  b("E por que vale o esforço?",
    tipo="titulo", rotulo="Capítulo 8", texto="Por que importa", destaques=["importa"]),
  b("Um bom histórico não serve só pra ser aprovado. Ele pode significar juros menores num financiamento, num empréstimo ou no cartão. E juro menor, em contratos longos, é muito dinheiro economizado.",
    tipo="frase", texto="Bom histórico pode significar juros menores.", destaques=["juros", "menores."]),
  b("E quando for pedir crédito, mesmo com score alto, compare o Custo Efetivo Total, o CET, entre as opções. Ele soma juros, tarifas e seguros, e mostra quanto o crédito custa de verdade.",
    tipo="frase", texto="Vai pedir crédito? Compare o CET.", destaques=["CET."]),
  b("Mas atenção: score alto não é motivo pra pegar crédito. É só uma porta aberta. A melhor dívida continua sendo a que você não precisa fazer.",
    tipo="aviso", texto="Score alto é porta aberta, não convite pra dívida."),
  b("E se você está com dívidas agora, temos um vídeo inteiro sobre como sair delas, com os métodos bola de neve e avalanche. Vale assistir depois deste.",
    tipo="frase", texto="Com dívidas? Veja o vídeo bola de neve × avalanche.", destaques=["bola", "de", "neve"]),
  # resumo e fim
  b("Resumindo: o score é uma previsão de pagamento, de zero a mil. O que mais pesa é pagar em dia. O Cadastro Positivo é o seu aliado. Consultar o próprio score não derruba. E a melhora vem com tempo e consistência.",
    tipo="lista", titulo="Resumo", itens=["Score = previsão de pagamento", "Pagar em dia é o que mais pesa", "Ative o Cadastro Positivo", "Melhora com tempo"]),
  b("Lembrando: este vídeo é educativo. Cada empresa tem os seus próprios critérios pra aprovar crédito.",
    tipo="aviso", texto="Cada empresa tem seus critérios."),
  b("Se esse vídeo te ajudou, se inscreve no canal e ativa o sininho. E me conta aqui embaixo: qual dúvida você tinha sobre o score?",
    tipo="fim", texto="Se inscreva pra descomplicar o seu dinheiro"),
 ],
 fontes=["https://www.serasa.com.br/score/o-que-e-score/", "https://www.serasa.com.br/score/faq/",
         "https://www.planalto.gov.br/ccivil_03/leis/lcp/lcp166.htm",
         "https://www.planalto.gov.br/ccivil_03/leis/l8078compilado.htm"],
)

CORTES = [
 dict(titulo_youtube="O que é o score de crédito, rapidinho 📊 #shorts",
      descricao="De 0 a 1.000, o Serasa Score indica a chance de pagar em dia nos próximos 6 meses. Mas quem decide o crédito é a empresa. O vídeo completo está no canal.",
      tags=["score de crédito", "Serasa Score", "crédito", "educação financeira", "shorts"],
      hashtags=["#score", "#credito", "#educacaoFinanceira", "#shorts"],
      comentario="Você sabe em qual faixa está? 👇", cartao="O vídeo completo está no canal"),
 dict(titulo_youtube="O que mais pesa no seu score (não é a renda) 💳 #shorts",
      descricao="Pagamentos, experiência no mercado e dívidas são os pilares que mais pesam no Serasa Score. O vídeo completo está no canal.",
      tags=["como aumentar o score", "score de crédito", "cadastro positivo", "finanças pessoais", "shorts"],
      hashtags=["#score", "#financasPessoais", "#dinheiro", "#shorts"],
      comentario="Qual desses pilares é o seu ponto fraco? 👇", cartao="O vídeo completo está no canal"),
 dict(titulo_youtube="3 mitos sobre o score que você provavelmente acredita 🤔 #shorts",
      descricao="Consultar o próprio score não derruba, pagar a dívida não sobe na hora e ninguém aumenta o score por fora. O vídeo completo está no canal.",
      tags=["mitos do score", "score de crédito", "nome limpo", "educação financeira", "shorts"],
      hashtags=["#score", "#credito", "#educacaoFinanceira", "#shorts"],
      comentario="Você acreditava em algum desses? 👇", cartao="O vídeo completo está no canal"),
]
for k, ct in enumerate(CORTES, 1):
    ct["blocos"] = [i for i, bl in enumerate(LONGO["blocos"]) if k in bl.get("_c", [])]
for bl in LONGO["blocos"]:
    bl.pop("_c", None)
LONGO["cortes"] = CORTES
LONGO["capa"] = {"tipo": "capa", "rotulo": "Score de crédito", "de": "0", "para": "1.000", "rodape": "O que faz ele subir de verdade."}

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
