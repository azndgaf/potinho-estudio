# Símbolos desenhados em geometria pura, viewBox 0 0 100 100, cor = currentColor
import math
def pause_bang():
    # barra esquerda reta; barra direita vira "!" (haste afunilada + ponto)
    y0,y1=27,73
    L='<rect x="29" y="%d" width="15" height="%d" rx="3.2"/>'%(y0,y1-y0)
    # haste afunilada: topo 15 largo, base 11, raios suaves no topo
    xs,xe=56,71; yb=58.5
    stem=f'<path d="M{xs+3.2},{y0} H{xe-3.2} Q{xe},{y0} {xe},{y0+3.2} L{xe-2},{yb} H{xs+2} L{xs},{y0+3.2} Q{xs},{y0} {xs+3.2},{y0} Z"/>'
    dot=f'<circle cx="{(xs+xe)/2}" cy="{y1-7.5+0.6}" r="7.5"/>'
    return L+stem+dot
def relogio_check():
    # relógio de bolso: aro, coroa, ponteiros formam um ✓
    cx,cy,r=50,55,33; w=7.5
    aro=f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="none" stroke="currentColor" stroke-width="{w}"/>'
    coroa=f'<rect x="{cx-6.5}" y="{cy-r-12.5}" width="13" height="9" rx="2.5"/><rect x="{cx-2.6}" y="{cy-r-6}" width="5.2" height="6"/>'
    # ponteiros: curto para 8h (240°), longo para 1h30 (45° acima)
    def p(ang,comp):
        a=math.radians(ang); return cx+comp*math.cos(a), cy-comp*math.sin(a)
    vx,vy=cx-4,cy+8   # vértice do check deslocado p/ baixo-esq (centro óptico do ✓)
    a1=math.radians(135); x1,y1=vx+13*math.cos(a1), vy-13*math.sin(a1)
    a2=math.radians(48);  x2,y2=vx+30*math.cos(a2), vy-30*math.sin(a2)
    hands=f'<path d="M{x1:.2f},{y1:.2f} L{vx},{vy} L{x2:.2f},{y2:.2f}" fill="none" stroke="currentColor" stroke-width="8.5" stroke-linecap="round" stroke-linejoin="round"/>'
    pino=f'<circle cx="{vx}" cy="{vy}" r="2.2" fill="var(--bg,#fff)"/>'
    return aro+coroa+hands+pino
def double_take():
    # dois olhos: esquerdo normal, direito arregalado + sobrancelha levantada
    e1=('<circle cx="33" cy="58" r="12.5"/>','<circle cx="37.5" cy="57" r="5.2" fill="var(--bg,#fff)"/>')
    e2=('<circle cx="67" cy="57" r="17"/>','<circle cx="72" cy="56" r="5.2" fill="var(--bg,#fff)"/>')
    b1='<path d="M22,38 L44,38" stroke="currentColor" stroke-width="6.5" stroke-linecap="round" fill="none"/>'
    b2='<path d="M53,30 Q66,17 81,25" stroke="currentColor" stroke-width="6.5" stroke-linecap="round" fill="none"/>'
    # olhos ocos: anel grosso com pupila sólida (mais legível)
    o1='<circle cx="33" cy="58" r="10.5" fill="none" stroke="currentColor" stroke-width="5.5"/><circle cx="36.5" cy="58" r="4.6"/>'
    o2='<circle cx="67" cy="57" r="15" fill="none" stroke="currentColor" stroke-width="5.5"/><circle cx="72" cy="57" r="4.6"/>'
    return o1+o2+b1+b2
# ---------- Potinho
def pote_base(extra='', tampa_y=22, aberto=False):
    corpo='<path d="M30,34 H70 Q78,34 79,42 L80,78 Q80,88 70,88 H30 Q20,88 20,78 L21,42 Q22,34 30,34 Z"/>'
    gargalo='<rect x="31" y="26" width="38" height="10" rx="2"/>'
    if aberto:
        tampa='<g transform="rotate(-18 30 20)"><rect x="24" y="10" width="46" height="11" rx="3"/></g>'
    else:
        tampa=f'<rect x="26" y="{tampa_y-9}" width="48" height="12" rx="3"/>'
    return corpo+gargalo+tampa+extra
def pote_fechadura():
    f='<g fill="var(--bg,#fff)"><circle cx="50" cy="55" r="7.5"/><path d="M45.5,58 L54.5,58 L57,75 L43,75 Z"/></g>'
    return pote_base(f)
def pote_aberto():
    raios=''.join(f'<path d="{d}" stroke="currentColor" stroke-width="5" stroke-linecap="round" fill="none"/>' for d in ['M50,4 L50,-4','M66,8 L72,2','M80,20 L88,18'])
    corpo='<path d="M30,38 H70 Q78,38 79,46 L80,80 Q80,90 70,90 H30 Q20,90 20,80 L21,46 Q22,38 30,38 Z"/><rect x="31" y="30" width="38" height="10" rx="2"/>'
    tampa='<g transform="rotate(-24 27 27)"><rect x="22" y="15" width="46" height="11" rx="3"/></g>'
    faisca='<path d="M70,12 l3,-9 l3,9 l9,3 l-9,3 l-3,9 l-3,-9 l-9,-3 Z"/><circle cx="56" cy="14" r="3.2"/>'
    return corpo+tampa+faisca
def pote_formas():
    bg='var(--bg,#fff)'
    f=f'<g fill="{bg}"><circle cx="38" cy="72" r="9"/><rect x="51" y="62" width="17" height="17" rx="1.5"/><path d="M45,44 L55,60 L35,60 Z"/></g>'
    return pote_base(f)
TODOS={'A · Pause-bang':pause_bang,'B · Relógio-check':relogio_check,'C · Olhar duplo':double_take,
       'P1 · Pote-fechadura':pote_fechadura,'P2 · Pote aberto':pote_aberto,'P3 · Pote de formas':pote_formas}
def svg(fn,cor='#111',bg='#fff',size=100,vb='0 0 100 100'):
    return f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="{vb}" width="{size}" height="{size}" style="color:{cor};--bg:{bg};overflow:visible" fill="{cor}">{fn()}</svg>'
def baleiro(cores=None):
    bg='var(--bg,#fff)'
    c=cores or ['currentColor']*3
    corpo='<circle cx="50" cy="60" r="33"/>'
    vidro=f'<circle cx="50" cy="60" r="26.5" fill="{bg}"/>'
    gargalo='<rect x="34" y="23" width="32" height="12" rx="2"/>'
    tampa='<path d="M30,23 Q30,11 50,11 Q70,11 70,23 Z"/><circle cx="50" cy="7" r="5"/>'
    balas=(f'<circle cx="40" cy="70" r="8.5" fill="{c[0]}"/><circle cx="59.5" cy="71" r="8.5" fill="{c[1]}"/>'
           f'<circle cx="50" cy="55.5" r="8.5" fill="{c[2]}"/>')
    brilho=f'<path d="M30,52 Q32,42 40,37" stroke="{bg}" stroke-width="0" fill="none"/>'
    return corpo+vidro+gargalo+tampa+balas
def doce_vo():
    bg='var(--bg,#fff)'
    corpo='<path d="M26,40 H74 Q80,40 80,47 V82 Q80,90 72,90 H28 Q20,90 20,82 V47 Q20,40 26,40 Z"/>'
    pano='<path d="M22,22 Q50,10 78,22 L82,34 Q76,30 72,36 Q66,30 61,36 Q55,30 50,36 Q45,30 39,36 Q34,30 28,36 Q24,30 18,34 Z"/>'
    fita=f'<rect x="27" y="38" width="46" height="4.5" fill="{bg}"/>'
    rot=f'<rect x="31" y="54" width="38" height="22" rx="11" fill="{bg}"/>'
    return pano+corpo+fita+rot
TODOS.update({'P4 · Baleiro':baleiro,'P5 · Doce da vó':doce_vo})
def baleiro2(cores=None, brilho=True):
    bg='var(--bg,#fff)'
    c=cores or ['currentColor']*3
    corpo='<circle cx="50" cy="61" r="33"/>'
    vidro=f'<circle cx="50" cy="61" r="26" fill="{bg}"/>'
    gargalo='<rect x="35.5" y="24" width="29" height="13" rx="2"/>'
    tampa='<path d="M29.5,25 Q29.5,12 50,12 Q70.5,12 70.5,25 Z"/><circle cx="50" cy="7.5" r="5.2"/>'
    # bala embrulhada (topo) + duas balas redondas
    emb=(f'<g transform="rotate(-28 50 52.5)" fill="{c[2]}"><ellipse cx="50" cy="52.5" rx="10.5" ry="7.8"/>'
         f'<path d="M40.5,52.5 L33,46.5 L33,58.5 Z"/><path d="M59.5,52.5 L67,46.5 L67,58.5 Z"/></g>')
    redondas=f'<circle cx="39.5" cy="72.5" r="9.6" fill="{c[0]}"/><circle cx="60" cy="73.5" r="8.6" fill="{c[1]}"/>'
    return corpo+vidro+gargalo+tampa+redondas+emb
def pause_bang2():
    y0,y1=26,74
    L=f'<rect x="28.5" y="{y0}" width="15.5" height="{y1-y0}" rx="3.4"/>'
    xs,xe=56,72; yb=58
    stem=f'<path d="M{xs+3.4},{y0} H{xe-3.4} Q{xe},{y0} {xe},{y0+3.4} L{xe-2.3},{yb} Q{xe-2.5},{yb+1.6} {xe-4.2},{yb+1.6} H{xs+4.2} Q{xs+2.5},{yb+1.6} {xs+2.3},{yb} L{xs},{y0+3.4} Q{xs},{y0} {xs+3.4},{y0} Z"/>'
    r=7.7; dot=f'<circle cx="{(xs+xe)/2}" cy="{y1-r+0.8}" r="{r}"/>'
    return f'<g transform="translate(0,-1.2)">{L}{stem}{dot}</g>'
