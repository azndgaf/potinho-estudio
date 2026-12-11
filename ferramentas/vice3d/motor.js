// Palco Vice: motor 3D (Three.js) que renderiza cenas originais no clima de Vice City, quadro a quadro.
// Uso pelo render.py: await preparar(nome, params) e depois quadro(t) -> dataURL JPEG.
import * as THREE from 'three';
import { EffectComposer } from 'three/addons/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/addons/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/addons/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/addons/postprocessing/OutputPass.js';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { CENAS } from './cenas.js';

const q = new URLSearchParams(location.search);
const W = +(q.get('w') || 1080), H = +(q.get('h') || 1920);
const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true, powerPreference: 'high-performance' });
renderer.setPixelRatio(1); renderer.setSize(W, H);
renderer.toneMapping = THREE.ACESFilmicToneMapping; renderer.toneMappingExposure = 1.0;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = false;
document.body.appendChild(renderer.domElement);

// ---------- utilidades ----------
export const ease = (u) => u < 0 ? 0 : u > 1 ? 1 : u * u * (3 - 2 * u);
export const lerp = (a, b, u) => a + (b - a) * u;
export const v3 = (a) => new THREE.Vector3(...a);
export function rng(seed = 1) { let s = seed >>> 0 || 1; return () => ((s = (s * 1664525 + 1013904223) >>> 0) / 4294967296); }
export function cor(c) { return new THREE.Color(c); }

// céu em degradê com sol listrado (synthwave)
export function ceu(scene, o = {}) {
  const top = cor(o.topo || '#12002b'), mid = cor(o.meio || '#7a1f7a'), bot = cor(o.base || '#ff7a3d');
  const g = new THREE.SphereGeometry(900, 48, 24);
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { top: { value: top }, mid: { value: mid }, bot: { value: bot }, hz: { value: o.horizonte ?? 0.0 } },
    vertexShader: 'varying vec3 vp; void main(){ vp = normalize(position); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} ',
    fragmentShader: `uniform vec3 top; uniform vec3 mid; uniform vec3 bot; uniform float hz; varying vec3 vp;
      void main(){ float y = vp.y - hz; vec3 c = y>0.18 ? mix(mid, top, smoothstep(0.18,0.75,y)) : mix(bot, mid, smoothstep(-0.02,0.18,y));
      gl_FragColor = vec4(c,1.0); }` });
  const s = new THREE.Mesh(g, m); s.renderOrder = -10; scene.add(s);
  if (o.estrelas) {
    const r = rng(7), pts = [];
    for (let i = 0; i < 900; i++) { const th = r() * Math.PI * 2, y = 0.15 + r() * 0.85, rr = Math.sqrt(1 - y * y); pts.push(Math.cos(th) * rr * 850, y * 850, Math.sin(th) * rr * 850); }
    const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
    scene.add(new THREE.Points(pg, new THREE.PointsMaterial({ color: 0xffffff, size: 1.6, sizeAttenuation: false, fog: false, transparent: true, opacity: o.estrelas })));
  }
  if (o.sol !== false) {
    const sm = new THREE.ShaderMaterial({ transparent: true, fog: false, depthWrite: false, toneMapped: false,
      uniforms: { a: { value: cor(o.solTopo || '#ffe45c') }, b: { value: cor(o.solBase || '#ff2a8a') }, faixas: { value: o.faixas ?? 1.0 } },
      vertexShader: 'varying vec2 uv0; void main(){ uv0=uv; gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.0);} ',
      fragmentShader: `uniform vec3 a; uniform vec3 b; uniform float faixas; varying vec2 uv0;
        void main(){ vec2 p = uv0*2.0-1.0; float d = length(p); if(d>1.0) discard;
        float y = uv0.y; float band = 1.0; if(faixas>0.5 && y<0.55){ float k = (0.55-y)/0.55; float per = 0.11; float w = per*(0.15+0.6*k);
          if(mod(0.55-y, per) < w) discard; }
        vec3 c = mix(b, a, smoothstep(0.0,1.0,y)); gl_FragColor = vec4(c*${(o.solBrilho ?? 1.0).toFixed(2)}, 1.0); }` });
    const sol = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), sm);
    const R = o.solRaio || 140, ang = o.solAz ?? 0, el = o.solEl ?? 0.06;
    sol.scale.setScalar(R * 2); sol.position.set(Math.sin(ang) * 800, el * 800, -Math.cos(ang) * 800); sol.lookAt(0, el * 800, 0);
    sol.renderOrder = -9; scene.add(sol);
  }
  scene.fog = new THREE.Fog(o.neblina || mid.clone().lerp(bot, 0.5), o.neblinaPerto ?? 60, o.neblinaLonge ?? 520);
}

// mar com ondas low-poly
export function mar(scene, o = {}) {
  const g = new THREE.PlaneGeometry(o.tam || 1400, o.tam || 1400, o.seg || 140, o.seg || 140); g.rotateX(-Math.PI / 2);
  const base = g.attributes.position.array.slice();
  const m = new THREE.MeshStandardMaterial({ color: o.cor || '#1b1046', roughness: o.rug ?? 0.7, metalness: o.met ?? 0.1, flatShading: true, emissive: o.brilhoCor || o.cor || '#1b1046', emissiveIntensity: o.brilho ?? 0.35 });
  const mesh = new THREE.Mesh(g, m); mesh.position.y = o.y ?? 0; scene.add(mesh);
  return { mesh, update(t) {
    const p = g.attributes.position.array, A = o.amp ?? 0.35;
    for (let i = 0; i < p.length; i += 3) { const x = base[i], z = base[i + 2];
      p[i + 1] = A * (Math.sin(x * 0.11 + t * 1.3) + Math.cos(z * 0.13 + t * 1.1) * 0.8 + Math.sin((x + z) * 0.05 + t * 0.7) * 0.6); }
    g.attributes.position.needsUpdate = true; g.computeVertexNormals();
  } };
}

export function chao(scene, o = {}) {
  const g = new THREE.PlaneGeometry(o.w || 600, o.d || 600, 1, 1); g.rotateX(-Math.PI / 2);
  const m = new THREE.MeshStandardMaterial({ color: o.cor || '#2a1838', roughness: o.rug ?? 0.9, metalness: o.met ?? 0.0 });
  const c = new THREE.Mesh(g, m); c.position.set(o.x || 0, o.y || 0, o.z || 0); scene.add(c); return c;
}

// grade neon do chão
export function grade(scene, o = {}) {
  const n = o.n || 60, tam = o.tam || 600, pts = [];
  for (let i = -n; i <= n; i++) { const k = (i / n) * tam / 2; pts.push(-tam / 2, 0, k, tam / 2, 0, k, k, 0, -tam / 2, k, 0, tam / 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  const l = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: o.cor || '#ff3df0', transparent: true, opacity: o.op ?? 0.8, toneMapped: false }));
  l.position.y = (o.y ?? 0) + 0.02; scene.add(l); return l;
}

// palmeira procedural
export function palmeira(o = {}) {
  const r = rng(o.seed || 3), grp = new THREE.Group(), h = o.h || 9, curva = o.curva ?? 1.6;
  const tronco = new THREE.MeshStandardMaterial({ color: o.troncoCor || '#3b2417', roughness: 1, flatShading: true });
  const folha = new THREE.MeshStandardMaterial({ color: o.folhaCor || '#0f3d2c', roughness: 0.9, side: THREE.DoubleSide, flatShading: true });
  const segs = 7; let topo = new THREE.Vector3();
  for (let i = 0; i < segs; i++) {
    const u0 = i / segs, u1 = (i + 1) / segs;
    const p0 = new THREE.Vector3(curva * u0 * u0, h * u0, 0), p1 = new THREE.Vector3(curva * u1 * u1, h * u1, 0);
    const len = p0.distanceTo(p1), cil = new THREE.Mesh(new THREE.CylinderGeometry(0.22 - u1 * 0.08, 0.26 - u0 * 0.08, len * 1.04, 6), tronco);
    cil.position.copy(p0).lerp(p1, 0.5); cil.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), p1.clone().sub(p0).normalize()); grp.add(cil); topo = p1;
  }
  const nf = o.folhas || 9;
  for (let i = 0; i < nf; i++) {
    const L = 3.0 + r() * 1.6, sh = new THREE.Shape(); sh.moveTo(0, 0);
    sh.quadraticCurveTo(L * 0.45, 0.6, L, 0.0); sh.quadraticCurveTo(L * 0.45, -0.6, 0, 0);
    const fg = new THREE.ShapeGeometry(sh, 8); fg.rotateX(-Math.PI / 2);
    const pos = fg.attributes.position, k = 0.10 + r() * 0.08;
    for (let j = 0; j < pos.count; j++) { const x = pos.getX(j), z = pos.getZ(j); pos.setY(j, -k * x * x + 0.35 * x - Math.abs(z) * 0.25); }
    fg.computeVertexNormals();
    const pivo = new THREE.Group(); pivo.position.copy(topo); pivo.rotation.y = (i / nf) * Math.PI * 2 + r() * 0.35;
    const f = new THREE.Mesh(fg, folha); f.rotation.z = -0.15 + r() * 0.3; pivo.add(f); grp.add(pivo);
  }
  grp.position.set(o.x || 0, o.y || 0, o.z || 0); grp.rotation.y = o.ry ?? r() * 6.28; grp.scale.setScalar(o.s || 1);
  return grp;
}

// textura de janelas acesas para prédios
const _jan = {};
export function texJanelas(seed = 1, cores = ['#ffd27a', '#7af0ff', '#ff7ad9']) {
  const k = seed + cores.join(); if (_jan[k]) return _jan[k];
  const c = document.createElement('canvas'); c.width = 128; c.height = 256; const x = c.getContext('2d'), r = rng(seed);
  x.fillStyle = '#05030c'; x.fillRect(0, 0, 128, 256);
  for (let j = 0; j < 32; j++) for (let i = 0; i < 8; i++) { if (r() < 0.42) { x.fillStyle = cores[Math.floor(r() * cores.length)]; x.globalAlpha = 0.5 + r() * 0.5; x.fillRect(i * 16 + 3, j * 8 + 2, 10, 4); } }
  x.globalAlpha = 1; const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.NearestFilter; _jan[k] = t; return t;
}
export function predio(o = {}) {
  const w = o.w || 8, d = o.d || 8, h = o.h || 30, grp = new THREE.Group();
  const tex = texJanelas(o.seed || 1, o.cores).clone(); tex.needsUpdate = true; tex.repeat.set(Math.max(1, w / 8), Math.max(1, h / 30));
  const m = new THREE.MeshStandardMaterial({ color: o.cor || '#151020', emissive: '#ffffff', emissiveMap: tex, emissiveIntensity: o.brilho ?? 1.2, roughness: 0.7 });
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); b.position.y = h / 2; grp.add(b);
  if (o.neon) { // contorno neon no topo
    const nm = new THREE.MeshBasicMaterial({ color: o.neon, toneMapped: false });
    for (const [sx, sz, lx, lz] of [[0, d / 2, w, 0.25], [0, -d / 2, w, 0.25], [w / 2, 0, 0.25, d], [-w / 2, 0, 0.25, d]]) {
      const e = new THREE.Mesh(new THREE.BoxGeometry(lx, 0.3, lz), nm); e.position.set(sx, h - 0.4, sz); grp.add(e);
    }
  }
  grp.position.set(o.x || 0, o.y || 0, o.z || 0); grp.rotation.y = o.ry || 0; return grp;
}
export function skyline(scene, o = {}) {
  const r = rng(o.seed || 11), grp = new THREE.Group(), neons = ['#ff3df0', '#3dfcff', '#ffb13d', '#9d5cff'];
  for (let i = 0; i < (o.n || 40); i++) {
    const x = (r() - 0.5) * (o.largura || 260), z = (o.z || -160) - r() * (o.prof || 80);
    grp.add(predio({ x, z, w: 6 + r() * 10, d: 6 + r() * 10, h: 14 + Math.pow(r(), 1.6) * (o.alt || 70), seed: i + 1, neon: r() < 0.35 ? neons[i % 4] : null }));
  }
  scene.add(grp); return grp;
}

// letreiro/placa: texto desenhado num canvas
export function placa(texto, o = {}) {
  const c = document.createElement('canvas'), x = c.getContext('2d'), fs = o.fs || 96, font = `${o.peso || 900} ${fs}px ${o.fonte || 'Arial Black, Arial, sans-serif'}`;
  x.font = font; const linhas = String(texto).split('\n'); const tw = Math.max(...linhas.map(l => x.measureText(l).width));
  c.width = Math.ceil(tw + fs * 0.8); c.height = Math.ceil(fs * 1.25 * linhas.length + fs * 0.5);
  if (o.fundo) { x.fillStyle = o.fundo; x.fillRect(0, 0, c.width, c.height); }
  x.font = font; x.textAlign = 'center'; x.textBaseline = 'middle';
  linhas.forEach((l, i) => { const y = fs * 0.85 + i * fs * 1.25;
    if (o.brilho !== false && !o.fundo) { x.shadowColor = o.cor || '#ff3df0'; x.shadowBlur = fs * 0.35; }
    x.fillStyle = o.cor || '#ff3df0'; x.fillText(l, c.width / 2, y); x.shadowBlur = 0; });
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 4;
  const alt = o.alt || 2, larg = alt * c.width / c.height;
  const m = new THREE.MeshBasicMaterial({ map: t, transparent: !o.fundo, toneMapped: o.fundo ? true : false, side: THREE.DoubleSide, fog: o.fog ?? true });
  const p = new THREE.Mesh(new THREE.PlaneGeometry(larg, alt), m); if (o.int) m.color.setScalar(o.int); return p;
}

// GLTF do KayKit (CC0)
const loader = new GLTFLoader(), _gl = {};
export async function gltf(nome) {
  if (!_gl[nome]) _gl[nome] = loader.loadAsync(`./ativos/${nome}.gltf`).then(g => g.scene);
  const s = await _gl[nome]; return s.clone(true);
}

export function luzes(scene, o = {}) {
  scene.add(new THREE.HemisphereLight(o.ceu || '#ff9ad5', o.chao || '#1a0a33', o.hemi ?? 0.9));
  const d = new THREE.DirectionalLight(o.sol || '#ffb38a', o.dir ?? 1.6); d.position.set(...(o.pos || [-40, 30, -80])); scene.add(d);
  return d;
}

// câmera que se move suavemente de "de" para "para", olhando de "olhar" para "olhar2"
export function camera(P, dur) {
  const cam = new THREE.PerspectiveCamera(P.fov || 50, W / H, 0.1, 2000);
  const a = v3(P.de), b = v3(P.para || P.de), la = v3(P.olhar || [0, 0, 0]), lb = v3(P.olhar2 || P.olhar || [0, 0, 0]);
  const tremor = P.tremor || 0;
  return { cam, update(t) { const u = ease(t / dur); cam.position.lerpVectors(a, b, u);
    if (tremor) { cam.position.x += Math.sin(t * 37) * tremor; cam.position.y += Math.cos(t * 41) * tremor; }
    cam.lookAt(new THREE.Vector3().lerpVectors(la, lb, u)); } };
}

// ---------- ciclo ----------
let atual = null, composer = null, bloom = null;
window.preparar = async (nome, P = {}) => {
  const fab = CENAS[nome]; if (!fab) throw new Error('cena desconhecida: ' + nome);
  const scene = new THREE.Scene(); const dur = P.dur || 9;
  const c = await fab(scene, P, dur);
  const cam = c.camera || camera(c.cam, dur);
  composer = new EffectComposer(renderer, new THREE.WebGLRenderTarget(W, H, { type: THREE.HalfFloatType, samples: 4 }));
  composer.setPixelRatio(1); composer.setSize(W, H);
  composer.addPass(new RenderPass(scene, cam.cam));
  bloom = new UnrealBloomPass(new THREE.Vector2(W / 2, H / 2), c.bloom ?? 0.9, c.bloomRaio ?? 0.55, c.bloomLimiar ?? 0.72);
  composer.addPass(bloom); composer.addPass(new OutputPass());
  renderer.toneMappingExposure = c.exposicao ?? 1.0;
  atual = { scene, cam, c, dur };
  return true;
};
window.quadro = (t, qualidade = 0.9) => {
  const { cam, c } = atual; cam.update(t); c.update && c.update(t);
  composer.render(); return renderer.domElement.toDataURL('image/jpeg', qualidade);
};
window.pronto = true;
// ---------- peças extras ----------
export function caixa(w, h, d, c, o = {}) {
  const m = o.basico ? new THREE.MeshBasicMaterial({ color: c, toneMapped: o.tm ?? false, transparent: !!o.op, opacity: o.op ?? 1, fog: o.fog ?? true })
    : new THREE.MeshStandardMaterial({ color: c, roughness: o.rug ?? 0.7, metalness: o.met ?? 0.1, emissive: o.em || '#000000', emissiveIntensity: o.emi ?? 1, flatShading: o.flat ?? false, transparent: !!o.op, opacity: o.op ?? 1 });
  const b = new THREE.Mesh(new THREE.BoxGeometry(w, h, d), m); if (o.pos) b.position.set(...o.pos); if (o.rot) b.rotation.set(...o.rot); return b;
}
export function neon(pontos, c, raio = 0.08, fechado = false) {
  const curva = new THREE.CatmullRomCurve3(pontos.map(p => v3(p)), fechado, 'centripetal');
  return new THREE.Mesh(new THREE.TubeGeometry(curva, Math.max(16, pontos.length * 12), raio, 8, fechado), new THREE.MeshBasicMaterial({ color: c, toneMapped: false }));
}
export function sala(scene, o = {}) {
  const w = o.w || 10, h = o.h || 4, d = o.d || 10;
  const g = new THREE.BoxGeometry(w, h, d); const m = new THREE.MeshStandardMaterial({ color: o.parede || '#2b1b3a', roughness: 0.85, side: THREE.BackSide });
  const r = new THREE.Mesh(g, m); r.position.set(o.x || 0, h / 2, o.z || 0); scene.add(r);
  const piso = chao(scene, { w: w - 0.02, d: d - 0.02, y: 0.01, x: o.x || 0, z: o.z || 0, cor: o.piso || '#1a1222', rug: o.pisoRug ?? 0.35, met: 0.2 });
  return { r, piso };
}
export function balao(c, o = {}) {
  const g = new THREE.Group();
  const b = new THREE.Mesh(new THREE.SphereGeometry(0.35, 24, 18), new THREE.MeshStandardMaterial({ color: c, roughness: 0.25, metalness: 0.05, emissive: c, emissiveIntensity: o.emi ?? 0.25 }));
  b.scale.set(1, 1.18, 1); g.add(b);
  const n = new THREE.Mesh(new THREE.ConeGeometry(0.06, 0.1, 8), b.material); n.position.y = -0.44; n.rotation.x = Math.PI; g.add(n);
  if (o.fio !== false) { const fg = new THREE.BufferGeometry().setFromPoints([0, 1, 2, 3, 4, 5].map(i => new THREE.Vector3(Math.sin(i) * 0.04, -0.5 - i * 0.25, 0)));
    g.add(new THREE.Line(fg, new THREE.LineBasicMaterial({ color: '#dddddd' }))); }
  return g;
}
export function pizza(o = {}) {
  const g = new THREE.Group();
  const massa = new THREE.Mesh(new THREE.CylinderGeometry(0.5, 0.5, 0.05, 32), new THREE.MeshStandardMaterial({ color: '#e0a252', roughness: 0.9 }));
  const molho = new THREE.Mesh(new THREE.CylinderGeometry(0.44, 0.44, 0.06, 32), new THREE.MeshStandardMaterial({ color: '#f2c94c', roughness: 0.7 }));
  g.add(massa, molho); const r = rng(o.seed || 5);
  for (let i = 0; i < 9; i++) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.06, 0.06, 0.07, 12), new THREE.MeshStandardMaterial({ color: '#b3261e', roughness: 0.6 }));
    const a = r() * 6.28, d = 0.1 + r() * 0.28; p.position.set(Math.cos(a) * d, 0.01, Math.sin(a) * d); g.add(p); }
  return g;
}
export function caixaPizza(o = {}) {
  const g = new THREE.Group(); const m = new THREE.MeshStandardMaterial({ color: o.cor || '#d8c7a3', roughness: 0.95 });
  const base = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.12, 1.1), m); g.add(base);
  const tampa = new THREE.Mesh(new THREE.BoxGeometry(1.1, 0.03, 1.1), m); tampa.position.set(0, 0.06, -0.55); tampa.geometry.translate(0, 0, 0.55);
  tampa.rotation.x = -(o.aberta ?? 1.2); tampa.position.z = -0.55; g.add(tampa);
  const sel = new THREE.Mesh(new THREE.CircleGeometry(0.25, 20), new THREE.MeshBasicMaterial({ color: '#c0392b' })); sel.rotation.x = -Math.PI / 2; sel.position.y = 0.065;
  if (!(o.aberta > 0.2)) g.add(sel);
  return g;
}

export { THREE, W, H };
