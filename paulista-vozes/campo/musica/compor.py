#!/usr/bin/env python3
"""Compoe no Eleven Music as letras de campo/musica/nossas. Roda so no GitHub Actions, com o segredo ELEVENLABS_API_KEY, que nunca e impresso.
Uma variante por faixa. Le o saldo antes, espera a cobranca cair e so segue se couber no teto e na reserva. O que ja foi gerado nunca e pedido de novo. Nao compra, nao renova, nao muda plano."""
import json, os, pathlib, sys, time, urllib.error, urllib.request
A = pathlib.Path(__file__).resolve().parent / 'nossas'; API = 'https://api.elevenlabs.io'; CHAVE = os.environ.get('ELEVENLABS_API_KEY', '').strip()
ped = json.loads(pathlib.Path('/tmp/PEDIDO.json').read_text('utf8')); R = A / 'resultado.json'
res = json.loads(R.read_text('utf8')) if R.exists() else {'faixas': {}, 'rodadas': []}
agora = lambda: time.strftime('%d/%m/%Y %Hh%M', time.gmtime(time.time() - 3 * 3600))
rod = {'quando': agora(), 'pedido': ped, 'passos': []}; res['rodadas'].append(rod)
def diz(x): print(x, flush=True); rod['passos'].append(x); R.write_text(json.dumps(res, ensure_ascii=False, indent=1), 'utf8')
def req(c, corpo=None):
    r = urllib.request.Request(API + c, data=json.dumps(corpo).encode() if corpo is not None else None, headers={'xi-api-key': CHAVE, 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(r, timeout=600) as f: return f.read(), dict(f.headers)
    except urllib.error.HTTPError as e: raise RuntimeError(f"{e.code} {e.read().decode('utf8', 'replace')[:400]}") from None
def saldo():
    s = json.loads(req('/v1/user')[0])['subscription']; return int(s['character_limit']) - int(s['character_count']), s['tier'], s['status'], bool(s.get('allowed_to_extend_character_limit'))
def assenta(antes, previsto):
    """A cobranca cai atrasada: olha ate 6 min e so aceita um numero repetido tres vezes."""
    igual, ultimo = 0, None
    for _ in range(24):
        time.sleep(15); v = saldo()[0]; igual = igual + 1 if v == ultimo else 0; ultimo = v
        if igual >= 2 and antes - v >= previsto * .5: break
    return ultimo
if not CHAVE: diz('TRAVOU: falta o segredo ELEVENLABS_API_KEY.'); sys.exit(1)
try: ini, plano, sit, extra = saldo()
except Exception as e: diz(f'TRAVOU: o saldo nao abriu: {e}'); sys.exit(1)
diz(f'Saldo antes: {ini}. Plano {plano}, {sit}. Cobranca extra ligada: {extra}.')
if plano == 'free' or sit != 'active' or extra: diz('TRAVOU: preciso do plano pago ativo e sem cobranca extra. Nada gerado.'); sys.exit(1)
gasto = sum(max(f.get('creditos') or 0, f['previsto']) for f in res['faixas'].values()); atual = ini; taxa = ped["por_minuto"]   # o teto vale para o teste inteiro, nao por rodada
for nome in ped['faixas']:
    if nome in res['faixas']: diz(f'{nome}: ja existe, nao gero de novo.'); continue
    pl = json.loads((A / f'{nome}.plano.json').read_text('utf8')); ms = sum(c['duration_ms'] for c in pl['chunks']); prev = round(ms / 60000 * taxa)
    if gasto + prev > ped['teto'] or atual - prev < ped['reserva']: diz(f'{nome}: nao cabe (previsto {prev}, ja gasto {gasto}, restam {atual}). Nao gerei.'); continue
    diz(f'{nome}: {ms / 1000:.0f} s, previsto {prev} creditos. Gerando uma variante.')
    try: som, h = req('/v1/music?output_format=mp3_44100_128', {'composition_plan': pl, 'model_id': ped['modelo']})
    except Exception as e: diz(f'{nome}: FALHOU: {e}'); diz(f'Parei aqui, sem tentar de novo. Saldo: {saldo()[0]}.'); break
    (A / f'{nome}.mp3').write_bytes(som); h = {k.lower(): v for k, v in h.items()}
    res['faixas'][nome] = {'modelo': ped['modelo'], 'quando': agora(), 'plano': plano, 'song_id': h.get('song-id'), 'bytes': len(som), 'pedidos_ms': ms, 'previsto': prev}
    diz(f'{nome}: gravada, {len(som)} bytes.'); novo = assenta(atual, prev); custo = atual - novo
    res['faixas'][nome].update(creditos=custo, saldo_antes=atual, saldo_depois=novo); gasto += max(custo, prev) if custo < prev * .5 else custo
    if custo > prev: taxa = max(taxa, custo / (ms / 60000))
    atual = novo; diz(f'{nome}: custou {custo}. Restam {novo}.')
diz(f'Saldo depois: {saldo()[0]}. Gasto da rodada: {ini - saldo()[0]}.')
