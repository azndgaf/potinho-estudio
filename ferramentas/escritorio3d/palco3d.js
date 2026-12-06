/* ================= o escritório em 3D: cenário de verdade, câmera que gira, bonecos 2D virados para a câmera ================= */
const AG={}; // estado de cada boneco (posição no chão: x = eixo das colunas, y = eixo das linhas)
const PASSO=16,SALA=12;            // casa do grid: sala de 12x12 + corredor de 4 (unidades do mundo; 1 lajota = 4)
const ALT_PAREDE=.78;              // as paredes do pacote têm 4 de altura; 3,1 deixa a sala aconchegante
const PONTOS_COPA=[[-2.3,1],[1.5,1],[-.4,2.3],[2.4,2.6],[-2.4,-2.4]];   // em volta da mesa, perto do sofá e da pia
let PR={rows:4,cols:4,salas:{},decor:{}};
let LUG={L:{},S:{modo:"folga"},gc:[],reu:null};
let CV=null;
const HORA_TESTE=+(new URLSearchParams(location.search).get("hora")||NaN);
function horaAgora(t){return isNaN(HORA_TESTE)?horaBRT(t)+minBRT(t)/60:HORA_TESTE}
function ceuCor(t){const h=horaAgora(t);
  if(h<5.5||h>=20)return["#0b1230","#1c2752"];if(h<7)return["#f3b58c","#9fc0de"];if(h>=17.5)return["#e98a55","#5b6aa6"];return["#6fb7e6","#cfe9f7"]}
function rnd(i){const x=Math.sin(i*127.1+311.7)*43758.5453;return x-Math.floor(x)}
const no=(i,j)=>({x:j*PASSO+2,y:i*PASSO+2});            // cruzamento de corredores (linha i, coluna j)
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
  PR={rows,cols,salas:{},decor:{},W:cols*PASSO+4,H:rows*PASSO+4};
  const poe=p=>({r:p[0],c:p[1],x:p[1]*PASSO+4,y:p[0]*PASSO+4,w:SALA,h:SALA,cx:p[1]*PASSO+10,cy:p[0]*PASSO+10});
  for(const s of CFG.salas)PR.salas[s.id]={s,...poe(P[s.id])};
  for(const d of (CFG.decor||[]))if(P["_"+d.id])PR.decor[d.id]={d,...poe(P["_"+d.id])};
}
const caixaSala=id=>PR.salas[id]||null;
function arranjo(s){return ARRANJOS[s&&s.cenario]||ARRANJOS.generico}
function pontoNaSala(id,a,lista){
  const b=caixaSala(id),s=salaPorId(id)||{};const L=arranjo(s);let[x,z]=L.spot;
  if(Array.isArray(s.spot)){x+=(s.spot[0]-.5)*9;z+=(s.spot[1]-.8)*9}
  const i=Math.max(0,lista.indexOf(a)),n=lista.length;
  if(s.tipo==="copa"){const o=PONTOS_COPA[i%PONTOS_COPA.length];x=o[0];z=o[1]}
  else if(n>1){x+=(i-(n-1)/2)*1.5;z+=(i%2)*.5}
  x=Math.max(-4.6,Math.min(4.6,x));z=Math.max(-4.6,Math.min(4.7,z));
  return{x:b.cx+x,y:b.cy+z}}
function saidaSala(id){const b=PR.salas[id];return{x:b.cx,y:b.cy+4.4}}        // logo depois da porta, ainda dentro
function portaFora(id){const b=PR.salas[id];return{x:b.cx,y:(b.r+1)*PASSO+2}}   // no corredor, em frente à porta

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
  for(const a in FORCAR)if(L[a]&&salaPorId(FORCAR[a]))L[a].sala=FORCAR[a];   // só para testes
  return{L,S,gc,reu}}
const FORCAR={};
function proximoPasso(st){st.passo=st.plano.shift()||null;if(!st.passo){st.local=st.destino;st.andando=false;st.prox=Date.now()+4000+Math.random()*6000}}
/* corredores: as linhas entre as casas do grid. Sai pela porta, anda pelos corredores, entra pela porta */
function rota(i1,j1,i2,j2){const p=[];let i=i1,j=j1;while(i!==i2){i+=Math.sign(i2-i);p.push(no(i,j))}while(j!==j2){j+=Math.sign(j2-j);p.push(no(i,j))}return p}
function planejar(st,dest){
  const B=PR.salas[dest];if(!B)return;const plano=[];let i0,j0;
  if(st.local&&PR.salas[st.local]){const A=PR.salas[st.local];plano.push({a:"ir",...saidaSala(st.local)},{a:"ir",...portaFora(st.local)});i0=A.r+1;j0=A.c+1;plano.push({a:"ir",...no(i0,j0)})}
  else{i0=PR.rows;j0=PR.cols;plano.push({a:"ir",...no(i0,j0)})}   // quem chega de fora entra pela porta principal
  for(const p of rota(i0,j0,B.r+1,B.c+1))plano.push({a:"ir",...p});
  plano.push({a:"ir",...portaFora(dest)},{a:"ir",...saidaSala(dest)},{a:"sala",id:dest});
  st.plano=plano;st.destino=dest;st.local=null;proximoPasso(st)}
const INICIO=Date.now();
function anda(st,alvo,v){const dx=alvo.x-st.x,dy=alvo.y-st.y,d=Math.hypot(dx,dy);st.andando=true;
  if(d>1e-4){st.vx=dx/d;st.vy=dy/d}
  if(d<=v){st.x=alvo.x;st.y=alvo.y;return true}st.x+=dx/d*v;st.y+=dy/d*v;return false}
function atualiza(dt,t){
  if(!D&&t-INICIO<4000)return;
  const pos={};for(const a in LUG.L)(pos[LUG.L[a].sala]=pos[LUG.L[a].sala]||[]).push(a);
  for(const a in LUG.L){const info=LUG.L[a];if(!PR.salas[info.sala])continue;const lista=pos[info.sala];
    let st=AG[a];
    if(!st){
      if(a==="victor"&&CFG.agentes[a].visitante){st=AG[a]={x:PR.cols*PASSO+2,y:PR.rows*PASSO+13,vx:0,vy:-1,local:null,destino:null,plano:[],passo:null,fase:rnd(a.length)*9000,pose:"espera",prox:0};planejar(st,info.sala)}
      else{const p=pontoNaSala(info.sala,a,lista);st=AG[a]={x:p.x,y:p.y,vx:0,vy:1,local:info.sala,destino:info.sala,plano:[],passo:null,fase:rnd(a.length)*9000,pose:info.pose,prox:t+3000+rnd(a.length*3)*6000}}}
    st.pose=info.pose;
    if(st.destino!==info.sala)planejar(st,info.sala);
    const v=2.3*CFG.velocidade*dt/1000;
    if(st.passo){const alvo=st.passo.a==="ir"?st.passo:pontoNaSala(st.passo.id,a,lista);if(anda(st,alvo,v))proximoPasso(st)}
    else if(st.local===info.sala){
      const base=pontoNaSala(info.sala,a,lista);const tipo=(salaPorId(info.sala)||{}).tipo;
      if(st.alvoLivre){if(anda(st,st.alvoLivre,v*.6)){st.alvoLivre=null;st.andando=false;st.prox=t+5000+rnd(t+a.length)*9000}}
      else{st.andando=false;
        if(st.pose!=="espera"||tipo==="reuniao"){if(Math.hypot(st.x-base.x,st.y-base.y)>.05)st.alvoLivre={x:base.x,y:base.y}}
        else if(t>st.prox){const r=tipo==="copa"?.25:1.2;st.alvoLivre={x:base.x+(rnd(t+a.length*7)*2-1)*r,y:base.y+(rnd(t+a.length*7+1)*2-1)*r*.45}}
        else if(Math.hypot(st.x-base.x,st.y-base.y)>3)st.alvoLivre={x:base.x,y:base.y}}}
  }
  for(const a in AG)if(!LUG.L[a]){delete AG[a];if(R3&&R3.bonecos[a]){R3.mundo.remove(R3.bonecos[a].grupo);delete R3.bonecos[a]}}
}
function profundidade(st){return st.x+st.y}   // só para os testes antigos

/* ================= cenário 3D ================= */
const MODELOS=window.MODELOS_3D||{};          // nome -> arquivo (gerado pelo montador)
const BASE3D="3d/";
let R3=null;
const carregador=new GLTFLoader();
const CACHE_GLTF=new Map(),MAT_PACOTE=new Map();
THREE.Cache.enabled=true;
function texturaPacote(p){
  let m=MAT_PACOTE.get(p);if(m)return m;
  const arq={moveis:"furniturebits_texture.png",cozinha:"restaurantbits_texture.png",masmorra:"dungeon_texture.png",halloween:"halloweenbits_texture.png",cidade:"citybits_texture.png",medieval:"hexagons_medieval.png",prototipo:"prototypebits_texture.png",espaco:"spacebits_texture.png"}[p];
  const tx=new THREE.TextureLoader().load(BASE3D+p+"/"+arq);tx.flipY=false;tx.colorSpace=THREE.SRGBColorSpace;tx.magFilter=THREE.NearestFilter;
  m=new THREE.MeshLambertMaterial({map:tx});if(p==="medieval")m.color=new THREE.Color(0xffffff);MAT_PACOTE.set(p,m);return m}
const PAREDE_RE=/masmorra\/(wall|pillar|column)/;
function matParede(){let m=MAT_PACOTE.get("parede");if(!m){m=texturaPacote("masmorra").clone();m.color=new THREE.Color(2.05,1.85,1.55);MAT_PACOTE.set("parede",m)}return m}
function modelo(nome){ // Promise do modelo-base (geometria pronta, material do pacote, apoiado no chão)
  let pr=CACHE_GLTF.get(nome);if(pr)return pr;
  const arq=MODELOS[nome];if(!arq){pr=Promise.resolve(null);CACHE_GLTF.set(nome,pr);return pr}
  const pacote=nome.split("/")[0];
  pr=new Promise(ok=>carregador.load(BASE3D+arq,g=>{const r=g.scene;const mat=PAREDE_RE.test(nome)?matParede():texturaPacote(pacote);
      r.traverse(o=>{if(o.isMesh){if(o.material&&o.material.map&&o.material.map!==mat.map)o.material.map.dispose();o.material=mat;o.castShadow=true;o.receiveShadow=true}});ok(r)},undefined,()=>ok(null)));
  CACHE_GLTF.set(nome,pr);return pr}
/* coloca um modelo num grupo: x/z no chão do grupo, rotação em graus, escala, altura */
function poe(grupo,nome,x,z,rot=0,esc=1,y=0,ao){
  const ancora=new THREE.Group();ancora.position.set(x,y,z);ancora.rotation.y=rot*Math.PI/180;
  if(Array.isArray(esc))ancora.scale.set(esc[0],esc[1],esc[2]);else ancora.scale.setScalar(esc);
  grupo.add(ancora);
  modelo(nome).then(m=>{if(!m)return;const c=m.clone(true);ancora.add(c);if(ao)ao(c,ancora)});
  return ancora}
/* peças feitas aqui mesmo (telas, servidores, cavaletes...) */
const CORES3D={};
function matCor(cor,em){const k=cor+"|"+(em||"");let m=CORES3D[k];if(!m){m=CORES3D[k]=em?new THREE.MeshLambertMaterial({color:cor,emissive:em}):new THREE.MeshLambertMaterial({color:cor})}return m}
const GEO_CAIXA=new THREE.BoxGeometry(1,1,1);
function bloco(g,w,h,d,cor,x,y,z,rot=0,mat){const m=new THREE.Mesh(GEO_CAIXA,mat||matCor(cor));m.scale.set(w,h,d);m.position.set(x,y+h/2,z);m.rotation.y=rot*Math.PI/180;m.castShadow=true;m.receiveShadow=true;g.add(m);return m}
function cilindro(g,r,h,cor,x,y,z,seg=12,mat){const m=new THREE.Mesh(new THREE.CylinderGeometry(r,r,h,seg),mat||matCor(cor));m.position.set(x,y+h/2,z);m.castShadow=true;g.add(m);return m}
function texCanvas(w,h,des){const c=document.createElement("canvas");c.width=w;c.height=h;const x=c.getContext("2d");des(x,w,h);const t=new THREE.CanvasTexture(c);t.colorSpace=THREE.SRGBColorSpace;t.magFilter=THREE.NearestFilter;t.minFilter=THREE.LinearFilter;t.generateMipmaps=false;return t}
function placaTex(g,w,h,tex,x,y,z,rot=0,emiss=false){ // um quadro plano (pendurado na parede, de frente para +z)
  const mat=emiss?new THREE.MeshBasicMaterial({map:tex,toneMapped:false}):new THREE.MeshLambertMaterial({map:tex});
  const m=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mat);m.position.set(x,y,z);m.rotation.y=rot*Math.PI/180;g.add(m);return m}
/* tela de computador: base, haste, moldura e a tela que acende quando alguém trabalha */
function monitor(g,x,y,z,rot=0,w=1.15,h=.72,cor="#3fd7c0"){
  const p=new THREE.Group();p.position.set(x,y,z);p.rotation.y=rot*Math.PI/180;g.add(p);
  bloco(p,.42,.04,.3,"#2a2d35",0,0,0);bloco(p,.08,.34,.08,"#2a2d35",0,.04,-.04);
  bloco(p,w+.08,h+.08,.08,"#1d2027",0,.36,-.06);
  const mt=new THREE.MeshBasicMaterial({color:"#0d2a2a"});const tela=new THREE.Mesh(new THREE.PlaneGeometry(w,h),mt);tela.position.set(0,.36+(h+.08)/2,-.015);p.add(tela);
  R3.telas.push({mat:mt,cor:new THREE.Color(cor),sala:g.userData.sala,fase:Math.random()*9,sempre:false});
  return p}
function teclado(g,x,y,z,rot=0){bloco(g,.8,.04,.28,"#30333b",x,y,z,rot)}
function rack(g,x,z,rot=0){
  const p=new THREE.Group();p.position.set(x,0,z);p.rotation.y=rot*Math.PI/180;g.add(p);
  bloco(p,1.5,3,1.1,"#23262e",0,0,0);bloco(p,1.36,2.8,.04,"#14161b",0,.1,.56);
  for(let r=0;r<9;r++){bloco(p,1.2,.05,.03,"#3a3f4a",0,.3+r*.29,.585);
    for(let k=0;k<5;k++){const m=new THREE.MeshBasicMaterial({color:"#22ff88"});const led=new THREE.Mesh(GEO_CAIXA,m);led.scale.set(.06,.05,.02);led.position.set(-.5+k*.1,.4+r*.29,.6);p.add(led);
      R3.leds.push({mat:m,fase:Math.random()*20,per:.25+Math.random()*1.2,cor:Math.random()>.35?0x22ff88:0x45a8ff})}}
  return p}
function cavalete(g,x,z,rot,pintura){
  const p=new THREE.Group();p.position.set(x,0,z);p.rotation.y=rot*Math.PI/180;g.add(p);
  const pe=(a,b,c)=>{const m=bloco(p,.08,2.3,.08,"#8a5a32",a,0,b);m.rotation.x=c};pe(-.45,.1,-.08);pe(.45,.1,-.08);pe(0,-.55,.28);
  bloco(p,1.1,.06,.16,"#8a5a32",0,.82,.08);
  const t=placaTex(p,1.05,.8,pintura,0,1.3,.12);t.rotation.x=-.08;bloco(p,1.12,.86,.05,"#f1e7d2",0,.86,.08).rotation.x=-.08;
  return p}
function pintura(k){return texCanvas(64,48,(x,w,h)=>{const P=[["#7fb3d5","#f6d186","#5d8a4a","#2f5d3a"],["#e8b87a","#c45b3c","#6b3d2a","#f3e1b8"],["#3d405b","#e07a5f","#f2cc8f","#81b29a"]][k%3];
  x.fillStyle=P[0];x.fillRect(0,0,w,h*.55);x.fillStyle=P[1];x.beginPath();x.arc(w*.7,h*.25,6,0,7);x.fill();x.fillStyle=P[2];x.fillRect(0,h*.55,w,h);x.fillStyle=P[3];
  for(let i=0;i<5;i++){x.beginPath();x.moveTo(i*14,h*.62);x.lineTo(i*14+9,h*.35);x.lineTo(i*14+18,h*.62);x.fill()}
  if(k===1){x.fillStyle="#3b2a20";x.beginPath();x.ellipse(w/2,h*.5,10,14,0,0,7);x.fill();x.fillStyle="#e2b48e";x.beginPath();x.ellipse(w/2,h*.38,6,7,0,0,7);x.fill()}})}
function cortica(){return texCanvas(96,64,(x,w,h)=>{x.fillStyle="#b9875a";x.fillRect(0,0,w,h);for(let i=0;i<220;i++){x.fillStyle=Math.random()>.5?"#a87648":"#c99a6c";x.fillRect(Math.random()*w,Math.random()*h,1,1)}
  const pts=[];for(let i=0;i<7;i++){const px=8+Math.random()*(w-26),py=6+Math.random()*(h-22);pts.push([px+8,py+3]);x.fillStyle=["#fffbe8","#fff3a8","#e8f1ff"][i%3];x.fillRect(px,py,17,14);x.fillStyle="#9aa3ad";for(let l=0;l<3;l++)x.fillRect(px+2,py+4+l*3,12,1)}
  x.strokeStyle="#d22b2b";x.lineWidth=1;x.beginPath();pts.forEach((p,i)=>i?x.lineTo(p[0],p[1]):x.moveTo(p[0],p[1]));x.stroke();for(const p of pts){x.fillStyle="#e33";x.fillRect(p[0]-1,p[1]-1,2,2)}})}
function calendario(){return texCanvas(96,72,(x,w,h)=>{x.fillStyle="#fffdf6";x.fillRect(0,0,w,h);x.fillStyle="#d64545";x.fillRect(0,0,w,13);x.fillStyle="#fff";x.font="bold 9px monospace";x.fillText("DEZEMBRO",22,10);
  x.strokeStyle="#c9c2b2";for(let c=0;c<=7;c++){x.beginPath();x.moveTo(c*13.7,13);x.lineTo(c*13.7,h);x.stroke()}for(let r=0;r<=5;r++){x.beginPath();x.moveTo(0,13+r*11.8);x.lineTo(w,13+r*11.8);x.stroke()}
  for(const[c,r,cor]of[[1,1,"#f6c445"],[3,2,"#4cc38a"],[5,2,"#f6c445"],[2,3,"#4c8ec3"],[6,4,"#f6c445"],[0,4,"#4cc38a"]]){x.fillStyle=cor;x.fillRect(c*13.7+2,13+r*11.8+2,10,8)}})}
function quadroBranco(){return texCanvas(96,56,(x,w,h)=>{x.fillStyle="#f7f8fa";x.fillRect(0,0,w,h);x.strokeStyle="#2f6fd6";x.lineWidth=2;x.beginPath();x.moveTo(8,44);x.lineTo(26,30);x.lineTo(42,36);x.lineTo(62,16);x.lineTo(86,10);x.stroke();
  x.fillStyle="#e2574c";x.fillRect(10,8,22,4);x.fillStyle="#9aa3ad";x.fillRect(10,15,30,2);x.fillRect(10,19,24,2);x.strokeStyle="#4cc38a";x.strokeRect(60,32,26,16)})}
function relogio(g,x,y,z,rot=0){
  const p=new THREE.Group();p.position.set(x,y,z);p.rotation.y=rot*Math.PI/180;g.add(p);
  const aro=new THREE.Mesh(new THREE.CylinderGeometry(.42,.42,.08,20),matCor("#6b4a2e"));aro.rotation.x=Math.PI/2;p.add(aro);
  const face=new THREE.Mesh(new THREE.CircleGeometry(.36,20),matCor("#fbf6ea"));face.position.z=.045;p.add(face);
  const ponteiro=(c,l,w)=>{const h=new THREE.Group();h.position.z=.05;const m=new THREE.Mesh(GEO_CAIXA,matCor(c));m.scale.set(w,l,.01);m.position.y=l/2;h.add(m);p.add(h);return h};
  R3.relogios.push({h:ponteiro("#222",.2,.05),m:ponteiro("#222",.3,.03)});return p}
function espuma(g,x,y,z,rot,w,h){const p=new THREE.Group();p.position.set(x,y,z);p.rotation.y=rot*Math.PI/180;g.add(p);
  const nx=Math.round(w/.5),ny=Math.round(h/.5);for(let i=0;i<nx;i++)for(let j=0;j<ny;j++){const m=bloco(p,.44,.44,.12,(i+j)%2?"#2c4f9e":"#2a478c",-w/2+.25+i*.5,j*.5,0);m.castShadow=false}return p}
function moldura(g,x,y,z,rot,w,h,k){const p=new THREE.Group();p.position.set(x,y,z);p.rotation.y=rot*Math.PI/180;g.add(p);
  bloco(p,w+.16,h+.16,.08,"#6b4426",0,-(h+.16)/2,0);bloco(p,w+.04,h+.04,.1,"#c9a45c",0,-(h+.04)/2,.005);placaTex(p,w,h,pintura(k),0,0,.07);return p}
function plantaVaso(g,x,z,esc=1){poe(g,["moveis/cactus_medium_A","moveis/cactus_medium_B","moveis/cactus_small_A"][Math.floor(rnd(x*7+z*3)*3)],x,z,rnd(x+z)*360,esc)}
function luzNoAr(g,x,y,z,rot=0){const m=new THREE.MeshBasicMaterial({color:"#551515"});bloco(g,1.1,.4,.12,"#1b1b1b",x,y,z,rot);const t=new THREE.Mesh(new THREE.PlaneGeometry(.95,.28),m);t.position.set(x,y+.2,z+.07);t.rotation.y=rot*Math.PI/180;g.add(t);
  const tx=texCanvas(64,20,(c,w,h)=>{c.fillStyle="#fff";c.font="bold 14px monospace";c.fillText("NO AR",8,15)});m.map=tx;R3.noAr.push({mat:m,sala:g.userData.sala})}
function vapor(g,x,y,z){R3.vapores.push({g,x,y,z,p:[...Array(5)].map((_,i)=>{const s=new THREE.Mesh(new THREE.SphereGeometry(.07,6,4),new THREE.MeshBasicMaterial({color:"#ffffff",transparent:true,opacity:.5,depthWrite:false}));g.add(s);return{s,k:i/5}})})}

/* ===== o que vai dentro de cada sala (coordenadas da sala: centro 0,0; fundo em z=-5,5; porta na frente, z=+5,5) ===== */
const ARRANJOS={
 sala_pautas:{piso:"masmorra/floor_wood_large",spot:[0,2.2],monta(g){
   poe(g,"moveis/shelf_B_large_decorated",-3.2,-5.45,0,1.2,1.4);poe(g,"moveis/shelf_B_large_decorated",-3.2,-5.45,0,1.2,2.4);
   poe(g,"moveis/cabinet_medium_decorated",3.6,-5,0,1.1);poe(g,"moveis/cabinet_medium_decorated",5,-2.8,-90,1.1);
   const q=placaTex(g,2.6,1.7,cortica(),.6,2,-5.42);bloco(g,2.8,1.9,.06,"#6b4a2e",.6,1.05,-5.5);
   poe(g,"masmorra/table_medium",0,-.6,90,[1.1,.95,1]);poe(g,"moveis/book_set",-.5,-.9,20,1,1);poe(g,"masmorra/candle_triple",.6,-.9,0,.7,.95);
   poe(g,"moveis/chair_A_wood",0,-2,180);poe(g,"moveis/rug_rectangle_stripes_A",0,1.3,0,1.2);poe(g,"masmorra/trunk_medium_A",-4.3,-1.5,90,.8);
   poe(g,"moveis/lamp_standing",-4.6,3.8);plantaVaso(g,4.4,3.9)}},
 sala_roteiro:{piso:"masmorra/floor_wood_large",spot:[.3,2.3],monta(g){
   poe(g,"masmorra/table_medium",0,-1,90,[1.1,.95,1]);bloco(g,.7,.22,.55,"#2b2b2b",0,.95,-1.2);bloco(g,.5,.25,.05,"#f8f4e8",0,1.1,-1.45);
   poe(g,"moveis/lamp_table",.9,-1.2,0,.6,.95);for(let i=0;i<3;i++)bloco(g,.5,.08+i*.05,.38,"#f3efe3",-.9,.95+i*.0,-.8+i*.0);
   poe(g,"moveis/armchair_pillows",0,-2.6,180,.9);poe(g,"moveis/shelf_A_big",-4,-5.45,0,1,2.2);poe(g,"moveis/shelf_A_big",-4,-5.45,0,1,1.4);
   poe(g,"moveis/cabinet_medium_decorated",3.6,-5);poe(g,"moveis/rug_oval_A",0,1.5,0,1.1);moldura(g,-5.45,2.0,-1.0,90,1.69,1.30,1);
   for(let i=0;i<6;i++)bloco(g,.32,.02,.24,"#fbf6ea",-2+rnd(i)*4,0,1+rnd(i+5)*2,rnd(i+9)*90);plantaVaso(g,4.4,3.9);poe(g,"masmorra/candle_lit",4.6,-2.5,0,.8)}},
 sala_checagem:{piso:"masmorra/floor_tile_large",spot:[0,2.4],monta(g){
   for(let i=0;i<4;i++){const x=-4.4+i*1.15;bloco(g,1.05,2.3,1,"#8a929e",x,0,-4.9);for(let d=0;d<4;d++){bloco(g,.9,.04,.02,"#5d6570",x,.45+d*.52,-4.39);bloco(g,.22,.06,.04,"#c9ced6",x,.6+d*.52,-4.38)}}
   poe(g,"masmorra/table_long",1.2,-1,90,[.9,.95,.9]);monitor(g,1.6,.95,-1.4,0);teclado(g,1.6,.95,-.8);
   const lupa=new THREE.Group();lupa.position.set(.2,.95,-1.2);g.add(lupa);bloco(lupa,.2,.05,.2,"#333",0,0,0);const br=bloco(lupa,.05,.6,.05,"#333",0,.05,0);br.rotation.z=.4;
   const aro=new THREE.Mesh(new THREE.TorusGeometry(.22,.03,6,14),matCor("#b38b3c"));aro.position.set(-.25,.7,0);lupa.add(aro);
   poe(g,"moveis/chair_B",1.6,-2.3,180);poe(g,"moveis/book_set",-.2,-1.4,0,1,.95);poe(g,"moveis/shelf_B_small",4.8,-3.5,-90,1.2,1.6);
   poe(g,"masmorra/box_stacked",-4.4,2,0,.7);poe(g,"masmorra/box_small",-4.3,3.7,30,.8);poe(g,"moveis/lamp_standing",4.6,2.5);poe(g,"moveis/rug_rectangle_A",0,1.6,0,1)}},
 sala_imagens:{piso:"masmorra/floor_wood_large",spot:[.6,1.8],monta(g){
   cavalete(g,-.6,-.6,15,pintura(0));cavalete(g,-3.3,-2.6,35,pintura(1));cavalete(g,3,-3,-30,pintura(2));
   poe(g,"masmorra/table_small_decorated_A",2.9,1,0,.9);for(let i=0;i<5;i++)cilindro(g,.07,.22,["#e63946","#f1c453","#2a9d8f","#4361ee","#f4a261"][i],2.5+i*.2,.95,.9);
   moldura(g,-5.45,2.2,2.4,90,1.3,1,0);moldura(g,-2.6,2.3,-5.45,0,1.82,1.40,2);moldura(g,1.2,2.2,-5.45,0,1.26,0.98,3);moldura(g,3.4,2.4,-5.45,0,.8,1,7);
   poe(g,"moveis/pictureframe_standing_A",-4.6,2.8,60,1.2);poe(g,"masmorra/stool",-.6,.6,0,.9);poe(g,"moveis/rug_oval_B",0,1.6,0,1.1);plantaVaso(g,4.5,3.9);poe(g,"masmorra/barrel_small",-4.6,-4.6,0,.8)}},
 sala_voz:{piso:"masmorra/floor_wood_large_dark",spot:[-.4,1.2],monta(g){
   espuma(g,0,.3,-5.45,0,10,2.6);espuma(g,-5.45,.3,-1,90,7,2.6);espuma(g,5.45,.3,-1,-90,7,2.6);
   cilindro(g,.04,1.7,"#2a2a2a",-.4,0,-.4);cilindro(g,.3,.04,"#2a2a2a",-.4,0,-.4);const mic=new THREE.Mesh(new THREE.SphereGeometry(.12,10,8),matCor("#555"));mic.position.set(-.4,1.78,-.3);g.add(mic);
   const filtro=new THREE.Mesh(new THREE.CircleGeometry(.2,14),new THREE.MeshLambertMaterial({color:"#111",transparent:true,opacity:.6,side:THREE.DoubleSide}));filtro.position.set(-.4,1.8,.0);g.add(filtro);
   poe(g,"masmorra/table_medium",2.8,-3.3,0,[.9,.95,.8]);monitor(g,2.5,.95,-3.6,0,1,.6,"#7c9cff");monitor(g,3.5,.95,-3.55,-10,1,.6,"#7c9cff");teclado(g,2.9,.95,-2.9);
   bloco(g,1.4,.08,.5,"#1d1f25",2.9,.95,-2.55);for(let i=0;i<8;i++)bloco(g,.06,.1,.12,"#d9d9d9",2.35+i*.16,1.03,-2.5);
   poe(g,"moveis/armchair",-3.5,2.5,60,.9);luzNoAr(g,-1.2,2.55,-5.38);poe(g,"moveis/lamp_standing",-4.6,-3.8)}},
 sala_edicao:{piso:"masmorra/floor_wood_large_dark",spot:[0,1.5],monta(g){
   poe(g,"masmorra/table_long",0,-3.4,90,[1,.95,1]);monitor(g,-1.3,.95,-3.7,15,1.2,.72,"#ff7aa2");monitor(g,0,.95,-3.85,0,1.4,.8,"#ff7aa2");monitor(g,1.3,.95,-3.7,-15,1.2,.72,"#ff7aa2");teclado(g,0,.95,-3);
   poe(g,"moveis/chair_C",0,-2,180);poe(g,"moveis/couch_pillows",3.5,2.6,-90,.9);poe(g,"moveis/table_low",1.8,2.6,90,.8);
   for(let i=0;i<3;i++){const r=new THREE.Mesh(new THREE.CylinderGeometry(.35,.35,.08,16),matCor("#2a2a2a"));r.position.set(-4.4,.5+i*.09,3.6);g.add(r)}
   moldura(g,-5.45,2.2,-1.0,90,1.82,1.40,4);moldura(g,5.45,2.2,-1.5,-90,1.82,1.40,5);poe(g,"moveis/rug_rectangle_B",0,0,0,1.1);poe(g,"moveis/lamp_standing",-4.6,-4.6)}},
 sala_qualidade:{piso:"masmorra/floor_tile_large",spot:[0,1.6],monta(g){
   poe(g,"masmorra/table_long",-2.3,-3.6,90,[.9,.95,.9]);monitor(g,-2.9,.95,-3.9,0,1.1,.7,"#7dffb0");monitor(g,-1.7,.95,-3.9,0,1.1,.7,"#7dffb0");teclado(g,-2.3,.95,-3.2);
   const qb=placaTex(g,2.3,1.3,quadroBranco(),2.6,2,-5.42);bloco(g,2.45,1.45,.05,"#c9ced6",2.6,1.27,-5.48);
   poe(g,"moveis/chair_B",-2.3,-2.4,180);poe(g,"prototipo/Box_A",4.4,-1.2,0,.6);poe(g,"prototipo/Box_B",4.5,.3,20,.6);poe(g,"prototipo/Box_A",4.4,-1.2,10,.45,1.2);
   poe(g,"moveis/shelf_B_large_decorated",-5.45,1,90,1.1,1.6);poe(g,"moveis/lamp_standing",4.6,3.8);plantaVaso(g,-4.4,3.9);poe(g,"moveis/rug_rectangle_stripes_B",0,1.4,0,1)}},
 sala_publicacao:{piso:"masmorra/floor_wood_large",spot:[0,1.8],monta(g){
   placaTex(g,2.4,1.8,calendario(),-1.6,2.1,-5.42);bloco(g,2.5,1.9,.05,"#3a2a1c",-1.6,1.15,-5.48);relogio(g,2,2.5,-5.4);
   poe(g,"masmorra/table_medium",1.4,-1.6,90,[1,.95,.9]);monitor(g,1.4,.95,-2,0,1.1,.7,"#ffd36b");teclado(g,1.4,.95,-1.3);poe(g,"moveis/chair_A",1.4,-.4,180);
   poe(g,"cozinha/crate",-3.9,-2.6,15,.8);poe(g,"cozinha/crate",-4,-1,0,.8);for(let i=0;i<8;i++)bloco(g,.32,.02,.22,"#fbf6ea",-4.2+rnd(i)*.6,.75+i*.025,-2.8+rnd(i+4)*.5,rnd(i)*40);
   poe(g,"moveis/cabinet_small_decorated",4.6,1.5,-90);poe(g,"moveis/rug_rectangle_A",0,2,0,1);plantaVaso(g,-4.4,3.9)}},
 sala_recepcao:{piso:"masmorra/floor_wood_large",spot:[0,-1.2],monta(g){
   const b=new THREE.Mesh(new THREE.CylinderGeometry(2.6,2.6,1.05,24,1,true,Math.PI*.62,Math.PI*.76),new THREE.MeshLambertMaterial({color:"#8a5a32",side:THREE.DoubleSide}));b.position.set(0,.52,-1.2);b.castShadow=true;g.add(b);
   const tp=new THREE.Mesh(new THREE.RingGeometry(2.4,2.85,24,1,Math.PI*.62+Math.PI/2,Math.PI*.76),matCor("#c99a63"));tp.rotation.x=-Math.PI/2;tp.rotation.z=Math.PI;tp.position.set(0,1.06,-1.2);g.add(tp);
   monitor(g,.7,1.07,-.2,200,.9,.55,"#ff9ad5");
   poe(g,"moveis/couch_pillows",-3.6,3,90,.85);poe(g,"moveis/table_low",-1.8,3.4,90,.6);plantaVaso(g,4.4,3.9,1.2);plantaVaso(g,-4.5,-4.5,1.2);
   moldura(g,0.0,2.3,-5.45,0,2.08,1.60,6);poe(g,"moveis/lamp_standing",4.6,-4.4);poe(g,"moveis/rug_oval_A",0,2.4,0,1.2);poe(g,"masmorra/banner_patternA_red",-3.3,-5.0,0,.7)}},
 sala_servidores:{piso:"masmorra/floor_tile_large",spot:[0,2.6],monta(g){
   for(let i=0;i<4;i++)rack(g,-3.6+i*1.6,-4.6,0);for(let i=0;i<3;i++)rack(g,-3.6+i*1.6,-1.4,180);
   bloco(g,.25,.25,9.6,"#1a1c22",-5.1,0,0);monitor(g,3.4,.95,1.4,-60,.9,.55,"#5fe8ff");poe(g,"masmorra/table_small",3.6,1.2,0,.9);
   R3.telas[R3.telas.length-1].sempre=true;poe(g,"prototipo/Box_A",4.4,-1.8,0,.5)}},
 sala_gerencia:{piso:"masmorra/floor_wood_large",spot:[0,1.3],monta(g){
   poe(g,"moveis/table_medium_long",0,-2.6,0,1);monitor(g,-.7,1,-3,0,.9,.55,"#9ec5ff");poe(g,"moveis/lamp_table",.9,-3.1,0,.6,1);poe(g,"moveis/book_set",.3,-2.4,0,.9,1);
   poe(g,"moveis/armchair_pillows",0,-4.2,0,.9);poe(g,"moveis/chair_A_wood",-.8,-.9,180);poe(g,"moveis/chair_A_wood",.8,-.9,180);
   for(const[x,k]of[[-3.6,0],[-2.4,1],[2.4,2],[3.6,0]])moldura(g,x,2.3,-5.45,0,.7,.9,k);
   poe(g,"moveis/cabinet_medium_decorated",-5,-1.5,90,1.1);poe(g,"moveis/shelf_B_large_decorated",5.45,-1.5,-90,1.1,1.7);poe(g,"moveis/rug_rectangle_stripes_A",0,0,0,1.3);
   poe(g,"masmorra/banner_patternB_blue",3,-5.0,0,.7);plantaVaso(g,4.4,3.9,1.2);plantaVaso(g,-4.4,3.9,1.2)}},
 sala_reuniao:{piso:"masmorra/floor_wood_large",spot:[0,2],monta(g){
   poe(g,"masmorra/table_long_tablecloth",0,-1.2,90,[1,.95,1.05]);for(let i=-1;i<=1;i++){poe(g,"moveis/chair_A",i*1.4,-2.6,0);poe(g,"moveis/chair_A",i*1.4,.2,180)}
   monitor(g,0,1.5,-5.3,0,3,1.6,"#a8c8ff");R3.telas[R3.telas.length-1].sempre=true;
   poe(g,"masmorra/candle_triple",0,-1.2,0,.6,.95);plantaVaso(g,4.4,-4.4,1.2);plantaVaso(g,-4.4,-4.4,1.2);poe(g,"moveis/lamp_standing",-4.6,3.8);poe(g,"masmorra/banner_patternC_green",-5.0,0,90,.7)}},
 sala_copa:{piso:"cozinha/floor_kitchen",spot:[-.4,1.4],monta(g){
   poe(g,"cozinha/kitchencounter_straight_A_backsplash",-3.5,-4.5,0);poe(g,"cozinha/kitchencounter_sink_backsplash",-1.5,-4.5,0);poe(g,"cozinha/kitchencounter_straight_decorated",.5,-4.5,0);
   poe(g,"cozinha/fridge_A_decorated",3,-4.5,0);bloco(g,.5,.6,.45,"#2d2d33",.4,1,-4.6);const luz=bloco(g,.06,.06,.02,"#f33",.4,1.45,-4.37,0,new THREE.MeshBasicMaterial({color:"#ff3b3b"}));vapor(g,.4,1.7,-4.3);
   poe(g,"cozinha/table_round_A",-.4,.2,0,.8);poe(g,"cozinha/chair_A",-1.8,.2,90);poe(g,"cozinha/chair_A",1,.2,-90);
   poe(g,"moveis/couch_pillows",3.6,1.6,-90,.85);poe(g,"cozinha/shelf_papertowel_decorated",-5.45,-1.5,90);plantaVaso(g,-4.4,3.9)}},
 generico:{piso:"masmorra/floor_wood_large",spot:[0,1.6],monta(g,s){
   poe(g,"masmorra/table_medium",0,-1.6,90,[1,.95,.9]);monitor(g,0,.95,-2,0);teclado(g,0,.95,-1.3);poe(g,"moveis/chair_A",0,-.5,180);
   poe(g,"moveis/cabinet_medium_decorated",3.6,-5);plantaVaso(g,4.4,3.9);poe(g,"moveis/rug_rectangle_A",0,1.6,0,1);
   const u=s&&s.cenario&&s.cenario.startsWith("img:")?src(s.cenario):null;
   if(u){const tx=new THREE.TextureLoader().load(u);tx.colorSpace=THREE.SRGBColorSpace;placaTex(g,3,2,tx,-1.8,2.1,-5.42);bloco(g,3.15,2.15,.05,"#3a2a1c",-1.8,1.02,-5.48)}}}};
const ENFEITES={
 decor_lounge:{piso:"masmorra/floor_wood_large",monta(g){poe(g,"moveis/rug_rectangle_stripes_B",0,0,0,1.6);poe(g,"moveis/couch_pillows",0,-2.6,0);poe(g,"moveis/couch_pillows",0,2.6,180);
   poe(g,"moveis/table_low",0,0,0,1);poe(g,"moveis/armchair_pillows",-3,0,90);poe(g,"moveis/lamp_standing",3.6,-3.6);plantaVaso(g,-4.2,-4.2,1.3);plantaVaso(g,4.2,4.2,1.3);plantaVaso(g,-4.2,4.2,1.3)}},
 decor_cafe:{piso:"masmorra/floor_wood_large",monta(g){poe(g,"moveis/rug_rectangle_B",0,0,0,2);for(const[x,z]of[[-2.6,-2.4],[2.6,2.4],[2.6,-2.4],[-2.6,2.4]]){poe(g,"cozinha/table_round_A_small_decorated",x,z,0,.8);poe(g,"cozinha/chair_B",x-1.1,z,90);poe(g,"cozinha/chair_B",x+1.1,z,-90)}
   plantaVaso(g,0,0,1.4)}},
 decor_jardim:{piso:"grama",monta(g){poe(g,"medieval/tree_single_A",-3.4,-3.2,0,4.2,-.02);poe(g,"medieval/tree_single_B",3.6,-3.4,40,3.8,-.02);poe(g,"medieval/trees_A_small",-3.6,3.2,0,3,-.02);
   poe(g,"medieval/building_well_green",.6,-.6,30,3.2);poe(g,"cidade/bench",.4,2.6,0,1);poe(g,"cidade/bush",3.6,2.4,0,1.4);poe(g,"cidade/bush",-1.6,-4.2,90,1.1);
   for(let i=0;i<4;i++)poe(g,"medieval/rock_single_"+"ABCD"[i],-4+i*2.6,4.6,i*40,4)}}};

/* ===== montar o mundo ===== */
function texGrama(){const t=texCanvas(64,64,(x,w,h)=>{x.fillStyle="#6fa04a";x.fillRect(0,0,w,h);for(let i=0;i<500;i++){x.fillStyle=["#5f9140","#7fb257","#689a45","#86ba5c"][i%4];x.fillRect(Math.random()*w|0,Math.random()*h|0,1,2)}});t.wrapS=t.wrapT=THREE.RepeatWrapping;return t}
function criarPalco(box){
  if(R3){R3.vivo=false;try{R3.controle.dispose();R3.renderer.dispose()}catch(e){}if(R3.obs)R3.obs.disconnect()}
  box.innerHTML=`<div class="camera"><button data-c="esq" title="Girar para a esquerda (Q)">⟲</button><button data-c="dir" title="Girar para a direita (E)">⟳</button><button data-c="-1" title="Afastar">−</button><button data-c="0" title="Ver tudo">⤢</button><button data-c="1" title="Aproximar">+</button></div>
    <div class="rolaPredio palco3d" id="rolaPredio"><canvas id="cv3d"></canvas><div id="sobre2"></div><div id="nomes2"></div><div class="dica3d">arraste para andar · botão direito ou dois dedos para girar · roda ou pinça para zoom</div></div>`;
  const cont=$("rolaPredio"),cv=$("cv3d");
  const renderer=new THREE.WebGLRenderer({canvas:cv,antialias:true,alpha:true,powerPreference:"high-performance"});
  renderer.setPixelRatio(Math.min(devicePixelRatio||1,2));renderer.outputColorSpace=THREE.SRGBColorSpace;
  renderer.shadowMap.enabled=true;renderer.shadowMap.type=THREE.PCFSoftShadowMap;
  const cena=new THREE.Scene();const camera=new THREE.PerspectiveCamera(30,1,.5,600);
  const controle=new MapControls(camera,cv);controle.enableDamping=true;controle.dampingFactor=.12;controle.screenSpacePanning=false;
  controle.minPolarAngle=.38;controle.maxPolarAngle=1.12;controle.minDistance=14;controle.maxDistance=190;controle.zoomSpeed=1.2;controle.rotateSpeed=.6;
  R3={renderer,cena,camera,controle,cont,cv,vivo:true,mundo:new THREE.Group(),paredes:[],pilares:[],telas:[],leds:[],relogios:[],noAr:[],vapores:[],portas:[],luzesSala:{},tochas:[],bonecos:{},giro:null};
  cena.add(R3.mundo);
  const hemi=new THREE.HemisphereLight(0xfff4e0,0x5a4a3a,1.1);cena.add(hemi);
  const sol=new THREE.DirectionalLight(0xfff0d8,2.2);sol.castShadow=true;sol.shadow.mapSize.set(2048,2048);sol.shadow.bias=-.0004;sol.shadow.normalBias=.03;cena.add(sol);cena.add(sol.target);
  R3.hemi=hemi;R3.sol=sol;
  const tam=()=>{const w=cont.clientWidth,h=cont.clientHeight;if(!w||!h)return;renderer.setSize(w,h,false);camera.aspect=w/h;camera.updateProjectionMatrix()};
  R3.obs=new ResizeObserver(tam);R3.obs.observe(cont);tam();
  cv.addEventListener("contextmenu",e=>e.preventDefault());
  for(const bt of box.querySelectorAll(".camera button"))bt.addEventListener("click",()=>{const c=bt.dataset.c;
    if(c==="esq")girar(-Math.PI/4);else if(c==="dir")girar(Math.PI/4);else if(c==="0")enquadrar(true);else zoom(c==="1"?.72:1.38)});
  if(!window.__tecla3d){window.__tecla3d=true;addEventListener("keydown",e=>{if(!R3||/INPUT|TEXTAREA|SELECT/.test((e.target||{}).tagName||""))return;if(e.key==="q"||e.key==="Q")girar(-Math.PI/4);if(e.key==="e"||e.key==="E")girar(Math.PI/4)})}
}
function girar(a){if(!R3)return;R3.giro={de:R3.controle.getAzimuthalAngle(),para:R3.controle.getAzimuthalAngle()+a,t0:performance.now()}}
function zoom(f){if(!R3)return;const c=R3.camera,t=R3.controle.target;const v=c.position.clone().sub(t).multiplyScalar(f);const d=Math.min(R3.controle.maxDistance,Math.max(R3.controle.minDistance,v.length()));c.position.copy(t).add(v.setLength(d))}
function enquadrar(anim){if(!R3)return;const W=PR.W,H=PR.H,c=R3.camera;const alvo=new THREE.Vector3(W/2,0,H/2);
  const raio=Math.hypot(W,H)/2;const dist=raio/Math.tan(c.fov*Math.PI/360)/Math.min(1,c.aspect)*.78+6;
  const az=Math.PI/4,pol=.92;const off=new THREE.Vector3(Math.sin(pol)*Math.sin(az),Math.cos(pol),Math.sin(pol)*Math.cos(az)).multiplyScalar(dist);
  R3.controle.target.copy(alvo);c.position.copy(alvo).add(off);R3.controle.update()}
function focar(id,dist=34){const b=PR.salas[id]||PR.decor[id];if(!b||!R3)return;const t=R3.controle.target,c=R3.camera;const off=c.position.clone().sub(t).setLength(dist);
  R3.voo={de:t.clone(),para:new THREE.Vector3(b.cx,0,b.cy),off0:c.position.clone().sub(t),off1:off,t0:performance.now()}}
function limparMundo(){const m=R3.mundo;for(const k of [...m.children])m.remove(k);
  for(const k of ["paredes","pilares","telas","leds","relogios","noAr","vapores","tochas","portas"])R3[k]=[];R3.luzesSala={};R3.bonecos={}}
function piso(g,nome,x,z){if(nome==="grama"){if(!R3.matJardim){const t=texGrama();R3.matJardim=new THREE.MeshLambertMaterial({map:t})}const m=new THREE.Mesh(new THREE.PlaneGeometry(4,4),R3.matJardim);m.rotation.x=-Math.PI/2;m.position.set(x,.02,z);m.receiveShadow=true;g.add(m);return}
  if(/floor_kitchen/.test(nome)){for(const[a,b]of[[-1,-1],[1,-1],[-1,1],[1,1]])poe(g,nome,x+a,z+b,0,[.5,1,.5],-.05);return}
  poe(g,nome,x,z,/tile/.test(nome)?Math.round(rnd(x*3+z*7)*4)*90:0,1,-.05)}
/* portas de verdade: abrem quando alguém chega perto e fecham depois */
function porta(x,z){return c=>{const d=c.getObjectByName("wall_doorway_door");if(d)R3.portas.push({d,x,z,base:d.rotation.y,ab:0})}}
function portas(){for(const P of R3.portas){let perto=false;for(const a in AG){const st=AG[a];if(Math.abs(st.x-P.x)<1.8&&Math.abs(st.y-P.z)<2.6){perto=true;break}}
  P.ab+=((perto?1.45:0)-P.ab)*.12;P.d.rotation.y=P.base+P.ab}}
function parede(lado,grupoSala,nome,x,z,rot,ao){const a=poe(grupoSala,nome,x,z,rot,[1,ALT_PAREDE,1],0,ao);lado.itens.push(a);return a}
function montarMundo(){
  limparMundo();const M=R3.mundo;const{rows,cols,W,H}=PR;
  R3.matGrama=R3.matGrama||new THREE.MeshLambertMaterial({map:texGrama()});
  // gramado em volta e a laje do prédio
  const gt=R3.matGrama.map;gt.repeat.set(70,70);
  const chao=new THREE.Mesh(new THREE.PlaneGeometry(280,280),R3.matGrama);chao.rotation.x=-Math.PI/2;chao.position.set(W/2,-.62,H/2);chao.receiveShadow=true;M.add(chao);
  const laje=new THREE.Mesh(new THREE.BoxGeometry(W+1.2,.6,H+1.2),[matCor("#8d7b68"),matCor("#8d7b68"),matCor("#b9a68e"),matCor("#6d5d4d"),matCor("#9c8a75"),matCor("#9c8a75")]);laje.position.set(W/2,-.32,H/2);laje.receiveShadow=true;M.add(laje);
  // ocupação das casas
  const ocup={};for(const id in PR.salas){const b=PR.salas[id];ocup[b.r+","+b.c]={tipo:"sala",id}}for(const id in PR.decor){const b=PR.decor[id];ocup[b.r+","+b.c]={tipo:"decor",id}}
  // piso: lajotas de 4x4. Corredores em pedra; cada sala com o seu
  const pisos=new THREE.Group();M.add(pisos);
  for(let ti=0;ti<rows*4+1;ti++)for(let tj=0;tj<cols*4+1;tj++){const x=tj*4+2,z=ti*4+2;
    const corr=ti%4===0||tj%4===0;const o=corr?null:ocup[Math.floor(ti/4)+","+Math.floor(tj/4)];
    let nome="masmorra/floor_tile_large";
    if(o&&o.tipo==="sala")nome=arranjo(PR.salas[o.id].s).piso;else if(o&&o.tipo==="decor")nome=(ENFEITES[PR.decor[o.id].d.img]||{piso:"masmorra/floor_wood_large"}).piso;
    piso(pisos,nome,x,z)}
  const tapete=R3.matTapete||(R3.matTapete=new THREE.MeshLambertMaterial({map:texCanvas(16,64,(x,w,h)=>{x.fillStyle="#8e2430";x.fillRect(0,0,w,h);x.fillStyle="#d7b25a";x.fillRect(1,0,1,h);x.fillRect(w-2,0,1,h);x.fillStyle="#6f1a24";x.fillRect(3,0,1,h);x.fillRect(w-4,0,1,h);
    for(let y=4;y<h;y+=16){x.fillStyle="#d7b25a";x.fillRect(7,y,2,2);x.fillRect(6,y+1,4,0)}})}));
  tapete.map.wrapT=THREE.RepeatWrapping;tapete.map.wrapS=THREE.ClampToEdgeWrapping;
  const faixaT=(x0,z0,x1,z1)=>{const L=Math.hypot(x1-x0,z1-z0);const t=tapete.clone();t.map=tapete.map.clone();t.map.needsUpdate=true;t.map.repeat.set(1,L/6);
    const m=new THREE.Mesh(new THREE.PlaneGeometry(1.7,L),t);m.rotation.x=-Math.PI/2;m.rotation.z=Math.atan2(x1-x0,z1-z0);m.position.set((x0+x1)/2,.03,(z0+z1)/2);m.receiveShadow=true;M.add(m)};
  for(let i=1;i<rows;i++){const a=no(i,0),b=no(i,cols);faixaT(a.x+2,a.y,b.x-2,b.y)}
  for(let j=1;j<cols;j++){const a=no(0,j),b=no(rows,j);faixaT(a.x,a.y+2,b.x,b.y-2)}
  const pf=no(rows,cols);faixaT(pf.x,pf.y-6,pf.x,pf.y+2.4);
  // salas: paredes com pilares nos cantos, porta na frente, janela no fundo; móveis do arranjo; luz própria
  for(const id in PR.salas){const b=PR.salas[id];const g=new THREE.Group();g.position.set(b.cx,0,b.cy);g.userData.sala=id;M.add(g);
    const lados={fundo:{n:[0,-1],itens:[],montados:[]},frente:{n:[0,1],itens:[],montados:[]},esq:{n:[-1,0],itens:[],montados:[]},dir:{n:[1,0],itens:[],montados:[]}};
    for(let k=0;k<3;k++){const o=-4+k*4;
      parede(lados.fundo,g,k===1?"masmorra/wall_window_open":"masmorra/wall",o,-6,0);
      parede(lados.frente,g,k===1?"masmorra/wall_doorway":"masmorra/wall",o,6,180,k===1?porta(b.cx,b.cy+6):undefined);
      parede(lados.esq,g,k===1&&b.c===0?"masmorra/wall_window_open":"masmorra/wall",-6,o,90);
      parede(lados.dir,g,"masmorra/wall",6,o,-90)}
    // tocha na frente, do lado da porta, e faixa da cor da sala sobre a porta
    const t=poe(g,"masmorra/torch_mounted",-2.6,6.55,0,.8,1.7);lados.frente.montados.push(t);
    const faixa=bloco(g,3.2,.36,.12,b.s.cor||"#888",0,2.62,6.58);lados.frente.montados.push(faixa);
    for(const L of Object.values(lados))R3.paredes.push({...L,sala:id,alvo:1,atual:1});
    for(const[px,pz,a,c]of[[-6,-6,"fundo","esq"],[6,-6,"fundo","dir"],[-6,6,"frente","esq"],[6,6,"frente","dir"]]){const p=poe(g,"masmorra/pillar",px,pz,0,[.62,ALT_PAREDE*1.03,.62]);R3.pilares.push({p,lados:[lados[a],lados[c]]})}
    const antes=g.children.length;(arranjo(b.s).monta)(g,b.s);
    for(const o of g.children.slice(antes)){const p=o.position;if(p.y<.28)continue;
      const L=p.z<-5.05?lados.fundo:p.z>5.05?lados.frente:p.x<-5.05?lados.esq:p.x>5.05?lados.dir:null;if(L)L.montados.push(o)}
    const luz=new THREE.PointLight(0xffc98a,0,15,1.6);luz.position.set(0,3.1,.5);g.add(luz);R3.luzesSala[id]={luz,atual:0}}
  for(const id in PR.decor){const b=PR.decor[id];const g=new THREE.Group();g.position.set(b.cx,0,b.cy);M.add(g);const E=ENFEITES[b.d.img];if(E)E.monta(g)}
  // parede externa baixa em volta (mureta) com pilares, e a porta principal na frente, perto do canto da direita
  const muro=(x,z,rot,nome,lado)=>{const a=poe(M,nome,x,z,rot,[1,.42,1],0,/doorway/.test(nome)?porta(x,z):undefined);lado.itens.push(a)};
  const ext={fundo:{n:[0,-1],itens:[],montados:[],alvo:1,atual:1},frente:{n:[0,1],itens:[],montados:[],alvo:1,atual:1},esq:{n:[-1,0],itens:[],montados:[],alvo:1,atual:1},dir:{n:[1,0],itens:[],montados:[],alvo:1,atual:1}};
  for(let k=0;k<cols*4+1;k++){const x=k*4+2;muro(x,-.5,0,"masmorra/wall",ext.fundo);muro(x,H+.5,180,k===cols*4?"masmorra/wall_doorway":"masmorra/wall",ext.frente)}
  for(let k=0;k<rows*4+1;k++){const z=k*4+2;muro(-.5,z,90,"masmorra/wall",ext.esq);muro(W+.5,z,-90,"masmorra/wall",ext.dir)}
  for(const L of Object.values(ext))R3.paredes.push(L);
  // tochas nos cruzamentos dos corredores (pilares de pedra), lampiões e árvores lá fora
  // lá fora: vila medieval em volta (como os campos do Ragnarok): caminho de terra até um poço, árvores, casinhas, pedras, nuvens e montanhas
  const terra=R3.matTerra||(R3.matTerra=new THREE.MeshLambertMaterial({map:texCanvas(32,32,(x,w,h)=>{x.fillStyle="#b8915f";x.fillRect(0,0,w,h);for(let i=0;i<160;i++){x.fillStyle=["#a8814f","#c7a06c","#9c7646"][i%3];x.fillRect(Math.random()*w|0,Math.random()*h|0,2,1)}})}));
  terra.map.wrapS=terra.map.wrapT=THREE.RepeatWrapping;terra.map.repeat.set(1,6);
  const cam=(x,z,w,l,rot=0)=>{const m=new THREE.Mesh(new THREE.PlaneGeometry(w,l),terra);m.rotation.x=-Math.PI/2;m.rotation.z=rot;m.position.set(x,-.58,z);m.receiveShadow=true;M.add(m)};
  const px=W-2;cam(px,H+13,4.2,24);
  const praca=new THREE.Mesh(new THREE.CircleGeometry(7,24),terra);praca.rotation.x=-Math.PI/2;praca.position.set(px,-.57,H+26);praca.receiveShadow=true;M.add(praca);
  poe(M,"medieval/building_well_blue",px,H+26,0,5,-.6);
  for(const[x,z]of[[px-3,H+3.5],[px+3,H+3.5]])poe(M,"halloween/lantern_standing",x,z,0,1.6,-.6);
  const livre=(x,z,r)=>!(x>-r&&x<W+r&&z>-r&&z<H+r)&&!(Math.abs(x-px)<6&&z>H&&z<H+36);
  const casas=[["medieval/building_home_A_red",-26,H*.25,90],["medieval/building_home_B_yellow",-28,H*.6,90],["medieval/building_tavern_blue",W*.3,H+30,180],["medieval/building_market_red",W*.55,H+34,180],
    ["medieval/building_home_A_blue",W+28,H*.35,-90],["medieval/building_windmill_yellow",W+34,H*.8,-90],["medieval/building_home_B_green",W*.4,-28,0],["medieval/building_church_blue",W*.75,-32,0],["medieval/tent",px+12,H+24,0],["medieval/tent",px-11,H+28,30]];
  for(const[n,x,z,r]of casas)poe(M,n,x,z,r,/tent/.test(n)?6:5.5,-.62);
  let k=0,pos=[];
  for(let i=0;i<900&&pos.length<120;i++){const ang=rnd(i*3.1)*Math.PI*2,d=16+rnd(i*7.7)*80;const x=W/2+Math.cos(ang)*(W/2+d),z=H/2+Math.sin(ang)*(H/2+d);
    if(!livre(x,z,10)||pos.some(p=>Math.hypot(p[0]-x,p[1]-z)<6.5)||casas.some(c=>Math.hypot(c[1]-x,c[2]-z)<9))continue;pos.push([x,z]);
    const tipo=["medieval/trees_A_large","medieval/trees_B_large","medieval/tree_single_A","medieval/trees_A_medium","medieval/tree_single_B","medieval/trees_B_medium"][k++%6];
    poe(M,tipo,x,z,rnd(i)*360,4.2+rnd(i+1)*1.4,-.62)}
  for(let i=0;i<30;i++){const ang=rnd(i*5.3+1)*Math.PI*2,d=10+rnd(i*2.9)*60;const x=W/2+Math.cos(ang)*(W/2+d),z=H/2+Math.sin(ang)*(H/2+d);if(livre(x,z,6))poe(M,"medieval/rock_single_"+"ABCDE"[i%5],x,z,rnd(i)*360,5+rnd(i)*4,-.62)}
  for(const[x,z]of[[-.6,-.6],[W+.6,-.6],[-.6,H+.6],[W+.6,H+.6]]){poe(M,"masmorra/pillar",x,z,0,[.7,.62,.7]);poe(M,"medieval/flag_red",x,z,0,7,2.4)}
  for(const id in R3.luzesSala)R3.luzesSala[id].luz.intensity=0;
}
function montar(){
  const box=$("escritorio");
  if(!CFG.salas.length){if(R3){R3.vivo=false;try{R3.renderer.dispose()}catch(e){}R3=null}box.innerHTML=`<div class="vazioEsc"><b>Escritório vazio.</b><br>Abra a engrenagem ⚙ e adicione a primeira sala. Depois coloque personagens nela.</div>`;CV=null;return}
  geometria();criarPalco(box);CV=R3.cv;montarMundo();enquadrar();
  for(const a in AG)delete AG[a];
  placas()}

/* ===== bonecos: folhas com 4 movimentos (andar de frente, andar de costas, parado, trabalhando) ===== */
const FOLHAS=new Map();
function carregaTex(u){return new Promise(ok=>new THREE.TextureLoader().load(u,t=>{t.magFilter=THREE.NearestFilter;t.minFilter=THREE.NearestFilter;t.generateMipmaps=false;t.colorSpace=THREE.SRGBColorSpace;ok(t)},undefined,()=>ok(null)))}
function folhaDe(sp){ // novas folhas (frente/costas/parado/trabalho); sem elas, usa as antigas (anda/parado/trab)
  let f=FOLHAS.get(sp);if(f)return f;
  const u=k=>"sprites/"+k+".png?v="+VERSAO_IMG;
  f={pronta:false};FOLHAS.set(sp,f);
  if(sp.startsWith("img:")){carregaTex(src(sp)).then(t=>{if(t){const q={tex:t,n:Math.max(1,Math.round(t.image.width/128))};Object.assign(f,{frente:q,costas:q,parado:{tex:t,n:1},trabalho:{tex:t,n:1},direita:false,pronta:true})}});return f}
  Promise.all(["frente","costas","parado","trabalho"].map(k=>carregaTex(u(sp+"_"+k)))).then(async([fr,co,pa,tr])=>{
    if(fr&&co&&pa){const q=t=>({tex:t,n:Math.max(1,Math.round(t.image.width/128))});Object.assign(f,{frente:q(fr),costas:q(co),parado:q(pa),trabalho:q(tr||pa),direita:false,pronta:true});return}
    const[an,p1,tb]=await Promise.all([carregaTex(u(sp+"_anda")),carregaTex(u(sp)),carregaTex(u(sp+"_trab"))]);if(!p1)return;
    const q=t=>({tex:t,n:Math.max(1,Math.round(t.image.width/128))});const andar=an?q(an):q(p1);
    Object.assign(f,{frente:andar,costas:andar,parado:{tex:p1,n:1},trabalho:tb?q(tb):{tex:p1,n:1},direita:true,antiga:true,pronta:true})});
  return f}
const SOMBRA_TEX=texCanvas(64,64,(x,w,h)=>{const g=x.createRadialGradient(32,32,2,32,32,31);g.addColorStop(0,"rgba(0,0,0,.55)");g.addColorStop(.6,"rgba(0,0,0,.3)");g.addColorStop(1,"rgba(0,0,0,0)");x.fillStyle=g;x.fillRect(0,0,w,h)});
const ESC_BONECO=2.75;   // um quadro de 128 px = 2,75 unidades (o boneco fica com ~2,3 de altura, na escala dos móveis)
function bonecoDe(a){
  let b=R3.bonecos[a];if(b)return b;const k=CFG.agentes[a];if(!k)return null;
  const grupo=new THREE.Group();R3.mundo.add(grupo);
  const mat=new THREE.SpriteMaterial({transparent:true,alphaTest:.5,depthWrite:true});const spr=new THREE.Sprite(mat);spr.center.set(.5,5/128);spr.scale.set(ESC_BONECO,ESC_BONECO,1);grupo.add(spr);
  const sombra=new THREE.Mesh(new THREE.PlaneGeometry(1.25,.62),new THREE.MeshBasicMaterial({map:SOMBRA_TEX,transparent:true,depthWrite:false}));sombra.rotation.x=-Math.PI/2;sombra.position.y=.07;grupo.add(sombra);
  b=R3.bonecos[a]={grupo,spr,mat,folha:folhaDe(k.sprite),tex:{},sprite:k.sprite,lado:-1};return b}
function quadroDo(b,qual,q,espelho){
  const f=b.folha[qual];if(!f)return;let t=b.tex[qual];
  if(!t||t.source!==f.tex.source){t=b.tex[qual]=f.tex.clone();t.needsUpdate=true}
  const n=f.n;q=((q%n)+n)%n;
  if(espelho){t.repeat.set(-1/n,1);t.offset.set((q+1)/n,0)}else{t.repeat.set(1/n,1);t.offset.set(q/n,0)}
  if(b.mat.map!==t){b.mat.map=t;b.mat.needsUpdate=true}}
const _v=new THREE.Vector3(),_d=new THREE.Vector3(),_up=new THREE.Vector3(),_pe=new THREE.Vector3();
function bonecos(t){
  const cam=R3.camera;_up.set(0,1,0).applyQuaternion(cam.quaternion);cam.getWorldDirection(_d);_d.y=0;_d.normalize();const dir={x:-_d.z,z:_d.x};   // à direita na tela
  for(const a in AG){const st=AG[a];const b=bonecoDe(a);if(!b)continue;
    if(b.sprite!==CFG.agentes[a].sprite){R3.mundo.remove(b.grupo);delete R3.bonecos[a];continue}
    b.grupo.position.set(st.x,0,st.y);_pe.set(st.x,0,st.y);_v.copy(cam.position).sub(_pe).setLength(.9);b.spr.position.copy(_v);
    const f=b.folha;b.spr.visible=!!f.pronta;if(!f.pronta)continue;
    const vel=CFG.velocidade||1;
    if(st.andando||st.passo){const fr=st.vx*_d.x+st.vy*_d.z;const lado=st.vx*dir.x+st.vy*dir.z;   // fr>0: indo para longe da câmera
      const qual=fr>0?"costas":"frente";const n=f[qual].n;const q=Math.floor(t/((n>8?640:720)/n/vel));
      if(Math.abs(lado)>.05)b.lado=lado>0?1:-1;quadroDo(b,qual,q,(lado>0)!==!!f.direita)}
    else if(st.pose==="trabalha"&&f.trabalho){const n=f.trabalho.n;quadroDo(b,"trabalho",Math.floor((t+st.fase)/((n>4?170:240)/vel)),(b.lado>0)!==!!f.direita)}
    else{const n=f.parado.n;const per=st.pose==="dorme"?320:200;quadroDo(b,"parado",n>1?Math.floor((t+st.fase)/per/ (st.pose==="dorme"?1.6:1)):0,(b.lado>0)!==!!f.direita)}
    _v.set(st.x,0,st.y).addScaledVector(_up,ESC_BONECO*.88).project(cam);st.tela={x:(_v.x+1)/2,y:(1-_v.y)/2,atras:_v.z>1}}}

/* ===== luz do dia, salas acesas, efeitos ===== */
const _c1=new THREE.Color(),_c2=new THREE.Color();
function iluminacao(t){
  const hr=CFG.luzDoDia?horaAgora(t):12;const W=PR.W,H=PR.H;
  let sol,int,hemi,hc;
  if(hr<5.5||hr>=20){sol=0x8fa6ff;int=.35;hemi=.32;hc=0x7a88c0}else if(hr<7){sol=0xffb07a;int=1.4;hemi=.75;hc=0xffd2b0}else if(hr>=17.5){sol=0xff9a5a;int=1.5;hemi=.75;hc=0xffc8a0}else{sol=0xfff1d8;int=2.3;hemi=1.05;hc=0xfff4e0}
  R3.sol.color.setHex(sol);R3.sol.intensity=int;R3.hemi.intensity=hemi;R3.hemi.color.setHex(hc);
  const ang=((hr-6)/14)*Math.PI;R3.sol.position.set(W/2-Math.cos(ang)*60,25+Math.max(0,Math.sin(ang))*45,H/2-35);R3.sol.target.position.set(W/2,0,H/2);
  const sc=R3.sol.shadow.camera,m=Math.hypot(W,H)*.62;sc.left=-m;sc.right=m;sc.top=m;sc.bottom=-m;sc.near=1;sc.far=260;sc.updateProjectionMatrix();
  const noite=hr<6||hr>=19;
  const porSala={};for(const a in AG){const st=AG[a];if(st.local&&!st.passo)(porSala[st.local]=porSala[st.local]||[]).push(a)}
  for(const id in R3.luzesSala){const L=R3.luzesSala[id];const aqui=porSala[id]||[];const trab=aqui.some(a=>AG[a].pose==="trabalha");const dorme=aqui.length&&aqui.every(a=>AG[a].pose==="dorme");
    let alvo=aqui.length?(dorme?6:trab?40:26):(noite?4:8);if(noite&&aqui.length&&!dorme)alvo*=1.5;
    L.atual+=(alvo-L.atual)*.06;L.luz.intensity=L.atual;L.luz.color.setHex(trab?0xffd9a0:0xffc07a)}
  const tr={};for(const id in porSala)tr[id]=porSala[id].some(a=>AG[a].pose==="trabalha");
  for(const s of R3.telas){const on=CFG.efeitos&&(s.sempre||tr[s.sala]);const k=on?.75+.25*Math.sin(t/180+s.fase):0;_c1.set("#0d2a2a");_c2.copy(s.cor);s.mat.color.copy(_c1.lerp(_c2,k))}
  for(const l of R3.leds){const on=!CFG.efeitos||((t/1000/l.per+l.fase)|0)%3!==0;l.mat.color.setHex(on?l.cor:0x0b2016)}
  for(const n of R3.noAr)n.mat.color.setHex(tr[n.sala]&&CFG.efeitos?((t/400|0)%2?0xff3030:0xd01818):0x441010);
  for(const v of R3.vapores)for(const p of v.p){const k=((t/1100+p.k)%1);p.s.visible=!!CFG.efeitos;p.s.position.set(v.x+Math.sin(k*6+p.k*9)*.08,v.y+k*.9,v.z);p.s.material.opacity=.45*(1-k);p.s.scale.setScalar(.6+k*1.2)}
  const d=new Date(t);const hh=+d.toLocaleString("en-US",{hour:"numeric",hour12:false,timeZone:TZ})%12,mm=d.getMinutes();
  for(const r of R3.relogios){r.h.rotation.z=-(hh+mm/60)/12*Math.PI*2;r.m.rotation.z=-mm/60*Math.PI*2}
  for(const c of R3.nuvens||[]){c.n.position.x+=c.v*.016;if(c.n.position.x>PR.W/2+110)c.n.position.x=PR.W/2-110}
  if(t-(R3.ultCeu||0)>5000){R3.ultCeu=t;const[c1,c2]=ceuCor(t);R3.cont.style.background=`linear-gradient(180deg,${c1},${c2})`;
    if(!R3.cena.fog)R3.cena.fog=new THREE.Fog(c2,150,330);R3.cena.fog.color.set(c2)}
}
/* paredes do lado da câmera abaixam (como num jogo de casinha), para ver quem está dentro */
function cortes(){
  const c=R3.camera.position,t=R3.controle.target;const fx=c.x-t.x,fz=c.z-t.z,fl=Math.hypot(fx,fz)||1;
  for(const L of R3.paredes){const dot=(L.n[0]*fx+L.n[1]*fz)/fl;L.alvo=dot>.22?.1:1;L.atual+=(L.alvo-L.atual)*.18;
    for(const it of L.itens){const base=it.userData.base||(it.userData.base=it.scale.y);it.scale.y=Math.max(.02,base*L.atual)}
    for(const it of L.montados)it.visible=L.atual>.6}
  for(const P of R3.pilares){const k=Math.min(P.lados[0].atual,P.lados[1].atual);const base=P.p.userData.base||(P.p.userData.base=P.p.scale.y);P.p.scale.y=base*Math.max(.1,k)}}
function limitaCamera(){const t=R3.controle.target,W=PR.W,H=PR.H;const x=Math.max(-6,Math.min(W+6,t.x)),z=Math.max(-6,Math.min(H+6,t.z));
  if(x!==t.x||z!==t.z){const dx=x-t.x,dz=z-t.z;t.x=x;t.z=z;R3.camera.position.x+=dx;R3.camera.position.z+=dz}
  if(R3.voo){const v=R3.voo;const k=Math.min(1,(performance.now()-v.t0)/650);const e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;
    t.lerpVectors(v.de,v.para,e);const o=v.off0.clone().lerp(v.off1,e);R3.camera.position.copy(t).add(o);if(k>=1)R3.voo=null}
  if(R3.giro){const g=R3.giro;const k=Math.min(1,(performance.now()-g.t0)/380);const e=k<.5?2*k*k:1-Math.pow(-2*k+2,2)/2;const az=g.de+(g.para-g.de)*e;
    const off=R3.camera.position.clone().sub(t);const r=Math.hypot(off.x,off.z);off.x=Math.sin(az)*r;off.z=Math.cos(az)*r;R3.camera.position.copy(t).add(off);if(k>=1)R3.giro=null}}

/* ===== placas, nomes e balão (HTML por cima do 3D) ===== */
const _p=new THREE.Vector3();
function naTela(x,y,z){_p.set(x,y,z).project(R3.camera);return{x:(_p.x+1)/2*100,y:(1-_p.y)/2*100,ok:_p.z<1&&Math.abs(_p.x)<1.1&&Math.abs(_p.y)<1.1}}
function placas(){if(!R3)return;let h="";
  for(const id in PR.salas){const s=PR.salas[id].s;h+=`<div class="placa2 chao" data-p="${id}" style="--c:${s.cor}">${esc(s.nome)}</div><div class="info2 chao" data-i="${id}" hidden></div>`}
  $("sobre2").innerHTML=h;for(const el of document.querySelectorAll("#sobre2 .placa2"))el.addEventListener("click",()=>focar(el.dataset.p));R3.placasEl=[...document.querySelectorAll("#sobre2 .placa2")];R3.infoEl=[...document.querySelectorAll("#sobre2 .info2")]}
function posPlacas(){
  for(const el of R3.placasEl||[]){const b=PR.salas[el.dataset.p];if(!b)continue;const p=naTela(b.cx,3.6,b.cy-6);el.style.left=p.x+"%";el.style.top=p.y+"%";el.style.display=p.ok?"":"none"}
  for(const el of R3.infoEl||[]){const b=PR.salas[el.dataset.i];if(!b)continue;const p=naTela(b.cx,3.6,b.cy-6);el.style.left=p.x+"%";el.style.top=`calc(${p.y}% + 20px)`;el.style.display=p.ok?"":"none"}}
let ultimo=performance.now(),ultTags=0;
function quadro(ts){
  const dt=Math.min(120,ts-ultimo);ultimo=ts;const t=Date.now();
  if(R3&&R3.vivo){atualiza(dt,t);limitaCamera();R3.controle.update();cortes();portas();bonecos(t);iluminacao(t);R3.renderer.render(R3.cena,R3.camera);posPlacas();if(t-ultTags>60){etiquetas();ultTags=t}}
  requestAnimationFrame(quadro)}
function etiquetas(){
  const fala=falaAtual();let h="";
  if(CFG.nomes){const W=R3.cont.clientWidth,H=R3.cont.clientHeight,pos=[];
    for(const a in AG){const st=AG[a];if(!st.tela||st.tela.atras)continue;pos.push({a,st,x:st.tela.x*W,y:st.tela.y*H})}
    pos.sort((p,q)=>q.y-p.y);const postos=[];   // nomes não se encavalam: quem está atrás sobe um pouco
    for(const p of pos){const w=nomeDe(p.a).length*7+8;let y=p.y;for(let k=0;k<6;k++){const bate=postos.find(o=>Math.abs(o.x-p.x)<(o.w+w)/2&&Math.abs(o.y-y)<13);if(!bate)break;y=bate.y-14}
      postos.push({x:p.x,y,w});h+=`<div class="nome${p.st.pose==="trabalha"&&!p.st.passo?" on":""}" style="left:${p.x.toFixed(1)}px;top:${y.toFixed(1)}px">${esc(nomeDe(p.a))}</div>`}}
  if(fala&&AG[fala.quem]&&AG[fala.quem].tela){const st=AG[fala.quem];const x=Math.min(.82,Math.max(.18,st.tela.x));
    h+=`<div class="balao" style="--c:${corDe(fala.quem)};--px:${Math.round(50+(st.tela.x-x)*100*2.2)}%;left:${(x*100).toFixed(2)}%;top:calc(${(st.tela.y*100).toFixed(2)}% - ${CFG.nomes?16:2}px)"><b>${esc(nomeDe(fala.quem))}</b>${esc(fala.texto)}</div>`}
  const N=$("nomes2");if(N&&N._h!==h){N.innerHTML=h;N._h=h}
  const {S}=LUG;const c=(S&&S.c)||canal();
  for(const el of document.querySelectorAll(".info2")){const s=salaPorId(el.dataset.i);if(!s)continue;let inf="";
    if(s.tipo==="recepcao")inf=`${(c.fila||[]).length} na fila`;
    else if(s.tipo==="publicacao")inf=S&&S.ag?`no ar às ${BRT(S.ag.quando)}`:`${(c.publicados||[]).length} no ar`;
    else if(s.tipo==="servidores")inf=D&&D.turno?"turno rodando":`turno às ${BRT(proxTurno())}`;
    else if(s.tipo==="gerencia"){const vm=((D&&D.conversa)||[]).find(m=>m.de==="minerva");if(vm)inf=/^(Parei|Atenção)/.test(vm.texto)?"✖ barrou":"✔ aprovado"}
    el.hidden=!inf;if(el.textContent!==inf)el.textContent=inf}}
const FX_PADRAO={};
window.__esc3d={FORCAR,mover(a,sala){FORCAR[a]=sala;LUG=lugares()},focar,girar,zoom,enquadrar,get R3(){return R3},seguir(){const a=Object.keys(AG).find(k=>AG[k].passo);if(!a)return null;const st=AG[a];R3.controle.target.set(st.x,0,st.y);const off=R3.camera.position.clone().sub(R3.controle.target).setLength(16);R3.camera.position.copy(R3.controle.target).add(off);return a}};
