#!/usr/bin/env python3
"""Vozes da rua no ElevenLabs (campo/vozes/MISSAO.md). Roda so no GitHub Actions, com o segredo ELEVENLABS_API_KEY; a chave nunca e impressa nem gravada.
PEDIDO.json: {"rodada": N, "modo": "conferencia" | "grava", "fila": "filas/x.json", "confirmar": "sim", "teto": creditos, "reserva": creditos}
conferencia: le saldo, modelos e a biblioteca oficial. Nao gera nada.
grava: grava a fila. Para antes de comecar se nao couber com a reserva, e no meio se passar do teto, da reserva ou do prazo.
Nunca adiciona voz a conta, nunca muda plano, nunca liga cobranca por uso. O que ja existe com o mesmo texto, voz e modelo nao e gravado de novo."""
import base64, hashlib, json, os, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
AQUI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, AQUI)
import medida as M
API = 'https://api.elevenlabs.io'; MODELO = 'eleven_v4'
CHAVE = os.environ.get('ELEVENLABS_API_KEY', '').strip()
ORIG = os.environ.get('ORIGINAIS', '/tmp/originais'); ARQ = AQUI; MAN = os.path.join(AQUI, 'gravado.json')
PRAZO = 1799085600          # 04/01/2027 18:00 UTC (15h00 de Brasilia): 1h40 antes de o credito acabar
FIM = time.time() + 45 * 60  # cada rodada para sozinha em 45 min
CUSTO = 0.50                 # credito por letra usado na conta de antes (medido: 0,39 a 0,44)
P = lambda *a: os.path.join(AQUI, *a)
le = lambda c, d=None: json.load(open(c, encoding='utf-8')) if os.path.exists(c) else d


def salva(c, o):
    with open(c + '.tmp', 'w', encoding='utf-8') as f: json.dump(o, f, ensure_ascii=False, indent=1)
    os.replace(c + '.tmp', c)


def req(caminho, corpo=None, binario=False):
    r = urllib.request.Request(API + caminho, data=json.dumps(corpo).encode() if corpo is not None else None, headers={**({'xi-api-key': CHAVE} if CHAVE else {}), 'Content-Type': 'application/json'})
    for n in range(5):
        try:
            with urllib.request.urlopen(r, timeout=180) as f: d = f.read()
            return d if binario else json.loads(d.decode('utf-8'))
        except urllib.error.HTTPError as e:
            m = e.read().decode('utf-8', 'replace')[:260]
            if e.code == 429 and n < 4: time.sleep(4 * (n + 1)); continue     # so repete o que com certeza nao gerou audio
            raise RuntimeError(f'{e.code} {m}') from None


def plano():
    s = req('/v1/user').get('subscription', {})
    return {k: s.get(k) for k in ('tier', 'status', 'character_limit', 'character_count', 'next_character_count_reset_unix', 'can_extend_character_limit', 'allowed_to_extend_character_limit', 'max_character_limit_extension', 'voice_slots_used', 'voice_limit')}


livre = lambda s: int(s['character_limit'] or 0) - int(s['character_count'] or 0)


def anota(titulo, linhas):
    c = P('SALDO.md'); t = open(c, encoding='utf-8').read() if os.path.exists(c) else '# Saldo do ElevenLabs\nMais novo em cima. Horario de Brasilia.\n'
    cab, _, resto = t.partition('\n## '); q = time.strftime('%d/%m/%Y %Hh%M', time.gmtime(time.time() - 3 * 3600))
    open(c, 'w', encoding='utf-8').write(cab.rstrip() + f'\n\n## {q} · {titulo}\n' + '\n'.join('- ' + x for x in linhas) + ('\n\n## ' + resto if resto else '\n'))


def le_biblioteca():
    vistos = {}; buscas = [{'gender': g, 'age': a} for g in ('male', 'female') for a in ('young', 'middle_aged', 'old')] + [{'gender': g} for g in ('male', 'female', 'neutral')] + \
        [{'search': t} for t in 'nordestino nordestina baiano baiana pernambucano recife cearense fortaleza paraibano maranhense potiguar mineiro mineira carioca gaúcho gaúcha paranaense catarinense paulista paulistano caipira interior goiano goiana manaus amazonense paraense belém nortista brasília capixaba haitian haitiano bolivian boliviano venezuelan venezolano nigerian nigeriano korean coreano angolano rouco rouca raspy husky nasal gravelly grandma grandpa vovó vovô idoso idosa street casual sotaque'.split()]
    for b in buscas:
        for pag in range(12):
            q = {'page_size': 100, 'page': pag, **({} if 'search' in b and b['search'] in ('haitian', 'haitiano', 'bolivian', 'boliviano', 'venezuelan', 'venezolano', 'nigerian', 'nigeriano', 'korean', 'coreano') else {'language': 'pt'}), **b}
            try: d = req('/v1/shared-voices?' + urllib.parse.urlencode(q))
            except Exception as e:
                print('  biblioteca', b, pag, str(e)[:120])
                if str(e).startswith('401'): return 0
                break
            for x in d.get('voices', []):
                o = vistos.setdefault(x['voice_id'], {'id': x['voice_id'], 'nome': x.get('name'), 'sexo': x.get('gender'), 'idade': x.get('age'), 'lingua': x.get('language'), 'local': x.get('locale'), 'sotaque': x.get('accent'), 'jeito': x.get('descriptive'), 'uso': x.get('use_case'), 'cat': x.get('category'),
                    'rate': x.get('rate'), 'fiat': x.get('fiat_rate'), 'aviso': x.get('notice_period'), 'moderada': x.get('live_moderation_enabled'), 'gratis': x.get('free_users_allowed'), 'letras_ano': x.get('usage_character_count_1y'), 'descr': (x.get('description') or '')[:300], 'previa': x.get('preview_url'), 'busca': []})
                if 'search' in b and b['search'] not in o['busca']: o['busca'].append(b['search'])
            if not d.get('has_more') or ('search' in b and pag >= 2): break
    if not vistos: print('a biblioteca nao abriu'); return 0
    with open(P('biblioteca.json'), 'w', encoding='utf-8') as f: f.write('[\n' + ',\n'.join(json.dumps(x, ensure_ascii=False) for x in vistos.values()) + '\n]\n')
    return len(vistos)


def conferencia():
    biblioteca = le_biblioteca() if CHAVE else 0
    s = plano(); v = s['next_character_count_reset_unix']; print('ASSINATURA', s, flush=True)
    mods = [m for m in req('/v1/models') if 'v4' in m.get('model_id', '') or 'v3' in m.get('model_id', '')]
    campos = [{k: m.get(k) for k in ('model_id', 'name', 'description', 'requires_alpha_access', 'model_rates', 'token_cost_factor', 'concurrency_group', 'maximum_text_length_per_request')} for m in mods]
    print(json.dumps(campos, ensure_ascii=False, indent=1), flush=True)
    anota('conferência, nada gerado', [f"Plano {s['tier']}, situação {s['status']}. **Restam {livre(s)}** de {s['character_limit']} créditos.", f"O crédito vira em {time.strftime('%d/%m/%Y %H:%M', time.gmtime(v - 3 * 3600)) if v else '?'} de Brasília.",
        f"Extensão paga: pode ligar = {s['can_extend_character_limit']}, ligada = {s['allowed_to_extend_character_limit']}, limite extra = {s['max_character_limit_extension']}. Eu nunca ligo.", f'{biblioteca} vozes lidas na biblioteca oficial (`biblioteca.json`).'])
    salva(P('estado.json'), {'lido': int(time.time()), 'livre': livre(s), 'assinatura': s, 'modelos': campos}); print('LIVRE', livre(s), 'vozes', biblioteca)


marca = lambda t: hashlib.sha1((MODELO + json.dumps([t['vozes'], t['linhas'], t.get('toma', 0)], ensure_ascii=False)).encode()).hexdigest()[:12]
trava = threading.Lock(); conta = {'ok': 0, 'erro': 0, 'fora': 0, 'letras': 0}; para = threading.Event(); erros = []


def git_salva():
    """Credito gasto nao volta: manda para o repositorio no meio da rodada."""
    if os.environ.get('GITHUB_REPOSITORY') != 'azndgaf/azndgaf.github.io': return
    subprocess.run(['bash', P('salva.sh'), 'vozes: gravando'], check=False)


HIST = {}; achou = [0]
chave = lambda v, ls: json.dumps([v, [x.strip() for x in ls]], ensure_ascii=False)


def le_historico(desde):
    """O servico guarda o que ja gerou. Baixar de la nao gasta credito: se uma rodada foi paga e o arquivo se perdeu, volta de graca. So entra o que bate em texto e voz com a nossa fila."""
    depois = None; n = 0
    for _ in range(12):
        q = {'page_size': 1000, 'date_after_unix': int(desde), **({'start_after_history_item_id': depois} if depois else {})}; d = req('/v1/history?' + urllib.parse.urlencode(q))
        for h in d.get('history', []):
            n += 1
            if h.get('model_id') not in (None, MODELO): continue
            k = chave([x['voice_id'] for x in h['dialogue']], [x['text'] for x in h['dialogue']]) if h.get('dialogue') else chave([h.get('voice_id')], [h.get('text') or ''])
            HIST.setdefault(k, h['history_item_id'])
        depois = d.get('last_history_item_id')
        if not d.get('has_more') or not depois: break
    print('historico:', n, 'itens lidos', flush=True); return n


def do_historico(t):
    i = None if t.get('toma') else HIST.get(chave([t['vozes'][q] for q, _ in t['linhas']], [x for _, x in t['linhas']]))
    return req(f'/v1/history/{i}/audio', None, True) if i else None


def faz(t):
    if para.is_set() or time.time() > min(FIM, PRAZO): conta['fora'] += 1; return
    try:
        fmt = os.environ.get('FORMATO', 'mp3_44100_192'); tr = None; velho = do_historico(t)
        if velho: mp3 = velho
        elif so_historico: conta['fora'] += 1; return
        elif len(t['vozes']) == 1: mp3 = req(f"/v1/text-to-speech/{t['vozes'][0]}?output_format={fmt}", {'text': t['linhas'][0][1], 'model_id': MODELO, 'language_code': 'pt', **({'voice_settings': t['ajuste']} if t.get('ajuste') else {})}, True)
        else:
            r = req(f'/v1/text-to-dialogue/with-timestamps?output_format={fmt}', {'inputs': [{'text': x, 'voice_id': t['vozes'][q]} for q, x in t['linhas']], 'model_id': MODELO, 'language_code': 'pt'}); mp3 = base64.b64decode(r['audio_base64'])
            tr = [[s['dialogue_input_index'], round(s['start_time_seconds'], 3), round(s['end_time_seconds'], 3)] for s in (r.get('voice_segments') or []) if s.get('dialogue_input_index') is not None]
        base = t['arq'].rsplit('.', 1)[0]; o = os.path.join(ORIG, base + '.mp3'); d = os.path.join(ARQ, base + '.opus')
        for c in (o, d): os.makedirs(os.path.dirname(c), exist_ok=True)
        open(o, 'wb').write(mp3)
        ex = {}
        try:
            y, tirou = M.apara(M.abre(o)); lu, pk = M.volume(y); ex = {'g': M.ganho(lu, pk), 'd': round(len(y) / M.SR, 2)}; tr = tr and [[q, round(max(0, i - tirou), 2), round(f - tirou, 2)] for q, i, f in tr]; M.grava_opus(y, d)
            if velho and len(t['linhas']) > 1: tr = M.turnos(y, [len(x) for _, x in t['linhas']]); ex['tr_calculado'] = True
        except Exception as e: print('  tratamento falhou, vai o arquivo cru', t['arq'], str(e)[:120]); subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', o, '-ac', '1', '-c:a', 'libopus', '-b:a', '96k', d], check=True); ex = {'cru': True}      # noqa: BLE001
        with trava:
            man[base + '.opus'] = {'h': marca(t), **{k: v for k, v in t.items() if k != 'arq'}, **ex, **({'tr': tr} if tr else {})}; conta['ok'] += 1; achou[0] += bool(velho); conta['letras'] += 0 if velho else sum(len(x) for _, x in t['linhas']); n = conta['ok']
            if n % 40 == 0:
                salva(MAN, man); pl = plano(); s = livre(pl); gasto = antes - s; print(f'{n} prontos, gasto {gasto}, restam {s}, vagas de voz {pl["voice_slots_used"]} de {pl["voice_limit"]}', flush=True)
                if (pl['voice_slots_used'] or 0) > vagas and pl['voice_slots_used'] >= (pl['voice_limit'] or 0): print('PAROU: acabaram as vagas de voz.'); para.set()
                if gasto > teto or s < reserva + 300: print('PAROU: teto ou reserva.'); para.set()
                if n % 120 == 0: git_salva()
    except Exception as e:  # noqa: BLE001
        with trava:
            conta['erro'] += 1; erros.append([t['arq'], str(e)[:200]]); print('  FALHOU', t['arq'], str(e)[:200], flush=True)
            if conta['erro'] >= 12 and conta['erro'] > conta['ok']: print('PAROU: erro demais.'); para.set()


if __name__ == '__main__':
    ped = le('/tmp/PEDIDO.json') or le(P('PEDIDO.json'))      # o pedido e o do proprio disparo, nao o mais novo da branch
    if ped.get('ler_biblioteca'): print('vozes lidas', le_biblioteca())
    if ped['modo'] in ('confere', 'medir', 'previas'): print('so conferencia de arquivos que ja existem, sem credito'); sys.exit(0)
    if ped['modo'] == 'lista': print('vozes lidas', le_biblioteca()); sys.exit(0)
    if not CHAVE: print('Falta o segredo ELEVENLABS_API_KEY neste repositorio.'); anota('conferência falhou', ['O segredo `ELEVENLABS_API_KEY` não existe neste repositório. Nada foi gerado.']); sys.exit(1)
    try:
        if ped['modo'] == 'conferencia': conferencia(); sys.exit(0)
    except RuntimeError as e: print('A CHAVE NAO FUNCIONOU:', e); anota('conferência falhou', ['O serviço recusou: ' + str(e)[:160]]); sys.exit(1)
    if ped['modo'] != 'grava': print('nada a gravar'); sys.exit(0)
    if ped.get('conferir_antes'): conferencia()
    os.makedirs(ORIG, exist_ok=True); os.makedirs(ARQ, exist_ok=True); man = le(MAN, {})
    pode = {v['id'] for v in le(P('elenco.json'), {'vozes': []})['vozes'] if v['estado'] in ('aprovada pelo Victor', 'aprovada', 'em teste')}; nunca = set(le(P('nunca.json'), {}).values())
    fila = le(P(ped['fila']))
    if ped.get('liberadas') and all(t['arq'].startswith('teste/') and t.get('ev') == 'teste' for t in fila): nunca -= set(ped['liberadas'])      # so para teste de protagonista, com o sim do Victor; na rua a lista continua valendo
    DOIS = {'ele': 'EeTjZnu1OfgjhGKT6ywY', 'ela': 'Elem61ktaoH7KEkgpgSF'}      # Victor aprovou de ouvido em 29/12: so os dois protagonistas, cada um com a sua voz
    if ped.get('liberadas') and all(t.get('ev') == 'protagonista' and t['arq'].startswith(f"protagonista/{t.get('quem')}/") and t['vozes'] == [DOIS.get(t.get('quem'))] for t in fila): nunca -= set(ped['liberadas']) & set(DOIS.values())
    ruins = {v for t in fila for v in t['vozes'] if v not in pode or v in nunca}
    if ruins: print('Voz fora do elenco, nada foi gerado:', ruins); sys.exit(1)
    fila = [t for t in fila if not (man.get(t['arq'], {}).get('h') == marca(t) and os.path.exists(os.path.join(ARQ, t['arq'])))]
    so_historico = bool(ped.get('so_historico'))
    try: hist = f"Histórico do serviço: {le_historico(ped.get('historico_desde', 1798426800))} itens lidos."      # desde 28/12/2026 00h de Brasilia
    except Exception as e: hist = 'O histórico não abriu: ' + str(e)[:200]; print(hist)      # noqa: BLE001
    tem = lambda t: not t.get('toma') and chave([t['vozes'][q] for q, _ in t['linhas']], [x for _, x in t['linhas']]) in HIST
    print('ja pagos e guardados no historico:', sum(map(tem, fila)), 'de', len(fila), flush=True)
    total = 0 if so_historico else sum(len(x) for t in fila if not tem(t) for _, x in t['linhas']); s = plano(); antes = livre(s); vagas = s['voice_slots_used'] or 0; teto = int(ped['teto']); reserva = max(500, int(ped['reserva'])); est = int(total * CUSTO)
    print(f"Arquivos: {len(fila)}. Letras: {total}. Custo previsto, com folga: {est}. Restam {antes}. Reserva {reserva}. Teto {teto}.", flush=True)
    if s['allowed_to_extend_character_limit']: print('AVISO: a conta aceita passar do limite pagando. Esta rodada nunca chega la: a reserva nao e tocada.')
    motivo = 'passou do prazo' if time.time() > PRAZO else 'não cabe com a reserva' if est > antes - reserva else 'passa do teto da rodada' if est > teto else 'falta confirmar' if ped.get('confirmar') != 'sim' else 'nada novo na fila' if not fila else ''
    if motivo: print('NADA FOI GERADO:', motivo); anota('rodada não rodou', [f"{ped['fila']}: {motivo}. {total} letras, restam {antes} créditos."]); sys.exit(0)
    try:
        with ThreadPoolExecutor(int(ped.get('juntos', 3))) as ex: list(ex.map(faz, fila))
    finally:
        salva(MAN, man); time.sleep(5); pl = plano(); dep = livre(pl); g = antes - dep
        anota(f"gravação: {ped['fila']}", [hist, f"{conta['ok']} arquivos ({achou[0]} vieram do histórico, sem gastar), {conta['letras']} letras pagas, {conta['erro']} falhas, {conta['fora']} ficaram para outra rodada.", f"Gasto: **{g}** créditos ({g / max(1, conta['letras']):.2f} por letra). **Restam {dep}**.", f"Vagas de voz na conta: {vagas} antes, {pl['voice_slots_used']} depois, limite {pl['voice_limit']}."] + [f'Falhou `{a}`: {b[:120]}' for a, b in erros[:8]])
        print(conta, 'gasto', g, 'restam', dep)
