# Kit do canal de ciência em inglês

Decidido em 07/12/2026: este canal entra no lugar do Segredos de Vice (games pagam pouco por visualização).
Educação e ciência é o nicho de maior RPM em vídeo longo, e o público dos EUA paga cerca de 7x mais por view de Short que o do Brasil.

## Nome

**Wait, That's Real?** — @WaitThatsRealScience (criado e autorizado em 07/12/2026). Nome com gancho para o público americano; o @ curto já era de outro canal.

## Passo a passo (igual ao Finanças)

1. youtube.com → foto do perfil → **Criar um canal** (conta de marca, com o nome escolhido). O clique final de criar é seu.
2. Me avise: eu faço logo, banner e marca d'água no Gemini, e preencho a descrição, as palavras-chave, o país (Estados Unidos) e o público ("não é para crianças").
3. Rodar o workflow **Autorizar YouTube** com o canal `ciencia` e colar de volta o endereço localhost.
4. Eu ligo `ativo: true` em `canais/ciencia.yaml` depois de revisar o primeiro vídeo inteiro.

## Descrição do canal (inglês)

One amazing piece of science or history a day, in under a minute.
How things work, what-if questions, weird science and the strangest true stories from the past, all fact-checked with sources.
New Shorts every day. Subscribe and open the next jar!

## Palavras-chave

science facts, how things work, what if, weird science, history facts, did you know, space facts, human body facts, curiosity, educational shorts

## Como os roteiros saem

- Os roteiros de ciência são escritos junto com os do Potinho: um texto, duas versões (português e inglês).
- As imagens das cenas (sem texto) servem para os dois canais. O pote de abertura do canal em inglês precisa de rótulo em inglês (gerar à parte).
- Voz: Gemini TTS em inglês (`voz_gemini` em `canais/ciencia.yaml`).
