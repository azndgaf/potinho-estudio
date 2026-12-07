from marcas import *
from render import render
import random
F="/home/claude/fontes/ttf/"
ff=''.join(f"@font-face{{font-family:'{n}';src:url('{F}{n}.ttf')}}" for n in ['fraunces-900','bricolage-grotesque-700','bricolage-grotesque-400'])
Y,INK='#FFD21F','#121212'; OR,TEAL,AM,CREAM,CHOC='#FF6B2C','#18A79B','#FFC93C','#FFF1DC','#2A1F1A'
pb=lambda c,bg,s: svg(pause_bang2,c,bg,s)
bl=lambda c,bg,s,cores=None: svg(lambda: baleiro2(cores),c,bg,s)
def pagina(nome,w,h,corpo,bg):
    p=f'/home/claude/marca/{nome}.html'
    open(p,'w').write(f"<html><style>{ff}body{{margin:0;width:{w}px;height:{h}px;overflow:hidden;background:{bg};position:relative}}</style><body>{corpo}</body></html>")
    render(p,f'/home/claude/marca/out/{nome}.png',w,h)
import os; os.makedirs('out',exist_ok=True)
def padrao(fn_svg,cor,bg,n=46,seed=3):
    random.seed(seed); s=''
    # grade com jitter na faixa visível (y 508..931) e fora dela
    for i,x in enumerate(range(40,2560,210)):
        for j,y in enumerate(range(30,1440,210)):
            if 330<x<2150 and 420<y<980: continue
            if random.random()<.55: continue
            rot=random.choice([-12,-6,0,6,12]); sz=random.choice([92,104,116])
            s+=f'<div style="position:absolute;left:{x+(j%2)*105}px;top:{y}px;transform:rotate({rot}deg);opacity:1">{fn_svg(cor,bg,sz)}</div>'
    return s
center=lambda inner: f'<div style="position:absolute;left:507px;top:508px;width:1546px;height:423px;display:flex;align-items:center;justify-content:center">{inner}</div>'
# ---------- EN
en_ban=f'<div style="position:absolute;left:2090px;top:330px">{pb("#F5C400",Y,780)}</div><div style="position:absolute;left:-330px;top:330px">{pb("#F5C400",Y,780)}</div>'+center(f'''<div style="display:flex;align-items:center;gap:46px;color:{INK}">
 <div style="width:190px;height:190px;border-radius:50%;background:{INK};display:flex;align-items:center;justify-content:center;flex:none">{pb(Y,INK,132)}</div>
 <div><div style="font:900 124px 'fraunces-900';letter-spacing:-3px;line-height:1;white-space:nowrap">Wait, That's Real?</div>
 <div style="font:400 38px 'bricolage-grotesque-400';margin-top:14px;white-space:nowrap">True stories from history &amp; science that sound made up.</div>
 <div style="font:700 24px 'bricolage-grotesque-700';letter-spacing:6px;margin-top:22px">NEW SHORTS DAILY · HISTORY · SCIENCE · 100% TRUE</div></div></div>''')
pagina('en_banner',2560,1440,en_ban,Y)
pagina('en_perfil',800,800,f'<div style="width:800px;height:800px;display:flex;align-items:center;justify-content:center">{pb(INK,Y,560)}</div>',Y)
pagina('en_marca_dagua',150,150,f'<div style="width:150px;height:150px;border-radius:50%;background:{Y};display:flex;align-items:center;justify-content:center">{pb(INK,Y,104)}</div>','transparent')
# ---------- Potinho
pt_ban=f'<div style="position:absolute;left:2080px;top:300px">{bl("#F8E3C4",CREAM,820)}</div><div style="position:absolute;left:-340px;top:300px;transform:rotate(-14deg)">{bl("#F8E3C4",CREAM,820)}</div>'+center(f'''<div style="display:flex;align-items:center;gap:46px;color:{CHOC}">
 <div style="width:220px;height:220px;border-radius:50%;background:{CHOC};display:flex;align-items:center;justify-content:center;flex:none">{bl(CREAM,CHOC,158,[OR,TEAL,AM])}</div>
 <div><div style="font:700 50px 'bricolage-grotesque-700';letter-spacing:9px;color:{OR}">UM POTINHO DE</div>
 <div style="font:900 158px 'fraunces-900';letter-spacing:-3px;line-height:.95">Curiosidades</div>
 <div style="font:400 42px 'bricolage-grotesque-400';margin-top:16px;white-space:nowrap">História e ciência que ninguém te contou. Uma por dia.</div></div></div>''')
pagina('pt_banner',2560,1440,pt_ban,CREAM)
pagina('pt_perfil',800,800,f'<div style="width:800px;height:800px;display:flex;align-items:center;justify-content:center;padding-top:10px;box-sizing:border-box">{bl(CHOC,CREAM,540,[OR,TEAL,AM])}</div>',CREAM)
pagina('pt_marca_dagua',150,150,f'<div style="width:150px;height:150px;border-radius:50%;background:{CREAM};display:flex;align-items:center;justify-content:center">{bl(CHOC,CREAM,104,[OR,TEAL,AM])}</div>','transparent')
