{
const $=id=>document.getElementById(id);
const esc=s=>String(s??"").replace(/[&<>"']/g,c=>({"&":"&amp;","<":"&lt;",">":"&gt;",'"':"&quot;","'":"&#39;"}[c]));
let D=null,ultimoOk=0,erroRede=0;

/* ================= configuração (padrão + o que foi personalizado neste navegador) ================= */
const PADRAO={
 versao:1,
 titulo:"Agência · escritório ao vivo",
 subtitulo:"Produção de vídeos para o YouTube, feita por uma equipe de agentes",
 nomes:true, velocidade:1, efeitos:true, luzDoDia:true,
 agentes:{
  minerva:{nome:"Minerva",cargo:"gerência",cor:"#7aa2c8",sprite:"minerva",sala:"gerencia"},
  iris:{nome:"Íris",cargo:"comunidade",cor:"#f15bb5",sprite:"iris",sala:"recepcao"},
  herodoto:{nome:"Heródoto",cargo:"pautas",cor:"#e07a5f",sprite:"herodoto",sala:"pautas"},
  sherazade:{nome:"Sherazade",cargo:"roteiro",cor:"#9b5de5",sprite:"sherazade",sala:"roteiro"},
  tome:{nome:"Tomé",cargo:"checagem de fatos",cor:"#2a9d8f",sprite:"tome",sala:"checagem"},
  davinci:{nome:"Da Vinci",cargo:"imagens",cor:"#f4a261",sprite:"davinci",sala:"imagens"},
  orfeu:{nome:"Orfeu",cargo:"voz e som",cor:"#3a86ff",sprite:"orfeu",sala:"voz"},
  lumiere:{nome:"Lumière",cargo:"edição",cor:"#ef476f",sprite:"lumiere",sala:"edicao"},
  argos:{nome:"Argos",cargo:"qualidade",cor:"#06d6a0",sprite:"argos",sala:"qualidade"},
  hermes:{nome:"Hermes",cargo:"publicação",cor:"#ffd166",sprite:"hermes",sala:"publicacao"},
  victor:{nome:"Victor",cargo:"chefe",cor:"#ffb547",sprite:"victor",sala:"gerencia",visitante:true}},
 salas:[
  {id:"recepcao",nome:"RECEPÇÃO · COMUNIDADE",cor:"#f15bb5",cenario:"sala_recepcao",tipo:"recepcao",spot:[.5,.8],pos:[3,1]},
  {id:"gerencia",nome:"GERÊNCIA",cor:"#7aa2c8",cenario:"sala_gerencia",tipo:"gerencia",spot:[.5,.8],pos:[1,1]},
  {id:"reuniao",nome:"SALA DE REUNIÃO",cor:"#7aa2c8",cenario:"sala_reuniao",tipo:"reuniao",spot:[.5,.82],pos:[1,2]},
  {id:"copa",nome:"COPA",cor:"#8a9aa8",cenario:"sala_copa",tipo:"copa",spot:[.52,.74],pos:[2,1]},
  {id:"pautas",nome:"PAUTAS",cor:"#e07a5f",cenario:"sala_pautas",tipo:"setor",spot:[.5,.8],pos:[0,0]},
  {id:"roteiro",nome:"ROTEIRO",cor:"#9b5de5",cenario:"sala_roteiro",tipo:"setor",spot:[.5,.8],pos:[0,1]},
  {id:"checagem",nome:"CHECAGEM DE FATOS",cor:"#2a9d8f",cenario:"sala_checagem",tipo:"setor",spot:[.5,.8],pos:[0,2]},
  {id:"imagens",nome:"IMAGENS",cor:"#f4a261",cenario:"sala_imagens",tipo:"setor",spot:[.52,.8],pos:[0,3]},
  {id:"voz",nome:"VOZ E SOM",cor:"#3a86ff",cenario:"sala_voz",tipo:"setor",spot:[.5,.8],pos:[1,3]},
  {id:"edicao",nome:"EDIÇÃO",cor:"#ef476f",cenario:"sala_edicao",tipo:"setor",spot:[.5,.8],pos:[2,3]},
  {id:"qualidade",nome:"QUALIDADE",cor:"#06d6a0",cenario:"sala_qualidade",tipo:"setor",spot:[.5,.8],pos:[3,3]},
  {id:"publicacao",nome:"PUBLICAÇÃO",cor:"#ffd166",cenario:"sala_publicacao",tipo:"publicacao",spot:[.5,.8],pos:[3,2]},
  {id:"servidores",nome:"SERVIDORES",cor:"#4fd1c5",cenario:"sala_servidores",tipo:"servidores",spot:[.5,.8],pos:[2,0]}],
 decor:[{id:"lounge",img:"decor_lounge",pos:[1,0]},{id:"cafe",img:"decor_cafe",pos:[2,2]},{id:"jardim",img:"decor_jardim",pos:[3,0]}],
 fx:{},          // efeitos por cenário: {sala_x:[{t:"tela",x,y,w,h},...]} (frações da imagem)
 imagens:{}      // imagens enviadas aqui (dataURL), usadas como "img:<chave>"
};
const CHAVE="escritorio.config.v1";
const clone=o=>JSON.parse(JSON.stringify(o));
let CFG=carregar();
function carregar(){
  let c=clone(PADRAO);
  try{const s=JSON.parse(localStorage.getItem(CHAVE)||"null");
    if(s&&s.versao===1){for(const k of ["titulo","subtitulo","nomes","velocidade","efeitos","luzDoDia","fx","imagens","decor"])if(k in s)c[k]=s[k];
      if(s.agentes&&typeof s.agentes==="object")c.agentes=s.agentes; // o que foi salvo vale inteiro (inclui quem foi apagado ou criado)
      if(Array.isArray(s.salas)){const base=Object.fromEntries(c.salas.map(x=>[x.id,x]));c.salas=s.salas.map(x=>({...(base[x.id]||{}),...x}))}}
  }catch(e){}
  return c}
function salvar(){try{localStorage.setItem(CHAVE,JSON.stringify(CFG))}catch(e){alert("Não consegui salvar neste navegador (espaço cheio?). Tente imagens menores.")}}
const equipe=()=>Object.keys(CFG.agentes).filter(a=>!CFG.agentes[a].visitante);
const nomeDe=a=>(CFG.agentes[a]&&CFG.agentes[a].nome)||(D&&D.agentes[a]&&D.agentes[a].nome)||a;
const corDe=a=>(CFG.agentes[a]&&CFG.agentes[a].cor)||"#9aa7ba";
const salaPorId=id=>CFG.salas.find(s=>s.id===id);

/* ================= imagens ================= */
const IMG={};
const VERSAO_IMG="2026120620";
function src(k){if(!k)return null;if(k.startsWith("img:"))return CFG.imagens[k.slice(4)]||null;return"sprites/"+k+".png?v="+VERSAO_IMG}
function img(k){const u=src(k);if(!u)return null;let o=IMG[u];
  if(!o){o=IMG[u]={im:new Image(),ok:false,falhou:false,bb:null};o.im.onload=()=>{o.ok=true;try{o.bb=caixa(o.im)}catch(e){o.bb=null}};o.im.onerror=()=>{o.falhou=true};o.im.src=u}
  return o}
function caixa(im){ // retângulo ocupado do primeiro quadro 128x128 (para saber onde fica a cintura)
  const w=Math.min(128,im.naturalWidth),h=Math.min(128,im.naturalHeight),c=document.createElement("canvas");c.width=w;c.height=h;
  const g=c.getContext("2d");g.drawImage(im,0,0);const d=g.getImageData(0,0,w,h).data;let x0=w,y0=h,x1=0,y1=0;
  for(let y=0;y<h;y++)for(let x=0;x<w;x++)if(d[(y*w+x)*4+3]>0){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}
  return x1>=x0?{x0,y0,x1,y1}:null}

/* ================= dados ao vivo ================= */
const TZ="America/Sao_Paulo";
const BRT=t=>new Date(t).toLocaleTimeString("pt-BR",{hour:"2-digit",minute:"2-digit",timeZone:TZ});
const DIA=t=>new Date(t).toLocaleDateString("pt-BR",{day:"2-digit",month:"2-digit",timeZone:TZ});
const atras=t=>{const m=Math.round((Date.now()-new Date(t))/6e4);if(m<1)return"agora";if(m<60)return`há ${m} min`;const h=Math.floor(m/60);return h<24?`há ${h}h${String(m%60).padStart(2,"0")}`:`há ${Math.floor(h/24)} d`};
const ESTADO={pauta:"pauta",roteiro:"roteiro",checado:"checado",pronto_para_imagens:"esperando imagens",imagens_ok:"imagens prontas",voz_ok:"narrado",renderizado:"editado"};
const FORMATO=f=>f?String(f).replace(/_/g," "):"";
const API="https://api.github.com/repos/azndgaf/azndgaf.github.io/contents/painel.json?ref=dados";
const RAW="https://raw.githubusercontent.com/azndgaf/azndgaf.github.io/dados/painel.json";
let pausaAPI=0;
function aplica(d){if(!d||!d.agentes)return;if(D&&d.gerado<D.gerado)return;const mudou=!D||d.gerado!==D.gerado;D=d;ultimoOk=Date.now();erroRede=0;if(mudou)render()}
async function buscar(){
  let ok=false;
  if(Date.now()>pausaAPI){
    try{const r=await fetch(API,{cache:"no-cache",headers:{Accept:"application/vnd.github.raw+json"}});
      if(r.ok){aplica(await r.json());ok=true}
      else if(r.status===403||r.status===429){const z=+r.headers.get("x-ratelimit-reset");pausaAPI=z?z*1000:Date.now()+15*6e4}
    }catch(e){}
  }
  if(!ok){try{const r=await fetch(RAW+"?t="+Date.now(),{cache:"no-store"});if(r.ok){aplica(await r.json());ok=true}}catch(e){}}
  if(!ok)erroRede++;
  setTimeout(buscar,D&&D.turno?5000:60000);
}
function proxTurno(){if(D&&D.proximo_turno&&new Date(D.proximo_turno)>Date.now())return new Date(D.proximo_turno).getTime();const H=4*36e5,b=Date.UTC(2026,0,1,0,37);return b+(Math.floor((Date.now()-b)/H)+1)*H}
function canal(){return(D&&D.canais&&D.canais[0])||{fila:[],agendados:[],publicados:[]}}
function estadoCena(){
  const c=canal();const now=Date.now();
  const ag=(c.agendados||[]).find(v=>new Date(v.quando)>now);
  if(!D)return{modo:"folga",ag,c};
  if(!D.ligado&&!D.turno)return{modo:"off",ag,c};
  if(D.turno)return{modo:"turno",ag,c};
  return{modo:ag?"espera":"folga",ag,c};
}
function horaBRT(t){return+new Date(t).toLocaleString("en-US",{hour:"numeric",hour12:false,timeZone:TZ})%24}
function minBRT(t){return+new Date(t).toLocaleString("en-US",{minute:"numeric",timeZone:TZ})}
function acordado(t){const h=horaBRT(t);return h>=6&&h<22}
function recado(){const m=D&&(D.conversa||[])[0];if(!m)return null;return{m,idade:Date.now()-new Date(m.quando)}}
function quemNaReuniao(){const r=recado();if(r&&r.m.para==="equipe"&&r.idade<18e4&&CFG.agentes[r.m.de]&&!CFG.agentes[r.m.de].visitante&&CFG.salas.some(s=>s.tipo==="reuniao"))return r.m.de;return null}
function poseDe(a,S,t){
  const g=(D&&D.agentes[a])||{};
  if(S.modo==="turno"&&g.nivel&&g.nivel!=="folga"&&g.quando&&t-new Date(g.quando)<4*6e4)return"trabalha";
  if(S.modo==="turno")return"espera";
  if(a==="hermes"&&S.modo==="espera")return"espera";
  return acordado(t)&&S.modo!=="off"?"espera":"dorme"}
/* quem vai pra copa: só de dia e sem turno; no máximo 5 (quem conversou lá por último primeiro) */
const COPA_MAX=5;
function genteNaCopa(S,t){
  if(!(S.modo==="espera"||S.modo==="folga")||!acordado(t)||!CFG.salas.some(s=>s.tipo==="copa"))return[];
  const pode=equipe().filter(a=>!(a==="hermes"&&S.modo==="espera"));
  const falou=[];for(const m of (D&&D.conversa)||[]){if(m.lugar==="copa"){for(const q of [m.de,m.para])if(pode.includes(q)&&!falou.includes(q))falou.push(q)}if(falou.length>=COPA_MAX)break}
  const h=horaBRT(t),resto=pode.filter(a=>!falou.includes(a));const k=h%Math.max(1,resto.length);
  return[...falou,...resto.slice(k),...resto.slice(0,k)].slice(0,COPA_MAX)}
function victorPresente(){const m=((D&&D.conversa)||[]).find(m=>m.de==="victor");return m&&Date.now()-new Date(m.quando)<30*6e4}

/* ================= onde cada um está ================= */
const AG={}; // estado de animação de cada boneco
/* ================= o escritório térreo: piso isométrico contínuo, cada sala na sua casa do grid ================= */
const G={CW:620,CH:310,PAREDE:140,LAJE:18,MARG:30};     // casa do grid (losango 2:1), altura das paredes externas
const OFF_COPA=[[-.26,.03],[0,.03],[.26,.03],[-.13,.11],[.13,.11]];
let PR={W:1200,H:900,cols:4,rows:4,O:{x:0,y:0},salas:{}};
let LUG={L:{},S:{modo:"folga"},gc:[],reu:null};
let CV=null,CX=null;
function vertices(o){
  if(o.vt)return o.vt;if(!o.ok)return{l:[0,.73],r:[1,.73]};
  try{const w=o.im.naturalWidth,h=o.im.naturalHeight,c=document.createElement("canvas");c.width=w;c.height=h;const g=c.getContext("2d");g.drawImage(o.im,0,0);const d=g.getImageData(0,0,w,h).data;
    const col=x=>{for(let y=h-1;y>=0;y--)if(d[(y*w+x)*4+3]>0)return y;return-1};
    let x0=0;while(x0<w&&col(x0)<0)x0++;let x1=w-1;while(x1>0&&col(x1)<0)x1--;
    o.vt={l:[x0/w,Math.max(col(x0),col(x0+1),col(x0+2))/h],r:[x1/w,Math.max(col(x1),col(x1-1),col(x1-2))/h]}}catch(e){o.vt={l:[0,.73],r:[1,.73]}}
  return o.vt}
function tam(k){const o=img(k);return o&&o.ok?{w:o.im.naturalWidth,h:o.im.naturalHeight,vt:vertices(o)}:{w:300,h:250,vt:{l:[0,.73],r:[1,.73]}}}
const no=(i,j)=>({x:PR.O.x+(j-i)*G.CW/2,y:PR.O.y+(j+i)*G.CH/2});   // canto do grid (i = linha, j = coluna)
function casas(){ // casa (linha, coluna) de cada sala e enfeite: a posição salva, ou a primeira casa livre
  const usado=new Set(),pos={};const dec=(CFG.decor||[]);
  const marca=(k,p)=>{pos[k]=p;usado.add(p[0]+","+p[1])};
  for(const s of CFG.salas)if(Array.isArray(s.pos)&&!usado.has(s.pos[0]+","+s.pos[1]))marca(s.id,s.pos);
  for(const d of dec)if(Array.isArray(d.pos)&&!usado.has(d.pos[0]+","+d.pos[1]))marca("_"+d.id,d.pos);
  const lado=Math.max(2,Math.ceil(Math.sqrt(CFG.salas.length+dec.length)));
  for(const s of CFG.salas)if(!pos[s.id]){for(let k=0;;k++){const p=[Math.floor(k/lado),k%lado];if(!usado.has(p[0]+","+p[1])){marca(s.id,p);break}}}
  return pos}
function geometria(){
  const P=casas();let rows=1,cols=2;for(const k in P){rows=Math.max(rows,P[k][0]+1);cols=Math.max(cols,P[k][1]+1)}
  const W=(rows+cols)*G.CW/2+2*G.MARG,H=(rows+cols)*G.CH/2+G.PAREDE+170+G.LAJE+G.MARG;
  PR={W:Math.round(W),H:Math.round(H),cols,rows,O:{x:G.MARG+rows*G.CW/2,y:G.PAREDE+150},salas:{},decor:{}};
  const poe=(k,cen,p)=>{const t=tam(cen);const centro=no(p[0]+.5,p[1]+.5);return{r:p[0],c:p[1],w:t.w,h:t.h,vt:t.vt,x:Math.round(centro.x-t.w/2),y:Math.round(centro.y-t.vt.l[1]*t.h),frente:no(p[0]+1,p[1]+1)}};
  for(const s of CFG.salas)PR.salas[s.id]={s,...poe(s.id,s.cenario,P[s.id])};
  for(const d of (CFG.decor||[]))if(P["_"+d.id])PR.decor[d.id]={d,...poe(d.id,d.img,P["_"+d.id])};
  if(CV&&(CV.width!==PR.W||CV.height!==PR.H)){CV.width=PR.W;CV.height=PR.H;$("predioBox").style.aspectRatio=`${PR.W}/${PR.H}`;placas()}
}
const caixaSala=id=>PR.salas[id]||null;
function pontoNaSala(id,a,lista){
  const b=caixaSala(id),s=salaPorId(id)||{};let[fx,fy]=s.spot||[.5,.8];
  const i=Math.max(0,lista.indexOf(a)),n=lista.length;
  if(s.tipo==="copa"){const o=OFF_COPA[i%OFF_COPA.length];fx+=o[0];fy+=o[1]}else if(n>1){fx+=(i-(n-1)/2)*.2;fy+=(i%2)*.04}
  return{x:b.x+fx*b.w,y:b.y+fy*b.h}}
function saidaSala(id){const b=PR.salas[id];return{x:b.x+b.w/2,y:b.y+b.h-8}}   // na frente, ainda dentro da sala

/* ---------- quem vai pra onde ---------- */
function lugares(){
  const t=Date.now(),S=estadoCena(),gc=genteNaCopa(S,t),reu=quemNaReuniao();const L={};
  const copa=CFG.salas.find(s=>s.tipo==="copa"),reun=CFG.salas.find(s=>s.tipo==="reuniao");
  for(const a of equipe()){const g=CFG.agentes[a];
    let sala=g.sala,pose=poseDe(a,S,t);
    if(reu===a&&reun){sala=reun.id;pose="espera"}
    else if(gc.includes(a)&&copa){sala=copa.id;pose="espera"}
    if(!salaPorId(sala))continue;
    L[a]={sala,pose}}
  for(const a in CFG.agentes){const g=CFG.agentes[a];if(g.visitante&&a==="victor"&&victorPresente()&&salaPorId(g.sala))L[a]={sala:g.sala,pose:"espera"}}
  return{L,S,gc,reu}}
function proximoPasso(st){st.passo=st.plano.shift()||null;if(!st.passo){st.local=st.destino;st.andando=false;st.prox=Date.now()+4000+Math.random()*6000}}
/* corredores: as linhas entre as casas do grid. De uma sala a outra: sai pela frente, anda pelas linhas, entra pela frente */
function rota(i1,j1,i2,j2){const p=[];let i=i1,j=j1;while(i!==i2){i+=Math.sign(i2-i);p.push(no(i,j))}while(j!==j2){j+=Math.sign(j2-j);p.push(no(i,j))}return p}
function planejar(st,dest){
  const B=PR.salas[dest];if(!B)return;const plano=[];let i0,j0;
  if(st.local&&PR.salas[st.local]){const A=PR.salas[st.local];plano.push({a:"ir",...saidaSala(st.local)});i0=A.r+1;j0=A.c+1;plano.push({a:"ir",...no(i0,j0)})}
  else{i0=PR.rows;j0=PR.cols;plano.push({a:"ir",...no(i0,j0)})}   // quem chega de fora entra pela frente do escritório
  for(const p of rota(i0,j0,B.r+1,B.c+1))plano.push({a:"ir",...p});
  plano.push({a:"ir",...saidaSala(dest)});plano.push({a:"sala",id:dest});
  st.plano=plano;st.destino=dest;st.local=null;proximoPasso(st)}
const INICIO=Date.now();
function atualiza(dt,t){
  if(!D&&t-INICIO<4000)return;
  const pos={};for(const a in LUG.L)(pos[LUG.L[a].sala]=pos[LUG.L[a].sala]||[]).push(a);
  for(const a in LUG.L){const info=LUG.L[a];if(!PR.salas[info.sala])continue;const lista=pos[info.sala];
    let st=AG[a];
    if(!st){
      if(a==="victor"&&CFG.agentes[a].visitante){const p=no(PR.rows+.6,PR.cols+.6);st=AG[a]={x:p.x,y:p.y,local:null,destino:null,plano:[],passo:null,dir:-1,fase:rnd(a.length)*9000,pose:"espera",prox:0};planejar(st,info.sala)}
      else{const p=pontoNaSala(info.sala,a,lista);st=AG[a]={x:p.x,y:p.y,local:info.sala,destino:info.sala,plano:[],passo:null,dir:-1,fase:rnd(a.length)*9000,pose:info.pose,prox:t+3000+rnd(a.length*3)*6000}}}
    st.pose=info.pose;
    if(st.destino!==info.sala)planejar(st,info.sala);
    const v=48*CFG.velocidade*dt/1000;
    if(st.passo){
      const alvo=st.passo.a==="ir"?st.passo:pontoNaSala(st.passo.id,a,lista);
      const dx=alvo.x-st.x,dy=alvo.y-st.y,d=Math.hypot(dx,dy);st.andando=true;
      if(Math.abs(dx)>.5)st.dir=dx>0?1:-1;
      if(d<=v){st.x=alvo.x;st.y=alvo.y;proximoPasso(st)}else{st.x+=dx/d*v;st.y+=dy/d*v}}
    else if(st.local===info.sala){
      const base=pontoNaSala(info.sala,a,lista);const tipo=(salaPorId(info.sala)||{}).tipo;
      if(st.alvoLivre){const dx=st.alvoLivre.x-st.x,dy=st.alvoLivre.y-st.y,d=Math.hypot(dx,dy);st.andando=true;if(Math.abs(dx)>.5)st.dir=dx>0?1:-1;
        if(d<=v*.7){st.x=st.alvoLivre.x;st.y=st.alvoLivre.y;st.alvoLivre=null;st.andando=false;st.prox=t+5000+rnd(t+a.length)*9000}else{st.x+=dx/d*v*.7;st.y+=dy/d*v*.7}}
      else if(st.pose!=="espera"||tipo==="reuniao"){if(Math.hypot(st.x-base.x,st.y-base.y)>1)st.alvoLivre={x:base.x,y:base.y}}
      else if(t>st.prox){const b=caixaSala(info.sala);const r=tipo==="copa"?.05:.11;st.alvoLivre={x:base.x+(rnd(t+a.length*7)*2-1)*r*b.w,y:base.y+(rnd(t+a.length*7+1)*2-1)*r*.35*b.h}}
      else if(Math.hypot(st.x-base.x,st.y-base.y)>40)st.alvoLivre={x:base.x,y:base.y}}
  }
  for(const a in AG)if(!LUG.L[a])delete AG[a];
}

/* ---------- desenho ---------- */
function fundoProvisorio(g,w,h,cor){
  const cx=w/2,cy=h*.73,rx=w*.5,ry=h*.27;
  g.fillStyle="#6b6a73";g.beginPath();g.moveTo(cx,cy-ry);g.lineTo(cx+rx,cy);g.lineTo(cx,cy+ry);g.lineTo(cx-rx,cy);g.closePath();g.fill();
  g.fillStyle=cor;g.globalAlpha=.4;g.fillRect(cx-rx,cy-ry-120,rx,120);g.globalAlpha=.25;g.fillRect(cx,cy-ry-120,rx,120);g.globalAlpha=1}
function ceuCor(t){const h=horaBRT(t)+minBRT(t)/60;
  if(h<5.5||h>=20)return["#0b1230","#1c2752"];if(h<7)return["#f3b58c","#9fc0de"];if(h>=17.5)return["#e98a55","#5b6aa6"];return["#6fb7e6","#cfe9f7"]}
function losango(g,a,b,c,d,cor){g.fillStyle=cor;g.beginPath();g.moveTo(a.x,a.y);g.lineTo(b.x,b.y);g.lineTo(c.x,c.y);g.lineTo(d.x,d.y);g.closePath();g.fill()}
let PISO=null;   // o piso e as paredes externas mudam pouco: desenhados uma vez numa tela à parte
function desenhaPiso(){
  const c=document.createElement("canvas");c.width=PR.W;c.height=PR.H;const g=c.getContext("2d");g.imageSmoothingEnabled=false;
  const{rows,cols}=PR;
  // laje: a espessura do piso nas bordas da frente
  const L=no(rows,0),B=no(rows,cols),R=no(0,cols);const e=G.LAJE;
  losango(g,L,B,{x:B.x,y:B.y+e},{x:L.x,y:L.y+e},"#3b3442");losango(g,B,R,{x:R.x,y:R.y+e},{x:B.x,y:B.y+e},"#2b2632");
  g.fillStyle="#57505f";for(let k=0;k<=cols;k++){const p=no(rows,k);g.fillRect(Math.round(p.x),Math.round(p.y),1,e)}
  // lajotas: cada casa dividida em 4x4, dois tons de pedra quente, com rejunte
  const N=4;
  for(let r=0;r<rows;r++)for(let cc=0;cc<cols;cc++)for(let a=0;a<N;a++)for(let b=0;b<N;b++){
    const i=r+a/N,j=cc+b/N,s=1/N;const p1=no(i,j),p2=no(i,j+s),p3=no(i+s,j+s),p4=no(i+s,j);
    const tom=((a+b)%2)?"#d6c7ac":"#cbbb9e";const v=rnd(r*97+cc*31+a*7+b)*.06;
    losango(g,p1,p2,p3,p4,tom);g.fillStyle=`rgba(90,60,30,${v})`;g.beginPath();g.moveTo(p1.x,p1.y);g.lineTo(p2.x,p2.y);g.lineTo(p3.x,p3.y);g.lineTo(p4.x,p4.y);g.closePath();g.fill();
    g.strokeStyle="rgba(120,96,70,.35)";g.lineWidth=1;g.beginPath();g.moveTo(p1.x+.5,p1.y+.5);g.lineTo(p2.x+.5,p2.y+.5);g.lineTo(p3.x+.5,p3.y+.5);g.stroke()}
  // corredores: linhas do grid um pouco mais escuras (caminho de passagem)
  g.strokeStyle="rgba(150,110,70,.25)";g.lineWidth=6;
  for(let r=0;r<=rows;r++){const a=no(r,0),b=no(r,cols);g.beginPath();g.moveTo(a.x,a.y);g.lineTo(b.x,b.y);g.stroke()}
  for(let cc=0;cc<=cols;cc++){const a=no(0,cc),b=no(rows,cc);g.beginPath();g.moveTo(a.x,a.y);g.lineTo(b.x,b.y);g.stroke()}
  // paredes externas do fundo (esquerda e direita), com rodapé e janelas
  const T=no(0,0),H=G.PAREDE;
  const parede=(p,q,cor,sombra)=>{losango(g,{x:p.x,y:p.y-H},{x:q.x,y:q.y-H},q,p,cor);
    losango(g,{x:p.x,y:p.y-8},{x:q.x,y:q.y-8},q,p,"#7a5a3e");
    g.strokeStyle=sombra;g.lineWidth=2;g.beginPath();g.moveTo(p.x,p.y-H);g.lineTo(q.x,q.y-H);g.stroke()};
  parede(no(rows,0),T,"#e9dcc6","#c9b79b");parede(T,no(0,cols),"#dccdb4","#bba889");
  // janelas nas paredes
  const janela=(p,q,f)=>{const a={x:p.x+(q.x-p.x)*f,y:p.y+(q.y-p.y)*f},bb={x:p.x+(q.x-p.x)*(f+.06),y:p.y+(q.y-p.y)*(f+.06)};
    losango(g,{x:a.x,y:a.y-H+26},{x:bb.x,y:bb.y-H+26},{x:bb.x,y:bb.y-30},{x:a.x,y:a.y-30},"#8fb9d8");
    g.strokeStyle="#6b4e36";g.lineWidth=3;g.beginPath();g.moveTo(a.x,a.y-H+26);g.lineTo(bb.x,bb.y-H+26);g.lineTo(bb.x,bb.y-30);g.lineTo(a.x,a.y-30);g.closePath();g.stroke();
    g.lineWidth=1;g.beginPath();g.moveTo((a.x+bb.x)/2,(a.y+bb.y)/2-H+26);g.lineTo((a.x+bb.x)/2,(a.y+bb.y)/2-30);g.stroke()};
  for(const f of [.08,.32,.56,.8]){janela(no(rows,0),T,f);janela(T,no(0,cols),f)}
  // contorno de cima das paredes
  g.fillStyle="#5d4634";for(const[p,q]of[[no(rows,0),T],[T,no(0,cols)]]){g.beginPath();g.moveTo(p.x,p.y-H-4);g.lineTo(q.x,q.y-H-4);g.lineTo(q.x,q.y-H+1);g.lineTo(p.x,p.y-H+1);g.closePath();g.fill()}
  PISO={c,chave:`${PR.W}x${PR.H}x${rows}x${cols}`}}
function bonecoEm(g,a,st,t){
  const k=CFG.agentes[a];if(!k)return;
  const parado=img(k.sprite),anda=img(k.sprite+"_anda"),trab=img(k.sprite+"_trab");
  if(!parado||!parado.ok)return;
  const X=Math.round(st.x),Y=Math.round(st.y);
  // sombra colada no pé: uma mais escura e pequena no centro, outra mais larga e suave
  g.fillStyle="rgba(20,12,8,.18)";g.beginPath();g.ellipse(X,Y,19,6,0,0,Math.PI*2);g.fill();
  g.fillStyle="rgba(20,12,8,.32)";g.beginPath();g.ellipse(X,Y,12,3.6,0,0,Math.PI*2);g.fill();
  g.save();g.translate(X,Y+1);
  const temTrab=st.pose==="trabalha"&&!st.andando&&!st.passo&&trab&&trab.ok;
  if(st.andando&&anda&&anda.ok){if(st.dir<0)g.scale(-1,1);const n=Math.max(1,Math.round(anda.im.naturalWidth/128));const q=((t/(640/n/CFG.velocidade))|0)%n;g.drawImage(anda.im,q*128,0,128,128,-64,-124,128,128)}
  else if(temTrab){const q=((t/(240/CFG.velocidade))|0)%4;g.drawImage(trab.im,q*128,0,128,128,-64,-124,128,128)}
  else{const bb=parado.bb||{y0:16,y1:123};const cintura=Math.round(bb.y0+(bb.y1-bb.y0)*.6);
    const per=st.pose==="dorme"?4200:2600;const off=Math.sin((t+st.fase)/per*Math.PI*2)>0.2?1:0;
    g.drawImage(parado.im,0,cintura,128,128-cintura,-64,-124+cintura,128,128-cintura);
    g.drawImage(parado.im,0,0,128,cintura,-64,-124+off,128,cintura);
    if(off)g.drawImage(parado.im,0,cintura-1,128,1,-64,-124+cintura,128,1)}
  g.restore();
  const topo=Y-(parado.bb?124-parado.bb.y0:108);st.topo=topo;
  if(st.pose==="trabalha"&&!st.andando&&!st.passo&&!temTrab){for(let i=0;i<3;i++){const on=((t/250|0)%4)>i;g.fillStyle=on?"#9ff0dc":"#ffffff44";g.fillRect(X-6+i*5,topo-8,3,3)}}
  if(st.pose==="dorme"&&!st.passo){const z=((t/700)|0)%3;g.fillStyle="#e8eefc";g.font="bold 10px monospace";g.fillText("z",X+12+z*3,topo-2-z*5)}}
/* profundidade no grid: quem está dentro de uma sala vem logo depois dela; quem está no corredor fica
   entre as salas de trás e as da frente. Assim ninguém some atrás da própria sala ao entrar ou sair. */
const ocupa={};
function casaDe(x,y){const u=(y-PR.O.y)/(G.CH/2),v=(x-PR.O.x)/(G.CW/2);return{i:(u-v)/2,j:(u+v)/2}}
function profundidade(st){
  const{i,j}=casaDe(st.x,st.y);const r=Math.floor(i),c=Math.floor(j),fi=i-r,fj=j-c;
  const id=Object.keys(PR.salas).find(k=>PR.salas[k].r===r&&PR.salas[k].c===c)||Object.keys(PR.decor||{}).find(k=>PR.decor[k].r===r&&PR.decor[k].c===c);
  if(id&&fi>.04&&fi<.96&&fj>.04&&fj<.96)return r+c+1+.001+(i+j)/1e4;
  return i+j}
function desenhaPredio(t){
  const g=CX,W=PR.W,H=PR.H;g.imageSmoothingEnabled=false;
  const[c1,c2]=ceuCor(t);const gr=g.createLinearGradient(0,0,0,H);gr.addColorStop(0,c1);gr.addColorStop(1,c2);g.fillStyle=gr;g.fillRect(0,0,W,H);
  const noite=c1==="#0b1230";if(noite)for(let i=0;i<70;i++){g.fillStyle=`rgba(255,255,240,${.3+.5*(((t/900+i)|0)%2)})`;g.fillRect((rnd(i)*W)|0,(rnd(i+9)*H)|0,1,1)}
  const chave=`${PR.W}x${PR.H}x${PR.rows}x${PR.cols}`;if(!PISO||PISO.chave!==chave)desenhaPiso();
  g.drawImage(PISO.c,0,0);
  // ordem de pintura: do fundo para a frente. Salas pela casa; bonecos pelo pé (quem está dentro de uma sala vem logo depois dela)
  const itens=[];
  for(const id in PR.salas){const b=PR.salas[id];itens.push({z:b.r+b.c+1,tipo:"sala",id})}
  for(const id in PR.decor){const b=PR.decor[id];itens.push({z:b.r+b.c+1,tipo:"decor",id})}
  for(const a in AG)itens.push({z:profundidade(AG[a]),tipo:"bon",a});
  itens.sort((p,q)=>p.z-q.z||(p.tipo==="sala"?-1:1));
  const porSala={};for(const a in AG){const st=AG[a];if(st.local&&!st.passo)(porSala[st.local]=porSala[st.local]||[]).push(a)}
  for(const it of itens){
    if(it.tipo==="decor"){const b=PR.decor[it.id];const o=img(b.d.img);if(o&&o.ok)g.drawImage(o.im,b.x,b.y);continue}
    if(it.tipo==="sala"){const b=PR.salas[it.id];const o=img(b.s.cenario);const aqui=porSala[it.id]||[];const trab=aqui.some(a=>AG[a].pose==="trabalha");
      g.save();g.translate(b.x,b.y);if(o&&o.ok)g.drawImage(o.im,0,0);else fundoProvisorio(g,b.w,b.h,b.s.cor||"#888");
      efeitos(g,b.w,b.h,b.s,t,aqui.length>0,trab);g.restore()}
    else{const st=AG[it.a];bonecoEm(g,it.a,st,t);
      // a luz da sala vale para quem está dentro dela
      const ult=st.local&&!st.passo&&(porSala[st.local]||[]).slice().sort((p,q)=>AG[p].y-AG[q].y).pop()===it.a;
      if(ult){const b=PR.salas[st.local];const aqui=porSala[st.local];g.save();g.translate(b.x,b.y);luzDoDia(g,b.w,b.h,t,true,aqui.some(a=>AG[a].pose==="trabalha"),aqui.every(a=>AG[a].pose==="dorme"),img(b.s.cenario));g.restore()}}}
  // salas vazias: penumbra (as ocupadas já receberam a luz junto com quem está dentro)
  for(const id in PR.salas){if(porSala[id])continue;const b=PR.salas[id];g.save();g.translate(b.x,b.y);luzDoDia(g,b.w,b.h,t,false,false,false,img(b.s.cenario));g.restore()}
}
function montar(){
  const box=$("escritorio");box.innerHTML="";
  if(!CFG.salas.length){box.innerHTML=`<div class="vazioEsc"><b>Escritório vazio.</b><br>Abra a engrenagem ⚙ e adicione a primeira sala. Depois coloque personagens nela.</div>`;CV=null;return}
  box.innerHTML=`<div class="camera"><button data-z="-1" title="Afastar">−</button><button data-z="0" title="Ver tudo">⤢</button><button data-z="1" title="Aproximar">+</button></div><div class="rolaPredio" id="rolaPredio"><div class="predio" id="predioBox"><canvas id="cvPredio"></canvas><div id="sobre2"></div><div id="nomes2"></div></div></div>`;
  ligarCamera();
  CV=$("cvPredio");CX=CV.getContext("2d");geometria();CV.width=PR.W;CV.height=PR.H;$("predioBox").style.aspectRatio=`${PR.W}/${PR.H}`;PISO=null;
  for(const a in AG)delete AG[a];
  placas()}
/* câmera: zoom pelos botões (ou Ctrl + roda do mouse) e arrastar para passear */
let ZOOM=1;
function aplicarZoom(z,cx,cy){const r=$("rolaPredio"),b=$("predioBox");if(!r||!b)return;
  const antes=b.offsetWidth;const fx=(r.scrollLeft+(cx??r.clientWidth/2))/Math.max(1,antes),fy=(r.scrollTop+(cy??r.clientHeight/2))/Math.max(1,b.offsetHeight);
  ZOOM=Math.min(3,Math.max(1,z));b.style.width=(ZOOM*100)+"%";
  r.scrollLeft=fx*b.offsetWidth-(cx??r.clientWidth/2);r.scrollTop=fy*b.offsetHeight-(cy??r.clientHeight/2)}
function ligarCamera(){
  const r=$("rolaPredio");
  for(const bt of document.querySelectorAll(".camera button"))bt.addEventListener("click",()=>{const z=+bt.dataset.z;aplicarZoom(z===0?1:ZOOM*(z>0?1.4:1/1.4))});
  r.addEventListener("wheel",e=>{if(!e.ctrlKey&&!e.metaKey)return;e.preventDefault();const k=r.getBoundingClientRect();aplicarZoom(ZOOM*(e.deltaY<0?1.12:1/1.12),e.clientX-k.left,e.clientY-k.top)},{passive:false});
  let arr=null;
  r.addEventListener("pointerdown",e=>{if(ZOOM<=1.01||e.pointerType==="touch")return;arr={x:e.clientX,y:e.clientY,l:r.scrollLeft,t:r.scrollTop};r.setPointerCapture(e.pointerId);r.classList.add("arrastando")});
  r.addEventListener("pointermove",e=>{if(!arr)return;r.scrollLeft=arr.l-(e.clientX-arr.x);r.scrollTop=arr.t-(e.clientY-arr.y)});
  const solta=()=>{arr=null;r.classList.remove("arrastando")};r.addEventListener("pointerup",solta);r.addEventListener("pointercancel",solta);
  r.addEventListener("dblclick",e=>{const k=r.getBoundingClientRect();aplicarZoom(ZOOM>1.5?1:2.2,e.clientX-k.left,e.clientY-k.top)})}
const P2=(x,y)=>`left:${(x/PR.W*100).toFixed(2)}%;top:${(y/PR.H*100).toFixed(2)}%`;
function placas(){if(!CV)return;let h="";
  for(const id in PR.salas){const b=PR.salas[id],s=b.s;const px=b.x+b.w/2,py=b.y+b.h+6;
    h+=`<div class="placa2 chao" style="--c:${s.cor};${P2(px,py)}">${esc(s.nome)}</div><div class="info2 chao" data-i="${id}" style="${P2(px,py+30)}" hidden></div>`}
  $("sobre2").innerHTML=h}
let ultimo=performance.now(),ultTags=0;
function quadro(ts){
  const dt=Math.min(120,ts-ultimo);ultimo=ts;const t=Date.now();
  if(CV){geometria();atualiza(dt,t);desenhaPredio(t);if(t-ultTags>120){etiquetas();ultTags=t}}
  requestAnimationFrame(quadro)}
function etiquetas(){
  const fala=falaAtual();let h="";
  if(CFG.nomes)for(const a in AG){const st=AG[a];h+=`<div class="nome${st.pose==="trabalha"&&!st.passo?" on":""}" style="${P2(st.x,(st.topo||st.y-108)-7)}">${esc(nomeDe(a))}</div>`}
  if(fala&&AG[fala.quem]){const st=AG[fala.quem];const x=Math.min(PR.W-160,Math.max(160,st.x));
    h+=`<div class="balao" style="--c:${corDe(fala.quem)};--px:${Math.round(50+(st.x-x)/2.4)}%;${P2(x,(st.topo||st.y-108)-(CFG.nomes?20:6))}"><b>${esc(nomeDe(fala.quem))}</b>${esc(fala.texto)}</div>`}
  const N=$("nomes2");if(N&&N._h!==h){N.innerHTML=h;N._h=h}
  const {S}=LUG;const c=(S&&S.c)||canal();
  for(const el of document.querySelectorAll(".info2")){const s=salaPorId(el.dataset.i);if(!s)continue;let inf="";
    if(s.tipo==="recepcao")inf=`${(c.fila||[]).length} na fila`;
    else if(s.tipo==="publicacao")inf=S&&S.ag?`no ar às ${BRT(S.ag.quando)}`:`${(c.publicados||[]).length} no ar`;
    else if(s.tipo==="servidores")inf=D&&D.turno?"turno rodando":`turno às ${BRT(proxTurno())}`;
    else if(s.tipo==="gerencia"){const vm=((D&&D.conversa)||[]).find(m=>m.de==="minerva");if(vm)inf=/^(Parei|Atenção)/.test(vm.texto)?"✖ barrou":"✔ aprovado"}
    el.hidden=!inf;if(el.textContent!==inf)el.textContent=inf}}

const FX_PADRAO={
 sala_servidores:[{t:"luzes",x:.04,y:.12,w:.22,h:.55},{t:"luzes",x:.27,y:.1,w:.24,h:.55},{t:"tela",x:.75,y:.5,w:.07,h:.05,sempre:1}],
 sala_copa:[{t:"vapor",x:.76,y:.42},{t:"brilho",x:.12,y:.36,r:.09}],
 sala_voz:[{t:"onair",x:.84,y:.24,r:.08},{t:"tela",x:.25,y:.39,w:.1,h:.08}],
 sala_imagens:[{t:"tela",x:.27,y:.37,w:.11,h:.09}],
 sala_edicao:[{t:"tela",x:.14,y:.36,w:.2,h:.09}],
 sala_checagem:[{t:"tela",x:.45,y:.34,w:.21,h:.09},{t:"brilho",x:.58,y:.42,r:.05}],
 sala_qualidade:[{t:"tela",x:.21,y:.39,w:.12,h:.09},{t:"luzes",x:.9,y:.34,w:.03,h:.08}],
 sala_publicacao:[{t:"tela",x:.31,y:.39,w:.11,h:.09}],
 sala_pautas:[{t:"tela",x:.67,y:.44,w:.11,h:.08}],
 sala_roteiro:[{t:"tela",x:.2,y:.4,w:.12,h:.08},{t:"brilho",x:.39,y:.36,r:.07}],
 sala_gerencia:[{t:"tela",x:.4,y:.38,w:.08,h:.1},{t:"tela",x:.77,y:.29,w:.13,h:.15,sempre:1}],
 sala_reuniao:[{t:"tela",x:.18,y:.25,w:.15,h:.18}],
 sala_recepcao:[{t:"brilho",x:.64,y:.33,r:.06},{t:"tela",x:.7,y:.42,w:.06,h:.05,sempre:1}]};
function fxDe(s){return CFG.fx[s.cenario]||FX_PADRAO[s.cenario]||[]}
function rnd(i){const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)}
function efeitos(g,w,h,s,t,ocupada,trabalhando){
  if(!CFG.efeitos)return;
  for(const f of fxDe(s)){const X=f.x*w,Y=f.y*h;
    if(f.t==="luzes"){const n=26;for(let i=0;i<n;i++){const px=X+rnd(i)*f.w*w,py=Y+rnd(i+50)*f.h*h;const on=((t/(260+rnd(i+9)*700))|0)%3!==0;
        g.fillStyle=on?(rnd(i+3)>.4?"#5dff9a":"#5ab8ff"):"#12301f";g.fillRect(px|0,py|0,2,1)}}
    else if(f.t==="vapor"){for(let i=0;i<5;i++){const k=((t/900+i/5)%1);g.fillStyle=`rgba(255,255,255,${.5*(1-k)})`;g.fillRect((X+Math.sin(k*6+i)*3)|0,(Y-k*22)|0,2,2)}}
    else if(f.t==="tela"){if(trabalhando||f.sempre){const a=.18+.12*Math.sin(t/180);g.fillStyle=`rgba(160,240,220,${a})`;g.fillRect(X|0,Y|0,(f.w*w)|0,(f.h*h)|0);const ly=(Y+((t/60)%(f.h*h)))|0;g.fillStyle="rgba(255,255,255,.25)";g.fillRect(X|0,ly,(f.w*w)|0,1)}}
    else if(f.t==="onair"){if(trabalhando){const a=.35+.25*Math.sin(t/200);const r=f.r*w;const gr=g.createRadialGradient(X,Y,0,X,Y,r*2);gr.addColorStop(0,`rgba(255,60,60,${a})`);gr.addColorStop(1,"rgba(255,60,60,0)");g.fillStyle=gr;g.fillRect(X-r*2,Y-r*2,r*4,r*4)}}
    else if(f.t==="brilho"){const a=.12+.08*Math.sin(t/700+f.x*9);const r=(f.r||.06)*w;const gr=g.createRadialGradient(X,Y,0,X,Y,r);gr.addColorStop(0,`rgba(255,220,150,${a})`);gr.addColorStop(1,"rgba(255,220,150,0)");g.fillStyle=gr;g.fillRect(X-r,Y-r,r*2,r*2)}}
  // poeira dourada flutuando na luz
  if(ocupada)for(let i=0;i<7;i++){const k=((t/(5000+rnd(i)*4000)+rnd(i+7))%1);const px=w*(.25+rnd(i+2)*.5)+Math.sin(t/1500+i)*6,py=h*(.25+rnd(i+4)*.4)-k*30;g.fillStyle=`rgba(255,230,170,${.55*Math.sin(k*Math.PI)})`;g.fillRect(px|0,py|0,1,1)}
}
const SILH=new Map();
function silhueta(o,cor){ // a forma da sala pintada numa cor só (para escurecer/esquentar só a sala, não o retângulo)
  const k=o.im.src+"|"+cor;let c=SILH.get(k);if(c)return c;
  c=document.createElement("canvas");c.width=o.im.naturalWidth;c.height=o.im.naturalHeight;const g=c.getContext("2d");
  g.drawImage(o.im,0,0);g.globalCompositeOperation="source-in";g.fillStyle=cor;g.fillRect(0,0,c.width,c.height);SILH.set(k,c);return c}
function luzDoDia(g,w,h,t,ocupada,trabalhando,dorme,o){
  if(!CFG.luzDoDia)return;
  const pinta=(cor,a)=>{if(o&&o.ok){g.globalAlpha=a;g.drawImage(silhueta(o,cor),0,0);g.globalAlpha=1}else{g.globalAlpha=a;g.fillStyle=cor;g.fillRect(0,0,w,h);g.globalAlpha=1}};
  const hr=horaBRT(t)+minBRT(t)/60;
  if(hr<5.5||hr>=20)pinta("#0a1030",.42);else if(hr>=17.5)pinta("#ff8c3c",.12);else if(hr<7)pinta("#ffbe8c",.12);
  if(!ocupada||dorme)pinta("#080c1e",.28);
  if(trabalhando)pinta("#ffd696",.06);
}
function falaAtual(){
  if(!D)return null;const t=Date.now(),{S,gc}=LUG;const r=recado();const c=S.c||canal();
  const papo=(D.conversa||[]).find(m=>m.lugar==="copa");
  let quem=null,texto=null;
  if(S.modo==="turno"&&r&&r.idade<10*6e4){quem=r.m.de;texto=r.m.texto}
  else if(gc.length&&papo&&gc.includes(papo.de)&&t-new Date(papo.quando)<6*36e5){quem=papo.de;texto=papo.texto}
  else if(S.modo==="espera"){quem="hermes";texto=`Próximo vídeo agendado: vai ao ar às ${BRT(S.ag.quando)}.`}
  else if(S.modo==="off"){quem="minerva";texto="Escritório desligado."}
  else{quem="herodoto";texto=(c.fila||[]).length?"Fila pronta. No próximo turno a gente produz o próximo vídeo.":"Fila vazia: precisamos de roteiros e imagens novos."}
  if(!AG[quem])quem=Object.keys(AG).includes("hermes")?"hermes":Object.keys(AG)[0];
  if(!quem)return null;
  if(texto.length>120)texto=texto.slice(0,117)+"…";
  return{quem,texto}}

/* ================= listas (as mesmas do painel) ================= */
function lista(id,itens,vazio,fn){$(id).innerHTML=itens.length?itens.map(fn).join(""):`<li class="vazio" style="display:block">${esc(vazio)}</li>`}
function avatar(k,a){const g=k.getContext("2d");g.clearRect(0,0,k.width,k.height);const o=CFG.agentes[a]&&img(CFG.agentes[a].sprite);if(!o)return;
  const des=()=>{g.imageSmoothingEnabled=false;g.clearRect(0,0,k.width,k.height);const bb=o.bb||{x0:24,y0:14,x1:104,y1:124};const s=Math.min(k.width/(bb.x1-bb.x0+1),k.height/(bb.y1-bb.y0+1));
    const w=(bb.x1-bb.x0+1)*s,h=(bb.y1-bb.y0+1)*s;g.drawImage(o.im,bb.x0,bb.y0,bb.x1-bb.x0+1,bb.y1-bb.y0+1,(k.width-w)/2,k.height-h,w,h)};
  if(o.ok)des();else o.im.addEventListener("load",()=>setTimeout(des,0),{once:true})}
function render(){
  LUG=lugares();
  if(!D)return;
  const S=LUG.S;const c=S.c;
  $("titulo").textContent=CFG.titulo;
  $("chipLigado").className="chip"+(D.ligado?"":" off");$("chipLigado").innerHTML=`● <b>${D.ligado?"ligado":"desligado"}</b>`;
  $("chipDados").className="chip"+(D.turno?" vivo":"");$("chipDados").textContent=D.turno?"🔴 ao vivo: turno rodando":`atualizado ${atras(D.gerado)}`;
  $("chipTurno").textContent=`próximo turno ${BRT(proxTurno())}`;
  $("sobre").textContent=CFG.subtitulo!==PADRAO.subtitulo?CFG.subtitulo:`Produção de vídeos para o YouTube · ${(D.canais||[]).length} ${(D.canais||[]).length===1?"canal":"canais"}: ${(D.canais||[]).map(k=>k.nome).join(", ")}`;
  lista("fila",c.fila||[],"Fila vazia. Hora de uma sessão de roteiros e imagens.",v=>`<li><span class="tema">${esc(v.pote||"vídeo")}</span><span class="lt">${esc(v.titulo)}</span><span class="est${v.imagens?"":" esp"}">${v.imagens?"pronto para produzir":esc(ESTADO[v.estado]||v.estado)}</span><span class="sub">${esc(FORMATO(v.formato))}${v.imagens?" · roteiro checado e imagens conferidas":" · sem imagens ainda"}</span></li>`);
  const pubs=[...(c.agendados||[]).map(v=>({...v,ag:1})),...(c.publicados||[])];
  lista("publicados",pubs,"Nada publicado ainda.",v=>{const u=/^[\w-]{6,20}$/.test(v.youtube||"")?`https://youtube.com/shorts/${v.youtube}`:null;
    return`<li><span class="tema">${esc(v.pote||"vídeo")}</span><span class="lt">${u&&!v.ag?`<a href="${u}">${esc(v.titulo)}</a>`:esc(v.titulo)}</span><span class="est${v.ag?" esp":" no"}">${v.ag?"agendado":"no ar"}</span><span class="sub">${v.ag?"vai ao ar":"saiu"} ${DIA(v.quando)} às ${BRT(v.quando)}${v.views!=null?` · ${v.views} visualizações`:""}</span></li>`});
  $("agentes").innerHTML=equipe().map(a=>{const g=D.agentes[a]||{};const ult=(D.eventos||[]).find(e=>e.agente===a);
    return`<div class="ag" style="--c:${corDe(a)}"><canvas width="44" height="60" data-a="${a}"></canvas><div class="n">${esc(nomeDe(a))}</div><div class="p">${esc(CFG.agentes[a].cargo||g.papel||"")}</div><div class="u">${ult?`${esc(ult.acao)} <small>${atras(ult.quando)}</small>`:"<small>ainda sem tarefas</small>"}</div></div>`}).join("");
  for(const k of document.querySelectorAll(".ag canvas"))avatar(k,k.dataset.a);
  $("diario").innerHTML=(D.eventos||[]).slice(0,18).map(e=>`<li class="${e.nivel==="alerta"?"alerta":""}"><span class="h">${DIA(e.quando)} ${BRT(e.quando)}</span><span class="q">${esc(nomeDe(e.agente))}</span><span class="a">${esc(e.acao)}</span></li>`).join("");
  $("numeros").innerHTML=`<div>Na fila: <b>${(c.fila||[]).length}</b></div><div>Agendados: <b>${(c.agendados||[]).length}</b></div><div>No ar: <b>${(c.publicados||[]).length}</b></div>`;
  $("chat").innerHTML=(D.conversa||[]).slice(0,30).map(m=>{const pa=m.para==="equipe"?"equipe":nomeDe(m.para);
    return`<li><canvas width="30" height="42" data-a="${esc(m.de)}"></canvas><div><div class="cq"><b>${esc(nomeDe(m.de))}</b> → ${esc(pa)}${m.lugar==="copa"?" · na copa":""} <span>${DIA(m.quando)} ${BRT(m.quando)}</span></div><div>${esc(m.texto)}</div></div></li>`}).join("")||`<li class="vazio" style="display:block">A conversa começa no próximo turno.</li>`;
  for(const k of document.querySelectorAll("#chat canvas"))avatar(k,k.dataset.a);
  $("licoes").innerHTML=(D.licoes||[]).slice(0,10).map(l=>`<li class="${l.tipo==="erro"?"alerta":""}"><span class="h">${DIA(l.quando)}</span><span class="a">${esc(l.texto)}</span></li>`).join("")||`<li class="vazio" style="display:block">Ainda sem números suficientes.</li>`;
  const txt={espera:`Hermes já deixou o próximo vídeo agendado no YouTube. O resto da equipe descansa até o turno das ${BRT(proxTurno())}.`,
    turno:`Turno em andamento (começou às ${D.turno?BRT(D.turno.desde):"—"}). Sala acesa e pontinhos piscando: quem está trabalhando agora.`,
    folga:"Equipe descansando. No próximo turno, se não houver vídeo agendado, eles produzem o próximo da fila.",
    off:"O escritório está desligado (arquivo LIGADO no GitHub)."}[S.modo];
  $("cena").textContent=LUG.gc.length?`Sem trabalho agora: ${LUG.gc.map(nomeDe).join(", ")} foram pra copa trocar ideia (conversa de verdade). Os outros descansam nas suas salas.`:txt;
  tick()}
function tick(){
  if(!D)return;
  const S=estadoCena();const now=Date.now();
  if(S.ag){const s=Math.max(0,Math.round((new Date(S.ag.quando)-now)/1e3));const h=Math.floor(s/3600),m=Math.floor(s%3600/60),ss=s%60;
    $("agoraRotulo").textContent="Próximo vídeo vai ao ar em";$("relogio").textContent=`${h}h ${String(m).padStart(2,"0")}m ${String(ss).padStart(2,"0")}s`;
    $("agoraQuando").textContent=`Agendado para ${DIA(S.ag.quando)} às ${BRT(S.ag.quando)} (horário de Brasília)`;$("agoraTitulo").textContent=S.ag.titulo}
  else{const p=(S.c.publicados||[])[0];const s=Math.max(0,Math.round((proxTurno()-now)/1e3));
    $("agoraRotulo").textContent=(S.c.fila||[]).length?"Próximo vídeo é produzido e agendado no turno em":"Fila vazia. Próximo turno em";
    $("relogio").textContent=`${Math.floor(s/3600)}h ${String(Math.floor(s%3600/60)).padStart(2,"0")}m`;
    $("agoraQuando").textContent=p?`Último no ar: ${DIA(p.quando)} às ${BRT(p.quando)}`:"Nenhum vídeo no ar ainda";
    $("agoraTitulo").textContent=(S.c.fila||[])[0]?`Próximo da fila: ${S.c.fila[0].titulo}`:"Sem vídeos prontos na fila"}
}

/* ================= engrenagem: personalizar ================= */
let ABA="agentes";
const TIPOS=[["setor","sala de trabalho"],["recepcao","recepção (mostra a fila)"],["gerencia","gerência (mostra o veredito)"],["publicacao","publicação (mostra o próximo horário)"],["servidores","servidores (mostra o turno)"],["copa","copa (quem está à toa vai pra cá)"],["reuniao","reunião (avisos para a equipe)"]];
const CORES=["#e07a5f","#9b5de5","#2a9d8f","#f4a261","#3a86ff","#ef476f","#06d6a0","#ffd166","#f15bb5","#7aa2c8","#4fd1c5"];
const novoId=p=>p+Date.now().toString(36)+Math.floor(Math.random()*99);
function novaSala(){const usados=new Set(CFG.salas.map(s=>s.cenario));const cen=(PADRAO.salas.find(s=>!usados.has(s.cenario))||PADRAO.salas[7]).cenario;
  const s={id:novoId("s"),nome:"NOVA SALA",cor:CORES[CFG.salas.length%CORES.length],cenario:cen,tipo:"setor",spot:[.5,.8]};CFG.salas.push(s);return s}
function novoAgente(){const usados=new Set(Object.values(CFG.agentes).map(g=>g.sprite));const base=Object.keys(PADRAO.agentes);
  const sp=base.find(b=>!usados.has(b))||base[0];const id=novoId("a");
  CFG.agentes[id]={nome:"Novo agente",cargo:"",cor:CORES[Object.keys(CFG.agentes).length%CORES.length],sprite:sp,sala:(CFG.salas[0]||{}).id||""};return id}
function abrirCfg(){$("cfg").classList.add("aberto");$("veu").classList.add("on");desenhaCfg()}
function fecharCfg(){$("cfg").classList.remove("aberto");$("veu").classList.remove("on")}
function mudou(reconstruir){salvar();if(reconstruir){montar();for(const a in AG)delete AG[a]}render();if(!D){LUG=lugares()}}
function opcoesSprites(atual){
  const base=["minerva","iris","herodoto","sherazade","tome","davinci","orfeu","lumiere","argos","hermes","victor"];
  const meus=Object.keys(CFG.imagens).filter(k=>k.startsWith("boneco_"));
  return[...base.map(b=>`<option value="${b}"${b===atual?" selected":""}>${esc(PADRAO.agentes[b]?PADRAO.agentes[b].nome:b)}</option>`),
    ...meus.map(m=>`<option value="img:${m}"${"img:"+m===atual?" selected":""}>enviado: ${esc(m.slice(7))}</option>`)].join("")}
function opcoesCenarios(atual){
  const base=PADRAO.salas.map(s=>s.cenario);const meus=Object.keys(CFG.imagens).filter(k=>k.startsWith("cenario_"));
  return[...base.map(b=>`<option value="${b}"${b===atual?" selected":""}>${esc(PADRAO.salas.find(s=>s.cenario===b).nome.toLowerCase())}</option>`),
    ...meus.map(m=>`<option value="img:${m}"${"img:"+m===atual?" selected":""}>enviado: ${esc(m.slice(8))}</option>`)].join("")}
function desenhaCfg(){
  for(const b of document.querySelectorAll(".abas button"))b.classList.toggle("on",b.dataset.aba===ABA);
  const C=$("cfgCorpo");let h="";
  if(ABA==="agentes"){
    h+=`<p class="nota">Mude nome, cargo, cor, boneco e sala de cada agente. Fica salvo neste navegador.</p><div class="bts"><button class="bt pri" id="novoAg">+ Novo personagem</button></div>`;
    if(!CFG.salas.length)h+=`<p class="nota">Crie uma sala primeiro (aba Salas) para ter onde colocar os personagens.</p>`;
    for(const a of Object.keys(CFG.agentes)){const g=CFG.agentes[a];
      h+=`<details style="--c:${g.cor}"><summary><canvas width="28" height="38" data-a="${a}"></canvas>${esc(g.nome)}<small>${esc(g.cargo||"")}</small></summary><div class="campos" data-ag="${a}">
        <div class="linha"><label>Nome<input type="text" data-k="nome" value="${esc(g.nome)}" maxlength="24"></label><label>Cargo<input type="text" data-k="cargo" value="${esc(g.cargo||"")}" maxlength="30"></label></div>
        <div class="linha"><label>Cor<input type="color" data-k="cor" value="${esc(g.cor)}"></label><label>Sala<select data-k="sala">${CFG.salas.length?"":`<option value="">(nenhuma sala)</option>`}${CFG.salas.map(s=>`<option value="${s.id}"${s.id===g.sala?" selected":""}>${esc(s.nome)}</option>`).join("")}</select></label></div>
        <label>Boneco<select data-k="sprite">${opcoesSprites(g.sprite)}</select></label>
        <label>Enviar outro boneco (imagem com fundo de uma cor só)<input type="file" accept="image/*" data-envia="boneco"></label>
        ${g.visitante?`<p class="nota">Visitante: aparece só quando manda um comando pelo painel.</p>`:""}
        <div class="bts"><button class="bt" data-apaga-ag="${a}">Apagar personagem</button></div>
      </div></details>`}}
  else if(ABA==="salas"){
    h+=`<p class="nota">Renomeie as plaquinhas, troque cores e cenários, mude a ordem e ajuste onde o boneco fica.</p><div class="bts"><button class="bt pri" id="novaSala">+ Nova sala</button></div>`;
    CFG.salas.forEach((s,i)=>{h+=`<details style="--c:${s.cor}"><summary>${esc(s.nome)}<small>${i+1}º</small></summary><div class="campos" data-sala="${s.id}">
      <label>Plaquinha<input type="text" data-k="nome" value="${esc(s.nome)}" maxlength="34"></label>
      <div class="linha"><label>Cor<input type="color" data-k="cor" value="${esc(s.cor)}"></label><label>Cenário<select data-k="cenario">${opcoesCenarios(s.cenario)}</select></label></div>
      <div class="linha"><label>Lugar do boneco (lado)<input type="range" min="0.15" max="0.85" step="0.01" data-k="sx" value="${s.spot[0]}"></label><label>Lugar do boneco (fundo/frente)<input type="range" min="0.55" max="0.95" step="0.01" data-k="sy" value="${s.spot[1]}"></label></div>
      <label>Enviar outro cenário (imagem isométrica, fundo de uma cor só)<input type="file" accept="image/*" data-envia="cenario"></label>
      <div class="linha"><label>Linha no escritório (0 = fundo)<input type="number" min="0" max="7" data-k="lin" value="${(s.pos||[0,0])[0]}"></label><label>Coluna<input type="number" min="0" max="7" data-k="col" value="${(s.pos||[0,0])[1]}"></label></div>
      <label>Tipo<select data-k="tipo">${TIPOS.map(([v,n])=>`<option value="${v}"${v===s.tipo?" selected":""}>${n}</option>`).join("")}</select></label>
      <div class="ordem2"><button data-mover="-1">↑ subir</button><button data-mover="1">↓ descer</button><button data-apaga-sala="${s.id}" style="margin-left:auto">Apagar sala</button></div>
    </div></details>`})}
  else{
    h+=`<div class="campos" style="padding:0">
      <label>Título<input type="text" id="cTitulo" value="${esc(CFG.titulo)}" maxlength="60"></label>
      <label>Subtítulo<input type="text" id="cSub" value="${esc(CFG.subtitulo)}" maxlength="120"></label>
      <label class="chk"><input type="checkbox" id="cNomes"${CFG.nomes?" checked":""}> Mostrar o nome em cima de cada um</label>
      <label class="chk"><input type="checkbox" id="cFx"${CFG.efeitos?" checked":""}> Efeitos nas salas (telas, luzes, vapor, poeira)</label>
      <label class="chk"><input type="checkbox" id="cDia"${CFG.luzDoDia?" checked":""}> Luz muda com o horário (dia, fim de tarde, noite)</label>
      <label>Velocidade das animações<input type="range" id="cVel" min="0.5" max="2" step="0.1" value="${CFG.velocidade}"></label>
      <div class="bts"><button class="bt pri" id="cExp">Exportar configuração</button><button class="bt" id="cZero">Começar do zero</button><label class="bt" style="display:inline-grid">Importar<input type="file" id="cImp" accept="application/json" hidden></label><button class="bt" id="cReset">Voltar ao padrão</button></div>
      <p class="nota">Tudo fica salvo neste navegador. Para levar para outro aparelho, exporte aqui e importe lá.</p></div>`}
  C.innerHTML=h;
  for(const k of C.querySelectorAll("summary canvas"))avatar(k,k.dataset.a);
}
function lerArquivo(f){return new Promise((ok,ruim)=>{const r=new FileReader();r.onload=()=>ok(r.result);r.onerror=ruim;r.readAsDataURL(f)})}
function carregarImg(u){return new Promise((ok,ruim)=>{const i=new Image();i.onload=()=>ok(i);i.onerror=ruim;i.src=u})}
/* transforma uma imagem com fundo liso em pixel art: recorta o fundo a partir das bordas, reduz e limita a paleta */
function paraPixel(im,altura,cores,quadro){
  const W=im.naturalWidth,H=im.naturalHeight;const c=document.createElement("canvas");c.width=W;c.height=H;const g=c.getContext("2d");g.drawImage(im,0,0);const d=g.getImageData(0,0,W,H).data;
  const bg=[d[(4*W+4)*4],d[(4*W+4)*4+1],d[(4*W+4)*4+2]];const tom=(r,gg,b)=>{const s=r+gg+b+1;return[r/s,gg/s,b/s]};const tb=tom(...bg);
  const pf=i=>{const a=d[i]-bg[0],b=d[i+1]-bg[1],cc=d[i+2]-bg[2];if(a*a+b*b+cc*cc<50*50)return true;const t=tom(d[i],d[i+1],d[i+2]);const dt=Math.abs(t[0]-tb[0])+Math.abs(t[1]-tb[1])+Math.abs(t[2]-tb[2]);const br=(d[i]+d[i+1]+d[i+2])/(bg[0]+bg[1]+bg[2]+1);return dt<.07&&br<1.05&&br>.3};
  const m=new Uint8Array(W*H);const st=[];for(let x=0;x<W;x++)st.push(x,(H-1)*W+x);for(let y=0;y<H;y++)st.push(y*W,y*W+W-1);
  while(st.length){const p=st.pop();if(m[p]||!pf(p*4))continue;m[p]=1;const x=p%W;if(x>0)st.push(p-1);if(x<W-1)st.push(p+1);if(p>=W)st.push(p-W);if(p<W*(H-1))st.push(p+W)}
  let x0=W,y0=H,x1=0,y1=0;for(let y=0;y<H;y++)for(let x=0;x<W;x++)if(!m[y*W+x]){if(x<x0)x0=x;if(x>x1)x1=x;if(y<y0)y0=y;if(y>y1)y1=y}
  if(x1<x0)throw new Error("não achei nada na imagem");
  let es=altura/(y1-y0+1);if(quadro&&(x1-x0+1)*es>124)es=124/(x1-x0+1);
  const tw=Math.max(1,Math.round((x1-x0+1)*es)),th=Math.max(1,Math.round((y1-y0+1)*es));const out=new Array(tw*th).fill(null);
  for(let ty=0;ty<th;ty++)for(let tx=0;tx<tw;tx++){const cnt=new Map();let n=0,tot=0;const sx0=Math.floor(x0+tx/es),sx1=Math.max(Math.floor(x0+(tx+1)/es),sx0+1),sy0=Math.floor(y0+ty/es),sy1=Math.max(Math.floor(y0+(ty+1)/es),sy0+1);
    for(let y=sy0;y<sy1;y++)for(let x=sx0;x<sx1;x++){tot++;if(m[y*W+x])continue;n++;const i=(y*W+x)*4;const k=((d[i]>>3)<<10)|((d[i+1]>>3)<<5)|(d[i+2]>>3);cnt.set(k,(cnt.get(k)||0)+1)}
    if(n/tot>.5){let bk=0,bv=-1;for(const[k,v]of cnt)if(v>bv){bv=v;bk=k}out[ty*tw+tx]=[(bk>>10)*8+4,((bk>>5)&31)*8+4,(bk&31)*8+4]}}
  const px=out.filter(Boolean);let cen=[];for(let k=0;k<cores;k++)cen.push(px[Math.floor((k+.5)*px.length/cores)].slice());
  for(let it=0;it<10;it++){const s=cen.map(()=>[0,0,0,0]);for(const p of px){let bi=0,bd=1e9;cen.forEach((q,j)=>{const e=(p[0]-q[0])**2+(p[1]-q[1])**2+(p[2]-q[2])**2;if(e<bd){bd=e;bi=j}});s[bi][0]+=p[0];s[bi][1]+=p[1];s[bi][2]+=p[2];s[bi][3]++}cen=cen.map((q,j)=>s[j][3]?[s[j][0]/s[j][3],s[j][1]/s[j][3],s[j][2]/s[j][3]]:q)}
  const perto=p=>{let bi=0,bd=1e9;cen.forEach((q,j)=>{const e=(p[0]-q[0])**2+(p[1]-q[1])**2+(p[2]-q[2])**2;if(e<bd){bd=e;bi=j}});return cen[bi]};
  const QW=quadro?128:tw,QH=quadro?128:th,o=document.createElement("canvas");o.width=QW;o.height=QH;const og=o.getContext("2d");const id=og.createImageData(QW,QH);
  const ox=quadro?Math.round((128-tw)/2):0,oy=quadro?124-th:0;
  for(let y=0;y<th;y++)for(let x=0;x<tw;x++){const p=out[y*tw+x];if(!p)continue;const q=perto(p);const i=((oy+y)*QW+ox+x)*4;id.data[i]=q[0];id.data[i+1]=q[1];id.data[i+2]=q[2];id.data[i+3]=255}
  og.putImageData(id,0,0);return o.toDataURL("image/png")}
async function enviar(input,tipo,dono){
  const f=input.files&&input.files[0];if(!f)return;
  try{const im=await carregarImg(await lerArquivo(f));
    const url=tipo==="boneco"?paraPixel(im,107,32,true):paraPixel(im,250,48,false);
    const chave=(tipo==="boneco"?"boneco_":"cenario_")+(f.name.replace(/\.[^.]+$/,"").replace(/[^\w-]+/g,"").slice(0,20)||"img")+"_"+Date.now().toString(36).slice(-4);
    CFG.imagens[chave]=url;
    if(tipo==="boneco")CFG.agentes[dono].sprite="img:"+chave;else salaPorId(dono).cenario="img:"+chave;
    mudou(false);desenhaCfg()}
  catch(e){alert("Não consegui transformar essa imagem: "+e.message)}}
function ligarCfg(){
  $("abrirCfg").addEventListener("click",abrirCfg);$("fecharCfg").addEventListener("click",fecharCfg);$("veu").addEventListener("click",fecharCfg);
  document.addEventListener("keydown",e=>{if(e.key==="Escape")fecharCfg()});
  for(const b of document.querySelectorAll(".abas button"))b.addEventListener("click",()=>{ABA=b.dataset.aba;desenhaCfg()});
  const C=$("cfgCorpo");
  C.addEventListener("input",e=>{const el=e.target;const camp=el.closest(".campos");if(!camp)return;
    if(camp.dataset.ag){const g=CFG.agentes[camp.dataset.ag];const k=el.dataset.k;if(!k)return;g[k]=el.value;
      if(k==="nome"||k==="cor"){const sm=camp.parentElement.querySelector("summary");if(k==="cor")camp.parentElement.style.setProperty("--c",el.value)}
      mudou(false)}
    else if(camp.dataset.sala){const s=salaPorId(camp.dataset.sala);const k=el.dataset.k;if(!k)return;
      if(k==="sx")s.spot=[+el.value,s.spot[1]];else if(k==="sy")s.spot=[s.spot[0],+el.value];
      else if(k==="lin"||k==="col"){const p=s.pos||[0,0];s.pos=k==="lin"?[Math.max(0,+el.value||0),p[1]]:[p[0],Math.max(0,+el.value||0)];
        const outra=CFG.salas.find(x=>x!==s&&x.pos&&x.pos[0]===s.pos[0]&&x.pos[1]===s.pos[1]);if(outra)outra.pos=null;   // quem estava lá vai pra uma casa livre
        CFG.decor=(CFG.decor||[]).filter(d=>!(d.pos[0]===s.pos[0]&&d.pos[1]===s.pos[1]));for(const a in AG)delete AG[a];placas()}
      else s[k]=el.value;
      if(k==="nome"||k==="cor"){placas();camp.parentElement.style.setProperty("--c",s.cor)}
      if(k==="sx"||k==="sy"){for(const a in AG)if(AG[a].local===s.id&&!AG[a].passo)AG[a].alvoLivre=null}
      mudou(false)}
    else{CFG.titulo=$("cTitulo")?$("cTitulo").value:CFG.titulo;CFG.subtitulo=$("cSub")?$("cSub").value:CFG.subtitulo;
      if($("cNomes"))CFG.nomes=$("cNomes").checked;if($("cFx"))CFG.efeitos=$("cFx").checked;if($("cDia"))CFG.luzDoDia=$("cDia").checked;if($("cVel"))CFG.velocidade=+$("cVel").value;
      $("titulo").textContent=CFG.titulo;mudou(false)}});
  C.addEventListener("change",e=>{const el=e.target;
    if(el.dataset.envia){const camp=el.closest(".campos");enviar(el,el.dataset.envia,camp.dataset.ag||camp.dataset.sala);return}
    if(el.id==="cImp"){const f=el.files[0];if(!f)return;f.text().then(t=>{const s=JSON.parse(t);if(s.versao!==1)throw new Error("arquivo de outra versão");localStorage.setItem(CHAVE,t);CFG=carregar();mudou(true);desenhaCfg()}).catch(er=>alert("Não consegui importar: "+er.message));return}
    if(el.dataset.k==="sala"||el.dataset.k==="sprite"||el.dataset.k==="cenario"||el.dataset.k==="tipo"){mudou(false);desenhaCfg()}});
  C.addEventListener("click",e=>{const el=e.target;
    if(el.id==="novaSala"){const s=novaSala();mudou(true);desenhaCfg();const d=C.querySelector(`[data-sala="${s.id}"]`);if(d){d.parentElement.open=true;d.parentElement.scrollIntoView({block:"center"})}return}
    if(el.id==="novoAg"){const id=novoAgente();mudou(false);desenhaCfg();const d=C.querySelector(`[data-ag="${id}"]`);if(d){d.parentElement.open=true;d.parentElement.scrollIntoView({block:"center"})}return}
    if(el.dataset.apagaSala){const s=salaPorId(el.dataset.apagaSala);if(!s||!confirm(`Apagar a sala "${s.nome}"? Quem trabalha nela vai para outra sala.`))return;
      CFG.salas=CFG.salas.filter(x=>x.id!==s.id);for(const a in CFG.agentes)if(CFG.agentes[a].sala===s.id)CFG.agentes[a].sala=(CFG.salas[0]||{}).id||"";mudou(true);desenhaCfg();return}
    if(el.dataset.apagaAg){const g=CFG.agentes[el.dataset.apagaAg];if(!g||!confirm(`Apagar "${g.nome}" do escritório?`))return;delete CFG.agentes[el.dataset.apagaAg];delete AG[el.dataset.apagaAg];mudou(false);desenhaCfg();return}
    if(el.id==="cZero"){if(!confirm("Começar do zero? O escritório fica vazio (sem salas e sem personagens) e você monta do jeito que quiser."))return;CFG.salas=[];CFG.agentes={};mudou(true);desenhaCfg();return}
    if(el.dataset.mover){e.preventDefault();const id=el.closest(".campos").dataset.sala;const i=CFG.salas.findIndex(s=>s.id===id);const j=i+(+el.dataset.mover);if(j<0||j>=CFG.salas.length)return;const t=CFG.salas[i];CFG.salas[i]=CFG.salas[j];CFG.salas[j]=t;mudou(true);desenhaCfg();return}
    if(el.id==="cExp"){const b=new Blob([JSON.stringify(CFG,null,1)],{type:"application/json"});const a=document.createElement("a");a.href=URL.createObjectURL(b);a.download="escritorio-config.json";a.click();setTimeout(()=>URL.revokeObjectURL(a.href),2000)}
    if(el.id==="cReset"){if(confirm("Voltar tudo ao padrão? As personalizações deste navegador serão apagadas.")){localStorage.removeItem(CHAVE);CFG=carregar();mudou(true);desenhaCfg()}}});
}

/* ================= início ================= */
function enviarCmd(t){t=(t||"").trim();if(!t)return;window.open("https://github.com/azndgaf/potinho-estudio/issues/new?title="+encodeURIComponent(t)+"&body="+encodeURIComponent("Comando para o escritório: confirme em Create."),"_blank","noopener")}
$("formCmd")&&$("formCmd").addEventListener("submit",ev=>{ev.preventDefault();enviarCmd($("cmd").value);$("cmd").value=""});
for(const b of document.querySelectorAll(".atalhos button"))b.addEventListener("click",()=>enviarCmd(b.dataset.c));
$("titulo").textContent=CFG.titulo;
montar();ligarCfg();LUG=lugares();buscar();
for(const k of ["decor_lounge","decor_cafe","decor_jardim"])img(k);
for(const a in CFG.agentes){img(CFG.agentes[a].sprite);img(CFG.agentes[a].sprite+"_anda");img(CFG.agentes[a].sprite+"_trab")}
if(matchMedia("(prefers-reduced-motion:reduce)").matches)CFG.velocidade=Math.min(CFG.velocidade,.6);
window.__esc={AG,profundidade,get PR(){return PR}};   // só para testes
requestAnimationFrame(quadro);
setInterval(()=>{LUG=lugares();if(D){tick();if(erroRede>2)$("chipDados").textContent="sem conexão com o GitHub, tentando de novo"}},1000);
setInterval(()=>{if(D)render()},60000);
}
