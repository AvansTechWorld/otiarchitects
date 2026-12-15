/* Oti Architects 3D home film: "A year in three places".
   Loaded as a module only through the gate in app.js (fast connection, no data saver,
   quality not Low). All art direction comes from src/data/timeline.json, embedded in
   the page as #cineTimeline. The DOM carries the story at all times; this file only
   draws the illustrative model and reacts to the lens state in window.otiCine. */
import * as THREE from '../vendor/three.module.min.js';

const root = document.documentElement;
const cine = document.getElementById('cine');
const canvas = document.getElementById('cineCanvas');
const pin = canvas && canvas.parentElement;

if (cine && canvas && pin) {
  if (root.classList.contains('rmx') || root.classList.contains('q-low')) fallback();
  else { try { init(); } catch (e) { fallback(); } }
}

function fallback() {
  root.classList.remove('has3d');
  root.classList.add('no3d');
}

function init() {
  const test = document.createElement('canvas');
  if (!(test.getContext('webgl2') || test.getContext('webgl'))) return fallback();

  const TL = JSON.parse(document.getElementById('cineTimeline').textContent);
  const KF = TL.keyframes;
  const N = KF.length;
  const lb = () => root.classList.contains('lb');
  const highQ = () => root.classList.contains('q-high') && !lb();
  const medQ = () => root.classList.contains('q-medium') || lb();

  const S = Object.assign({
    place: 'pom', season: 'dry', hour: 12, tide: 0.45,
    compare: false, place2: 'lae', braced: false, shake: false
  }, window.otiCine || {});
  let dirty = true;

  const renderer = new THREE.WebGLRenderer({ canvas, antialias: highQ(), alpha: false, powerPreference: 'high-performance' });
  renderer.shadowMap.enabled = false;
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1;
  let dprCap = highQ() ? 2 : (medQ() ? 1.5 : 1.5);
  let dpr = Math.min(window.devicePixelRatio || 1, dprCap);
  renderer.setPixelRatio(dpr);

  const scene = new THREE.Scene();
  scene.fog = new THREE.Fog('#cfdbe6', 30, 150);
  const camera = new THREE.PerspectiveCamera(40, 1, 0.1, 400);
  const camera2 = new THREE.PerspectiveCamera(40, 1, 0.1, 400);
  const V = (a) => new THREE.Vector3(a[0], a[1], a[2]);
  const col = (h) => new THREE.Color(h);

  /* ---------- sky dome (vertex colours) ---------- */
  const skyGeo = new THREE.SphereGeometry(190, 24, 12);
  const skyMat = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, fog: false, depthWrite: false });
  const skyDome = new THREE.Mesh(skyGeo, skyMat);
  scene.add(skyDome);
  const skyBase = skyGeo.attributes.position.array;
  function paintSky(top, horizon) {
    const t = col(top), h = col(horizon), c = new THREE.Color();
    const arr = skyGeo.attributes.color.array;
    for (let i = 0; i < skyBase.length; i += 3) {
      const ny = skyBase[i + 1] / 190;
      const k = Math.max(0, Math.min(1, (ny + 0.04) / 0.72));
      c.copy(h).lerp(t, k);
      arr[i] = c.r; arr[i + 1] = c.g; arr[i + 2] = c.b;
    }
    skyGeo.attributes.color.needsUpdate = true;
  }
  skyGeo.setAttribute('color', new THREE.BufferAttribute(new Float32Array(skyBase.length), 3));

  /* ---------- lights ---------- */
  const hemi = new THREE.HemisphereLight(0xbfd4ff, 0x7a5a2e, 0.8);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffffff, 2);
  scene.add(sun);

  /* ---------- ground, grid ---------- */
  const groundMat = new THREE.MeshStandardMaterial({ color: '#b08a4a', roughness: 1, metalness: 0 });
  const ground = new THREE.Mesh(new THREE.CircleGeometry(150, 48), groundMat);
  ground.rotation.x = -Math.PI / 2;
  ground.position.y = -0.03;
  scene.add(ground);

  const gridMat = new THREE.LineBasicMaterial({ color: '#0A1560', transparent: true, opacity: 0.16 });
  const gp = [];
  for (let i = -14; i <= 14; i++) gp.push(-42, 0, i * 3, 42, 0, i * 3, i * 3, 0, -42, i * 3, 0, 42);
  const gridGeo = new THREE.BufferGeometry();
  gridGeo.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3));
  scene.add(new THREE.LineSegments(gridGeo, gridMat));

  /* ---------- illustrative building ---------- */
  const solidMat = new THREE.MeshStandardMaterial({ color: '#e9e2d2', roughness: 0.72, metalness: 0.04, transparent: true, opacity: 0, side: THREE.DoubleSide });
  const colMat = new THREE.MeshStandardMaterial({ color: '#e9e2d2', roughness: 0.6, transparent: true, opacity: 0 });
  const wireMat = new THREE.LineBasicMaterial({ color: '#0459F1', transparent: true, opacity: 0.95 });
  const edgeMat = new THREE.LineBasicMaterial({ color: '#0A1560', transparent: true, opacity: 0 });
  const building = new THREE.Group();
  scene.add(building);

  function prism(w, d, h) {
    const hw = w / 2, hd = d / 2;
    const v = [
      -hw, 0, hd, hw, 0, hd, hw, h, 0, -hw, 0, hd, hw, h, 0, -hw, h, 0,
      hw, 0, -hd, -hw, 0, -hd, -hw, h, 0, hw, 0, -hd, -hw, h, 0, hw, h, 0,
      -hw, 0, -hd, -hw, 0, hd, -hw, h, 0, hw, 0, hd, hw, 0, -hd, hw, h, 0,
      -hw, 0, -hd, hw, 0, -hd, hw, 0, hd, -hw, 0, -hd, hw, 0, hd, -hw, 0, hd
    ];
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.Float32BufferAttribute(v, 3));
    g.computeVertexNormals();
    return g;
  }
  const parts = [
    { geo: new THREE.BoxGeometry(6.8, 0.36, 4.8), y: 0.18 },
    { geo: new THREE.BoxGeometry(6, 4.5, 4), y: 2.6 },
    { geo: prism(8.6, 5.9, 1.25), y: 4.85 }
  ];
  const wires = [];
  parts.forEach((p) => {
    const m = new THREE.Mesh(p.geo, solidMat);
    m.position.y = p.y;
    building.add(m);
    const l = new THREE.LineSegments(new THREE.EdgesGeometry(p.geo), wireMat);
    l.position.y = p.y;
    building.add(l);
    wires.push(l);
    const e = new THREE.LineSegments(new THREE.EdgesGeometry(p.geo), edgeMat);
    e.position.y = p.y;
    building.add(e);
  });
  // columns under the deep overhang (one instanced draw call)
  const colGeo = new THREE.CylinderGeometry(0.11, 0.11, 4.5, 8);
  const columns = new THREE.InstancedMesh(colGeo, colMat, 6);
  const dmy = new THREE.Object3D();
  [[-3.6, 2.5], [3.6, 2.5], [-3.6, -2.5], [3.6, -2.5], [-1.2, 2.5], [1.2, 2.5]].forEach((p, i) => {
    dmy.position.set(p[0], 2.6, p[1]); dmy.rotation.set(0, 0, 0); dmy.scale.set(1, 1, 1);
    dmy.updateMatrix(); columns.setMatrixAt(i, dmy.matrix);
  });
  columns.instanceMatrix.needsUpdate = true;
  building.add(columns);

  /* ---------- brand mark: roof triangle over a ring on a broken base line ---------- */
  const mark = new THREE.Group();
  const markMat = new THREE.LineBasicMaterial({ color: '#0A1560', transparent: true, opacity: 0.92 });
  const tri = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(0, 1.5, 0), new THREE.Vector3(-1.8, -0.4, 0), new THREE.Vector3(1.8, -0.4, 0),
    new THREE.Vector3(0, 1.5, 0)
  ]);
  mark.add(new THREE.Line(tri, markMat));
  const ring = new THREE.Mesh(new THREE.TorusGeometry(0.78, 0.07, 8, 40),
    new THREE.MeshBasicMaterial({ color: '#0459F1', transparent: true, opacity: 0.92 }));
  ring.position.y = -0.85;
  mark.add(ring);
  const base = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(-3.1, -0.4, 0), new THREE.Vector3(-1.9, -0.4, 0),
    new THREE.Vector3(1.9, -0.4, 0), new THREE.Vector3(3.1, -0.4, 0)
  ]);
  mark.add(new THREE.LineSegments(base, markMat));
  mark.position.set(0, 7.5, 0);
  scene.add(mark);

  /* ---------- braces, roof ties, load paths (shown only when asked) ---------- */
  const braceMat = new THREE.LineBasicMaterial({ color: '#0459F1', transparent: true, opacity: 0 });
  const bp = [];
  const X0 = -3, X1 = 3, ZF = 2.04, ZB = -2.04, Y0 = 0.35, Y1 = 4.82;
  [ZF, ZB].forEach((z) => {
    bp.push(X0, Y0, z, X1, Y1, z, X1, Y0, z, X0, Y1, z);
    bp.push(X0, Y0, z, 0, Y1, z, 0, Y0, z, X1, Y1, z);
  });
  [[0, 2], [0, -2]].forEach((p) => bp.push(X0, 0, p[1], X0, 0, p[1] + 0.001));
  [-3.75, 3.75].forEach((x) => { bp.push(x, Y0, ZF, x, Y1, ZF, x, Y0, ZF, x, Y1, ZB); });
  [-1.9, 1.9].forEach((y) => bp.push(-4.2, y, 2.8, 4.2, y, 2.8, -4.2, y, -2.8, 4.2, y, -2.8));
  [[-3, 2], [3, 2], [-3, -2], [3, -2]].forEach((p) => bp.push(p[0], 4.6, p[1], p[0], 0.05, p[1], p[0] - 0.18, 0.4, p[1], p[0], 0.05, p[1], p[0] + 0.18, 0.4, p[1]));
  const braceGeo = new THREE.BufferGeometry();
  braceGeo.setAttribute('position', new THREE.Float32BufferAttribute(bp, 3));
  const braces = new THREE.LineSegments(braceGeo, braceMat);
  scene.add(braces);

  /* ---------- trees: instanced trunks and canopies, canopy sways in the vertex shader ---------- */
  const TREE_N = highQ() ? 30 : (medQ() ? 16 : 18);
  const treeRnd = (() => { let s = 7; return () => (s = (s * 16807) % 2147483647) / 2147483647; })();
  const treePos = [];
  for (let i = 0; i < TREE_N; i++) {
    const a = treeRnd() * Math.PI * 2, r = 9 + treeRnd() * 26;
    const x = Math.cos(a) * r, z = Math.sin(a) * r - 3;
    if (z < -19 && z > -27) continue;
    treePos.push({ x, z, s: 0.75 + treeRnd() * 0.9, r: treeRnd() * Math.PI * 2 });
  }
  const trunkMat = new THREE.MeshStandardMaterial({ color: '#4a3a2a', roughness: 0.95 });
  const canopyMat = new THREE.MeshStandardMaterial({ color: '#2f6b3c', roughness: 0.9, flatShading: true });
  const trunks = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.16, 0.24, 1, 6), trunkMat, treePos.length);
  trunks.geometry.translate(0, 0.5, 0);
  const canopies = new THREE.InstancedMesh(new THREE.IcosahedronGeometry(1, 1), canopyMat, treePos.length);
  canopies.geometry.translate(0, 0.35, 0);
  function sway(mat, amp) {
    mat.onBeforeCompile = (sh) => {
      sh.uniforms.uTime = { value: 0 };
      sh.uniforms.uWind = { value: 0.5 };
      sh.vertexShader = 'uniform float uTime;\nuniform float uWind;\n' + sh.vertexShader.replace('#include <begin_vertex>', `#include <begin_vertex>
#ifdef USE_INSTANCING
  float ph = instanceMatrix[3].x * 0.6 + instanceMatrix[3].z * 0.4;
  float sw = sin(uTime * 1.3 + ph) * uWind * ${amp};
  transformed.x += sw * max(position.y, 0.0);
  transformed.z += cos(uTime * 1.05 + ph) * uWind * ${amp} * 0.6 * max(position.y, 0.0);
#endif`);
      mat.userData.shader = sh;
    };
    mat.customProgramCacheKey = () => 'sway' + amp;
  }
  sway(canopyMat, '0.10');
  scene.add(trunks); scene.add(canopies);
  function paintTrees(veg) {
    treePos.forEach((t, i) => {
      const sc = 0.35 + veg * 1.25;
      dmy.position.set(t.x, 0, t.z); dmy.rotation.set(0, t.r, 0); dmy.scale.set(sc * t.s, 6.2 * sc * t.s, sc * t.s);
      dmy.updateMatrix(); trunks.setMatrixAt(i, dmy.matrix);
      dmy.position.set(t.x, 6.0 * sc * t.s, t.z); dmy.rotation.set(0, t.r, 0); dmy.scale.set(2.4 * sc * t.s, 2.0 * sc * t.s, 2.4 * sc * t.s);
      dmy.updateMatrix(); canopies.setMatrixAt(i, dmy.matrix);
    });
    trunks.instanceMatrix.needsUpdate = true;
    canopies.instanceMatrix.needsUpdate = true;
  }

  /* ---------- grass: instanced crossed blades ---------- */
  const GRASS_N = highQ() ? 340 : (medQ() ? 170 : 200);
  const grassGeo = new THREE.PlaneGeometry(0.16, 0.55, 1, 2);
  grassGeo.translate(0, 0.275, 0);
  const grassMat = new THREE.MeshLambertMaterial({ color: '#c9a55c', side: THREE.DoubleSide });
  sway(grassMat, '0.07');
  const grass = new THREE.InstancedMesh(grassGeo, grassMat, GRASS_N);
  (() => {
    let s = 19; const rnd = () => (s = (s * 48271) % 2147483647) / 2147483647;
    for (let i = 0; i < GRASS_N; i++) {
      let x, z;
      do { x = (rnd() - 0.5) * 46; z = (rnd() - 0.5) * 40 - 2; } while (Math.abs(x) < 5.2 && z > -4 && z < 3.6);
      const h = 0.5 + rnd() * 0.9;
      dmy.position.set(x, 0, z); dmy.rotation.set(0, rnd() * Math.PI, 0); dmy.scale.set(1 + rnd(), h, 1);
      dmy.updateMatrix(); grass.setMatrixAt(i, dmy.matrix);
    }
    grass.instanceMatrix.needsUpdate = true;
  })();
  scene.add(grass);

  /* ---------- water: one plane with a small animated normal map ---------- */
  const nc = document.createElement('canvas'); nc.width = nc.height = 64;
  const nctx = nc.getContext('2d');
  nctx.fillStyle = '#8080ff'; nctx.fillRect(0, 0, 64, 64);
  for (let y = 0; y < 64; y++) for (let x = 0; x < 64; x++) {
    const v = Math.sin(x * 0.4 + y * 0.2) * 14 + Math.sin(y * 0.5 - x * 0.15) * 10;
    nctx.fillStyle = `rgb(${128 + v | 0},${128 + (v * 0.6) | 0},255)`;
    nctx.fillRect(x, y, 1, 1);
  }
  const waterTex = new THREE.CanvasTexture(nc);
  waterTex.wrapS = waterTex.wrapT = THREE.RepeatWrapping;
  waterTex.repeat.set(14, 14);
  const waterMat = new THREE.MeshStandardMaterial({ color: '#2f7f8c', transparent: true, opacity: 0.82, roughness: 0.16, metalness: 0.35, normalMap: waterTex });
  const water = new THREE.Mesh(new THREE.PlaneGeometry(220, 220), waterMat);
  water.rotation.x = -Math.PI / 2;
  water.position.y = -0.1;
  scene.add(water);

  /* ---------- rain: one Points cloud ---------- */
  const RAIN_N = highQ() ? 620 : (medQ() ? 320 : 360);
  const rainGeo = new THREE.BufferGeometry();
  const rainArr = new Float32Array(RAIN_N * 3);
  for (let i = 0; i < RAIN_N; i++) {
    rainArr[i * 3] = (Math.random() - 0.5) * 30;
    rainArr[i * 3 + 1] = Math.random() * 14;
    rainArr[i * 3 + 2] = (Math.random() - 0.5) * 24 + 2;
  }
  rainGeo.setAttribute('position', new THREE.BufferAttribute(rainArr, 3));
  const rainMat = new THREE.PointsMaterial({ color: 0xd6e4ff, size: 0.085, transparent: true, opacity: 0 });
  const rain = new THREE.Points(rainGeo, rainMat);
  scene.add(rain);

  /* ---------- twelve project massing models, one InstancedMesh ---------- */
  const ROW_Z = -23;
  const modelGeo = new THREE.BoxGeometry(2.2, 1, 2.2);
  modelGeo.translate(0, 0.5, 0);
  const modelMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.7, metalness: 0.05 });
  const models = new THREE.InstancedMesh(modelGeo, modelMat, 12);
  const modelPos = [];
  const heights = [2.4, 1.9, 1.7, 1.4, 1.1, 1.9, 1.5, 1.4, 2.1, 1.9, 1.7, 1.2];
  const cA = col('#0A1560'), cB = col('#0459F1'), cC = col('#A9C6FF');
  for (let i = 0; i < 12; i++) {
    const x = (i - 5.5) * 3.4;
    dmy.position.set(x, 0, ROW_Z); dmy.rotation.set(0, 0, 0); dmy.scale.set(1, heights[i] * 1.7, 1);
    dmy.updateMatrix(); models.setMatrixAt(i, dmy.matrix);
    models.setColorAt(i, i % 3 === 0 ? cB : i % 3 === 1 ? cA : cC);
    modelPos.push([x, heights[i] * 1.7 + 0.8, ROW_Z]);
  }
  models.instanceMatrix.needsUpdate = true;
  if (models.instanceColor) models.instanceColor.needsUpdate = true;
  scene.add(models);

  /* ---------- seven service stage bars ---------- */
  const stageMats = [];
  const stages = new THREE.Group();
  for (let i = 0; i < 7; i++) {
    const m = new THREE.MeshStandardMaterial({ color: '#0A1560', emissive: col('#E0A458'), emissiveIntensity: 0, roughness: 0.5, transparent: true, opacity: 0.2 });
    const s = new THREE.Mesh(new THREE.BoxGeometry(0.72, 4.0, 0.12), m);
    s.position.set(-2.7 + i * 0.9, 2.65, 2.1);
    stages.add(s);
    stageMats.push(m);
  }
  stages.visible = false;
  scene.add(stages);

  /* ---------- sun glow (High tier only) ---------- */
  let glow = null;
  if (highQ()) {
    const gc = document.createElement('canvas'); gc.width = gc.height = 128;
    const gx = gc.getContext('2d');
    const gr = gx.createRadialGradient(64, 64, 2, 64, 64, 64);
    gr.addColorStop(0, 'rgba(255,245,220,.9)'); gr.addColorStop(0.35, 'rgba(255,230,180,.32)'); gr.addColorStop(1, 'rgba(255,230,180,0)');
    gx.fillStyle = gr; gx.fillRect(0, 0, 128, 128);
    glow = new THREE.Sprite(new THREE.SpriteMaterial({ map: new THREE.CanvasTexture(gc), transparent: true, depthWrite: false, fog: false, blending: THREE.AdditiveBlending }));
    glow.scale.set(46, 46, 1);
    scene.add(glow);
  }

  /* ---------- camera path from the timeline keyframes ---------- */
  const camCurve = new THREE.CatmullRomCurve3(KF.map((k) => V(k.cam)), false, 'catmullrom', 0.5);
  const lookCurve = new THREE.CatmullRomCurve3(KF.map((k) => V(k.look)), false, 'catmullrom', 0.5);

  /* ---------- DOM wiring ---------- */
  const chapters = Array.from(cine.querySelectorAll('[data-chapter]'));
  const callouts = Array.from(cine.querySelectorAll('[data-pt]'));
  const projectLinks = Array.from(cine.querySelectorAll('.cine-work a[data-p]'));
  let activeProject = -1;
  projectLinks.forEach((a, idx) => {
    const n = parseInt(a.getAttribute('data-p'), 10);
    const on = () => { activeProject = n; dirty = true; };
    a.addEventListener('mouseenter', on);
    a.addEventListener('focus', on);
    a.addEventListener('touchstart', on, { passive: true });
  });

  let overall = 0, chSub = 0, activeChapter = 0, rafId = 0;
  let px = 0, py = 0, pointerX = 0, pointerY = 0;
  let time = 0, lastNow = 0, activeUntil = 0, perfEma = 16, perfBad = 0;
  const targetPos = new THREE.Vector3(), targetLook = new THREE.Vector3();
  const curPos = new THREE.Vector3(KF[0].cam[0], KF[0].cam[1], KF[0].cam[2]);
  const curLook = new THREE.Vector3(KF[0].look[0], KF[0].look[1], KF[0].look[2]);
  const sunDir = new THREE.Vector3(0.3, 0.8, 0.4);
  const tmpC = new THREE.Color(), cTop = new THREE.Color(), cHor = new THREE.Color(), cFog = new THREE.Color();
  let rainTarget = 0, braceTarget = 0, waterTarget = 0, waterY = -0.1, vegNow = 0.5;

  function touch() { activeUntil = performance.now() + 2600; }

  document.addEventListener('cine:state', (e) => { Object.assign(S, e.detail); dirty = true; touch(); schedule(); });

  function measure() {
    /* chapter progress comes from the real chapter sections, so unequal chapter heights stay in step with the film */
    const vh = window.innerHeight, mid = vh * 0.5;
    let idx = 0, sub = 0;
    for (let i = 0; i < chapters.length; i++) {
      const r = chapters[i].getBoundingClientRect();
      if (i === 0) sub = Math.max(0, Math.min(1, window.scrollY / Math.max(1, r.height - vh * 0.5)));
      if (r.top <= mid) {
        idx = i;
        if (i > 0) sub = Math.max(0, Math.min(1, (mid - r.top) / Math.max(1, r.height)));
      }
    }
    activeChapter = Math.min(N - 1, idx);
    chSub = sub;
    overall = Math.min(1, (idx + sub) / N);
    dbgAt = 0;
    touch(); dirty = true; schedule();
  }
  function resize() {
    const w = pin.clientWidth || window.innerWidth;
    const h = pin.clientHeight || window.innerHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / Math.max(1, h); camera.updateProjectionMatrix();
    camera2.aspect = (w / 2) / Math.max(1, h); camera2.updateProjectionMatrix();
    dirty = true; touch();
  }

  /* ---------- look per place and season ---------- */
  function computeLook(L, out) {
    const pl = TL.places[L.place] || TL.places.pom;
    const se = TL.seasons[L.season] || TL.seasons.wet;
    const amb = se.tintAmount;
    cTop.set(pl.skyTop).lerp(tmpC.set(se.skyTint), amb * 0.35);
    cHor.set(pl.skyHorizon).lerp(tmpC.set(se.skyTint), amb * 0.55);
    cFog.set(pl.fog).lerp(tmpC.set(se.skyTint), amb * 0.35);
    out.top = cTop.getHex(); out.horizon = cHor.getHex(); out.fog = cFog.getHex();
    out.ground = pl.ground; out.grass = pl.grass; out.canopy = pl.canopy; out.water = pl.water;
    out.hemiSky = pl.hemiSky; out.hemiGround = pl.hemiGround; out.hemiInt = pl.hemiInt;
    out.sunColor = pl.sunColor; out.sunInt = pl.sunInt * se.sunMul; out.exposure = pl.exposure;
    out.fogNear = pl.fogNear; out.fogFar = pl.fogFar;
    out.rain = pl.rain * se.rainMul; out.wind = pl.wind * se.windMul;
    out.veg = pl.veg * se.vegMul; out.mist = pl.mist;
    out.waterLevel = pl.waterLevel;
    out.isDaru = L.place === 'daru';
    return out;
  }
  const lookA = {}, lookB = {};

  function applyLook(L, ch, sub, kf, kf2) {
    const lo = computeLook(L, L === S ? lookA : lookB);
    // sky override from the timeline keyframes (hero night, since dawn, contact dusk)
    let top = lo.top, hor = lo.horizon, fog = lo.fog, ov = 0;
    const a = kf.sky, b = kf2 ? kf2.sky : null;
    if (a && b) { ov = 1; cTop.set(a.top).lerp(tmpC.set(b.top), sub); top = cTop.getHex(); cHor.set(a.horizon).lerp(tmpC.set(b.horizon), sub); hor = cHor.getHex(); cFog.set(a.fog).lerp(tmpC.set(b.fog), sub); fog = cFog.getHex(); }
    else if (a) { ov = 1 - sub; cTop.set(top).lerp(tmpC.set(a.top), ov); top = cTop.getHex(); cHor.set(hor).lerp(tmpC.set(a.horizon), ov); hor = cHor.getHex(); cFog.set(fog).lerp(tmpC.set(a.fog), ov); fog = cFog.getHex(); }
    else if (b) { ov = sub; cTop.set(top).lerp(tmpC.set(b.top), ov); top = cTop.getHex(); cHor.set(hor).lerp(tmpC.set(b.horizon), ov); hor = cHor.getHex(); cFog.set(fog).lerp(tmpC.set(b.fog), ov); fog = cFog.getHex(); }
    paintSky(top, hor);
    scene.fog.color.set(fog); scene.fog.near = lo.fogNear; scene.fog.far = lo.fogFar;
    renderer.setClearColor(fog, 1);
    groundMat.color.set(lo.ground);
    grassMat.color.set(lo.grass);
    canopyMat.color.set(lo.canopy);
    waterMat.color.set(lo.water);
    hemi.color.set(lo.hemiSky); hemi.groundColor.set(lo.hemiGround);
    sun.color.set(lo.sunColor);
    vegNow = lo.veg;
    paintTrees(lo.veg);

    // sun position: keyframe elevation and azimuth, shifted by the time of day slider
    const elK = kf.sun.el + (kf2 ? (kf2.sun.el - kf.sun.el) * sub : 0);
    const azK = kf.sun.az + (kf2 ? (kf2.sun.az - kf.sun.az) * sub : 0);
    const hour = Math.max(6, Math.min(18, S.hour));
    const dEl = 56 * (Math.sin(Math.PI * (hour - 6) / 12) - 1);
    const el = THREE.MathUtils.degToRad(Math.max(1.5, Math.min(88, elK + dEl)));
    const az = THREE.MathUtils.degToRad(azK + (hour - 12) * 15);
    sunDir.set(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
    sun.position.copy(sunDir).multiplyScalar(80);
    const day = Math.max(0, Math.min(1, (Math.sin(el) + 0.1) / 0.55));
    hemi.intensity = lo.hemiInt * (0.35 + 0.65 * day);
    sun.intensity = lo.sunInt * (0.15 + 0.85 * day) * (0.55 + 0.45 * Math.sin(el));
    renderer.toneMappingExposure = lo.exposure * (0.82 + 0.18 * day);
    if (glow) {
      glow.position.copy(sunDir).multiplyScalar(-160);
      glow.material.color.set(lo.sunColor);
      glow.material.opacity = day * (0.55 + 0.25 * ov);
      glow.visible = day > 0.05;
    }

    // rain, wind, water, vegetation
    const rainMul = typeof kf.rain === 'number' ? kf.rain : 1;
    rainTarget = (ch >= 2 && ch <= 4) ? lo.rain * rainMul : (ch === 5 ? 0.12 : (ch === 7 ? 0.08 : 0));
    if (kf.rain === 0) rainTarget = 0;
    const wind = lo.wind * (typeof kf.wind === 'number' ? kf.wind : 1);
    const sh1 = canopyMat.userData.shader, sh2 = grassMat.userData.shader;
    if (sh1) { sh1.uniforms.uTime.value = time; sh1.uniforms.uWind.value = wind; }
    if (sh2) { sh2.uniforms.uTime.value = time; sh2.uniforms.uWind.value = wind; }
    water.visible = lo.isDaru || ov > 0.99 && false;
    waterY = lo.waterLevel + (typeof kf.water === 'number' ? kf.water : 0) + (S.tide - 0.5) * 1.0;
    water.position.y += (waterY - water.position.y) * 0.12;
    waterTex.offset.x = (time * 0.012) % 1; waterTex.offset.y = (time * 0.007) % 1;
    braceTarget = (S.braced && ch === 5) ? 1 : 0;
  }

  /* ---------- callout anchors ---------- */
  const PTS = {
    mark: [0, 7.5, 0], dim: [0, 0.35, 2.75], rain: [0, 5.6, 0], vent: [-3.9, 2.6, 2.7],
    floor: [0, 0.4, 3.4], tide: [0, 0.2, 8], brace: [0, 3.2, 2.12], stage: [0, 2.7, 2.3], contact: [0, 1.7, 0]
  };
  for (let i = 0; i < 12; i++) PTS['p' + i] = modelPos[i];

  function projectCallouts() {
    if (S.compare) { callouts.forEach((el) => el.classList.remove('on')); return; }
    const w = pin.clientWidth || window.innerWidth, h = pin.clientHeight || window.innerHeight;
    const kf = KF[activeChapter];
    callouts.forEach((el) => {
      const chEl = el.closest('[data-chapter]');
      const chIdx = chEl ? parseInt(chEl.getAttribute('data-chapter'), 10) : -1;
      let show = chIdx === activeChapter;
      const pt = el.getAttribute('data-pt');
      if (el.classList.contains('cine-proj')) {
        const n = parseInt(pt.slice(1), 10);
        const isP = S.place === 'lae' ? [4] : S.place === 'daru' ? [0, 3] : [1, 2, 5, 6, 7, 8, 9, 10, 11];
        show = show && isP.indexOf(n) > -1 && (activeProject === n || (activeProject < 0 && n === isP[0]));
        if (show) PTS[pt] = modelPos[n];
      } else {
        show = show && kf.callouts.indexOf(pt) > -1;
      }
      if (!show) { el.classList.remove('on'); return; }
      const p = PTS[pt];
      if (!p) { el.classList.remove('on'); return; }
      const v = new THREE.Vector3(p[0], p[1], p[2]).project(camera);
      if (v.z < -1 || v.z > 1) { el.classList.remove('on'); return; }
      el.style.left = ((v.x * 0.5 + 0.5) * w).toFixed(1) + 'px';
      el.style.top = ((-v.y * 0.5 + 0.5) * h).toFixed(1) + 'px';
      el.classList.add('on');
    });
  }

  /* ---------- debug overlay (?debug) ---------- */
  const dbgQ = /[?&]debug\b/.test(location.search);
  let dbg = null, dbgAt = 0;
  if (dbgQ) { dbg = document.createElement('div'); dbg.className = 'cine-debug'; dbg.setAttribute('aria-hidden', 'true'); pin.appendChild(dbg); }

  function draw(now) {
    const dt = lastNow ? Math.min(0.1, (now - lastNow) / 1000) : 0.016;
    if (lastNow) {
      perfEma = perfEma * 0.92 + (dt * 1000) * 0.08;
      if (perfEma > 20) { perfBad++; } else if (perfBad > 0) perfBad = Math.max(0, perfBad - 2);
      if (perfBad > 45 && dpr > 1) {
        perfBad = 0; dpr = Math.max(1, dpr - 0.25); renderer.setPixelRatio(dpr); resize();
        if (dpr <= 1) { grass.count = Math.min(grass.count, 90); rain.geometry.setDrawRange(0, Math.min(RAIN_N, 180)); }
      }
    }
    lastNow = now;
    if (now < activeUntil) time += dt;

    const ch = activeChapter;
    const sub = Math.max(0, Math.min(1, chSub));
    const kf = KF[ch], kf2 = KF[Math.min(N - 1, ch + 1)];

    targetPos.copy(camCurve.getPointAt(Math.min(1, Math.max(0, overall))));
    targetLook.copy(lookCurve.getPointAt(Math.min(1, Math.max(0, overall))));
    targetPos.x += pointerX * 0.8; targetPos.y += pointerY * 0.4;
    curPos.lerp(targetPos, 0.1);
    curLook.lerp(targetLook, 0.1);
    const fov = kf.fov + (kf2.fov - kf.fov) * sub;
    camera.fov += (fov - camera.fov) * 0.15;
    camera.updateProjectionMatrix();
    camera.position.copy(curPos); camera.lookAt(curLook);
    if (S.shake && S.braced) {
      camera.position.x += Math.sin(time * 11) * 0.03;
      camera.position.y += Math.sin(time * 8.3) * 0.018;
    }

    /* the building: wireframe to solid massing in chapter 1, then solid */
    let solid = 1, wire = 0.2;
    if (ch === 0) {
      solid = Math.max(0, Math.min(1, (sub - 0.12) / 0.55));
      wire = 0.95 - solid * 0.72;
    }
    solidMat.opacity += (solid * 0.96 - solidMat.opacity) * 0.2;
    colMat.opacity = solidMat.opacity;
    wireMat.opacity = wire;
    edgeMat.opacity = 0.5 * solidMat.opacity;
    mark.position.y = 7.5 + (ch === 0 ? (1 - sub) * 0.5 : 0);
    mark.scale.setScalar(ch === 0 ? 1 : (ch === 1 ? 0.62 : 0.001));
    mark.quaternion.copy(camera.quaternion);
    mark.visible = ch <= 1;
    gridMat.opacity = ch === 0 ? 0.34 : 0.12;

    models.visible = ch >= 2 && ch <= 4;
    const placeIdx = S.place === 'lae' ? [4] : S.place === 'daru' ? [0, 3] : [1, 2, 5, 6, 7, 8, 9, 10, 11];
    if (models.visible) {
      const key = S.place + ':' + activeProject;
      if (models.userData.key !== key) {
        models.userData.key = key;
        for (let i = 0; i < 12; i++) {
          const on = placeIdx.indexOf(i) > -1;
          const x = (i - 3.5) * 3.3;
          dmy.position.set(on ? x : 0, -80, ROW_Z); dmy.rotation.set(0, 0, 0);
          dmy.scale.set(1, heights[i] * 1.7, 1); dmy.updateMatrix(); models.setMatrixAt(i, dmy.matrix);
        }
        models.instanceMatrix.needsUpdate = true;
      }
    }
    stages.visible = ch === 6;
    for (let i = 0; i < 7; i++) {
      const on = ch === 6 ? (i <= Math.floor(sub * 7.2) ? 1 : 0) : 0;
      stageMats[i].emissiveIntensity += (on * 1.7 - stageMats[i].emissiveIntensity) * 0.16;
      stageMats[i].opacity += ((ch === 6 ? 0.35 + on * 0.4 : 0.15) - stageMats[i].opacity) * 0.14;
    }
    braceMat.opacity += (braceTarget * 0.95 - braceMat.opacity) * 0.15;
    braces.visible = braceMat.opacity > 0.01;

    rainMat.opacity += (rainTarget * 0.7 - rainMat.opacity) * 0.1;
    rain.visible = rainMat.opacity > 0.01;
    if (rain.visible && now < activeUntil) {
      const p = rainGeo.attributes.position.array;
      for (let i = 0; i < RAIN_N; i++) {
        p[i * 3 + 1] -= 0.16 + (i % 5) * 0.03;
        p[i * 3] -= 0.03;
        if (p[i * 3 + 1] < 0) { p[i * 3 + 1] = 12 + (i % 4); p[i * 3] = (Math.random() - 0.5) * 30; p[i * 3 + 2] = (Math.random() - 0.5) * 24 + 2; }
      }
      rainGeo.attributes.position.needsUpdate = true;
    }

    /* render: one viewport, or a split screen when Compare is on */
    const w = pin.clientWidth || window.innerWidth, h = pin.clientHeight || window.innerHeight;
    if (S.compare && S.place2 !== S.place) {
      applyLook(S, ch, sub, kf, kf2);
      renderer.setScissorTest(true);
      renderer.setViewport(0, 0, w / 2, h); renderer.setScissor(0, 0, w / 2, h);
      renderer.render(scene, camera);
      applyLook(S.place2, ch, sub, kf, kf2);
      camera2.position.copy(curPos); camera2.rotation.copy(camera.rotation);
      camera2.fov = camera.fov; camera2.aspect = (w / 2) / Math.max(1, h); camera2.updateProjectionMatrix();
      if (S.shake && S.braced) { camera2.position.x += Math.sin(time * 11) * 0.03; camera2.position.y += Math.sin(time * 8.3) * 0.018; }
      renderer.setViewport(w / 2, 0, w / 2, h); renderer.setScissor(w / 2, 0, w / 2, h);
      renderer.render(scene, camera2);
      renderer.setScissorTest(false);
      applyLook(S, ch, sub, kf, kf2);
    } else {
      applyLook(S, ch, sub, kf, kf2);
      renderer.render(scene, camera);
    }
    projectCallouts();

    if (dbg && now - dbgAt > 250) {
      dbgAt = now;
      dbg.textContent = `frame ${perfEma.toFixed(1)} ms · calls ${renderer.info.render.calls}` +
        ` · keyframe ${ch + 1}/${N} (${kf.chapter}, ${sub.toFixed(2)}) · ${S.place}/${S.season}` +
        ` · dpr ${dpr.toFixed(2)} · ${Math.round(1000 / Math.max(1, perfEma))} fps`;
    }
    const moving = curPos.distanceToSquared(targetPos) > 1e-5 || curLook.distanceToSquared(targetLook) > 1e-5
      || Math.abs(camera.fov - fov) > 0.02
      || rainMat.opacity > 0.01 || Math.abs(rainMat.opacity - rainTarget * 0.7) > 0.01 && rainTarget < 0.01
      || Math.abs(braceMat.opacity - braceTarget * 0.95) > 0.01
      || stageMats.some((m) => Math.abs(m.emissiveIntensity - (ch === 6 ? 1.7 : 0)) > 0.03)
      || Math.abs(water.position.y - waterY) > 0.01
      || Math.abs(solidMat.opacity - solid * 0.96) > 0.01
      || pointerX !== px || pointerY !== py;
    px = pointerX; py = pointerY;
    return dirty || moving || (now < activeUntil && (rain.visible || water.visible || ch <= 1 || ch === 6));
  }

  function loop(now) {
    rafId = 0;
    if (document.hidden || root.classList.contains('rmx')) return;
    dirty = false;
    let more = false;
    try { more = draw(now); } catch (e) { return fallback(); }
    if (more) schedule();
  }
  function schedule() {
    if (rafId || document.hidden || root.classList.contains('rmx')) return;
    rafId = requestAnimationFrame(loop);
  }

  /* events */
  window.addEventListener('scroll', () => { measure(); schedule(); }, { passive: true });
  window.addEventListener('resize', () => { resize(); measure(); schedule(); }, { passive: true });
  window.addEventListener('pointermove', (e) => {
    if (root.classList.contains('rmx') || !window.matchMedia('(pointer:fine)').matches) return;
    pointerX = (e.clientX / window.innerWidth - 0.5) * 1.1;
    pointerY = (e.clientY / window.innerHeight - 0.5) * 0.7;
    touch(); schedule();
  }, { passive: true });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { if (rafId) cancelAnimationFrame(rafId); rafId = 0; lastNow = 0; }
    else { measure(); schedule(); }
  });
  if (window.ResizeObserver) new ResizeObserver(() => { resize(); schedule(); }).observe(pin);
  if (window.MutationObserver) {
    new MutationObserver(() => { resize(); themeUpdate(); schedule(); })
      .observe(root, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  }
  function themeUpdate() {
    // theme tokens recolour the grid and the mark; the landscape keeps its own palette
    const v = getComputedStyle(root).getPropertyValue('--sc-grid').trim();
    if (v) gridMat.color.set(v);
    dirty = true;
  }
  const lbBtn = document.getElementById('lbBtn');
  if (lbBtn) lbBtn.addEventListener('click', () => {
    dpr = Math.min(window.devicePixelRatio || 1, lb() ? 1 : dprCap);
    renderer.setPixelRatio(dpr); resize(); schedule();
  });
  canvas.addEventListener('webglcontextlost', (e) => { e.preventDefault(); fallback(); }, false);
  canvas.addEventListener('webglcontextrestored', () => { try { location.reload(); } catch (e) { /* keep the static chapters */ } }, false);
  if (window.matchMedia) {
    const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
    const onChange = () => { if (mq.matches) { fallback(); if (rafId) cancelAnimationFrame(rafId); rafId = 0; } };
    if (mq.addEventListener) mq.addEventListener('change', onChange);
  }

  /* start after first contentful paint, never before it */
  const start = () => { root.classList.add('has3d'); resize(); measure(); touch(); schedule(); };
  if (document.readyState === 'complete') requestAnimationFrame(() => setTimeout(start, 0));
  else window.addEventListener('load', () => requestAnimationFrame(() => setTimeout(start, 0)), { once: true });
}
