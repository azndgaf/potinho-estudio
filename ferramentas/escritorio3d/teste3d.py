import asyncio, sys, json, datetime
from playwright.async_api import async_playwright
CEN = (sys.argv[1] if len(sys.argv)>1 else "turno")
ACOES = [a for a in sys.argv[2:] if not a.startswith("hora=")]
HORA = next((a[5:] for a in sys.argv[2:] if a.startswith("hora=")), "")
def ajusta(d):
    agora=datetime.datetime.now(datetime.timezone.utc)
    for i,m in enumerate(d.get("conversa",[])):
        m["quando"]=(agora-datetime.timedelta(minutes=3+i*7)).isoformat()
    return d
async def main():
    async with async_playwright() as p:
        b = await p.chromium.launch(args=["--use-gl=angle","--use-angle=swiftshader","--enable-unsafe-swiftshader","--ignore-gpu-blocklist"])
        d=ajusta(json.load(open(f"/home/claude/painel/dados_{CEN}.json")))
        if CEN=="turno":
            ag=datetime.datetime.now(datetime.timezone.utc).isoformat()
            d["turno"]={"desde":ag}
            for a in ["davinci","orfeu","sherazade"]:
                d["agentes"].setdefault(a,{}).update({"nivel":"info","quando":ag})
        dados=json.dumps(d)
        w,h=(1440,1000)
        pg = await b.new_page(viewport={"width":w,"height":h})
        erros=[]
        pg.on("console", lambda m: erros.append(m.text) if m.type in("error","warning") else None)
        pg.on("pageerror", lambda e: erros.append("PAGEERROR "+str(e)))
        async def rota(route):
            u=route.request.url
            if "painel.json" in u: await route.fulfill(status=200, content_type="application/json", body=dados)
            elif "fonts" in u: await route.abort()
            else: await route.continue_()
        await pg.route("**/*", rota)
        await pg.goto("http://localhost:8765/3d.html"+(("?hora="+HORA) if HORA else ""))
        await pg.wait_for_timeout(9000)
        el = await pg.query_selector("#rolaPredio")
        await el.screenshot(path=f"/home/claude/esc3d/shot_{CEN}.png")
        if ACOES==["salas"]:
            from PIL import Image
            ids=await pg.evaluate("Object.keys(__esc3d.R3?PR_ids():{})") if False else ["pautas","roteiro","checagem","imagens","gerencia","reuniao","voz","servidores","copa","edicao","recepcao","publicacao","qualidade","lounge","cafe","jardim"]
            tiles=[]
            for i in ids:
                await pg.evaluate(f"__esc3d.focar('{i}',30)"); await pg.wait_for_timeout(1600)
                await el.screenshot(path=f"/tmp/sala_{i}.png"); tiles.append(Image.open(f"/tmp/sala_{i}.png").convert("RGB"))
            w,h=tiles[0].size; G=Image.new("RGB",(w*4//2,h*4//2))
            for k,t in enumerate(tiles): G.paste(t.resize((w//2,h//2)),((k%4)*w//2,(k//4)*h//2))
            G.save(f"/home/claude/esc3d/salas_{CEN}.png"); ACOES.clear()
        for k,ac in enumerate(ACOES):
            if ac.startswith("girar"):
                n=int(ac.split(":")[1])
                for _ in range(abs(n)):
                    await pg.click('.camera button[data-c="%s"]'%("dir" if n>0 else "esq")); await pg.wait_for_timeout(700)
            elif ac.startswith("zoom"):
                f=ac.split(":")[1]; await pg.click('.camera button[data-c="%s"]'%f); await pg.wait_for_timeout(500)
            elif ac.startswith("js"):
                await pg.evaluate(ac[3:]); await pg.wait_for_timeout(800)
            await pg.wait_for_timeout(1500)
            await el.screenshot(path=f"/home/claude/esc3d/shot_{CEN}_{k}.png")
        print("erros:", [e for e in erros if "404" not in e and "Failed to load" not in e][:15])
        await b.close()
asyncio.run(main())
