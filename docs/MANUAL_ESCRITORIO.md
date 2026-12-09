# Manual do escritório visual (para o Claude)

Como criar e trocar **personagens** e **salas** do painel `azndgaf.github.io/escritorio`,
sem errar e sem gastar crédito. Leia inteiro antes de mexer.

## Onde está cada coisa

| O quê | Onde |
|---|---|
| Painel (salas isométricas, bonecos animados, engrenagem) | `painel_site/index.html` (o anterior ficou em `antigo.html`) |
| Bonecos e salas (PNG) | `painel_site/sprites/` |
| Conversor Gemini → pixel art | `ferramentas/sprites_gemini.py` |
| Workflow que roda o conversor | `.github/workflows/sprites.yml` (“Bonecos do escritório”) |
| Deploy do painel | `.github/workflows/painel.yml` → `vitrine.publicar_site()` sobe **tudo** de `painel_site/` |

### Nomes dos arquivos em `painel_site/sprites/`

| Arquivo | Tamanho | O que é |
|---|---|---|
| `<id>.png` | 128×128 | boneco parado (pés na linha y=124, centralizado) |
| `<id>_anda.png` | 512×128 | 4 quadros andando, lado a lado |
| `<id>_trab.png` | 512×128 | 4 quadros trabalhando (animação própria de cada um) |
| `sala_<id>.png` | ~260×250 | cenário isométrico da sala (altura 250) |

Se `_anda` ou `_trab` não existir, a página usa o boneco parado: respiração ao ficar parado, balanço ao andar e “…” ao trabalhar.

## Estilo (regra do Victor)

### Bonecos
Prompt base (só troque o que está entre colchetes):

> 2.5D isometric game character sprite of [NOME, descrição: gênero, cabelo, pele, roupa, cores], super deformed chibi proportions, strictly 2.5 heads tall, oversized expressive anime head, large stylized eyes, tiny hands and stubby feet. Early 2000s Korean PC MMORPG pixel art aesthetic, 32-bit era graphics, low-resolution sprite feel with a visible pixel grid, crisp dark colored outlines (sel-out), vibrant cel-shaded pixel coloring with subtle dithering. Front-three-quarter isometric angle, slightly top-down camera view, standing in an idle stance [com o OBJETO de trabalho dele], soft oval drop shadow underneath, isolated on a solid flat magenta background.

Regras:
- Cada personagem é **diferente**: homem ou mulher, cabelo, cores e roupa combinando com o nome (mitologia ou história).
- Cada um tem um **objeto de trabalho** próprio. Esse objeto aparece no boneco parado, no andando e no trabalhando.
- Fundo **magenta liso**, sempre. O conversor recorta o fundo a partir das bordas, então cores parecidas por dentro do contorno (como uma blusa rosa) ficam intactas.

### Folhas de animação
Sempre **na mesma conversa** em que o boneco foi gerado, pra manter a mesma cara.
- **Andando:** “Now create a walking animation sprite sheet of the exact same [X] character… [carrega o objeto num braço e balança o outro]… Exactly 4 frames… single horizontal row, evenly spaced with clear gaps… solid flat magenta background, no text, no frame numbers.”
- **Trabalhando:** a mesma estrutura, “standing in place (not walking)”, com a ação típica dele (pintar, bater claquete, carimbar…).

### Salas
Prompt base:

> 2.5D isometric pixel art game environment: cutaway view of one small office room seen from slightly above, only two walls (back-left wall and back-right wall) and the floor, open front so we can see inside, empty of people. The room: [descrição com toques pessoais do dono da sala]. Early 2000s Korean PC MMORPG pixel art aesthetic, 32-bit era graphics, … isolated on a solid flat magenta background.

As plaquinhas desenhadas pelo Gemini saem com letras embaralhadas. Por isso, o nome da sala é escrito pelo código, numa plaquinha HTML no rodapé do card.

## Passo a passo: novo personagem

1. Gere no Gemini (conta do Victor, pelo Chrome): o boneco parado, depois a folha andando e depois a folha trabalhando, nessa ordem e na mesma conversa.
2. Confira cada imagem na tela: mesma cara, 4 quadros separados, fundo magenta.
3. Compartilhe a conversa: botão “Abrir o menu de conversa.” → “Compartilhar conversa”. O link fica em `a[href*="share.gemini"]`.
4. Conte o **número** de cada imagem gerada na conversa (1, 2, 3…; imagens enviadas por nós não contam).
5. Dispare o conversor:
   ```bash
   gh api -X POST repos/azndgaf/potinho-estudio/actions/workflows/sprites.yml/dispatches -f ref=main \
     -f "inputs[link]=<link>" -f "inputs[nomes]=zeca:1,zeca_anda:2:4,zeca_trab:3:4" -f "inputs[altura]=107"
   ```
   - `nome:N` = imagem N vira boneco 128×128.
   - `nome:N:4` = imagem N é uma folha com 4 quadros e vira uma faixa 512×128, com a mesma escala e a mesma paleta em todos os quadros (assim não pisca).
   - Altura: **107** para bonecos (todos do mesmo tamanho) e **250** para salas.
6. `git pull` e **confira** montando uma folha de contato ampliada com PIL e olhando: tamanho, recorte, buracos, quadros na ordem. Nunca dê como pronto sem olhar.
7. Pra ele vir no escritório padrão: acrescente em `PADRAO.agentes` (dentro de `index.html`) `{nome,cargo,cor,sprite,sala}`. Se for um agente que trabalha de verdade, ele precisa existir também em `escritorio/comum.AGENTES`, com o mesmo id.

## Passo a passo: nova sala

1. Gere no Gemini com o prompt de sala, com detalhes do dono e do setor.
2. Converta com `nomes=sala_<id>:N` e `altura=250`.
3. Pra ela vir no escritório padrão: acrescente em `PADRAO.salas` `{id,nome,cor,cenario:"sala_<id>",tipo,spot:[x,y]}`.
   - `tipo`: `setor`, `recepcao` (mostra a fila), `gerencia` (veredito da Minerva), `publicacao` (próximo horário), `servidores` (turno), `copa` (quem está à toa vai pra lá), `reuniao` (avisos pra equipe).
   - `spot`: onde ficam os pés do dono, em frações da imagem. O padrão é `[.5,.8]`; ajuste olhando o print.
4. Efeitos animados opcionais em `FX_PADRAO["sala_<id>"]`, como lista de pontos em frações da imagem:
   - `tela` (x,y,w,h): monitor brilhando quando alguém trabalha;
   - `luzes` (x,y,w,h): luzinhas piscando;
   - `vapor` (x,y): café;
   - `onair` (x,y,r): luz vermelha ao gravar;
   - `brilho` (x,y,r): luminária pulsando.

   A poeira dourada e a luz do horário (dia, entardecer, noite) já valem pra todas as salas.

## O escritório (térreo, piso isométrico contínuo)

- As salas ficam num **grid isométrico** de casas (`G.CW`×`G.CH`, losango 2:1), sobre um piso de lajotas contínuo, com paredes externas ao fundo e laje na frente.
  - A ordem das salas (engrenagem → Salas) preenche o grid linha a linha.
  - O número de colunas é calculado sozinho, entre 2 e 4.
- **Tamanho padrão das salas:** todas com **300 px de largura de piso**. Converta com `altura=L300`, que reduz direto da imagem original do Gemini, sem esticar pixel.
- **Planta:** cada sala tem `pos:[linha, coluna]`, onde linha 0 é o fundo. As casas vazias recebem enfeites (`decor`), como lounge, café e jardim, convertidos com `L230`. Na engrenagem dá pra mudar a linha e a coluna de cada sala.
- **Câmera:** botões − ⤢ +, Ctrl + roda do mouse, duplo clique pra aproximar e arrastar pra passear.
- Cada sala é centralizada na sua casa pelo **centro do piso**, que fica na altura dos cantos laterais. Esses cantos são calculados da própria imagem (`vertices()`).
- **Corredores:** são as linhas entre as casas. Para ir de uma sala a outra, o boneco sai pela frente da sala, anda pelas linhas do grid (`rota()`) e entra pela frente da outra.
- **Profundidade:** salas e bonecos são pintados do fundo pra frente. Quem passa atrás de uma sala fica escondido pelas paredes dela.
- **Andar:** `ferramentas/andar_suave.py` gera 24 quadros a partir do boneco parado (sempre o mesmo desenho, então nada pisca). A página toca quantos quadros a faixa tiver.
- **Sombra:** duas elipses coladas no pé, uma larga e suave e outra pequena e escura.
- Depois de trocar imagens em `sprites/`, aumente `VERSAO_IMG` no `index.html`.
- O hall do elevador, a portaria, o telhado e a rua (`hall_*`, `sala_portaria`, `predio_*`) ficaram guardados, para uma futura versão com andares.

## O criador no painel (engrenagem ⚙)

Tudo fica no navegador de quem usa, em `localStorage["escritorio.config.v1"]`, e dá pra exportar e importar em JSON.
- **Agentes:** criar, apagar, nome, cargo, cor, sala, escolher boneco da galeria ou **enviar imagem**. A imagem enviada vira pixel art no próprio navegador, com a mesma lógica do conversor: recorte pelas bordas, redução pela cor mais frequente e paleta de 32 cores.
- **Salas:** criar, apagar, ordem, plaquinha, cor, tipo, cenário (galeria ou envio) e lugar do boneco.
- **Geral:** título, subtítulo, nomes, efeitos, luz do dia, velocidade, exportar, importar, voltar ao padrão e **começar do zero** (escritório vazio).

O que é **dado real** e não se mexe pela engrenagem: quem está trabalhando (turno), fila, agendados, conversas e copa. Isso vem do `painel.json`, no ramo `dados` de `azndgaf.github.io`.

## Cuidados com o Gemini (aprendidos na prática)

- Limite diário de imagens. Quando ele responde “Sou só um modelo de linguagem…”, acabou por hoje: pare e continue no dia seguinte.
- Aba em segundo plano atrasa os timers. Não deixe laço `setTimeout` rodando na página; conduza imagem por imagem com `computer wait` e uma checagem rápida.
- Pra mandar o prompt: `execCommand("insertText")` no `rich-textarea .ql-editor` e depois o botão “Enviar mensagem”.
- Imagens de cena (lotes de vídeo) são outra coisa: prompts em português, 9:16, e a regra de **conferir imagem por imagem** antes de registrar em `painel/lotes_conferidos.json`.
- Nunca confie na ordem da rede. O `lote_gemini.py` casa cada imagem pela aparência, na ordem da conversa (diferença menor que 12).

## Escritório 3D (prévia em /escritorio/3d.html)

- Código: `ferramentas/escritorio3d/palco3d.js` (cenário Three.js) + a lógica do painel (`novo_script.js`, `novo_topo.html`).
  Monta com `python montar.py` (copia só os modelos usados para `painel_site/3d/`, gera `painel_site/escritorio3d.js` e `3d.html`).
- Modelos: pacotes KayKit CC0 em `ativos3d/kaykit_*` (móveis, cozinha, masmorra, medieval, cidade, halloween, protótipo, espaço).
  Nome no código = `pacote/arquivo` (ex.: `masmorra/wall_doorway`). O site só leva os usados.
- Cada sala: `ARRANJOS[cenario]` com `piso`, `spot` (onde o boneco trabalha, coordenadas da sala: centro 0,0; fundo z=-5,5; porta z=+5,5) e `monta(g)`.
  Itens a menos de 0,5 da parede e acima de 0,28 de altura somem quando a parede abaixa.
- Bonecos: folhas 4x6 do Gemini cortadas por `sprites_gemini.py nome:N:folha` -> `<id>_frente/_costas/_parado/_trabalho.png` (6 quadros cada).
  Convenção: frente, parado e trabalho olhando para a ESQUERDA; costas indo para cima e para a ESQUERDA. Se uma fileira vier virada, espelhe
  (4º campo: `nome:N:folha:12` espelha as fileiras 1 e 2). Antes de usar, confira as cabeças em zoom (a orelha aparece do lado de trás da cabeça).
- Testes locais: `teste3d.py <cenario> hora=11 "js:__esc3d.focar('copa',30)"` ou `salas` (mosaico de todas as salas).

## Vinheta do Potinho

- `assets/potinho/intro.mp4` + `intro.wav`: gerados por `ferramentas/intro_pote.py` a partir de `marca.jpg`, `intro_meio.png` e `intro_aberto.png`.
- Com a vinheta presente, o Orfeu começa a fala com "Episódio de hoje: <episodio>." (campo `episodio` do roteiro; sem ele, o tema até a vírgula)
  e o Lumière mostra "EPISÓDIO DE HOJE:" + o nome sincronizados com a voz, em cima do potinho do episódio.

## Temas entre canais (09/12/2026)
Nenhum canal repete tema de outro canal do escritório, em nenhuma língua. Todo roteiro leva `chave_tema`: poucas
palavras EM INGLÊS com nome, lugar e ano do fato (ex.: "halifax explosion 1917 mont-blanc munitions ship"). O
`repetidos.cruzados` compara as chaves entre todos os canais (vídeos antigos só do YouTube ficam em
`fila/_temas_extras.json`); sem chave, compara nomes próprios e anos. Ganha quem pegou o tema primeiro, e entre um
canal em português e um em outra língua o português fica com o tema enquanto o outro não estiver publicado.
Antes de escrever: `python3 ferramentas/checar_tema.py "tema" "título" "" <canal> "chave em inglês"`.
