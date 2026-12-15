/* Oti Architects 3D home scene: "the drawing becomes the building".
   Loaded as a deferred module. If WebGL, the engine or this file fails, the page keeps its
   static chapters and poster images; nothing is hidden behind the canvas. */
import * as THREE from '../vendor/three.module.min.js';

const root = document.documentElement;
const cine = document.getElementById('cine');
const canvas = document.getElementById('cineCanvas');
const pin = canvas && canvas.parentElement;

if (!cine || !canvas || !pin) {
  /* not the home page */
} else if (root.classList.contains('rmx')) {
  /* reduced motion or the motion switch: keep the chapter stills */
} else {
  try { init(); } catch (e) { fallback(); }
}

function fallback() {
  root.classList.remove('has3d');
  root.classList.add('no3d');
}

function init() {
  const test = document.createElement('canvas');
  const ok = test.getContext('webgl2') || test.getContext('webgl');
  if (!ok) return fallback();

  const lowBW = () => root.classList.contains('lb');
  const renderer = new THREE.WebGLRenderer({
    canvas, antialias: !lowBW(), alpha: false, powerPreference: 'high-performance'
  });
  renderer.shadowMap.enabled = false;
  renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, lowBW() ? 1 : 2));

  const scene = new THREE.Scene();
  scene.background = new THREE.Color('#070C22');
  scene.fog = new THREE.Fog('#070C22', 26, 110);
  const camera = new THREE.PerspectiveCamera(42, 1, 0.1, 300);

  /* ---- palette from CSS custom properties, so themes recolour the scene live ---- */
  const css = (name, back) => {
    const v = getComputedStyle(root).getPropertyValue(name).trim();
    return v || back;
  };
  const pal = {};
  function readPalette() {
    pal.grid = css('--sc-grid', '#A9C6FF');
    pal.edge = css('--sc-edge', '#0459F1');
    pal.fill = css('--sc-fill', '#0A1560');
    pal.glow = css('--sc-glow', '#E0A458');
    pal.ink = css('--sc-ink', '#E7EDFF');
  }
  readPalette();

  /* ---- lights: hemisphere plus one directional sun ---- */
  const hemi = new THREE.HemisphereLight(0xbfd4ff, 0x0a1560, 0.9);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffffff, 1.4);
  sun.position.set(8, 14, 10);
  scene.add(sun);

  /* ---- ground grid ---- */
  const gridMat = new THREE.LineBasicMaterial({ color: pal.grid, transparent: true, opacity: 0.34 });
  const gp = [];
  for (let i = -16; i <= 16; i++) {
    gp.push(-48, 0, i * 3, 48, 0, i * 3, i * 3, 0, -48, i * 3, 0, 48);
  }
  const gridGeo = new THREE.BufferGeometry();
  gridGeo.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3));
  scene.add(new THREE.LineSegments(gridGeo, gridMat));

  /* ---- the illustrative building: wireframe to solid massing ---- */
  const wireMat = new THREE.LineBasicMaterial({ color: pal.edge, transparent: true, opacity: 0.95 });
  const solidMat = new THREE.MeshStandardMaterial({
    color: pal.fill, roughness: 0.65, metalness: 0.05, transparent: true, opacity: 0
  });
  const edgeMat = new THREE.LineBasicMaterial({ color: pal.ink, transparent: true, opacity: 0.55 });
  const building = new THREE.Group();

  const bodyGeo = new THREE.BoxGeometry(6, 4.6, 4);
  const body = new THREE.Mesh(bodyGeo, solidMat);
  body.position.y = 2.5;
  building.add(body);
  const roof = new THREE.Mesh(new THREE.BoxGeometry(8.4, 0.32, 5.8), solidMat);
  roof.position.y = 5.02;
  building.add(roof);
  const plinth = new THREE.Mesh(new THREE.BoxGeometry(6.8, 0.3, 4.8), solidMat);
  plinth.position.y = 0.15;
  building.add(plinth);

  const wireParts = [bodyGeo, roof.geometry, plinth.geometry];
  wireParts.forEach((g, i) => {
    const l = new THREE.LineSegments(new THREE.EdgesGeometry(g), wireMat);
    l.position.copy(i === 0 ? body.position : i === 1 ? roof.position : plinth.position);
    building.add(l);
  });
  [bodyGeo, roof.geometry, plinth.geometry].slice(1).forEach((g, i) => {
    const l = new THREE.LineSegments(new THREE.EdgesGeometry(g), edgeMat);
    l.position.copy(i === 0 ? roof.position : plinth.position);
    building.add(l);
  });

  /* deep roof overhang visual and columns */
  const overMat = new THREE.LineBasicMaterial({ color: pal.edge, transparent: true, opacity: 0.8 });
  const op = [];
  [-3.9, -2.6, 2.6, 3.9].forEach(x => op.push(x, 4.9, 2.9, x, 4.9, 2.5, x, 0.2, 2.2, x, 4.9, 2.2));
  const overGeo = new THREE.BufferGeometry();
  overGeo.setAttribute('position', new THREE.Float32BufferAttribute(op, 3));
  building.add(new THREE.LineSegments(overGeo, overMat));
  scene.add(building);

  /* ---- brand mark: roof triangle over a ring on a broken base line ---- */
  const mark = new THREE.Group();
  const markMat = new THREE.LineBasicMaterial({ color: pal.ink, transparent: true, opacity: 0.9 });
  const tri = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(0, 1.5, 0), new THREE.Vector3(-1.8, -0.4, 0), new THREE.Vector3(1.8, -0.4, 0),
    new THREE.Vector3(0, 1.5, 0)
  ]);
  mark.add(new THREE.Line(tri, markMat));
  const ring = new THREE.Mesh(
    new THREE.TorusGeometry(0.78, 0.07, 8, 40),
    new THREE.MeshBasicMaterial({ color: pal.edge, transparent: true, opacity: 0.9 })
  );
  ring.position.y = -0.85;
  mark.add(ring);
  const base = new THREE.BufferGeometry().setFromPoints([
    new THREE.Vector3(-3.1, -0.4, 0), new THREE.Vector3(-1.9, -0.4, 0),
    new THREE.Vector3(1.9, -0.4, 0), new THREE.Vector3(3.1, -0.4, 0)
  ]);
  mark.add(new THREE.LineSegments(base, markMat));
  mark.position.set(0, 7.4, 0);
  scene.add(mark);

  /* ---- seven service stages, one lit box per stage ---- */
  const stageMats = [];
  const stages = new THREE.Group();
  for (let i = 0; i < 7; i++) {
    const m = new THREE.MeshStandardMaterial({
      color: pal.fill, emissive: new THREE.Color(pal.glow), emissiveIntensity: 0.0, roughness: 0.5,
      transparent: true, opacity: 0.25
    });
    const s = new THREE.Mesh(new THREE.BoxGeometry(0.72, 4.0, 0.12), m);
    s.position.set(-2.7 + i * 0.9, 2.5, 2.08);
    stages.add(s);
    stageMats.push(m);
  }
  scene.add(stages);

  /* ---- twelve project massing models, one InstancedMesh ---- */
  const ROW_Z = -24;
  const heights = { Residential: 1.5, Commercial: 2.4, Industrial: 1.2, Institutional: 2.0 };
  const types = ['Institutional', 'Commercial', 'Institutional', 'Residential', 'Industrial', 'Commercial',
    'Residential', 'Residential', 'Commercial', 'Commercial', 'Commercial', 'Industrial'];
  const modelGeo = new THREE.BoxGeometry(2.3, 1, 2.3);
  modelGeo.translate(0, 0.5, 0);
  const modelMat = new THREE.MeshStandardMaterial({ color: 0xffffff, roughness: 0.7, metalness: 0.05 });
  const models = new THREE.InstancedMesh(modelGeo, modelMat, 12);
  models.instanceMatrix.setUsage(THREE.DynamicDrawUsage);
  const modelPos = [];
  const dummy = new THREE.Object3D();
  const cA = new THREE.Color('#0A1560'), cB = new THREE.Color('#0459F1'), cC = new THREE.Color('#A9C6FF');
  for (let i = 0; i < 12; i++) {
    const x = (i - 5.5) * 3.5;
    const h = (heights[types[i]] || 1.8) * (1 + ((i * 7) % 5) * 0.05);
    dummy.position.set(x, 0, ROW_Z);
    dummy.scale.set(1, h * 1.6, 1);
    dummy.rotation.y = 0;
    dummy.updateMatrix();
    models.setMatrixAt(i, dummy.matrix);
    models.setColorAt(i, i % 3 === 0 ? cB : i % 3 === 1 ? cA : cC);
    modelPos.push(new THREE.Vector3(x, h * 1.6 + 0.9, ROW_Z));
  }
  models.instanceMatrix.needsUpdate = true;
  if (models.instanceColor) models.instanceColor.needsUpdate = true;
  scene.add(models);

  /* ---- rain: one Points cloud, shown only in the climate chapter ---- */
  const RAIN_N = 420;
  const rainGeo = new THREE.BufferGeometry();
  const rainPos = new Float32Array(RAIN_N * 3);
  for (let i = 0; i < RAIN_N; i++) {
    rainPos[i * 3] = (Math.random() - 0.5) * 26;
    rainPos[i * 3 + 1] = Math.random() * 12;
    rainPos[i * 3 + 2] = (Math.random() - 0.5) * 20;
  }
  rainGeo.setAttribute('position', new THREE.BufferAttribute(rainPos, 3));
  const rainMat = new THREE.PointsMaterial({ color: 0xcfe0ff, size: 0.09, transparent: true, opacity: 0 });
  const rain = new THREE.Points(rainGeo, rainMat);
  scene.add(rain);

  /* ---- cross-ventilation arrows (two small line groups) ---- */
  const arrowMat = new THREE.LineBasicMaterial({ color: pal.glow, transparent: true, opacity: 0 });
  const arrowGeo = new THREE.BufferGeometry();
  arrowGeo.setAttribute('position', new THREE.Float32BufferAttribute([
    -3.6, 2.6, 2.4, 3.6, 2.6, 2.4, 3.2, 2.75, 2.4, 3.6, 2.6, 2.4, 3.2, 2.45, 2.4,
    -3.6, 1.9, -2.4, 3.6, 1.9, -2.4, 3.2, 2.05, -2.4, 3.6, 1.9, -2.4, 3.2, 1.75, -2.4
  ], 3));
  const arrows = new THREE.LineSegments(arrowGeo, arrowMat);
  scene.add(arrows);

  /* ---- camera path on a Catmull-Rom curve ---- */
  const pathPts = [
    [0, 4.6, 18], [0, 3.3, 11.5],
    [5.6, 3.0, 10], [3.2, 2.8, 8.5],
    [-13.0, 5.6, -1.5], [13.0, 5.6, -1.5],
    [-2.0, 3.4, 10], [4.4, 4.4, 9],
    [-4.0, 3.8, 10], [4.2, 3.8, 10],
    [0, 4.4, 16.5], [0, 5.2, 25]
  ].map(p => new THREE.Vector3(p[0], p[1], p[2]));
  const camCurve = new THREE.CatmullRomCurve3(pathPts, false, 'catmullrom', 0.5);
  const lookPts = [
    [0, 2.4, 0], [0, 2.2, 0],
    [0, 2.1, 0], [0, 2.0, 0],
    [0, 2.0, ROW_Z], [0, 2.0, ROW_Z],
    [0, 2.4, 0], [0, 2.4, 0],
    [0, 2.4, 0], [0, 2.4, 0],
    [0, 2.4, 0], [0, 2.6, 0]
  ].map(p => new THREE.Vector3(p[0], p[1], p[2]));
  const lookCurve = new THREE.CatmullRomCurve3(lookPts, false, 'catmullrom', 0.5);

  /* ---- sky and fog colour stops across the six chapters ---- */
  const skyStops = ['#070C22', '#25356e', '#7ea3cf', '#a9bcc9', '#d8b98c', '#5b3346'].map(c => new THREE.Color(c));
  const sky = new THREE.Color();

  /* ---- callout anchors ---- */
  const PTS = {
    mark: [0, 7.4, 0], dim: [0, 0.3, 2.6], rain: [0, 5.4, 0], vent: [-3.6, 2.6, 2.4],
    floor: [0, 0.2, 3.2], stage: [0, 2.7, 2.2], contact: [0, 1.4, 0]
  };
  modelPos.forEach((p, i) => { PTS['p' + i] = [p.x, p.y, p.z]; });

  /* ---- DOM wiring: chapters, callouts, project labels ---- */
  const chapters = Array.from(cine.querySelectorAll('[data-chapter]'));
  const callouts = Array.from(cine.querySelectorAll('[data-pt]'));
  const projectLinks = Array.from(cine.querySelectorAll('.cine-work a[data-p]'));
  const projectLabels = Array.from(cine.querySelectorAll('.cine-proj'));
  let activeProject = 0;
  projectLinks.forEach((a, i) => {
    const on = () => { activeProject = i; };
    a.addEventListener('mouseenter', on);
    a.addEventListener('focus', on);
    a.addEventListener('touchstart', on, { passive: true });
  });

  let overall = 0, activeChapter = 0, dirty = true, running = false, rafId = 0;
  const targetPos = new THREE.Vector3();
  const targetLook = new THREE.Vector3();
  const curPos = new THREE.Vector3(0, 4.6, 18);
  const curLook = new THREE.Vector3(0, 2.4, 0);
  let px = 0, py = 0, pointerX = 0, pointerY = 0;

  function measure() {
    const r = cine.getBoundingClientRect();
    const total = Math.max(1, r.height - window.innerHeight);
    overall = Math.max(0, Math.min(1, (-r.top) / total));
    activeChapter = Math.max(0, Math.min(5, Math.floor(overall * 6 + 0.0001)));
    dirty = true;
  }

  function resize() {
    const w = pin.clientWidth || window.innerWidth;
    const h = pin.clientHeight || window.innerHeight;
    renderer.setSize(w, h, false);
    camera.aspect = w / Math.max(1, h);
    camera.updateProjectionMatrix();
    dirty = true;
  }

  function readMotion() {
    return window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches;
  }

  function themeUpdate() {
    readPalette();
    gridMat.color.set(pal.grid);
    wireMat.color.set(pal.edge);
    overMat.color.set(pal.edge);
    markMat.color.set(pal.ink);
    solidMat.color.set(pal.fill);
    edgeMat.color.set(pal.ink);
    stageMats.forEach(m => { m.color.set(pal.fill); m.emissive.set(pal.glow); });
    arrowMat.color.set(pal.glow);
    ring.material.color.set(pal.edge);
    dirty = true;
  }

  function chapterFloat() { return overall * 6; }

  function updateScene() {
    const f = chapterFloat();
    const ch = Math.min(5, Math.floor(f));
    const sub = Math.max(0, Math.min(1, f - ch));

    /* sky and fog follow scroll */
    const prev = skyStops[ch];
    const next = skyStops[Math.min(5, ch + 1)];
    sky.copy(prev).lerp(next, ch < 5 ? sub : 0);
    scene.background.copy(sky);
    scene.fog.color.copy(sky);

    /* sun angle follows scroll */
    const ang = overall * Math.PI * 1.15 + 0.35;
    sun.position.set(Math.cos(ang) * 16, 6 + Math.sin(ang) * 12, Math.sin(ang) * 12);
    sun.intensity = 0.7 + (1 - ch / 6) * 0.8;
    hemi.intensity = 0.55 + (1 - ch / 6) * 0.45;

    /* wireframe becomes solid massing in chapter 1, then stays lit */
    let solid = 1, wire = 0.28;
    if (ch === 0) {
      solid = Math.max(0, Math.min(1, (sub - 0.3) / 0.45));
      wire = 0.95 - solid * 0.65;
      mark.position.y = 7.4 + (1 - sub) * 0.5;
    }
    solidMat.opacity = solid;
    body.visible = roof.visible = plinth.visible = solid > 0.01;
    wireMat.opacity = wire;
    edgeMat.opacity = 0.55 * solid;
    overMat.opacity = (0.8 - solid * 0.45) * (0.35 + solid * 0.65);
    models.visible = ch >= 2 && ch <= 3;
    stages.visible = ch === 4;

    /* service stages light in order */
    for (let i = 0; i < 7; i++) {
      const on = ch === 4 ? (i <= Math.floor(sub * 6.999) ? 1 : 0) : 0;
      stageMats[i].emissiveIntensity += (on * 1.6 - stageMats[i].emissiveIntensity) * 0.18;
      stageMats[i].opacity += ((ch === 4 ? 0.4 + on * 0.35 : 0.18) - stageMats[i].opacity) * 0.15;
    }

    /* rain and ventilation only in the climate chapter */
    const climate = ch === 3 ? 1 : 0;
    rainMat.opacity += (climate * 0.75 - rainMat.opacity) * 0.12;
    arrowMat.opacity += (climate * 0.85 - arrowMat.opacity) * 0.12;
    if (climate && rainMat.opacity > 0.02) {
      const p = rainGeo.attributes.position.array;
      for (let i = 0; i < RAIN_N; i++) {
        p[i * 3 + 1] -= 0.09 + (i % 5) * 0.012;
        p[i * 3] -= 0.02;
        if (p[i * 3 + 1] < 0) { p[i * 3 + 1] = 11 + (i % 3); p[i * 3] = (Math.random() - 0.5) * 26; }
      }
      rainGeo.attributes.position.needsUpdate = true;
      arrows.position.x = Math.sin(performance.now() / 1600) * 0.35;
    }
  }

  function projectCallouts() {
    const w = pin.clientWidth || window.innerWidth;
    const h = pin.clientHeight || window.innerHeight;
    callouts.forEach(el => {
      const chEl = el.closest('[data-chapter]');
      const chIdx = chEl ? parseInt(chEl.getAttribute('data-chapter'), 10) : -1;
      let show = chIdx === activeChapter;
      if (el.classList.contains('cine-proj')) {
        const n = parseInt(el.getAttribute('data-pt').slice(1), 10);
        show = show && n === activeProject;
      }
      if (!show) { el.classList.remove('on'); return; }
      const p = PTS[el.getAttribute('data-pt')];
      if (!p) { el.classList.remove('on'); return; }
      const v = new THREE.Vector3(p[0], p[1], p[2]).project(camera);
      if (v.z < -1 || v.z > 1) { el.classList.remove('on'); return; }
      el.style.left = ((v.x * 0.5 + 0.5) * w).toFixed(1) + 'px';
      el.style.top = ((-v.y * 0.5 + 0.5) * h).toFixed(1) + 'px';
      el.classList.add('on');
    });
  }

  function draw() {
    /* damped camera along the curve */
    targetPos.copy(camCurve.getPointAt(Math.min(1, Math.max(0, overall))));
    targetLook.copy(lookCurve.getPointAt(Math.min(1, Math.max(0, overall))));
    targetPos.x += pointerX * 0.9;
    targetPos.y += pointerY * 0.45;
    const ease = 0.085;
    curPos.lerp(targetPos, ease);
    curLook.lerp(targetLook, ease);
    camera.position.copy(curPos);
    camera.lookAt(curLook);
    updateScene();
    renderer.render(scene, camera);
    projectCallouts();
    const moving = curPos.distanceToSquared(targetPos) > 1e-5 || curLook.distanceToSquared(targetLook) > 1e-5
      || rainMat.opacity > 0.02 || rainMat.opacity < 0.01 && activeChapter === 3
      || stageMats.some(m => Math.abs(m.emissiveIntensity - (activeChapter === 4 ? 1.6 : 0)) > 0.02);
    return dirty || moving || (activeChapter === 3 && rainMat.opacity > 0.001);
  }

  function loop() {
    rafId = 0;
    if (document.hidden || readMotion()) return;
    dirty = false;
    const more = draw();
    if (more || pointerX !== px || pointerY !== py) {
      px = pointerX; py = pointerY;
      schedule();
    } else {
      px = pointerX; py = pointerY;
    }
  }
  function schedule() {
    if (rafId || document.hidden || readMotion()) return;
    rafId = requestAnimationFrame(loop);
  }

  /* events */
  window.addEventListener('scroll', () => { measure(); schedule(); }, { passive: true });
  window.addEventListener('resize', () => { resize(); measure(); schedule() }, { passive: true });
  window.addEventListener('pointermove', e => {
    if (readMotion() || !window.matchMedia('(pointer:fine)').matches) return;
    pointerX = (e.clientX / window.innerWidth - 0.5) * 1.2;
    pointerY = (e.clientY / window.innerHeight - 0.5) * 0.8;
    schedule();
  }, { passive: true });
  document.addEventListener('visibilitychange', () => {
    if (document.hidden) { if (rafId) cancelAnimationFrame(rafId); rafId = 0; }
    else { measure(); schedule(); }
  });
  if (window.ResizeObserver) {
    new ResizeObserver(() => { resize(); schedule(); }).observe(pin);
  }
  if (window.MutationObserver) {
    new MutationObserver(() => { resize(); schedule(); themeUpdate(); })
      .observe(root, { attributes: true, attributeFilter: ['data-theme', 'class'] });
  }
  const lbBtn = document.getElementById('lbBtn');
  if (lbBtn) lbBtn.addEventListener('click', () => {
    renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, root.classList.contains('lb') ? 1 : 2));
    schedule();
  });

  canvas.addEventListener('webglcontextlost', e => { e.preventDefault(); fallback(); }, false);
  canvas.addEventListener('webglcontextrestored', () => {
    try { location.reload(); } catch (e) { /* keep the static chapters */ }
  }, false);

  /* reduced motion can switch on while the page is open */
  if (window.matchMedia) {
    const mq = window.matchMedia('(prefers-reduced-motion: reduce)');
    const onChange = () => { if (mq.matches) { fallback(); } };
    if (mq.addEventListener) mq.addEventListener('change', onChange);
  }

  /* the scene starts after first contentful paint, never before it */
  const start = () => {
    root.classList.add('has3d');
    resize();
    measure();
    schedule();
  };
  if (document.readyState === 'complete') {
    requestAnimationFrame(() => setTimeout(start, 0));
  } else {
    window.addEventListener('load', () => requestAnimationFrame(() => setTimeout(start, 0)), { once: true });
  }
}

/* chapter navigation and progress work with or without the 3D scene */
(function chapterNav() {
  const cine = document.getElementById('cine');
  if (!cine) return;
  const chapters = Array.from(cine.querySelectorAll('[data-chapter]'));
  const btns = Array.from(cine.querySelectorAll('[data-go]'));
  const pos = document.getElementById('cinePos');
  let last = -1, tick = false;
  function frame() {
    tick = false;
    const mid = window.innerHeight * 0.5;
    let cur = 0;
    chapters.forEach((c, i) => { const r = c.getBoundingClientRect(); if (r.top <= mid) cur = i; });
    if (cur !== last) {
      last = cur;
      chapters.forEach((c, i) => c.classList.toggle('active', i === cur));
      btns.forEach(b => {
        const i = chapters.findIndex(c => c.id === b.getAttribute('data-go'));
        if (i === cur) b.setAttribute('aria-current', 'true'); else b.removeAttribute('aria-current');
      });
      if (pos) pos.textContent = 'Chapter ' + (cur + 1) + ' of ' + chapters.length + ': ' + (chapters[cur].getAttribute('data-name') || '');
    }
  }
  function ask() { if (!tick) { tick = true; requestAnimationFrame(frame); } }
  window.addEventListener('scroll', ask, { passive: true });
  window.addEventListener('resize', ask, { passive: true });
  btns.forEach(b => b.addEventListener('click', () => {
    const target = document.getElementById(b.getAttribute('data-go'));
    if (!target) return;
    const soft = !(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches);
    target.scrollIntoView({ behavior: soft ? 'smooth' : 'auto', block: 'start' });
  }));
  frame();
})();
