# Palco Vice (3D próprio do Segredos de Vice)

Cenas originais em Three.js no clima de Vice City (sem personagens, logos ou cenas do jogo), renderizadas quadro a
quadro num Chrome sem tela (SwiftShader) e gravadas como `cNN.mp4` no lote do vídeo. Custo zero.

- `cenas.js`: biblioteca de cenas (cada roteiro aponta `cena3d: {nome, P}` em cada cena).
- `motor.js`: céu synthwave, mar, palmeiras, prédios com janelas, neon, placas, câmera e bloom.
- `render.py jobs.json`: renderiza (1080x1920, 30 fps, ~0,5 s por quadro em CPU).
- Precisa de `npm i three@0.170.0` nesta pasta e de `ativos` → `../../ativos3d/kaykit_cidade`.
- Lote: `docs/vice3d_lote.py <trecho-do-id> --subir` (renderiza e sobe c01.mp4... e pote.jpg).
