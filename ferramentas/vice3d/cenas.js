// Biblioteca de cenas do Segredos de Vice (arte original, sem personagens nem marcas do jogo).
// Cada cena: async (scene, P, dur) => { cam: {de, para, olhar, olhar2, fov}, update?(t), bloom?, exposicao? }
import { THREE, ceu, mar, chao, grade, palmeira, predio, skyline, placa, gltf, luzes, rng, ease, lerp, v3, cor,
  caixa, neon, sala, balao, pizza, caixaPizza } from './motor.js';

export const CENAS = {};
const NEONS = ['#ff3df0', '#3dfcff', '#ffb13d', '#9d5cff', '#47ff8a'];
const clamp01 = (x) => Math.max(0, Math.min(1, x));

// ---------- teste ----------
CENAS.praia_noite = async (scene, P, dur) => {
  ceu(scene, { estrelas: 0.6, solEl: 0.05, neblinaPerto: 80, neblinaLonge: 700 });
  luzes(scene, {});
  const m = mar(scene, {});
  chao(scene, { w: 400, d: 60, z: 40, y: 0.3, cor: '#3a2346' });
  skyline(scene, { z: -260, prof: 120, n: 50 });
  for (let i = 0; i < 9; i++) scene.add(palmeira({ x: -24 + i * 6 + Math.sin(i) * 2, z: 22 + (i % 3) * 3, h: 8 + (i % 4), seed: i + 2, y: 0.3 }));
  return { cam: { de: [0, 5, 48], para: [0, 7, 34], olhar: [0, 9, -100], olhar2: [0, 10, -100], fov: 55 }, update: (t) => m.update(t) };
};

// ================= 1. PALHAÇO DO ELEVADOR =================
CENAS.hotel_praia = async (scene, P, dur) => {
  ceu(scene, { topo: '#0b0024', meio: '#3a0f5e', base: '#c2406e', estrelas: 0.8, sol: false, neblina: '#2a0d40', neblinaPerto: 60, neblinaLonge: 420 });
  luzes(scene, { hemi: 0.55, dir: 0.4, ceu: '#b07aff', sol: '#ff8ad1' });
  chao(scene, { w: 300, d: 300, cor: '#1c1226', rug: 0.4, met: 0.3 });
  // calçada e rua molhada
  scene.add(caixa(120, 0.2, 10, '#2a2233', { pos: [0, 0.1, 6], rug: 0.3, met: 0.4 }));
  // hotel art déco: corpo + faixas + torre central
  const H = new THREE.Group(); const corpo = '#e9d6f2';
  H.add(caixa(26, 18, 12, corpo, { pos: [0, 9, -8], rug: 0.8 }));
  H.add(caixa(8, 26, 12.4, '#f4e8fa', { pos: [0, 13, -8], rug: 0.8 }));
  for (let y = 3; y < 18; y += 3.2) H.add(caixa(26.4, 0.35, 12.6, '#5ad7e8', { pos: [0, y, -8], em: '#2ec5da', emi: 0.6 }));
  // janelas acesas
  const r = rng(4);
  for (let y = 4.4; y < 17; y += 3.2) for (let x = -11.5; x <= 11.5; x += 2.3) { if (Math.abs(x) < 4.5) continue;
    const ac = r() < 0.55; H.add(caixa(1.3, 1.6, 0.1, ac ? '#ffd9a0' : '#1a1030', { pos: [x, y, -1.95], basico: true, tm: !ac })); }
  // neon vertical "HOTEL" (genérico) e contorno da torre
  const let1 = placa('HOTEL', { cor: '#ff3df0', fs: 120, alt: 2.2 }); let1.position.set(0, 21.5, -1.7); H.add(let1);
  H.add(neon([[-4, 0.5, -1.75], [-4, 26, -1.75]], '#3dfcff', 0.09)); H.add(neon([[4, 0.5, -1.75], [4, 26, -1.75]], '#3dfcff', 0.09));
  H.add(neon([[-13, 18.1, -1.8], [13, 18.1, -1.8]], '#ff3df0', 0.1));
  // marquise da entrada
  H.add(caixa(8, 0.5, 3, '#2b1640', { pos: [0, 4, -0.6] })); H.add(neon([[-4, 3.75, 0.9], [4, 3.75, 0.9]], '#ffb13d', 0.08));
  H.add(caixa(3, 3.4, 0.1, '#ffcf8a', { pos: [0, 1.8, -1.95], basico: true }));
  scene.add(H);
  for (let i = 0; i < 6; i++) scene.add(palmeira({ x: -15 + i * 6 + (i > 2 ? 0 : 0), z: 9 + (i % 2) * 1.5, h: 10 + (i % 3), seed: 20 + i, folhaCor: '#0a2a22' }));
  // reflexos na rua molhada
  const refl = new THREE.Mesh(new THREE.PlaneGeometry(10, 10), new THREE.MeshBasicMaterial({ color: '#ff3df0', transparent: true, opacity: 0.12, toneMapped: false }));
  refl.rotation.x = -Math.PI / 2; refl.position.set(0, 0.22, 7); scene.add(refl);
  return { cam: { de: [0, 3, 48], para: [0, 5, 38], olhar: [0, 11, -8], olhar2: [0, 12, -8], fov: 50 }, bloom: 0.6, bloomLimiar: 0.8 };
};

CENAS.relogio_neon = async (scene, P, dur) => {
  ceu(scene, { topo: '#07001a', meio: '#22083d', base: '#4a0f4f', estrelas: 0.5, sol: false, neblina: '#120424' });
  luzes(scene, { hemi: 0.3, dir: 0.2 });
  grade(scene, { cor: '#9d5cff', op: 0.5, y: 0 }); chao(scene, { cor: '#07030f', rug: 0.2, met: 0.6 });
  const moldura = new THREE.Group(); moldura.add(caixa(9, 4, 0.6, '#120a1d', { pos: [0, 0, 0], rug: 0.3, met: 0.6 }));
  moldura.add(neon([[-4.6, -2.1, 0.35], [4.6, -2.1, 0.35], [4.6, 2.1, 0.35], [-4.6, 2.1, 0.35]], '#3dfcff', 0.06, true));
  const a = placa('22:00', { cor: '#ff3df0', fs: 200, alt: 3, fonte: 'Courier New, monospace', peso: 700 });
  const b = placa('02:00', { cor: '#ffb13d', fs: 200, alt: 3, fonte: 'Courier New, monospace', peso: 700 });
  a.position.z = b.position.z = 0.36; moldura.add(a, b); moldura.position.set(0, 5.5, 0); scene.add(moldura);
  const lua = new THREE.Mesh(new THREE.CircleGeometry(9, 48), new THREE.MeshBasicMaterial({ color: '#fbe6ff', toneMapped: false, fog: false }));
  lua.position.set(-30, 60, -300); scene.add(lua);
  return { cam: { de: [-2.5, 4.5, 13], para: [1.5, 5.6, 10.5], olhar: [0, 5.5, 0], fov: 45 }, bloom: 1.1,
    update: (t) => { const u = t / dur; const fl = u > 0.48 && u < 0.56 ? (Math.sin(t * 60) > 0 ? 1 : 0) : 1;
      a.visible = u < 0.52 && fl; b.visible = u >= 0.52 && fl; } };
};

CENAS.saguao_elevador = async (scene, P, dur) => {
  scene.fog = new THREE.Fog('#120a18', 8, 40);
  sala(scene, { w: 16, h: 6, d: 16, parede: '#3a2a3a', piso: '#2a1e2a', pisoRug: 0.15 });
  scene.add(new THREE.HemisphereLight('#ffd7b0', '#2a1020', 0.6));
  const pl = new THREE.PointLight('#ffb37a', 14, 18, 1.6); pl.position.set(0, 5.5, 2); scene.add(pl);
  // xadrez art déco no piso
  for (let i = -7; i < 8; i += 2) for (let j = -7; j < 8; j += 2) scene.add(caixa(1, 0.02, 1, ((i + j) / 2) % 2 ? '#e8d9c4' : '#1a1418', { pos: [i, 0.03, j], rug: 0.2, met: 0.2 }));
  const fundo = -7.9;
  for (const [x, quebrado] of [[-2.2, true], [2.2, false]]) {
    scene.add(caixa(3.2, 4.4, 0.2, '#b89a5a', { pos: [x, 2.2, fundo], met: 0.8, rug: 0.25 }));
    scene.add(caixa(1.35, 3.8, 0.12, '#cdb98a', { pos: [x - 0.7, 1.95, fundo + 0.14], met: 0.9, rug: 0.2 }));
    scene.add(caixa(1.35, 3.8, 0.12, '#cdb98a', { pos: [x + 0.7, 1.95, fundo + 0.14], met: 0.9, rug: 0.2 }));
    const ind = caixa(0.9, 0.3, 0.05, quebrado ? '#3a0a0a' : '#ff9a3d', { pos: [x, 4.7, fundo + 0.12], basico: true }); scene.add(ind);
  }
  const plac = placa('FORA DE\nSERVIÇO', { fundo: '#f3eee2', cor: '#1b1b1b', fs: 70, alt: 0.9, brilho: false });
  plac.position.set(-2.2, 2.2, fundo + 0.25); plac.rotation.z = 0.05; scene.add(plac);
  const b = balao('#e0141e', { emi: 0.35 }); b.position.set(-0.3, 2.6, fundo + 0.9); scene.add(b);
  const luzB = new THREE.PointLight('#ff2a2a', 4, 4, 2); luzB.position.set(-0.3, 2.6, fundo + 1.4); scene.add(luzB);
  return { cam: { de: [3, 1.7, 3.5], para: [0.6, 1.8, -2.5], olhar: [-1.2, 2.3, fundo], olhar2: [-0.8, 2.5, fundo], fov: 50 }, bloom: 0.6, bloomLimiar: 0.85,
    update: (t) => { b.position.y = 2.6 + Math.sin(t * 1.7) * 0.06; b.rotation.y = Math.sin(t * 0.8) * 0.3; } };
};

CENAS.elevador_baloes = async (scene, P, dur) => {
  scene.fog = new THREE.Fog('#0a0510', 2, 14);
  sala(scene, { w: 3.2, h: 3.4, d: 3.2, parede: '#8a7650', piso: '#3a2d22' });
  const hemi = new THREE.HemisphereLight('#ffe3b8', '#40202a', 1.0); scene.add(hemi);
  const lamp = new THREE.PointLight('#ffd9a0', 8, 8, 1.5); lamp.position.set(0, 3.2, 0); scene.add(lamp);
  const painel = caixa(1.2, 0.08, 1.2, '#fff1d0', { pos: [0, 3.38, 0], basico: true }); scene.add(painel);
  const r = rng(9), bals = [];
  for (let i = 0; i < 26; i++) { const c = NEONS[i % 5] === '#47ff8a' ? '#e0141e' : ['#e0141e', '#ffcc00', '#2f80ff', '#ff4fb0', '#22c55e'][i % 5];
    const b = balao(c, { fio: false, emi: 0.2 }); b.position.set((r() - 0.5) * 2.6, 0.6 + r() * 2.5, (r() - 0.5) * 2.6); b.userData = { y0: b.position.y, f: r() * 6, pop: 0.35 + r() * 0.35 };
    b.scale.setScalar(0.9 + r() * 0.4); scene.add(b); bals.push(b); }
  return { cam: { de: [0, 1.6, 1.45], para: [0, 1.7, 1.2], olhar: [0, 1.8, -1.5], fov: 75, tremor: 0.004 }, bloom: 0.5, bloomLimiar: 0.9,
    update: (t) => { const u = t / dur;
      bals.forEach((b, i) => { const vivo = u < b.userData.pop; const s = vivo ? 1 : 0; b.visible = vivo;
        b.position.y = b.userData.y0 + Math.sin(t * 1.3 + b.userData.f) * 0.08 + u * 0.4; });
      let k = 1; if (u > 0.55) k = Math.sin(t * 47) > 0.2 ? 0.9 : 0.15; if (u > 0.78) k = 0.03;
      hemi.intensity = 1.0 * k; lamp.intensity = 8 * k; painel.visible = k > 0.5; } };
};

CENAS.cupom_chao = async (scene, P, dur) => {
  scene.fog = new THREE.Fog('#0d0712', 3, 22);
  sala(scene, { w: 4, h: 3.2, d: 20, parede: '#3d2a3a', piso: '#5a1f2a', pisoRug: 0.9 });
  scene.add(new THREE.HemisphereLight('#ffc9a6', '#200a14', 0.35));
  const pl = new THREE.PointLight('#ffaa66', 10, 10, 1.5); pl.position.set(0, 3, 1); scene.add(pl);
  for (let z = -9; z < 10; z += 4) scene.add(caixa(0.5, 0.06, 0.5, '#ffe2b0', { pos: [0, 3.17, z], basico: true }));
  const cup = placa('VALE 1\nCUECA LIMPA\nGRÁTIS', { fundo: '#ff7ac0', cor: '#3a0626', fs: 64, alt: 0.55, brilho: false });
  cup.rotation.x = -Math.PI / 2; cup.rotation.z = 0.35; cup.position.set(0.1, 0.03, 0); scene.add(cup);
  const bal = balao('#e0141e', { emi: 0.3 }); bal.position.set(1.2, 0.35, -3); bal.scale.setScalar(0.8); bal.rotation.z = 1.2; scene.add(bal);
  return { cam: { de: [0.6, 1.8, 2.4], para: [0.15, 0.95, 0.85], olhar: [0, 0, 0.3], olhar2: [0.05, 0, 0.62], fov: 45 }, bloom: 0.45, bloomLimiar: 0.9 };
};

// ================= 2. MENSAGEM NA RÁDIO =================
CENAS.radio_carro = async (scene, P, dur) => {
  scene.fog = new THREE.Fog('#05030a', 3, 30); scene.background = new THREE.Color('#05030a');
  scene.add(new THREE.HemisphereLight('#7a5cff', '#0a0510', 0.25));
  const painel = caixa(8, 1.6, 2, '#140d1c', { pos: [0, 0.8, 0], rug: 0.5 }); scene.add(painel);
  const frente = caixa(2.6, 1.0, 0.1, '#0a0710', { pos: [0, 1.0, 1.02], rug: 0.4, met: 0.5 }); scene.add(frente);
  const visor = placa('FM 107.7', { fundo: '#031a1f', cor: '#3dfcff', fs: 110, alt: 0.34, fonte: 'Courier New, monospace', peso: 700 });
  visor.position.set(0, 1.2, 1.08); visor.material.toneMapped = false; visor.material.color.setScalar(1.6); scene.add(visor);
  const barras = [];
  for (let i = 0; i < 14; i++) { const b = caixa(0.09, 0.3, 0.02, '#ff3df0', { basico: true, pos: [-0.75 + i * 0.115, 0.82, 1.08] }); barras.push(b); scene.add(b); }
  for (const x of [-1.05, 1.05]) { const k = new THREE.Mesh(new THREE.CylinderGeometry(0.16, 0.16, 0.12, 24), new THREE.MeshStandardMaterial({ color: '#c0c0c8', metalness: 0.9, roughness: 0.3 }));
    k.rotation.x = Math.PI / 2; k.position.set(x, 1.0, 1.12); scene.add(k); }
  scene.add(neon([[-4, 1.62, 1.0], [4, 1.62, 1.0]], '#9d5cff', 0.025));
  // para-brisa: estrada noturna lá fora
  const fora = new THREE.Group(); fora.position.set(0, 0, -40); scene.add(fora);
  for (let i = 0; i < 12; i++) fora.add(caixa(0.3, 0.02, 3, '#ffd27a', { basico: true, pos: [0, -1.5, -i * 10] }));
  for (let i = 0; i < 8; i++) { const p = palmeira({ x: (i % 2 ? 9 : -9), z: -i * 14, h: 10, seed: i + 40, folhaCor: '#050308', troncoCor: '#050308' }); p.position.y = -1.6; fora.add(p); }
  const ceuF = new THREE.Mesh(new THREE.PlaneGeometry(400, 120), new THREE.MeshBasicMaterial({ color: '#3a0f5e', fog: false })); ceuF.position.set(0, 30, -200); scene.add(ceuF);
  return { cam: { de: [0.9, 1.9, 3.6], para: [0.2, 1.4, 2.35], olhar: [0, 1.05, 1.0], fov: 50 }, bloom: 1.0, bloomLimiar: 0.6,
    update: (t) => { barras.forEach((b, i) => { const v = 0.25 + 0.75 * Math.abs(Math.sin(t * 5 + i * 0.7) * Math.sin(t * 2.3 + i)); b.scale.y = v; b.position.y = 0.67 + 0.15 * v; });
      fora.children.forEach(c => { if (c.geometry && c.geometry.type === 'BoxGeometry') { c.position.z = ((c.position.z + t * 0) % 120); } }); } };
};

CENAS.onda_sonora = async (scene, P, dur) => {
  ceu(scene, { topo: '#05001a', meio: '#1d0640', base: '#6a1460', sol: false, estrelas: 0.7, neblina: '#0c0222' });
  grade(scene, { cor: '#ff3df0', op: 0.55 }); chao(scene, { cor: '#05020c', rug: 0.2, met: 0.7 });
  const N = 220, pts = new Float32Array(N * 3), g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pts, 3));
  const linha = new THREE.Line(g, new THREE.LineBasicMaterial({ color: '#3dfcff', toneMapped: false })); scene.add(linha);
  const tubos = new THREE.Group(); scene.add(tubos);
  const barras = []; for (let i = 0; i < 40; i++) { const b = caixa(0.32, 1, 0.32, i % 2 ? '#ff3df0' : '#9d5cff', { basico: true }); b.position.set(-13 + i * 0.66, 0, -6); barras.push(b); scene.add(b); }
  return { cam: { de: [-4, 4, 14], para: [4, 5, 12], olhar: [0, 4, -4], fov: 55 }, bloom: 1.2, bloomLimiar: 0.55,
    update: (t) => { for (let i = 0; i < N; i++) { const x = -16 + i * (32 / N); const env = Math.exp(-Math.pow((x - (t * 3 - 10)) / 6, 2));
        const y = 4.5 + (Math.sin(x * 3.1 + t * 9) * 0.8 + Math.sin(x * 7.3 - t * 13) * 0.35) * (0.25 + 1.6 * env); pts[i * 3] = x; pts[i * 3 + 1] = y; pts[i * 3 + 2] = 0; }
      g.attributes.position.needsUpdate = true;
      barras.forEach((b, i) => { const h = 0.3 + 3.2 * Math.abs(Math.sin(t * 3 + i * 0.45) * Math.cos(t * 1.7 + i * 0.2)); b.scale.y = h; b.position.y = h / 2; }); } };
};

function farol(o = {}) {
  const g = new THREE.Group();
  g.add(caixa(0.1, 0.1, 0.1, '#000')); // âncora
  const torre = new THREE.Mesh(new THREE.CylinderGeometry(1.1, 1.8, 14, 16), new THREE.MeshStandardMaterial({ color: '#e8e4dc', roughness: 0.8 }));
  torre.position.y = 7; g.add(torre);
  for (let y = 2; y < 14; y += 4) { const f = new THREE.Mesh(new THREE.CylinderGeometry(1.1 + (14 - y) * 0.05 + 0.02, 1.1 + (14 - y - 2) * 0.05 + 0.02, 2, 16), new THREE.MeshStandardMaterial({ color: '#b3262e', roughness: 0.8 }));
    f.position.y = y + 1; g.add(f); }
  g.add(caixa(3, 0.3, 3, '#222', { pos: [0, 14.2, 0] }));
  const lamp = new THREE.Mesh(new THREE.SphereGeometry(0.7, 16, 12), new THREE.MeshBasicMaterial({ color: o.cor || '#fff4c2', toneMapped: false })); lamp.position.y = 15.2; g.add(lamp);
  g.add(caixa(1.8, 0.2, 1.8, '#111', { pos: [0, 16.2, 0] }));
  const feixeM = new THREE.MeshBasicMaterial({ color: o.cor || '#fff4c2', transparent: true, opacity: 0.18, depthWrite: false, toneMapped: false, side: THREE.DoubleSide });
  const feixe = new THREE.Mesh(new THREE.ConeGeometry(4, 60, 24, 1, true), feixeM); feixe.geometry.translate(0, -30, 0); feixe.rotation.z = Math.PI / 2;
  const piv = new THREE.Group(); piv.position.y = 15.2; piv.add(feixe); g.add(piv);
  const rocha = new THREE.Mesh(new THREE.DodecahedronGeometry(4, 0), new THREE.MeshStandardMaterial({ color: '#1d1724', roughness: 1, flatShading: true })); rocha.scale.set(1.3, 0.5, 1.3); g.add(rocha);
  return { g, lamp, piv, feixeM };
}

CENAS.farol_mar = async (scene, P, dur) => {
  const verm = !!P.vermelho;
  ceu(scene, { topo: '#05021a', meio: '#22104a', base: verm ? '#5a1a3a' : '#3a2070', sol: false, estrelas: 0.9, neblina: verm ? '#150410' : '#0b0620', neblinaPerto: 30, neblinaLonge: 260 });
  luzes(scene, { hemi: 0.9, dir: 0.9, ceu: '#8a7cff', sol: '#b8c8ff', pos: [-80, 90, -400] });
  const m = mar(scene, { cor: '#1c1a4a', amp: 0.45 });
  const f = farol({ cor: verm ? '#ff2a2a' : '#fff4c2' }); f.g.position.set(verm ? 10 : 0, 0, -55); scene.add(f.g);
  if (verm) { for (const [x, z, s] of [[-30, -70, 6], [-14, -80, 4], [34, -90, 7]]) { const i = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), new THREE.MeshStandardMaterial({ color: '#120d18', flatShading: true }));
      i.scale.y = 0.35; i.position.set(x, 0, z); scene.add(i); scene.add(palmeira({ x, z: z + 1, y: s * 0.3, h: 7, seed: s, folhaCor: '#05030a', troncoCor: '#05030a' })); } }
  const lua = new THREE.Mesh(new THREE.CircleGeometry(14, 48), new THREE.MeshBasicMaterial({ color: '#cfc8ee', fog: false })); lua.position.set(-60, 120, -400); scene.add(lua);
  return { cam: { de: [-8, 3, -10], para: [-2, 5, -22], olhar: [f.g.position.x, 11, -55], fov: 50 }, bloom: 0.8, bloomLimiar: 0.8,
    update: (t) => { m.update(t); f.piv.rotation.y = t * 0.9; const u = t / dur;
      let on = verm ? (Math.sin(t * 5) > 0 ? 1 : 0.1) : ((u > 0.35 && u < 0.5) || u > 0.85 ? 0 : 1);
      f.lamp.material.color.set(on > 0.5 ? (verm ? '#ff2a2a' : '#fff4c2') : '#1a1520'); f.feixeM.opacity = 0.18 * on; } };
};

CENAS.runas_grama = async (scene, P, dur) => {
  ceu(scene, { topo: '#020010', meio: '#0d0a2a', base: '#1f1840', sol: false, estrelas: 1.0, neblina: '#080616', neblinaPerto: 20, neblinaLonge: 160 });
  scene.add(new THREE.HemisphereLight('#6a7cff', '#050505', 0.35));
  chao(scene, { cor: '#0d1a10', rug: 1 });
  // grama: lâminas instanciadas
  const lam = new THREE.ConeGeometry(0.05, 0.7, 3); lam.translate(0, 0.35, 0);
  const inst = new THREE.InstancedMesh(lam, new THREE.MeshStandardMaterial({ color: '#16361d', roughness: 1 }), 14000); const r = rng(3), mm = new THREE.Matrix4();
  for (let i = 0; i < 14000; i++) { const x = (r() - 0.5) * 60, z = -r() * 60 + 8; mm.compose(new THREE.Vector3(x, 0, z), new THREE.Quaternion().setFromEuler(new THREE.Euler((r() - 0.5) * 0.5, r() * 6, (r() - 0.5) * 0.5)), new THREE.Vector3(1, 0.6 + r(), 1)); inst.setMatrixAt(i, mm); }
  scene.add(inst);
  // runas: símbolos inventados com tubos neon no chão, num círculo
  const runas = new THREE.Group(); runas.position.set(0, 0.06, -8); scene.add(runas);
  const formas = [[[0, 0], [0, 1], [0.5, 0.6]], [[0, 0], [0.5, 1], [1, 0], [0.2, 0.5]], [[0, 1], [0, 0], [0.7, 0.3], [0, 0.6]], [[0.5, 0], [0.5, 1], [0, 0.7], [1, 0.3]], [[0, 0], [1, 1], [0, 1], [1, 0]], [[0, 0.5], [0.5, 1], [1, 0.5], [0.5, 0], [0, 0.5]]];
  const mats = [];
  for (let i = 0; i < 12; i++) { const a = (i / 12) * Math.PI * 2, R = 5, f = formas[i % formas.length];
    const n = neon(f.map(([x, y]) => [x * 0.9 - 0.45, 0, -(y * 1.2 - 0.6)]), '#47ff8a', 0.045); n.position.set(Math.cos(a) * R, 0, Math.sin(a) * R); n.rotation.y = -a + Math.PI / 2; runas.add(n); mats.push(n.material); }
  const anel = neon(Array.from({ length: 33 }, (_, i) => [Math.cos(i / 32 * 6.283) * 6.4, 0, Math.sin(i / 32 * 6.283) * 6.4]), '#2fbf6a', 0.035); runas.add(anel); mats.push(anel.material);
  const luz = new THREE.PointLight('#47ff8a', 6, 14, 1.5); luz.position.set(0, 1.5, -8); scene.add(luz);
  return { cam: { de: [0, 9, 8], para: [0, 5, 0], olhar: [0, 0, -8], fov: 55 }, bloom: 1.1, bloomLimiar: 0.5,
    update: (t) => { const k = 0.5 + 0.5 * Math.sin(t * 2.2); mats.forEach((m, i) => m.color.setRGB(0.2 * k + 0.08, 0.6 + 0.6 * Math.max(0, Math.sin(t * 2.2 + i * 0.5)), 0.35)); luz.intensity = 3 + 4 * k; runas.rotation.y = t * 0.05; } };
};

// ================= 3. TARTARUGAS NO ESGOTO =================
CENAS.lago_represa = async (scene, P, dur) => {
  ceu(scene, { topo: '#1c0a3d', meio: '#b0407a', base: '#ffb066', solEl: 0.05, solRaio: 90, solAz: 0.12, solBrilho: 0.85, neblina: '#8a3a6a', neblinaPerto: 60, neblinaLonge: 500 });
  luzes(scene, { hemi: 0.8, dir: 0.9, sol: '#ffb38a', pos: [36, 30, -300] });
  const m = mar(scene, { cor: '#3a1a4a', brilhoCor: '#8a3060', amp: 0.12, tam: 600, seg: 100 });
  // represa de concreto atravessando o lago
  const rep = new THREE.Group(); rep.add(caixa(80, 6, 4, '#8f8a92', { pos: [0, 2.5, 0], rug: 0.9 }));
  for (let x = -36; x <= 36; x += 8) rep.add(caixa(1.2, 7, 4.4, '#77727c', { pos: [x, 3, 0] }));
  rep.position.set(0, 0, -70); scene.add(rep);
  // margens com mato e morros
  const r = rng(12);
  for (let i = 0; i < 40; i++) { const s = 6 + r() * 14, x = (r() < 0.5 ? -1 : 1) * (40 + r() * 80), z = -40 - r() * 160;
    const mo = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), new THREE.MeshStandardMaterial({ color: '#1f2a20', flatShading: true, roughness: 1 })); mo.scale.y = 0.45; mo.position.set(x, 0, z); scene.add(mo); }
  for (let i = 0; i < 16; i++) scene.add(palmeira({ x: (i % 2 ? 1 : -1) * (22 + r() * 30), z: -20 - r() * 60, h: 7 + r() * 5, seed: i + 60, folhaCor: '#0d2416' }));
  return { cam: { de: [-10, 5, 30], para: [6, 7, 24], olhar: [0, 6, -70], fov: 52 }, bloom: 0.45, bloomLimiar: 0.9, update: (t) => m.update(t) };
};

CENAS.boca_esgoto = async (scene, P, dur) => {
  const perto = !!P.perto;
  ceu(scene, { topo: '#4a7cc9', meio: '#a7c7e8', base: '#f2d9b0', sol: false, neblina: '#c9d6e0', neblinaPerto: 30, neblinaLonge: 220 });
  luzes(scene, { hemi: 1.3, dir: 2.4, ceu: '#cfe6ff', chao: '#6b5a40', sol: '#fff1d6', pos: [30, 50, 20] });
  chao(scene, { cor: '#6d6a4a', rug: 1 });
  // talude de pedras e o tubo de concreto
  const r = rng(21);
  for (let i = 0; i < 60; i++) { const s = 0.6 + r() * 2.2; const p = new THREE.Mesh(new THREE.DodecahedronGeometry(s, 0), new THREE.MeshStandardMaterial({ color: ['#7d776d', '#8d8577', '#6a645c'][i % 3], flatShading: true, roughness: 1 }));
    p.position.set((r() - 0.5) * 22, s * 0.4 + (i % 7 === 0 ? 2 : 0), -4 - r() * 6); scene.add(p); }
  const muro = caixa(16, 6, 3, '#a19c93', { pos: [0, 3, -6], rug: 1 }); scene.add(muro);
  const tubo = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.2, 4, 32, 1, true), new THREE.MeshStandardMaterial({ color: '#b5b0a6', roughness: 0.95, side: THREE.DoubleSide }));
  tubo.rotation.x = Math.PI / 2; tubo.position.set(0, 2.3, -4.6); scene.add(tubo);
  const aro = new THREE.Mesh(new THREE.TorusGeometry(2.35, 0.32, 10, 40), new THREE.MeshStandardMaterial({ color: '#c4bfb4', roughness: 1 })); aro.position.set(0, 2.3, -2.6); scene.add(aro);
  const interior = new THREE.Mesh(new THREE.CylinderGeometry(2.18, 2.18, 4, 32, 1, true), new THREE.MeshBasicMaterial({ color: '#0c0c0c', side: THREE.BackSide })); interior.rotation.x = Math.PI / 2; interior.position.set(0, 2.3, -4.6); scene.add(interior);
  const escuro = new THREE.Mesh(new THREE.CircleGeometry(2.15, 32), new THREE.MeshBasicMaterial({ color: '#050505' })); escuro.position.set(0, 2.3, -6.3); scene.add(escuro);
  const agua = new THREE.Mesh(new THREE.PlaneGeometry(3.2, 30), new THREE.MeshStandardMaterial({ color: '#5a7a72', roughness: 0.1, metalness: 0.5 })); agua.rotation.x = -Math.PI / 2; agua.position.set(0, 0.08, 9); scene.add(agua);
  for (const [x, z, ry, ab] of [[2.6, -1.2, 0.4, 1.4], [-2.4, -0.4, -0.6, 0], [3.4, 0.6, 1.2, 0], [-1.2, 1.4, 2.1, 1.1]]) { const c = caixaPizza({ aberta: ab }); c.position.set(x, 0.06, z); c.rotation.y = ry; scene.add(c); }
  for (let i = 0; i < 30; i++) { const m = new THREE.Mesh(new THREE.ConeGeometry(0.35, 1.6, 4), new THREE.MeshStandardMaterial({ color: '#4f6b2c', flatShading: true })); m.position.set((r() - 0.5) * 24, 0.6, 2 + r() * 8); if (Math.abs(m.position.x) < 2.5) m.position.x += 4; scene.add(m); }
  const cam = perto ? { de: [6.5, 2.2, 5.5], para: [5.4, 1.7, 4.0], olhar: [2.8, 0.2, -0.2], fov: 50 } : { de: [-3, 4, 16], para: [1, 3.2, 10], olhar: [0, 2, -5], fov: 50 };
  return { cam, bloom: 0.25, bloomLimiar: 0.95 };
};

CENAS.gosma_verde = async (scene, P, dur) => {
  scene.background = new THREE.Color('#030308'); scene.fog = new THREE.Fog('#03050a', 4, 30);
  scene.add(new THREE.HemisphereLight('#3a5cff', '#000', 0.15));
  chao(scene, { cor: '#14141a', rug: 0.9 });
  const tubo = new THREE.Mesh(new THREE.CylinderGeometry(2.2, 2.2, 14, 32, 1, true), new THREE.MeshStandardMaterial({ color: '#4a4a52', roughness: 0.9, side: THREE.BackSide }));
  tubo.rotation.x = Math.PI / 2; tubo.position.set(0, 2.2, -5); scene.add(tubo);
  const gos = new THREE.Mesh(new THREE.PlaneGeometry(3.6, 16, 40, 120), new THREE.MeshStandardMaterial({ color: '#2bff6a', emissive: '#16ff4a', emissiveIntensity: 0.55, roughness: 0.2 }));
  gos.rotation.x = -Math.PI / 2; gos.position.set(0, 0.25, -2); scene.add(gos);
  const base = gos.geometry.attributes.position.array.slice();
  const luz = new THREE.PointLight('#3dff6e', 5, 12, 1.4); luz.position.set(0, 1.4, -1); scene.add(luz);
  // vapor: partículas subindo
  const N = 260, pp = new Float32Array(N * 3), r = rng(5), seeds = []; for (let i = 0; i < N; i++) { seeds.push([(r() - 0.5) * 3, r() * 3, -r() * 10 + 2, r()]); }
  const pg = new THREE.BufferGeometry(); pg.setAttribute('position', new THREE.BufferAttribute(pp, 3));
  const vap = new THREE.Points(pg, new THREE.PointsMaterial({ color: '#9dffb8', size: 0.06, transparent: true, opacity: 0.45 })); scene.add(vap);
  const bolhas = []; for (let i = 0; i < 18; i++) { const b = new THREE.Mesh(new THREE.SphereGeometry(0.08 + r() * 0.08, 10, 8), new THREE.MeshBasicMaterial({ color: '#b6ffc9', toneMapped: false })); b.userData = [(r() - 0.5) * 2.8, -r() * 8, r() * 6]; scene.add(b); bolhas.push(b); }
  return { cam: { de: [0.4, 1.0, 5], para: [0, 1.3, 2.2], olhar: [0, 0.4, -4], fov: 55 }, bloom: 0.7, bloomLimiar: 0.8, exposicao: 0.9,
    update: (t) => { const p = gos.geometry.attributes.position.array; for (let i = 0; i < p.length; i += 3) p[i + 2] = 0.04 * Math.sin(base[i] * 5 + t * 3) * Math.cos(base[i + 1] * 3 + t * 2);
      gos.geometry.attributes.position.needsUpdate = true;
      seeds.forEach((s, i) => { pp[i * 3] = s[0] + Math.sin(t + i) * 0.1; pp[i * 3 + 1] = 0.3 + ((s[1] + t * (0.3 + s[3] * 0.4)) % 3.2); pp[i * 3 + 2] = s[2]; }); pg.attributes.position.needsUpdate = true;
      bolhas.forEach((b) => { const k = ((t + b.userData[2]) % 1.2) / 1.2; b.position.set(b.userData[0], 0.25 + Math.sin(k * Math.PI) * 0.05, b.userData[1]); b.scale.setScalar(k < 0.9 ? 1 : 0.01); });
      luz.intensity = 5 + 1.5 * Math.sin(t * 4); } };
};

function tartaruga(o = {}) {
  const g = new THREE.Group(), r = rng(o.seed || 1);
  const pele = new THREE.MeshStandardMaterial({ color: o.pele || '#4c9a3a', roughness: 0.7, flatShading: true });
  const casco = new THREE.Mesh(new THREE.SphereGeometry(0.55, 10, 8, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#5a3d1e', roughness: 0.8, flatShading: true }));
  casco.scale.set(1, 0.7, 1.2); casco.position.y = 0.25; g.add(casco);
  const barriga = new THREE.Mesh(new THREE.CylinderGeometry(0.55, 0.5, 0.12, 10), new THREE.MeshStandardMaterial({ color: '#d8c27a', flatShading: true })); barriga.scale.z = 1.2; barriga.position.y = 0.22; g.add(barriga);
  const cab = new THREE.Mesh(new THREE.SphereGeometry(0.2, 10, 8), pele); cab.position.set(0, 0.38, 0.72); cab.scale.set(1, 0.9, 1.15); g.add(cab);
  for (const s of [-1, 1]) { const olho = new THREE.Mesh(new THREE.SphereGeometry(0.035, 8, 6), new THREE.MeshBasicMaterial({ color: '#111' })); olho.position.set(s * 0.09, 0.44, 0.88); g.add(olho); }
  for (const [x, z] of [[-0.45, 0.45], [0.45, 0.45], [-0.45, -0.45], [0.45, -0.45]]) { const p = new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.12, 0.25, 8), pele); p.position.set(x, 0.12, z); g.add(p); }
  return { g, cab };
}
function rato() {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: '#7a6a5e', roughness: 0.9, flatShading: true });
  const corpo = new THREE.Mesh(new THREE.SphereGeometry(0.4, 10, 8), m); corpo.scale.set(0.8, 1.1, 0.9); corpo.position.y = 0.45; g.add(corpo);
  const cab = new THREE.Mesh(new THREE.ConeGeometry(0.22, 0.45, 10), m); cab.rotation.x = Math.PI / 2; cab.position.set(0, 0.85, 0.3); g.add(cab);
  for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.CircleGeometry(0.12, 12), new THREE.MeshStandardMaterial({ color: '#d49a9a', side: THREE.DoubleSide })); o.position.set(s * 0.17, 1.02, 0.16); g.add(o); }
  const rabo = neon([[0, 0.2, -0.3], [0.2, 0.1, -0.7], [-0.1, 0.05, -1.1]], '#c79a8a', 0.03); rabo.material = new THREE.MeshStandardMaterial({ color: '#c79a8a' }); g.add(rabo);
  const manto = new THREE.Mesh(new THREE.ConeGeometry(0.45, 0.8, 10, 1, true), new THREE.MeshStandardMaterial({ color: '#7a3d22', side: THREE.DoubleSide, flatShading: true })); manto.position.y = 0.35; g.add(manto);
  return g;
}
CENAS.tartarugas_pizza = async (scene, P, dur) => {
  scene.background = new THREE.Color('#030308'); scene.fog = new THREE.Fog('#04060a', 5, 26);
  scene.add(new THREE.HemisphereLight('#7a8cff', '#201810', 0.7));
  chao(scene, { cor: '#1a1a20', rug: 0.95 });
  const tubo = new THREE.Mesh(new THREE.CylinderGeometry(3, 3, 16, 32, 1, true), new THREE.MeshStandardMaterial({ color: '#3a3a42', roughness: 0.9, side: THREE.BackSide }));
  tubo.rotation.x = Math.PI / 2; tubo.position.set(0, 2.8, -6); scene.add(tubo);
  const gos = new THREE.Mesh(new THREE.PlaneGeometry(2, 12), new THREE.MeshBasicMaterial({ color: '#2bff6a', toneMapped: false, transparent: true, opacity: 0.85 })); gos.rotation.x = -Math.PI / 2; gos.position.set(-2.4, 0.03, -5); scene.add(gos);
  const luzG = new THREE.PointLight('#3dff6e', 6, 10, 1.5); luzG.position.set(-2.4, 1, -3); scene.add(luzG);
  const vela = new THREE.PointLight('#ffb35c', 4, 8, 1.4); vela.position.set(0.3, 2.2, 1.5); scene.add(vela);
  const pz = pizza(); pz.position.set(0, 0.05, 0); pz.scale.setScalar(1.4); scene.add(pz);
  const cx = caixaPizza({ aberta: 0 }); cx.position.set(-2.6, 0, 1.4); cx.rotation.y = 0.6; scene.add(cx); pz.position.y = 0.04;
  const peles = ['#4c9a3a', '#5aa846', '#3f8a33', '#62b04e'], turts = [];
  for (let i = 0; i < 4; i++) { const a = (i / 4) * Math.PI * 2 + 0.4, T = tartaruga({ pele: peles[i], seed: i }); T.g.position.set(Math.cos(a) * 1.9, 0, Math.sin(a) * 1.9); T.g.lookAt(0, 0, 0); T.g.scale.setScalar(1.1); scene.add(T.g); turts.push(T); }
  const R = rato(); R.position.set(0.6, 0, -2.4); R.lookAt(0, 0, 0); R.scale.setScalar(1.2); scene.add(R);
  return { cam: { de: [0.5, 4.6, 5.2], para: [0.3, 3.6, 4.0], olhar: [0, 0.3, -0.2], fov: 50 }, bloom: 0.4, bloomLimiar: 0.9,
    update: (t) => { turts.forEach((T, i) => { T.cab.position.y = 0.38 + Math.max(0, Math.sin(t * 3 + i * 1.7)) * 0.05; }); vela.intensity = 4 + Math.sin(t * 13) * 0.4 + Math.sin(t * 7) * 0.3; } };
};

// ================= 4. CARANGUEJO GIGANTE =================
function jacare() {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: '#2c3a22', roughness: 0.8, flatShading: true });
  const foc = caixa(0.5, 0.18, 1.4, '#2c3a22', { flat: true }); foc.position.set(0, 0.05, 0.6); g.add(foc);
  const cab = new THREE.Mesh(new THREE.SphereGeometry(0.4, 8, 6), m); cab.scale.set(1, 0.45, 1.1); g.add(cab);
  for (const s of [-1, 1]) { const o = new THREE.Mesh(new THREE.SphereGeometry(0.09, 10, 8), new THREE.MeshBasicMaterial({ color: '#ffd23a', toneMapped: false })); o.position.set(s * 0.18, 0.2, 0.1); g.add(o); }
  return g;
}
CENAS.pantano_base = async (scene, P, dur) => {
  const jac = !!P.jacares;
  ceu(scene, { topo: '#06102a', meio: '#1d3a52', base: '#4a6a70', sol: false, estrelas: 0.6, neblina: '#2a4448', neblinaPerto: 10, neblinaLonge: jac ? 70 : 140 });
  const luaP = new THREE.Mesh(new THREE.CircleGeometry(12, 48), new THREE.MeshBasicMaterial({ color: '#dfe8ff', fog: false })); luaP.position.set(-90, 110, -380); scene.add(luaP);
  luzes(scene, { hemi: 1.1, dir: 1.0, ceu: '#6aa0b0', chao: '#0a1208', sol: '#a0c0ff', pos: [-50, 60, -40] });
  const m = mar(scene, { cor: '#1a2e2a', amp: 0.04, tam: 400, seg: 80 });
  const r = rng(31);
  // base de pesquisa abandonada sobre palafitas
  const B = new THREE.Group(); B.position.set(4, 0, -30); scene.add(B);
  for (const [x, z] of [[-6, -3], [6, -3], [-6, 3], [6, 3]]) B.add(caixa(0.4, 3, 0.4, '#3a342c', { pos: [x, 1.5, z] }));
  B.add(caixa(14, 0.4, 8, '#5a5248', { pos: [0, 3, 0] }));
  B.add(caixa(10, 4, 6, '#8a8f88', { pos: [-1, 5.2, 0], rug: 0.9 }));
  B.add(caixa(10.4, 0.3, 6.4, '#5d625c', { pos: [-1, 7.3, 0] }));
  const jan = caixa(1.6, 1, 0.1, '#ffcf7a', { basico: true, pos: [1, 5.5, 3.05] }); B.add(jan);
  B.add(caixa(0.6, 6, 0.6, '#6a6f68', { pos: [5, 8, -2] })); const ant = caixa(0.25, 0.25, 0.25, '#ff2a2a', { basico: true, pos: [5, 11.2, -2] }); B.add(ant);
  // árvores de mangue
  for (let i = 0; i < 40; i++) { const x = (r() - 0.5) * 120, z = -10 - r() * 80; if (Math.abs(x - 4) < 10 && Math.abs(z + 30) < 8) continue;
    const t = new THREE.Group(); t.position.set(x, 0, z);
    for (let k = 0; k < 4; k++) t.add(neon([[0, 2.5, 0], [Math.cos(k * 1.6) * 1.2, 1, Math.sin(k * 1.6) * 1.2], [Math.cos(k * 1.6) * 1.6, -0.2, Math.sin(k * 1.6) * 1.6]], '#000', 0.08));
    t.children.forEach(c => c.material = new THREE.MeshStandardMaterial({ color: '#2a2218' }));
    const copa = new THREE.Mesh(new THREE.DodecahedronGeometry(2 + r() * 1.5, 0), new THREE.MeshStandardMaterial({ color: '#13261a', flatShading: true })); copa.position.y = 4; copa.scale.y = 0.6; t.add(copa);
    t.add(caixa(0.3, 3, 0.3, '#2a2218', { pos: [0, 2.8, 0] })); scene.add(t); }
  const nev = new THREE.Mesh(new THREE.PlaneGeometry(300, 6), new THREE.MeshBasicMaterial({ color: '#9fc4c0', transparent: true, opacity: 0.08, depthWrite: false })); nev.position.set(0, 1.2, -20); scene.add(nev);
  const jacs = [];
  if (jac) for (let i = 0; i < 5; i++) { const j = jacare(); j.position.set(-6 + i * 3 + r(), 0.05, -6 - r() * 10); j.rotation.y = (r() - 0.5) * 1.5; scene.add(j); jacs.push(j); }
  const cam = jac ? { de: [-1, 1.2, 4], para: [0.5, 1.0, 1.5], olhar: [0, 0.2, -10], fov: 50 } : { de: [-10, 5, 6], para: [-4, 6, 0], olhar: [4, 5, -30], fov: 50 };
  return { cam, bloom: 0.9, bloomLimiar: 0.7,
    update: (t) => { m.update(t); ant.visible = Math.sin(t * 4) > 0; jacs.forEach((j, i) => { j.position.y = 0.04 + Math.sin(t * 1.2 + i) * 0.03; }); } };
};

CENAS.computador_senha = async (scene, P, dur) => {
  scene.background = new THREE.Color('#05060a'); scene.fog = new THREE.Fog('#05060a', 2, 14);
  sala(scene, { w: 8, h: 3.5, d: 8, parede: '#3c4a44', piso: '#2a2a26' });
  scene.add(new THREE.HemisphereLight('#9fd0c0', '#100c08', 0.2));
  const mesa = caixa(3, 0.12, 1.4, '#4a3a2a', { pos: [0, 1.0, -2.6] }); scene.add(mesa);
  const mon = caixa(1.5, 1.2, 1.1, '#d8d2b8', { pos: [0, 1.75, -2.8], rug: 0.8 }); scene.add(mon);
  const tela = new THREE.Mesh(new THREE.PlaneGeometry(1.2, 0.9), new THREE.MeshBasicMaterial({ color: '#03140a', toneMapped: false })); tela.position.set(0, 1.78, -2.24); scene.add(tela);
  const c = document.createElement('canvas'); c.width = 640; c.height = 480; const x = c.getContext('2d'); const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const txt = new THREE.Mesh(new THREE.PlaneGeometry(1.14, 0.855), new THREE.MeshBasicMaterial({ map: tex, transparent: true, toneMapped: false })); txt.position.set(0, 1.78, -2.235); scene.add(txt);
  const luzT = new THREE.PointLight('#47ff8a', 3, 5, 1.6); luzT.position.set(0, 1.8, -1.6); scene.add(luzT);
  scene.add(caixa(1.4, 0.06, 0.45, '#cfc8ad', { pos: [0, 1.09, -2.0] }));
  // disjuntor na parede, com faíscas
  const disj = caixa(0.6, 0.9, 0.15, '#6c7370', { pos: [2.6, 1.9, -3.9] }); scene.add(disj);
  const led = caixa(0.08, 0.08, 0.02, '#ff2a2a', { basico: true, pos: [2.6, 2.2, -3.82] }); scene.add(led);
  const alvo = 'CLEAVES';
  function desenha(t) { x.fillStyle = '#03140a'; x.fillRect(0, 0, 640, 480); x.fillStyle = '#47ff8a'; x.font = 'bold 34px Courier New, monospace';
    x.fillText('PELICAN VALLEY OUTPOST', 40, 70); x.fillText('ACESSO RESTRITO', 40, 120); x.fillText('SENHA:', 40, 250);
    const n = Math.max(0, Math.min(alvo.length, Math.floor((t - dur * 0.2) / (dur * 0.07))));
    x.font = 'bold 64px Courier New, monospace'; x.fillText(alvo.slice(0, n) + (Math.floor(t * 2) % 2 ? '_' : ''), 40, 330);
    if (n >= alvo.length && t > dur * 0.78) { x.font = 'bold 34px Courier New, monospace'; x.fillText('> ACESSO LIBERADO', 40, 420); }
    tex.needsUpdate = true; }
  return { cam: { de: [0.9, 2.0, 0.6], para: [0.15, 1.85, -1.1], olhar: [0, 1.78, -2.3], fov: 50 }, bloom: 0.9, bloomLimiar: 0.5,
    update: (t) => { desenha(t); led.material.color.set(t > dur * 0.12 ? '#47ff8a' : '#ff2a2a'); luzT.intensity = 2.6 + Math.sin(t * 30) * 0.2; } };
};

function caranguejo() {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: '#c2412a', roughness: 0.55, flatShading: true }), m2 = new THREE.MeshStandardMaterial({ color: '#e8743c', roughness: 0.5, flatShading: true });
  const corpo = new THREE.Mesh(new THREE.SphereGeometry(1.6, 12, 8), m); corpo.scale.set(1.4, 0.5, 1); g.add(corpo);
  for (const s of [-1, 1]) {
    for (let k = 0; k < 4; k++) { const z = -0.9 + k * 0.6; g.add(neon([[s * 1.8, 0, z], [s * 3.0, 0.9, z * 1.3], [s * 3.8, -1.2, z * 1.6]], '#000', 0.13)); }
    const braco = neon([[s * 1.6, 0.2, 0.9], [s * 2.4, 0.8, 2.0], [s * 2.0, 0.6, 3.0]], '#000', 0.2); g.add(braco);
    const garra = new THREE.Mesh(new THREE.SphereGeometry(0.75, 10, 8), m2); garra.scale.set(0.7, 0.5, 1.2); garra.position.set(s * 2.0, 0.6, 3.5); g.add(garra);
    const ponta = new THREE.Mesh(new THREE.ConeGeometry(0.25, 1.0, 8), m2); ponta.rotation.x = Math.PI / 2; ponta.position.set(s * 1.75, 0.85, 4.4); g.add(ponta);
    const haste = caixa(0.08, 0.6, 0.08, '#c2412a', { pos: [s * 0.45, 0.85, 1.2] }); g.add(haste);
    const olho = new THREE.Mesh(new THREE.SphereGeometry(0.16, 10, 8), new THREE.MeshBasicMaterial({ color: '#111' })); olho.position.set(s * 0.45, 1.2, 1.2); g.add(olho);
  }
  g.children.forEach(c => { if (c.material && c.material.type === 'MeshBasicMaterial' && c.geometry.type === 'TubeGeometry') c.material = m; });
  return g;
}
CENAS.caranguejo_cai = async (scene, P, dur) => {
  scene.background = new THREE.Color('#05060a'); scene.fog = new THREE.Fog('#06070a', 3, 22);
  const s = sala(scene, { w: 12, h: 5, d: 12, parede: '#46524c', piso: '#2c2c28' });
  const hemi = new THREE.HemisphereLight('#c0e0d0', '#100c08', 0.35); scene.add(hemi);
  const lamp = new THREE.PointLight('#e8f4ff', 12, 14, 1.4); lamp.position.set(0, 4.6, -1); scene.add(lamp);
  const lampM = caixa(1.6, 0.08, 0.3, '#eaf6ff', { basico: true, pos: [0, 4.95, -1] }); scene.add(lampM);
  // forro quebrado e prateleiras
  for (let i = 0; i < 6; i++) scene.add(caixa(1.5, 0.05, 1.5, '#7d847f', { pos: [-4 + (i % 3) * 1.6, 4.9, -3 + Math.floor(i / 3) * 1.6], rot: [0.1 * (i % 2), 0, 0.05] }));
  for (let i = 0; i < 3; i++) scene.add(caixa(0.4, 2.6, 2.4, '#4a4036', { pos: [-5.7, 1.3, -3 + i * 2.6] }));
  for (let i = 0; i < 6; i++) scene.add(caixa(0.3, 0.45, 0.3, ['#3dfcff', '#47ff8a', '#ffb13d'][i % 3], { pos: [-5.4, 1.0 + (i % 2) * 0.9, -3.6 + i * 1.2], op: 0.7 }));
  const C = caranguejo(); C.scale.setScalar(0.85); scene.add(C);
  const poeira = []; const r = rng(4); for (let i = 0; i < 40; i++) { const p = caixa(0.06, 0.06, 0.06, '#9a948a', { pos: [0, -5, 0] }); p.userData = [(r() - 0.5) * 6, r() * 2 + 1, (r() - 0.5) * 6]; scene.add(p); poeira.push(p); }
  const queda = dur * 0.38, dq = 0.45;
  return { cam: { de: [0, 1.4, 5.2], para: [0, 1.2, 4.4], olhar: [0, 2.6, -1], olhar2: [0, 1.0, -1], fov: 62 }, bloom: 0.4, bloomLimiar: 0.9,
    camera: undefined,
    update: (t) => { let y; if (t < queda) y = 6.5; else if (t < queda + dq) { const u = (t - queda) / dq; y = 6.5 - 6.5 * u * u; } else { const k = t - queda - dq; y = Math.abs(Math.sin(k * 9)) * 0.35 * Math.exp(-k * 4); }
      C.position.set(0, y + 0.8, -1.2); C.rotation.y = Math.sin(t * 0.7) * 0.2; C.rotation.z = t > queda + dq ? Math.sin(t * 5) * 0.04 : 0;
      const imp = t > queda + dq ? Math.exp(-(t - queda - dq) * 3) : 0;
      poeira.forEach((p, i) => { if (t < queda + dq) { p.position.y = -5; return; } const k = t - queda - dq; p.position.set(p.userData[0] * Math.min(1, k * 2), 0.1 + p.userData[1] * Math.sin(Math.min(Math.PI, k * 2.5)) * 0.7, -1.2 + p.userData[2] * Math.min(1, k * 2)); });
      const pisca = t > queda - 0.6 && t < queda ? (Math.sin(t * 60) > 0 ? 1 : 0.1) : 1; lamp.intensity = 12 * pisca; lampM.visible = pisca > 0.5;
      lamp.position.x = imp * Math.sin(t * 50) * 0.3; } };
};

CENAS.cofre_dinheiro = async (scene, P, dur) => {
  scene.background = new THREE.Color('#06050a'); scene.fog = new THREE.Fog('#06050a', 3, 16);
  sala(scene, { w: 8, h: 4, d: 8, parede: '#3a3640', piso: '#24222a' });
  scene.add(new THREE.HemisphereLight('#ffe0b0', '#302418', 1.0));
  const luz = new THREE.PointLight('#ffd27a', 10, 8, 1.4); luz.position.set(-1.5, 3.2, 0.5); scene.add(luz);
  const cofre = new THREE.Group(); cofre.position.set(0, 0, -3); scene.add(cofre);
  for (const [w, h, d, x, y, z] of [[2.4, 2.6, 0.2, 0, 1.3, -0.9], [0.2, 2.6, 2, -1.1, 1.3, 0], [0.2, 2.6, 2, 1.1, 1.3, 0], [2.4, 0.2, 2, 0, 2.5, 0], [2.4, 0.2, 2, 0, 0.1, 0]])
    cofre.add(caixa(w, h, d, '#6a6f7a', { pos: [x, y, z], met: 0.3, rug: 0.45 }));
  cofre.add(caixa(2.0, 0.06, 1.7, '#5a5f6a', { pos: [0, 1.25, 0] }));
  const porta = new THREE.Group(); porta.position.set(1.1, 1.3, 1.05); cofre.add(porta);
  const pm = caixa(2.2, 2.4, 0.25, '#7a808c', { met: 0.3, rug: 0.4 }); pm.position.x = -1.1; porta.add(pm);
  const vol = new THREE.Mesh(new THREE.CylinderGeometry(0.35, 0.35, 0.12, 24), new THREE.MeshStandardMaterial({ color: '#c8c8d0', metalness: 1, roughness: 0.2 })); vol.rotation.x = Math.PI / 2; vol.position.set(-1.1, 0, 0.18); porta.add(vol);
  const notas = new THREE.Group(); cofre.add(notas);
  for (let i = 0; i < 4; i++) for (let j = 0; j < 3; j++) for (let k = 0; k < 2; k++) { const n = caixa(0.4, 0.2, 0.6, '#3f8f4a', { pos: [-0.68 + i * 0.45, 0.32 + j * 0.21 + k * 1.15, 0.3 - k * 0.1], rug: 0.9 });
    const fita = caixa(0.41, 0.21, 0.12, '#e8d9a0', { pos: [n.position.x, n.position.y, n.position.z] }); notas.add(n, fita); }
  const dentro = new THREE.PointLight('#ffe6a8', 5, 3, 1.2); dentro.position.set(0, 1.9, -2.3); scene.add(dentro);
  return { cam: { de: [-3.0, 2.4, 3.6], para: [-2.0, 2.1, 2.2], olhar: [0, 1.2, -2.4], fov: 50 }, bloom: 0.4, bloomLimiar: 0.9,
    update: (t) => { const u = clamp01((t - dur * 0.15) / (dur * 0.35)); porta.rotation.y = ease(u) * 1.75; vol.rotation.z = t * 2 * (u < 1 ? 1 : 0); luz.intensity = 6 + 8 * ease(u); } };
};

// ================= 5. DEXTER =================
CENAS.predio_dexter = async (scene, P, dur) => {
  const noite = !P.aereo || P.final;
  ceu(scene, noite ? { topo: '#070020', meio: '#3a1060', base: '#a03a6e', sol: false, estrelas: 0.8, neblina: '#2a0d3a', neblinaPerto: 40, neblinaLonge: 300 }
    : { topo: '#2a1a5e', meio: '#d45a8a', base: '#ffb36b', solEl: 0.04, solAz: -0.5, neblina: '#b05a7a', neblinaPerto: 60, neblinaLonge: 400 });
  luzes(scene, noite ? { hemi: 0.55, dir: 0.4, ceu: '#9a7cff', sol: '#ff9ad1' } : { hemi: 0.9, dir: 1.6, sol: '#ffb38a', pos: [-100, 40, -200] });
  const m = mar(scene, { cor: noite ? '#140f30' : '#2a2a5a', amp: 0.08, tam: 300, seg: 80 });
  // terreno e prédio azul-claro de dois andares com escada caracol
  scene.add(caixa(60, 1, 30, '#4a4452', { pos: [0, 0.4, -16] }));
  scene.add(caixa(60, 1.2, 1, '#6c6872', { pos: [0, 0.5, -1] }));
  const P0 = new THREE.Group(); P0.position.set(0, 0.9, -10); scene.add(P0);
  const az = '#9fd6e6';
  P0.add(caixa(22, 7, 9, az, { pos: [0, 3.5, 0], rug: 0.85 }));
  P0.add(caixa(22.4, 0.4, 9.4, '#f2f2f2', { pos: [0, 3.5, 0] })); P0.add(caixa(22.6, 0.5, 9.6, '#f2f2f2', { pos: [0, 7.1, 0] }));
  P0.add(caixa(22, 0.15, 2, '#e8e8e8', { pos: [0, 3.55, 5.4] }));
  for (let x = -10; x <= 10; x += 1) P0.add(caixa(0.06, 1, 0.06, '#f4f4f4', { pos: [x, 4.1, 6.35] }));
  P0.add(caixa(22, 0.08, 0.08, '#f4f4f4', { pos: [0, 4.6, 6.35] }));
  const r = rng(8);
  for (let x = -9; x <= 9; x += 3) for (const y of [1.6, 5.2]) { const ac = r() < 0.5 || (x === 9 && y === 5.2);
    P0.add(caixa(1.6, 1.3, 0.1, ac ? '#e8c080' : '#2a3040', { pos: [x, y, 4.55], basico: true, tm: true }));
    if (y > 3) P0.add(caixa(0.9, 2.2, 0.1, '#2f5fb0', { pos: [x - 1.3, 4.7, 4.56] })); }
  // escada caracol no canto
  for (let i = 0; i < 22; i++) { const a = i * 0.55; P0.add(caixa(1.2, 0.1, 0.4, '#f0f0f0', { pos: [12.6 + Math.cos(a) * 0.7, 0.3 + i * 0.32, 4 + Math.sin(a) * 0.7], rot: [0, -a, 0] })); }
  P0.add(new THREE.Mesh(new THREE.CylinderGeometry(0.1, 0.1, 7.2, 8), new THREE.MeshStandardMaterial({ color: '#eee' })).translateX(12.6).translateY(3.6).translateZ(4));
  // símbolo do prédio (três arcos, genérico) e caixa de ferramentas no telhado
  const sim = neon([[-0.6, 0, 0], [0, 1, 0], [0.6, 0, 0], [-0.6, 0, 0]], '#3dfcff', 0.05); sim.position.set(-11.5, 5.3, 4.6); P0.add(sim);
  P0.add(caixa(1.4, 0.6, 0.6, '#8a1c1c', { pos: [6, 7.7, -1] }));
  for (let i = 0; i < 6; i++) scene.add(palmeira({ x: -24 + i * 9, z: -2.5, y: 0.9, h: 9 + (i % 3), seed: 70 + i, folhaCor: noite ? '#0a2218' : '#1c4a2a' }));
  for (let i = 0; i < 3; i++) { const b = new THREE.Group(); b.add(caixa(1.6, 0.6, 4, '#f2f2f2', { pos: [0, 0.3, 0] })); b.position.set(-14 + i * 10, 0.1, 4); scene.add(b); }
  let cam;
  if (P.aereo) cam = { de: [-20, 18, 26], para: [-10, 15, 22], olhar: [0, 3, -10], fov: 50 };
  else if (P.perto) cam = { de: [6, 4.2, 10], para: [8, 5.6, 6.5], olhar: [9, 6, -5.5], fov: 45 };
  else if (P.final) cam = { de: [10, 2.5, 18], para: [-6, 3.5, 17], olhar: [0, 6, -10], fov: 50 };
  else cam = { de: [0, 2.5, 20], para: [0, 4, 15], olhar: [0, 6, -10], fov: 52 };
  return { cam, bloom: 0.5, bloomLimiar: 0.85, update: (t) => m.update(t) };
};

CENAS.barco_cais = async (scene, P, dur) => {
  ceu(scene, { topo: '#22104e', meio: '#c4407a', base: '#ffae5c', solEl: 0.05, solRaio: 80, solBrilho: 0.85, solAz: 0.5, neblina: '#a04a74', neblinaPerto: 50, neblinaLonge: 420 });
  luzes(scene, { hemi: 0.9, dir: 0.9, sol: '#ffae7a', pos: [140, 40, -260] });
  const m = mar(scene, { cor: '#3a1a4a', brilhoCor: '#8a3060', amp: 0.18, tam: 600, seg: 110 });
  // cais de madeira
  const C = new THREE.Group(); scene.add(C);
  for (let z = -2; z < 26; z += 0.9) C.add(caixa(3.2, 0.15, 0.8, '#6b4a32', { pos: [-3.5, 1.1, z], rug: 1 }));
  for (let z = -2; z < 26; z += 4) for (const x of [-5, -2]) C.add(caixa(0.3, 3, 0.3, '#4a3424', { pos: [x, 0, z] }));
  // lancha genérica
  const B = new THREE.Group(); B.position.set(1.8, 0.2, 8); scene.add(B);
  const casco = new THREE.Shape(); casco.moveTo(-1.3, 0); casco.lineTo(1.3, 0); casco.lineTo(1.4, 6); casco.quadraticCurveTo(0, 9, -1.4, 6); casco.lineTo(-1.3, 0);
  const cg = new THREE.ExtrudeGeometry(casco, { depth: 1.2, bevelEnabled: true, bevelSize: 0.15, bevelThickness: 0.15, bevelSegments: 2 }); cg.rotateX(Math.PI / 2); cg.translate(0, 1.3, -4);
  B.add(new THREE.Mesh(cg, new THREE.MeshStandardMaterial({ color: '#f4f4f6', roughness: 0.35 })));
  B.add(caixa(2.9, 0.18, 9.2, '#2a3a7a', { pos: [0, 0.25, 0.4] }));
  B.add(caixa(1.8, 0.9, 1.4, '#e8e8ee', { pos: [0, 1.8, 0.2] })); B.add(caixa(1.7, 0.6, 0.1, '#5ab0d8', { pos: [0, 2.0, 0.95], op: 0.7, rug: 0.1, met: 0.6 }));
  for (let i = 0; i < 7; i++) scene.add(palmeira({ x: -12 - i * 4, z: 2 + i * 3, h: 9 + (i % 3), seed: 90 + i }));
  return { cam: { de: [-4, 4.5, 24], para: [0, 3.2, 18], olhar: [1.8, 1.2, 6], fov: 50 }, bloom: 0.45, bloomLimiar: 0.9,
    update: (t) => { m.update(t); B.position.y = 0.2 + Math.sin(t * 1.4) * 0.12; B.rotation.z = Math.sin(t * 1.1) * 0.03; } };
};

// ================= 6. CASA DA INTERROGAÇÃO =================
function casa(o = {}) {
  const g = new THREE.Group();
  g.add(caixa(12, 4, 8, o.cor || '#f1e6d2', { pos: [0, 2, 0], rug: 0.9 }));
  const tel = new THREE.Mesh(new THREE.ConeGeometry(8.5, 3, 4, 1), new THREE.MeshStandardMaterial({ color: '#a8553a', flatShading: true })); tel.rotation.y = Math.PI / 4; tel.scale.set(1, 1, 0.68); tel.position.y = 5.5; g.add(tel);
  for (const x of [-4, 0, 4]) g.add(caixa(1.6, 1.4, 0.1, o.luz ? '#ffd9a0' : '#3a4a5a', { pos: [x, 2.2, 4.05], basico: !!o.luz }));
  g.add(caixa(1.4, 2.6, 0.1, '#5a3a2a', { pos: [5.2, 1.3, 4.05] }));
  return g;
}
function interrogacao() {
  // sebe em forma de "?": caixas verdes ao longo da curva
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: '#1f5a22', roughness: 1, flatShading: true });
  const pts = []; for (let i = 0; i <= 26; i++) { const a = Math.PI * 1.15 - i / 26 * Math.PI * 1.65; pts.push([Math.cos(a) * 3, -Math.sin(a) * 3 - 2]); }
  pts.push([0.3, 1.8], [0, 3.6], [0, 5.4]);
  for (let i = 0; i < pts.length - 1; i++) { const [x0, z0] = pts[i], [x1, z1] = pts[i + 1]; const n = Math.ceil(Math.hypot(x1 - x0, z1 - z0) / 0.6);
    for (let k = 0; k < n; k++) { const u = k / n; const b = new THREE.Mesh(new THREE.DodecahedronGeometry(0.75, 0), m); b.position.set(lerp(x0, x1, u), 0.6, lerp(z0, z1, u)); b.scale.y = 0.9; g.add(b); } }
  const ponto = new THREE.Mesh(new THREE.DodecahedronGeometry(1.0, 0), m); ponto.position.set(0, 0.6, 8.2); g.add(ponto);
  return g;
}
CENAS.casa_interrogacao = async (scene, P, dur) => {
  const perto = !!P.perto;
  ceu(scene, { topo: '#3a2a8a', meio: '#e06a9a', base: '#ffc27a', solEl: 0.08, solAz: 1.2, solRaio: 90, neblina: '#d08aa0', neblinaPerto: 80, neblinaLonge: 500 });
  luzes(scene, { hemi: 1.0, dir: 2.0, sol: '#ffc09a', pos: [200, 80, -100] });
  chao(scene, { cor: '#5fae4a', rug: 1 });
  scene.add(caixa(200, 0.05, 6, '#3a3a44', { pos: [0, 0.03, 22] }));
  const H = casa({}); H.position.set(0, 0, -6); scene.add(H);
  const Q = interrogacao(); Q.position.set(0, 0, 4); Q.scale.setScalar(1.6); scene.add(Q);
  const r = rng(5);
  for (let i = 0; i < 8; i++) { const h2 = casa({ cor: ['#f4dcc8', '#d8ecf0', '#f0e0f0'][i % 3] }); h2.position.set((i < 4 ? -1 : 1) * (26 + (i % 4) * 0), 0, -6 - (i % 4) * 22 + 22); if (i % 4 === 0) continue; scene.add(h2); }
  for (let i = 0; i < 10; i++) scene.add(palmeira({ x: (r() - 0.5) * 60, z: -20 + r() * 40, h: 8 + r() * 4, seed: 100 + i }));
  const cam = perto ? { de: [8, 7, 30], para: [4, 6, 24], olhar: [0, 0.5, 6], fov: 50 } : { de: [-4, 42, 34], para: [4, 38, 30], olhar: [0, 0, 6], fov: 48 };
  return { cam, bloom: 0.35, bloomLimiar: 0.9 };
};

function violao() {
  const g = new THREE.Group(), m = new THREE.MeshStandardMaterial({ color: '#c4782e', roughness: 0.45 });
  const a = new THREE.Mesh(new THREE.CylinderGeometry(0.75, 0.75, 0.35, 28), m); a.scale.z = 1.15; g.add(a);
  const b = new THREE.Mesh(new THREE.CylinderGeometry(0.58, 0.58, 0.35, 28), m); b.position.z = -0.95; g.add(b);
  const furo = new THREE.Mesh(new THREE.CircleGeometry(0.22, 20), new THREE.MeshBasicMaterial({ color: '#1a0e06' })); furo.rotation.x = -Math.PI / 2; furo.position.set(0, 0.18, -0.55); g.add(furo);
  g.add(caixa(0.2, 0.12, 2.4, '#4a2a14', { pos: [0, 0.18, -2.6] })); g.add(caixa(0.32, 0.14, 0.5, '#2a1608', { pos: [0, 0.18, -4.0] }));
  return g;
}
function ovni() {
  const g = new THREE.Group();
  const disco = new THREE.Mesh(new THREE.SphereGeometry(2.4, 32, 12), new THREE.MeshStandardMaterial({ color: '#c8ccd8', metalness: 0.9, roughness: 0.25 })); disco.scale.y = 0.22; g.add(disco);
  const cup = new THREE.Mesh(new THREE.SphereGeometry(0.9, 24, 12, 0, Math.PI * 2, 0, Math.PI / 2), new THREE.MeshStandardMaterial({ color: '#7af0ff', transparent: true, opacity: 0.7, emissive: '#3dfcff', emissiveIntensity: 0.6 })); cup.position.y = 0.35; g.add(cup);
  const luzes2 = []; for (let i = 0; i < 12; i++) { const a = i / 12 * 6.283; const l = new THREE.Mesh(new THREE.SphereGeometry(0.12, 8, 6), new THREE.MeshBasicMaterial({ color: NEONS[i % 4], toneMapped: false })); l.position.set(Math.cos(a) * 2.2, -0.05, Math.sin(a) * 2.2); g.add(l); luzes2.push(l); }
  return { g, luzes2 };
}
CENAS.violao_poste = async (scene, P, dur) => {
  ceu(scene, { topo: '#0a0430', meio: '#4a1a7a', base: '#e0608a', solEl: 0.0, solRaio: 70, estrelas: 0.6, neblina: '#4a1a5a', neblinaPerto: 40, neblinaLonge: 260 });
  luzes(scene, { hemi: 0.7, dir: 0.9, sol: '#ff9ac0', pos: [0, 20, -200] });
  chao(scene, { cor: '#2a4a2a', rug: 1 });
  const V = violao(); V.position.set(0, 0.2, 4); V.rotation.y = 0.15; scene.add(V);
  const poste = new THREE.Group(); poste.position.set(-2.2, 0, -14); scene.add(poste);
  poste.add(caixa(0.35, 9, 0.35, '#5a4a3a', { pos: [0, 4.5, 0] })); poste.add(caixa(3, 0.25, 0.25, '#5a4a3a', { pos: [0, 8.4, 0] }));
  const O = ovni(); O.g.position.set(-5, 14, -60); O.g.scale.setScalar(2.2); scene.add(O.g);
  const feixe = new THREE.Mesh(new THREE.ConeGeometry(5, 14, 24, 1, true), new THREE.MeshBasicMaterial({ color: '#7af0ff', transparent: true, opacity: 0.12, depthWrite: false, toneMapped: false })); feixe.position.set(-5, 7, -60); scene.add(feixe);
  const fest = new THREE.Group(); fest.position.set(-6, 0, -48); scene.add(fest);
  for (let i = 0; i < 18; i++) { const a = i / 18; fest.add(new THREE.Mesh(new THREE.SphereGeometry(0.18, 8, 6), new THREE.MeshBasicMaterial({ color: NEONS[i % 5], toneMapped: false }))); fest.children[i].position.set(-8 + a * 16, 3 + Math.sin(a * Math.PI) * -1.2, 0); }
  const seta = neon([[0, 0.3, 2], [-0.6, 0.3, -2], [-1.4, 0.3, -6], [-2.2, 0.3, -12.5]], '#ffb13d', 0.05); seta.material.transparent = true; scene.add(seta);
  return { cam: { de: [1.4, 1.3, 9], para: [0.2, 2.2, 6.5], olhar: [0, 0.3, 3], olhar2: [-3, 6, -40], fov: 55 }, bloom: 0.9, bloomLimiar: 0.7,
    update: (t) => { O.g.position.y = 14 + Math.sin(t * 1.5) * 0.6; O.g.rotation.y = t * 0.8; O.luzes2.forEach((l, i) => l.visible = Math.sin(t * 6 + i) > -0.3);
      seta.material.opacity = 0.4 + 0.6 * Math.abs(Math.sin(t * 2)); } };
};

function teia(R = 6) {
  const pts = [], raios = 16;
  for (let i = 0; i < raios; i++) { const a = i / raios * 6.283; pts.push(0, 0, 0, Math.cos(a) * R, Math.sin(a) * R, 0); }
  let prev = null; for (let k = 0; k < raios * 14; k++) { const a = k / raios * 6.283, rr = 0.3 + (k / (raios * 14)) * (R - 0.3); const p = [Math.cos(a) * rr, Math.sin(a) * rr, 0]; if (prev) pts.push(...prev, ...p); prev = p; }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(pts, 3));
  return new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: '#b8c0d8', transparent: true, opacity: 0.6 }));
}
CENAS.teia_lua = async (scene, P, dur) => {
  const lua = !!P.lua;
  ceu(scene, { topo: '#02000c', meio: '#120a2e', base: '#2a1a4a', sol: false, estrelas: 1.0, neblina: '#0a0618', neblinaPerto: 20, neblinaLonge: 200 });
  scene.add(new THREE.HemisphereLight('#7a8cff', '#05030a', 0.4));
  chao(scene, { cor: '#14101c', rug: 1 });
  const L = new THREE.Mesh(new THREE.CircleGeometry(lua ? 26 : 12, 64), new THREE.MeshBasicMaterial({ color: '#d8d0f0', fog: false })); L.position.set(lua ? 0 : 30, lua ? 70 : 60, -300); scene.add(L);
  const T = teia(lua ? 9 : 4); T.position.set(0, lua ? 8 : 3.5, lua ? -6 : -3); scene.add(T);
  if (!lua) { // depósito com placa
    scene.add(caixa(12, 5, 0.3, '#3a3444', { pos: [0, 2.5, -4.5] })); scene.add(caixa(0.3, 5, 6, '#3a3444', { pos: [-6, 2.5, -1.5] }));
    const pl = placa('INFESTAÇÃO DE ARANHAS:\nQUASE RESOLVIDO', { fundo: '#e8e0c8', cor: '#222', fs: 60, alt: 1.3, brilho: false }); pl.position.set(2.6, 2.4, -4.3); scene.add(pl);
    const V = violao(); V.scale.setScalar(0.8); V.position.set(1.2, 0.2, -0.6); V.rotation.y = 2.6; scene.add(V);
    const lamp = new THREE.PointLight('#ffd9a0', 8, 10, 1.5); lamp.position.set(1.5, 4, -2); scene.add(lamp);
    const T2 = teia(2.2); T2.position.set(-5.8, 4, -2.5); T2.rotation.y = Math.PI / 2; scene.add(T2);
  }
  const aranha = new THREE.Group(); const am = new THREE.MeshStandardMaterial({ color: '#0a0a0e', roughness: 0.6 });
  aranha.add(new THREE.Mesh(new THREE.SphereGeometry(0.35, 12, 10), am)); const ab = new THREE.Mesh(new THREE.SphereGeometry(0.5, 12, 10), am); ab.position.y = 0.6; aranha.add(ab);
  for (const s of [-1, 1]) for (let k = 0; k < 4; k++) { const l = neon([[0, 0, 0], [s * 0.7, 0.3 - k * 0.2, 0.2], [s * 1.1, -0.2 - k * 0.25, 0]], '#000', 0.04); l.material = am; aranha.add(l); }
  aranha.position.copy(T.position); aranha.position.z += 0.05; aranha.scale.setScalar(lua ? 1.2 : 0.5); scene.add(aranha);
  const cam = lua ? { de: [0, 3, 22], para: [0, 6, 15], olhar: [0, 10, -10], olhar2: [0, 14, -40], fov: 50 } : { de: [3, 2.6, 6], para: [1.5, 2.6, 3.8], olhar: [1.5, 2.6, -4], fov: 50 };
  return { cam, bloom: 0.5, bloomLimiar: 0.85, update: (t) => { aranha.position.y = T.position.y + Math.sin(t * 0.8) * 0.3; T.rotation.z = Math.sin(t * 0.5) * 0.03; } };
};
