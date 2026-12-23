// Rubrique « Mes photos utilisées dans le monde », version 4A validée par Karl (28 nov. 2026) : « Une photographie qui voyage ». Le globe de nuit (v3), puis l'affiche claire de chaque photo,
// inspirée de la maquette « Cognac, une photographie qui voyage » : éclat de triangles aux couleurs de la photo.
// three.js : le globe (points de terre, arcs, semis des sites en ligne, lieux racontés).
// Motion : le mouvement de l'interface (entrées des textes, cascades, panneau de la fiche).
import './dialogue.js';
import * as THREE from 'three';
import { animate, stagger } from 'motion';
import { demarrer, M, css, $, $$, esc, pluriel, calme, tactile, lieuMedia, repereLieu, credit, lienNotice, son } from './coquille.js';
import { eclatSVG, jouerEclat, graineDe } from './eclat.js';
import { couleurs, titreAffiche, compteur, regardsTitre, regardHTML } from './affiche.js';

const D = window.MONDE;
const RAD = Math.PI / 180, ORBITE = 1.36;
const sec = (ms) => ms / 1000;

/* ---------- Géographie ---------- */
function vec(lat, lon, r = 1) {
  const p = lat * RAD, t = lon * RAD;
  return new THREE.Vector3(r * Math.cos(p) * Math.sin(t), r * Math.sin(p), r * Math.cos(p) * Math.cos(t));
}
const FRANCE = vec(46.6, 2.4).normalize();
const NORD = new THREE.Vector3(0, 1, 0).sub(FRANCE.clone().multiplyScalar(FRANCE.y)).normalize();
const EST = new THREE.Vector3().crossVectors(NORD, FRANCE).normalize();
// Lieu d'un média -> son pays : la table d'origine, complétée par la clé « villes » des données (mise à jour du 5 décembre 2026).
const PAYS = Object.assign({ 'Dallas, Texas': 'États-Unis', 'Vexin, Oise': 'France', 'Deux-Sèvres': 'France', 'La Rochelle': 'France' }, D.villes || {});
const pays = (u) => (u.lieu ? (PAYS[u.lieu.nom] || u.lieu.nom) : null);

const usages = [];
D.photos.forEach((p, ip) => p.usages.forEach((u) => usages.push({ u, p, ip })));
const enLigne = usages.filter((x) => !x.u.lieu);
// Sites en ligne (lieu non établi) : posés au sol (demande de Karl, 29 novembre 2026), semés irrégulièrement sur l'Atlantique,
// au large de la France, jamais sur une terre et sans former de cercle (demande de Karl, 5 décembre 2026 : plus d'« auréole »).
// Un média en ligne = un seul point, que ses parutions partagent ; sa place est tirée de son nom, donc la même à chaque visite.
const SOL = 1.004;
const mediasEnLigne = []; enLigne.forEach((x) => { if (!mediasEnLigne.includes(x.u.nom)) mediasEnLigne.push(x.u.nom); });
function hache(s, k) { let h = (2166136261 ^ Math.imul(k + 1, 2654435761)) >>> 0; for (const c of s) h = Math.imul(h ^ c.codePointAt(0), 16777619) >>> 0; h ^= h >>> 15; h = Math.imul(h, 2246822507) >>> 0; h ^= h >>> 13; return (h >>> 0) / 4294967296; }
function auLarge(dx, dy) { // décalage en degrés depuis la France (vers l'est, vers le nord) -> point au sol
  const r = Math.hypot(dx, dy) * RAD, psi = Math.atan2(dy, dx);
  return FRANCE.clone().multiplyScalar(Math.cos(r)).add(EST.clone().multiplyScalar(Math.sin(r) * Math.cos(psi))).add(NORD.clone().multiplyScalar(Math.sin(r) * Math.sin(psi)));
}
const placesEnLigne = (() => {
  const T = (D.geo && D.geo.terres) || [], terres = [], places = {}, prises = [];
  for (let i = 0; i + 1 < T.length; i += 2) { const v = vec(T[i], T[i + 1]); if (v.dot(FRANCE) > Math.cos(50 * RAD)) terres.push(v); }
  const loin = (v, liste, deg) => { const c = Math.cos(deg * RAD); return liste.every((w) => v.dot(w) < c); };
  mediasEnLigne.forEach((nom) => {
    let v = null;
    for (let j = 0; j < 80 && !v; j++) {
      // Secteur ouest (de l'ouest-nord-ouest au sud-ouest), entre 12° et 31° de la France ; densité égale sur la surface.
      const psi = (146 + 70 * hache(nom, 2 * j)) * RAD, r = 12 + 19 * Math.sqrt(hache(nom, 2 * j + 1));
      const w = auLarge(r * Math.cos(psi), r * Math.sin(psi));
      if (loin(w, terres, 2.2) && loin(w, prises, j < 50 ? 3.4 : 2.4)) v = w;
    }
    v = v || auLarge(-20, 0);
    prises.push(v); places[nom] = v.clone().multiplyScalar(SOL);
  });
  return places;
})();
// Étiquette « En ligne » de l'index : au milieu du semis.
const CENTRE_EN_LIGNE = Object.values(placesEnLigne).reduce((s, v) => s.add(v), new THREE.Vector3()).normalize().multiplyScalar(SOL);
enLigne.forEach((x) => { x.sat = placesEnLigne[x.u.nom]; });
usages.forEach((x) => {
  x.a = vec(x.p.origine.lat, x.p.origine.lon);
  x.b = x.sat || vec(x.u.lieu.lat, x.u.lieu.lon);
  if (x.u.raconte && x.u.raconte.lat != null) x.c = vec(x.u.raconte.lat, x.u.raconte.lon);
  x.groupe = pays(x.u) || 'En ligne';
});
const GROUPES = ['France'].concat((D.pays || ['Espagne', 'Lituanie', 'États-Unis', 'Brésil']).filter((n) => n !== 'France'), ['En ligne']);

/* ---------- Scène three.js ---------- */
let renderer, scene3, camera, globe, decor, etiquettes, etat, arcs = [], marques = {}, horloge = new THREE.Timer(), boucle = 0, ok3d = true;
const vise = { lat: 46.6, lon: 2.4, cx: 0, cy: 0, rpx: 200 }, cur = { lat: 20, lon: -40, cx: 0, cy: 0, rpx: 600 };
let glisse = null, respire = 0, ambiance = true, surbrillance = null;

function texturePoint(type) {
  const c = document.createElement('canvas'); c.width = c.height = 64; const g = c.getContext('2d');
  g.translate(32, 32);
  if (type === 'plein') { g.fillStyle = '#fff'; g.beginPath(); g.arc(0, 0, 20, 0, 7); g.fill(); }
  if (type === 'anneau') { g.strokeStyle = '#fff'; g.lineWidth = 7; g.beginPath(); g.arc(0, 0, 22, 0, 7); g.stroke(); }
  if (type === 'carre') { g.fillStyle = '#fff'; g.fillRect(-16, -16, 32, 32); }
  if (type === 'onde') { g.strokeStyle = '#fff'; g.lineWidth = 3; g.beginPath(); g.arc(0, 0, 28, 0, 7); g.stroke(); }
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; return t;
}

function arcCourbe(a, b, haut) {
  const da = a.clone().normalize(), db = b.clone().normalize(), ra = a.length(), rb = b.length();
  const angle = da.angleTo(db), pts = [];
  const bosse = haut != null ? haut : 0.04 + 0.32 * angle / Math.PI;
  for (let i = 0; i <= 48; i++) {
    const t = i / 48, s = Math.sin(angle) || 1;
    const d = angle < 1e-4 ? da.clone() : da.clone().multiplyScalar(Math.sin((1 - t) * angle) / s).add(db.clone().multiplyScalar(Math.sin(t * angle) / s));
    pts.push(d.normalize().multiplyScalar(ra + (rb - ra) * t + bosse * Math.sin(Math.PI * t) + 0.004));
  }
  return new THREE.CatmullRomCurve3(pts);
}

function construire3D() {
  decor = $('#decor');
  try {
    renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true, powerPreference: 'high-performance' });
  } catch (e) { ok3d = false; decor.classList.add('sans-3d'); return; }
  renderer.setPixelRatio(Math.min(devicePixelRatio, 2));
  decor.appendChild(renderer.domElement);
  etiquettes = document.createElement('div'); etiquettes.className = 'etiquettes'; decor.appendChild(etiquettes);
  scene3 = new THREE.Scene();
  camera = new THREE.PerspectiveCamera(30, 1, 0.1, 100);
  globe = new THREE.Group(); scene3.add(globe);

  // Corps du globe : il cache ce qui est derrière ; un liseré de lumière en dessine le bord.
  globe.add(new THREE.Mesh(new THREE.SphereGeometry(0.992, 64, 48), new THREE.MeshBasicMaterial({ color: 0x0d0d0e })));
  const bord = new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, side: THREE.BackSide, blending: THREE.AdditiveBlending,
    vertexShader: 'varying vec3 n; void main(){ n = normalize(normalMatrix*normal); gl_Position = projectionMatrix*modelViewMatrix*vec4(position,1.); }',
    fragmentShader: 'varying vec3 n; void main(){ float f = pow(clamp(1.0 + n.z, 0., 1.), 9.0); gl_FragColor = vec4(vec3(1.), f*0.45); }',
  });
  scene3.add(new THREE.Mesh(new THREE.SphereGeometry(1.025, 64, 48), bord));

  // Terres : un semis de points, plus pâles vers le bord.
  const T = D.geo.terres, pos = new Float32Array(T.length / 2 * 3);
  for (let i = 0; i < T.length; i += 2) { const v = vec(T[i], T[i + 1], 1.0); pos.set([v.x, v.y, v.z], i / 2 * 3); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  etat = { echelle: { value: 300 } };
  const terre = new THREE.Points(g, new THREE.ShaderMaterial({
    transparent: true, depthWrite: false, uniforms: { echelle: etat.echelle },
    vertexShader: 'uniform float echelle; varying float a; void main(){ vec4 mv = modelViewMatrix*vec4(position,1.); vec3 n = normalize(normalMatrix*position); a = smoothstep(0.0, 0.55, n.z); gl_PointSize = max(1.5, echelle*0.02/(-mv.z)); gl_Position = projectionMatrix*mv; }',
    fragmentShader: 'varying float a; void main(){ vec2 c = gl_PointCoord-.5; if(dot(c,c)>.25) discard; gl_FragColor = vec4(vec3(.86), .10 + .62*a); }',
  }));
  globe.add(terre);

  // (Le cercle pointillé des sites en ligne est retiré le 5 décembre 2026 : ils sont désormais semés au large.)

  const tex = { plein: texturePoint('plein'), anneau: texturePoint('anneau'), carre: texturePoint('carre'), onde: texturePoint('onde') };
  const sprite = (t, taille, op = 1) => { const s = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex[t], transparent: true, opacity: op, depthTest: true, depthWrite: false })); s.scale.setScalar(taille); return s; };
  const marque = (cle, v, type, taille) => {
    if (marques[cle]) return marques[cle];
    const m = { v: v.clone(), s: sprite(type, taille, 0.35), onde: sprite('onde', taille * 2.4, 0), allume: 0, t0: -9 };
    m.s.position.copy(v); m.onde.position.copy(v); globe.add(m.s); globe.add(m.onde); marques[cle] = m; return m;
  };
  usages.forEach((x) => {
    x.mo = marque('o:' + x.p.origine.nom, x.a, 'anneau', 0.042);
    x.mb = marque(x.sat ? 'sat:' + x.u.nom : 'm:' + x.u.lieu.nom, x.b, 'plein', 0.03);
    if (x.c) x.mc = marque('r:' + x.u.raconte.nom, x.c, 'carre', 0.028);
    // Téléphone : traits plus fins et plus lisses (le globe y est vu de près).
    const geo = new THREE.TubeGeometry(arcCourbe(x.a, x.b), 200, etroit.matches ? 0.0022 : 0.0036, 8, false);
    const mat = new THREE.MeshBasicMaterial({ color: 0xffffff, transparent: true, opacity: 0.85, depthWrite: false });
    const mesh = new THREE.Mesh(geo, mat); globe.add(mesh);
    const total = geo.index.count; geo.setDrawRange(0, 0);
    const arc = { x, mesh, geo, total, prog: 0, cible: 0, op: 0.85 };
    if (x.c) {
      const lg = new THREE.BufferGeometry().setFromPoints(arcCourbe(x.b, x.c, 0.12).getPoints(80));
      arc.raconte = new THREE.Line(lg, new THREE.LineDashedMaterial({ color: 0xffffff, transparent: true, opacity: 0, dashSize: 0.02, gapSize: 0.016 }));
      arc.raconte.computeLineDistances(); globe.add(arc.raconte);
    }
    x.arc = arc; arcs.push(arc);
  });

  new ResizeObserver(cadrer).observe(decor);
  // Glisser pour tourner le globe (souris, doigt) ; la molette reste au défilement.
  renderer.domElement.addEventListener('pointerdown', (e) => {
    if (etroit.matches) return; // téléphone : pas de glisser, la démonstration tourne seule
    if (demo) { arreterDemo(); surbrillance = null; lots.forEach((m) => { m.montre = true; }); } // ordinateur : la main reprend le globe
    glisse = { x: e.clientX, y: e.clientY, lat: vise.lat, lon: vise.lon, id: e.pointerId }; ambiance = false;
    renderer.domElement.setPointerCapture(e.pointerId);
  });
  renderer.domElement.addEventListener('pointermove', (e) => {
    if (!glisse) return;
    const k = 90 / Math.max(120, vise.rpx * 1.6);
    vise.lon = glisse.lon - (e.clientX - glisse.x) * k; vise.lat = Math.max(-60, Math.min(75, glisse.lat + (e.clientY - glisse.y) * k));
  });
  const lacher = () => { glisse = null; };
  renderer.domElement.addEventListener('pointerup', lacher); renderer.domElement.addEventListener('pointercancel', lacher);
}

/* Cadrage : où se tient le globe selon la vue et l'écran */
let vueCourante = 'index';
function cadrer() {
  if (!ok3d) return;
  const W = decor.clientWidth, H = decor.clientHeight;
  renderer.setSize(W, H, false); camera.aspect = W / H;
  const large = innerWidth >= 900, barre = $('.barre').offsetHeight;
  const sous = large ? 0 : Math.max(0, barre - decor.offsetTop); // téléphone : part du décor cachée par la barre
  if (!large) { vise.cx = W / 2; vise.cy = sous + (H - sous) / 2; vise.rpx = Math.min(W * 0.3, (H - sous) * 0.37); }
  else if (vueCourante === 'fiche') { const pan = $('.panneau') ? $('.panneau').offsetWidth + 48 : W * 0.42; vise.cx = (W - pan) / 2 + 12; vise.cy = barre + (H - barre) / 2; vise.rpx = Math.min(W - pan, H - barre) * 0.33; }
  else { const col = $('.colonne') ? $('.colonne').getBoundingClientRect().right : W * 0.42; vise.cx = col + (W - col) / 2; vise.cy = barre + (H - barre) / 2; vise.rpx = Math.min(W - col, H - barre) * 0.33; }
  if (vueCourante === 'fiche' || (!large && demo)) vise.rpx *= zoom;
  // la caméra reste hors du globe
  vise.rpx = Math.min(vise.rpx, 0.7 * (H / 2) / Math.tan(camera.fov * RAD / 2));
  etat.echelle.value = H;
  // Zone permise aux étiquettes : jamais sous la colonne de texte, jamais hors de l'écran.
  if (!large) zone = { x0: 6, x1: W - 6, y0: sous + 6, y1: H - 6 };
  else if (vueCourante === 'fiche') zone = { x0: 8, x1: ($('.panneau') ? $('.panneau').getBoundingClientRect().left : W * 0.58) - 18, y0: barre + 8, y1: H - 8 };
  else zone = { x0: ($('.colonne') ? $('.colonne').getBoundingClientRect().right : W * 0.42) + 18, x1: W - 8, y0: barre + 8, y1: H - 8 };
}
let zone = { x0: 0, x1: 99999, y0: 0, y1: 99999 };
function orienter(points) {
  // Le globe se tourne vers le lieu de prise de vue (premier point) et s'en approche (× 2 à × 3,2) :
  // on voit clairement où l'on est ; les lieux proches restent dans le cadre, les lointains en sortent.
  const s = points[0].clone().normalize();
  vise.lat = Math.asin(s.y) / RAD; vise.lon = Math.atan2(s.x, s.z) / RAD;
  const sol = points.filter((v) => v.length() < 1.1);
  const ecart = Math.max(0.05, ...sol.map((v) => (v.clone().normalize().angleTo(s) < 0.6 ? Math.sin(v.clone().normalize().angleTo(s)) : 0)));
  zoom = Math.max(2, Math.min(3.2, 0.8 / ecart)); cadrer();
}
let zoom = 1;

/* Boucle : le temps fait avancer le mouvement, jamais le nombre d'images (référentiel, § 1 et § 8) */
const amortir = (a, b, dt, tau) => a + (b - a) * (1 - Math.exp(-dt / tau));
function tour() {
  boucle = requestAnimationFrame(tour);
  horloge.update(); const dt = Math.min(0.1, horloge.getDelta()), t = horloge.getElapsed(), tau = calme.matches ? 0.0001 : 0.48;
  if (ambiance && !calme.matches && vueCourante === 'index') respire += dt;
  const lonAmb = vueCourante === 'index' && ambiance && !calme.matches ? Math.sin(respire * 2 * Math.PI / 24) * 14 : 0;
  // court chemin en longitude
  let dl = ((vise.lon + lonAmb - cur.lon) % 360 + 540) % 360 - 180;
  cur.lon += dl * (1 - Math.exp(-dt / (glisse ? 0.08 : tau)));
  cur.lat = amortir(cur.lat, vise.lat, dt, glisse ? 0.08 : tau);
  cur.cx = amortir(cur.cx, vise.cx, dt, tau); cur.cy = amortir(cur.cy, vise.cy, dt, tau); cur.rpx = amortir(cur.rpx, vise.rpx, dt, tau);
  globe.rotation.set(cur.lat * RAD, -cur.lon * RAD, 0, 'XYZ');
  const W = decor.clientWidth, H = decor.clientHeight, f = (H / 2) / Math.tan(camera.fov * RAD / 2);
  camera.position.set(0, 0, f / cur.rpx); camera.lookAt(0, 0, 0);
  camera.setViewOffset(W, H, W / 2 - cur.cx, H / 2 - cur.cy, W, H); camera.updateProjectionMatrix();
  arcs.forEach((a) => {
    a.prog = calme.matches ? a.cible : Math.min(a.cible, a.prog + dt / sec(M.deplacement + 350)) ; if (a.cible < a.prog) a.prog = a.cible;
    const e = 1 - Math.pow(1 - a.prog, 3);
    a.geo.setDrawRange(0, Math.floor(a.total * e / 6) * 6);
    const visee = surbrillance ? (surbrillance(a.x) ? 1 : 0.1) : 0.78;
    a.mesh.material.opacity = amortir(a.mesh.material.opacity, visee, dt, 0.18);
    if (a.raconte) a.raconte.material.opacity = amortir(a.raconte.material.opacity, a.prog >= 1 ? visee * 0.8 : 0, dt, 0.18);
    if (a.prog >= 1 && !a.arrive) { a.arrive = true; [a.x.mb, a.x.mc].forEach((m) => { if (m) { m.allume = 1; m.t0 = t; } }); }
    if (a.prog < 1) a.arrive = false;
  });
  Object.values(marques).forEach((m) => {
    const vis = m.allume ? 1 : 0.35;
    m.s.material.opacity = amortir(m.s.material.opacity, vis, dt, 0.2);
    const k = (t - m.t0) / sec(M.attention);
    m.onde.material.opacity = !calme.matches && k >= 0 && k < 1 ? 0.7 * (1 - k) * (1 - k) : 0;
    m.onde.scale.setScalar(m.s.scale.x * (1 + k * 2.6));
  });
  renderer.render(scene3, camera);
  placerEtiquettes(W, H);
}

/* Étiquettes HTML posées sur le globe (noms lisibles, police du site) */
let lots = [];
function poserEtiquettes(liste) {
  etiquettes.innerHTML = liste.map((l, i) => '<div class="etq etq--' + l.type + (l.classe ? ' ' + l.classe : '') + '" data-i="' + i + '"' + (l.couleur ? ' style="--c:' + l.couleur + '"' : '') + '><b>' + esc(l.nom) + '</b>' + (l.sous ? '<span>' + esc(l.sous) + '</span>' : '') + '</div>').join('');
  lots = liste.map((l, i) => ({ ...l, el: etiquettes.children[i] }));
}
const vtmp = new THREE.Vector3();
function placerEtiquettes(W, H) {
  // Téléphone, fiche : les étiquettes sont cachées (le trajet se lit sous le globe) ; rien à placer.
  if (!etiquettes.offsetWidth) { lots.forEach((l) => { l.el.style.opacity = 0; }); return; }
  const places = [];
  lots.forEach((l) => {
    vtmp.copy(l.v).applyEuler(globe.rotation);
    const derriere = vtmp.z < 0 && Math.hypot(vtmp.x, vtmp.y) < 1.02, face = l.v.length() > 1.1 ? !derriere : vtmp.z > 0.3;
    vtmp.project(camera);
    let x = (vtmp.x + 1) / 2 * W, y = (1 - vtmp.y) / 2 * H;
    if (!face || l.montre === false) { l.el.style.opacity = 0; return; }
    const w = l.el.offsetWidth, h = l.el.offsetHeight;
    // Deux places possibles (à droite du point, puis à gauche), poussées vers le bas en cas de chevauchement ;
    // on garde la première qui tient dans la zone, sinon on borne la position.
    const Z = zone, libre = (ax, ay) => !places.some((q) => ax < q.x + q.w + 6 && ax + w + 6 > q.x && ay < q.y + q.h + 2 && ay + h + 2 > q.y);
    let px = null, py = null;
    if (l.type === 'pays' && vueCourante === 'index') {
      // Index : un nom de pays loin de son point désignerait un autre pays. On essaie à droite puis à gauche du point, en poussant
      // vers le bas ou vers le haut ; on garde la place la plus proche, et on cache le nom s'il devait s'éloigner de plus d'une ligne.
      // (Au survol d'une photo de la liste, seuls ses pays sont nommés : chacun trouve alors sa place.)
      const heurt = (ax, ay) => places.find((q) => ax < q.x + q.w + 6 && ax + w + 6 > q.x && ay < q.y + q.h + 2 && ay + h + 2 > q.y);
      let mieux = null;
      for (const cx of [x + 12, x - w - 12]) {
        const bx = Math.max(Z.x0, Math.min(Z.x1 - w, cx));
        if (Math.abs(bx - cx) > 1) continue; // bornée par le bord : elle ne serait plus à côté de son point
        for (const sens of [1, -1]) {
          let by = y - h / 2;
          for (let n = 0; n < 6 && heurt(bx, by); n++) { const c = heurt(bx, by); by = sens > 0 ? c.y + c.h + 3 : c.y - h - 3; }
          const ecart = Math.abs(by + h / 2 - y);
          if (by >= Z.y0 && by + h <= Z.y1 && !heurt(bx, by) && (!mieux || ecart < mieux.ecart)) mieux = { bx, by, ecart };
        }
      }
      const pres = mieux && mieux.ecart <= h * 0.8;
      if (pres) { l.el.style.transform = 'translate(' + Math.round(mieux.bx) + 'px,' + Math.round(mieux.by) + 'px)'; places.push({ x: mieux.bx, y: mieux.by, w, h }); }
      l.el.style.opacity = pres ? 1 : 0;
      return;
    }
    for (const cx of [x + 12, x - w - 12]) {
      const bx = Math.max(Z.x0, Math.min(Z.x1 - w, cx));
      let by = Math.max(Z.y0, Math.min(Z.y1 - h, y - h / 2));
      for (let n = 0; n < 14 && !libre(bx, by); n++) { const c = places.find((q) => bx < q.x + q.w + 6 && bx + w + 6 > q.x && by < q.y + q.h + 2 && by + h + 2 > q.y); by = c.y + c.h + 3; }
      if (by + h <= Z.y1 && libre(bx, by)) { px = bx; py = by; break; }
    }
    if (px === null) {
      // Plus de place sous le point : on remonte au-dessus des étiquettes déjà posées.
      const bx = Math.max(Z.x0, Math.min(Z.x1 - w, x + 12)); let by = Math.max(Z.y0, Math.min(Z.y1 - h, y - h / 2));
      for (let n = 0; n < 14 && !libre(bx, by); n++) { const c = places.find((q) => bx < q.x + q.w + 6 && bx + w + 6 > q.x && by < q.y + q.h + 2 && by + h + 2 > q.y); by = c.y - h - 3; }
      px = bx; py = Math.max(Z.y0, by);
    }
    const tient = px >= Z.x0 - 0.5 && px + w <= Z.x1 + 0.5 && py >= Z.y0 - 0.5 && py + h <= Z.y1 + 0.5 && libre(px, py);
    l.el.style.transform = 'translate(' + Math.round(px) + 'px,' + Math.round(py) + 'px)';
    l.el.style.opacity = tient ? (l.attenue ? 0.38 : 1) : 0;
    if (tient) places.push({ x: px, y: py, w, h });
  });
}

/* ---------- Interface ---------- */
const parId = {}; D.photos.forEach((p) => { parId[p.id] = p; });
const nbPays = D.pays.length;
// Tête de l'index : « chiffres » (par défaut) ou « phrase », par data-tete sur #entree.
const TETE = (document.getElementById('entree') || { dataset: {} }).dataset.tete || 'chiffres';
let repere = null, posIndex = 0, posPour = null;

function signe(t) { return '<i class="sg sg--' + t + '" aria-hidden="true"></i>'; }
function destinations(p) {
  const l = []; p.usages.forEach((u) => { const n = pays(u) || 'en ligne'; if (!l.includes(n)) l.push(n); }); return l.join(', ');
}
// Compteurs : le décompte (CSS seul) ne se joue qu'au premier affichage de l'index ; la vraie valeur reste dans le texte.
let chiffresJoues = false;
function chiffre(v, mot, i) { return '<li style="--v:' + v + ';--i:' + i + '"><b aria-hidden="true"></b><span><span class="vh">' + v + ' </span>' + mot + '</span></li>'; }
function indexHTML() {
  const html = '<div class="colonne"><header class="tete">' +
    '<h1 tabindex="-1"><span class="ligne">Mes photos</span> <span class="ligne">utilisées</span> <span class="ligne">dans le monde</span></h1>' +
    (TETE === 'phrase'
      ? '<p class="phrase"><b>' + D.photos.length + '</b> photographies publiées sur Pexels, reprises <b>' + D.total + '</b> fois par <b>' + D.repertoire.length + '</b> médias, guides et entreprises, dans <b>' + nbPays + '</b> pays.</p>' +
        '<p class="chapo chapo--petit">Chaque arc part du lieu de la prise de vue et va jusqu’au média qui a choisi l’image.</p>'
      : '<p class="chapo">Des photographies publiées sur Pexels, reprises par des médias, des guides et des entreprises. Chaque arc part du lieu de la prise de vue et va jusqu’au média qui a choisi l’image.</p>' +
        '<ul class="chiffres' + (chiffresJoues ? '' : ' joue') + '" aria-label="En chiffres">' + chiffre(D.photos.length, 'photos', 0) + chiffre(D.total, 'reprises', 1) + chiffre(D.repertoire.length, 'médias', 2) + '</ul>') +
    '<p class="source">Retrouvées par recherche d’images · parutions vérifiées au ' + esc(D.date) + '.<span class="source-geste"> Faites tourner le globe à la souris.</span></p></header>' +
    '<h2 class="liste-titre">Les ' + D.photos.length + ' photos</h2><ol class="liste">' + D.photos.map((p) =>
      '<li><a class="vue" href="#monde/photo-' + p.id + '" data-cle="' + p.id + '"><img src="' + p.vignette + '" alt="" loading="lazy">' +
      '<span class="vue-texte"><span class="vue-nom">' + esc(p.libelle) + '</span><span class="vue-trajet">' + esc(p.origine.inconnu ? 'Lieu de prise non indiqué' : p.origine.nom) + ' → ' + esc(destinations(p)) + '</span></span>' +
      '<span class="vue-compte" aria-label="' + pluriel(p.usages.length, 'parution') + '">' + p.usages.map((u, k) => '<i style="background:' + p.palette[k % 4].c + '"></i>').join('') + '</span></a></li>').join('') + '</ol></div>';
  chiffresJoues = true;
  return html;
}
function phraseTrajet(p) {
  const n = p.usages.length, lieux = destinations(p).replace('en ligne', 'un site en ligne');
  return (p.origine.inconnu ? 'Le lieu de la prise de vue n’est pas indiqué.' : 'Prise de vue : ' + esc(p.origine.nom) + '.') + ' ' +
    (n > 1 ? 'Reprise ' + n + ' fois' : 'Reprise une fois') + ' : ' + esc(lieux) + '.';
}
function noticeHTML(u) {
  return '<article class="notice" id="' + u.id + '" data-usage="' + u.id + '">' +
    '<p class="notice-lieu"' + repereLieu(u) + '>' + signe(u.lieu ? 'plein' : 'couronne') + esc(lieuMedia(u)) + '</p>' +
    '<h2 class="notice-nom">' + esc(u.nom) + '</h2><p class="notice-support">' + esc(u.support) + '</p>' +
    '<p class="notice-texte">' + esc(u.texte) + '</p>' +
    (u.titre ? '<p class="notice-titre"><span lang="' + u.langue + '">« ' + esc(u.titre) + ' »</span>' + (u.date ? ' <span class="date">· ' + esc(u.date) + '</span>' : '') + '</p>' : '') +
    (u.raconte ? '<p class="notice-raconte">' + signe('carre') + 'Raconte : ' + esc(u.raconte.nom) + '</p>' : '') +
    lienNotice(u) + '</article>';
}
function ficheHTML(p) {
  const n = D.photos.length, i = D.photos.indexOf(p), prec = D.photos[(i - 1 + n) % n], suiv = D.photos[(i + 1) % n];
  return '<article class="panneau affiche" data-cle="' + p.id + '" style="' + couleurs(p) + '">' +
    '<nav class="retour" aria-label="Rubrique"><a href="#monde" class="tout"><span class="tout-grille" aria-hidden="true"><i></i><i></i><i></i><i></i></span><span class="tout-texte"><small>Retour</small>Toutes les photos</span></a>' +
    '<span class="pas"><a class="pas-lien pas-lien--prec" href="#monde/photo-' + prec.id + '" aria-label="Photo précédente : ' + esc(prec.libelle) + '"><span class="pas-tri" aria-hidden="true"></span><span class="pas-texte" aria-hidden="true"><small>Précédente</small>' + esc(prec.titre || prec.libelle) + '</span></a>' +
    '<span class="pas-compte" aria-label="Photo ' + (i + 1) + ' sur ' + n + '"><b>' + String(i + 1).padStart(2, '0') + '</b><span aria-hidden="true">/</span><small>' + n + '</small></span>' +
    '<a class="pas-lien pas-lien--suiv" href="#monde/photo-' + suiv.id + '" aria-label="Photo suivante : ' + esc(suiv.libelle) + '"><span class="pas-texte" aria-hidden="true"><small>Suivante</small>' + esc(suiv.titre || suiv.libelle) + '</span><span class="pas-tri" aria-hidden="true"></span></a></span>' +
    '<span class="pas-fil" aria-hidden="true">' + D.photos.map((q, k) => '<i' + (k === i ? ' class="ici"' : '') + '></i>').join('') + '</span></nav>' +
    '<header class="affiche-tete">' + eclatSVG(p.palette, graineDe(p.id), { reserve: [0.8, 0.22, 0.8] }) + titreAffiche(p) + compteur(p) + '</header>' +
    '<div class="affiche-corps"><figure class="photo"><img src="' + p.grande + '" alt="' + esc(p.libelle) + '" style="aspect-ratio:' + p.ratio + '">' +
    '<figcaption><span class="photo-nom">' + esc(p.libelle) + '</span><span class="credit">' + credit(p) + '</span><span class="trajet">' + phraseTrajet(p) + '</span></figcaption></figure>' +
    '<section class="regards" aria-label="' + regardsTitre(p) + '"><h2 class="regards-titre">' + regardsTitre(p) + '</h2>' +
    p.usages.map((u, k) => regardHTML(u, k, signe)).join('') + '</section></div>' +
    '<nav class="suite" aria-label="Autres photos"><a rel="prev" href="#monde/photo-' + prec.id + '"><small>← Photo précédente</small>' + esc(prec.libelle) + '</a>' +
    '<a rel="next" href="#monde/photo-' + suiv.id + '"><small>Photo suivante →</small>' + esc(suiv.libelle) + '</a></nav></article>';
}

const etroit = matchMedia('(max-width:899px)');
function etiquettesIndex() {
  const l = [];
  const parGroupe = {};
  usages.forEach((x) => { (parGroupe[x.groupe] = parGroupe[x.groupe] || []).push(x); });
  const pos = { France: vec(46.6, 2.4), Espagne: vec(40.2, -3.7), Lituanie: vec(55.2, 23.9), 'États-Unis': vec(32.78, -96.8), 'Brésil': vec(-14.2, -51.9) };
  // Clé « positions_pays » des données : [latitude, longitude] de l'étiquette de chaque pays. Les pays les plus repris sont placés d'abord.
  Object.keys(D.positions_pays || {}).forEach((g) => { const q = D.positions_pays[g]; pos[g] = vec(q[0], q[1]); });
  Object.keys(pos).filter((g) => parGroupe[g]).sort((a, b) => (b === 'France') - (a === 'France') || parGroupe[b].length - parGroupe[a].length)
    .forEach((g, k, tous) => { l.push({ type: 'pays', nom: g, sous: pluriel(parGroupe[g].length, 'parution'), v: pos[g], classe: tous.length > 8 && parGroupe[g].length < 2 ? 'etq--discret' : '' }); });
  if (parGroupe['En ligne']) l.push({ type: 'couronne', nom: 'En ligne', sous: pluriel(parGroupe['En ligne'].length, 'parution'), v: CENTRE_EN_LIGNE.clone() });
  usages.filter((x) => x.c).forEach((x) => l.push({ type: 'raconte', nom: x.u.raconte.nom, sous: 'raconté par ' + x.u.nom, v: x.c }));
  return l;
}
function etiquettesFiche(p) {
  const l = [{ type: 'origine', nom: p.origine.inconnu ? 'Prise en France' : p.origine.nom, sous: p.origine.inconnu ? 'lieu non indiqué' : 'prise de vue', v: vec(p.origine.lat, p.origine.lon) }];
  if (etroit.matches) {
    // Téléphone : le globe dit où l'on est (lieu de prise, puis pays d'arrivée, une fois chacun) ; les médias se lisent dans la fiche.
    const vus = [];
    usages.filter((x) => x.p === p).forEach((x) => {
      const nom = x.sat ? 'En ligne' : (pays(x.u) || x.u.lieu.nom);
      if (vus.includes(nom)) return; vus.push(nom);
      l.push({ type: x.sat ? 'couronne' : 'pays', nom, sous: '', v: x.b, couleur: p.palette[p.usages.indexOf(x.u) % 4].c });
    });
    return l;
  }
  // Un média repris plusieurs fois au même endroit (TBM06, huit articles) n'a qu'une étiquette, qui dit le nombre de ses parutions.
  const vus = {};
  usages.filter((x) => x.p === p).forEach((x) => {
    const ou = x.sat ? 'en ligne' : x.u.lieu.nom, cle = x.u.nom + '|' + ou;
    let e = vus[cle];
    if (e) { e.usages.push(x.u.id); e.sous = ou + ' · ' + pluriel(e.usages.length, 'parution'); }
    else { e = { type: x.sat ? 'couronne' : 'media', nom: x.u.nom, sous: ou, v: x.b, usage: x.u.id, usages: [x.u.id], couleur: p.palette[p.usages.indexOf(x.u) % 4].c }; vus[cle] = e; l.push(e); }
    if (x.c) l.push({ type: 'raconte', nom: x.u.raconte.nom, sous: 'lieu raconté', v: x.c, usage: x.u.id });
  });
  return l;
}

/* Téléphone, index : démonstration continue. Le globe va d'un lieu à l'autre (pays, sites en ligne,
   lieux racontés), s'en approche, n'allume que ses arcs et ne nomme que lui ; pas de glisser à faire. */
let demo = null;
function arreterDemo() { if (demo) { clearTimeout(demo.t); demo = null; } }
function lancerDemo() {
  arreterDemo();
  if (!ok3d || !etroit.matches || calme.matches) return;
  const etapes = lots.slice();
  if (!etapes.length) return;
  demo = { k: -1, t: 0 };
  const pas = () => {
    if (!demo || vueCourante !== 'index') { arreterDemo(); return; }
    demo.k = (demo.k + 1) % etapes.length;
    const l = etapes[demo.k];
    const v = l.v.clone().normalize();
    vise.lat = Math.max(-60, Math.min(75, Math.asin(v.y) / RAD)); vise.lon = Math.atan2(v.x, v.z) / RAD;
    ambiance = false;
    zoom = l.type === 'couronne' ? 1.4 : 1.7; cadrer();
    const dedans = l.type === 'couronne' ? (x) => !!x.sat : l.type === 'raconte' ? (x) => !!x.c && x.u.raconte.nom === l.nom : (x) => x.groupe === l.nom;
    surbrillance = dedans;
    lots.forEach((m) => { m.montre = m === l; });
    const t = horloge.getElapsed();
    usages.filter(dedans).forEach((x) => { const m = l.type === 'raconte' ? x.mc : x.mb; if (m) { m.allume = 1; m.t0 = t + 0.5; } });
    demo.t = setTimeout(pas, 3600);
  };
  demo.t = setTimeout(pas, 2400);
}
etroit.addEventListener('change', () => { if (vueCourante === 'index') { if (etroit.matches) lancerDemo(); else { arreterDemo(); zoom = 1; ambiance = true; surbrillance = null; lots.forEach((m) => { m.montre = true; }); cadrer(); } } });

/* Fiche : le voyage de la photo, en boucle. On reste sur le lieu de prise de vue, on recule pour voir
   le trajet, puis on s'approche du lieu de parution, d'aussi près ; et ainsi pour chaque parution. */
function lancerVoyage(p) {
  const ZP = etroit.matches ? 2.3 : 3.2; // téléphone : moins près, points et traits restent fins
  arreterDemo();
  if (!ok3d || calme.matches || lots.length < 2) return;
  const o = lots[0], dests = lots.slice(1).filter((l) => l.type !== 'raconte');
  if (!dests.length) return;
  const viser = (v, z) => { const n = v.clone().normalize(); vise.lat = Math.max(-60, Math.min(75, Math.asin(n.y) / RAD)); vise.lon = Math.atan2(n.x, n.z) / RAD; zoom = z; cadrer(); };
  const vers = (d) => (d.usages ? (x) => d.usages.includes(x.u.id) : d.usage ? (x) => x.u.id === d.usage : (x) => x.p === p && (x.sat ? 'En ligne' : (pays(x.u) || x.u.lieu.nom)) === d.nom);
  const avec = (d) => (m) => m === d || (m.type === 'raconte' && (d.usages ? d.usages.includes(m.usage) : !!d.usage && m.usage === d.usage));
  const etapes = [{ duree: 3600, f() { viser(o.v, ZP); surbrillance = null; lots.forEach((m) => { m.montre = m === o; }); } }];
  dests.forEach((d) => {
    const recul = { duree: 2300, f() {
      const a = o.v.clone().normalize(), b = d.v.clone().normalize(), demi = a.angleTo(b) / 2;
      viser(a.add(b), Math.max(1, Math.min(2.2, 0.7 / Math.max(0.05, Math.sin(demi)))));
      surbrillance = vers(d); const ok = avec(d); lots.forEach((m) => { m.montre = m === o || ok(m); });
    } };
    etapes.push(recul, { duree: 3600, f() {
      viser(d.v, ZP);
      surbrillance = vers(d); const ok = avec(d); lots.forEach((m) => { m.montre = ok(m); });
      const t = horloge.getElapsed();
      usages.filter(vers(d)).forEach((x) => { [x.mb, x.mc].forEach((m) => { if (m) { m.allume = 1; m.t0 = t + 0.6; } }); });
    } }, recul);
  });
  demo = { k: 0, t: 0 };
  const pas = () => {
    if (!demo || vueCourante !== 'fiche') { arreterDemo(); return; }
    const e = etapes[demo.k % etapes.length]; demo.k++;
    e.f(); demo.t = setTimeout(pas, e.duree);
  };
  pas();
}

function montrerArcs(filtre, cascade) {
  // Cascade par groupe de destination (6 groupes au plus) : pas de 80 ms, total ≤ 600 ms (référentiel, § 5).
  arcs.forEach((a) => {
    const on = filtre(a.x);
    if (!on) { a.cible = 0; a.prog = 0; return; }
    if (!cascade || calme.matches) { a.cible = 1; if (calme.matches) a.prog = 1; return; }
    a.cible = 0; a.prog = 0;
    const g = GROUPES.indexOf(a.x.groupe);
    setTimeout(() => { a.cible = 1; }, cascade.delai + Math.min(7, Math.max(0, g)) * 80);
  });
}

let ctxG, sequenceEnCours = null;
const vue = {
  preparer(ctx) { ctxG = ctx; construire3D(); if (ok3d && !boucle) { horloge.update(); tour(); } },
  afficher(r, ctx, o) {
    const scene = ctx.scene, monde = ctx.monde, p = r.photo && parId[r.photo];
    if (!boucle && ok3d) { horloge.update(); tour(); }
    surbrillance = null; arreterDemo();
    if (p) {
      if (scene.dataset.vue === 'index') posIndex = monde.scrollTop;
      vueCourante = 'fiche'; scene.dataset.vue = 'fiche'; scene.innerHTML = ficheHTML(p); repere = p.id;
      monde.scrollTop = 0; $('h1', scene).focus({ preventScroll: true });
      if (ok3d) {
        cadrer(); ambiance = false;
        orienter([p.usages.length ? vec(p.origine.lat, p.origine.lon) : FRANCE].concat(usages.filter((x) => x.p === p).map((x) => x.c || x.b)));
        poserEtiquettes(etiquettesFiche(p));
        arcs.forEach((a) => { a.mesh.material.color.set(a.x.p === p ? p.palette[p.usages.indexOf(a.x.u) % 4].c : '#ffffff'); });
        montrerArcs((x) => x.p === p, { delai: o.premier ? 120 : 200 });
        lancerVoyage(p);
        if (o.premier) { cur.cx = vise.cx; cur.cy = vise.cy; cur.rpx = vise.rpx * 1.4; }
      }
      if (!calme.matches) {
        // L'affiche glisse depuis la droite (450 ms, « aller ») ; l'éclat arrive du côté du globe ; puis le titre.
        animate($('.panneau', scene), { transform: ['translateX(64px)', 'translateX(0)'], opacity: [0, 1] }, { duration: sec(M.deplacement), ease: M.aller });
        jouerEclat($('.affiche-tete', scene), 'gauche');
        animate($$('.titre-affiche .initiale, .titre-affiche .reste, .titre-affiche .sous, .compteur', scene), { opacity: [0, 1], transform: ['translateY(24px)', 'translateY(0)'] }, { duration: sec(M.entree), ease: M.sortie, delay: stagger(sec(M.pas), { startDelay: 0.32 }) });
      }
      ctx.annoncer(p.libelle + ', ' + pluriel(p.usages.length, 'parution'));
      son('grave');
      return;
    }
    zoom = 1;
    vueCourante = 'index'; scene.dataset.vue = 'index'; scene.innerHTML = indexHTML();
    if (ok3d) {
      cadrer(); ambiance = true; vise.lat = 38; vise.lon = 2.4;
      poserEtiquettes(etiquettesIndex());
      arcs.forEach((a) => { a.mesh.material.color.set('#ffffff'); });
      montrerArcs(() => true, o.premier ? null : { delai: 0 });
      if (o.premier) { cur.cx = vise.cx; cur.cy = vise.cy; cur.rpx = vise.rpx; cur.lat = vise.lat; cur.lon = vise.lon; }
      lancerDemo();
    }
    const cible = repere && scene.querySelector('[data-cle="' + repere + '"]');
    if (cible) { if (posPour === repere) monde.scrollTop = posIndex; else cible.scrollIntoView({ block: 'center' }); cible.focus({ preventScroll: true }); }
    else { monde.scrollTop = 0; $('h1', scene).focus({ preventScroll: true }); }
  },
  ouverture(ctx) {
    // Ouverture : la photographie du bouton se referme en un point sur Villandry, là où elle a été prise ;
    // de là partent les arcs vers les médias. Le globe arrive de près, en 0,5 s d'amortissement (τ du référentiel).
    if (!ok3d) return null;
    const scene = ctx.scene;
    let voile = $('#iris');
    if (!voile) { voile = document.createElement('div'); voile.id = 'iris'; voile.setAttribute('aria-hidden', 'true'); ctx.monde.insertBefore(voile, $('.barre')); }
    voile.hidden = false; ctx.voile.hidden = true;
    const villandry = vec(47.34, 0.514), W = () => decor.clientWidth, H = () => decor.clientHeight;
    cur.rpx = vise.rpx * 3.4; cur.lat = 47; cur.lon = -24; cur.cx = vise.cx; cur.cy = vise.cy;
    arcs.forEach((a) => { a.cible = 0; a.prog = 0; });
    Object.values(marques).forEach((m) => { m.allume = 0; });
    const textes = $$('.tete .ligne, .tete .chapo, .tete .phrase, .tete .chiffres, .tete .source, .liste-titre, .liste', scene);
    textes.forEach((e) => { e.style.opacity = '0'; });
    let t0 = performance.now(), fini = false, raf = 0, resoudre;
    const DUREE = 800;
    const pas = () => {
      const k = Math.min(1, (performance.now() - t0) / DUREE), e = k < 0.5 ? 4 * k * k * k : 1 - Math.pow(-2 * k + 2, 3) / 2; // proche de « aller »
      const v = villandry.clone().applyEuler(globe.rotation).project(camera);
      const x = (v.x + 1) / 2 * W(), y = (1 - v.y) / 2 * H(), rmax = Math.hypot(innerWidth, innerHeight);
      voile.style.clipPath = 'circle(' + (rmax * (1 - e) + 5 * e).toFixed(1) + 'px at ' + x.toFixed(1) + 'px ' + y.toFixed(1) + 'px)';
      if (k < 1) raf = requestAnimationFrame(pas);
      else { voile.hidden = true; voile.style.clipPath = ''; son('ping'); }
    };
    raf = requestAnimationFrame(pas);
    const minuteurs = [
      setTimeout(() => montrerArcs(() => true, { delai: 0 }), 620),
      setTimeout(() => {
        animate(textes, { opacity: [0, 1], transform: ['translateY(24px)', 'translateY(0)'] }, { duration: sec(M.entree), ease: M.sortie, delay: stagger(sec(M.pas)) });
      }, 900),
      setTimeout(() => { fini = true; resoudre(); }, 2200),
    ];
    return {
      fin: new Promise((r) => { resoudre = r; }),
      couper() {
        if (fini) return; fini = true; cancelAnimationFrame(raf); minuteurs.forEach(clearTimeout);
        voile.hidden = true; voile.style.clipPath = '';
        textes.forEach((e) => { e.getAnimations().forEach((a) => a.cancel()); e.style.opacity = ''; e.style.transform = ''; });
        arcs.forEach((a) => { a.cible = 1; a.prog = 1; });
        cur.rpx = vise.rpx; cur.lat = vise.lat; cur.lon = vise.lon; resoudre();
      },
    };
  },
  fermer() { arreterDemo(); cancelAnimationFrame(boucle); boucle = 0; repere = null; posPour = null; posIndex = 0; },
  touche(e, ctx) {
    if (ctx.scene.dataset.vue !== 'fiche') return;
    if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
      const a = ctx.scene.querySelector(e.key === 'ArrowLeft' ? 'a[rel=prev]' : 'a[rel=next]');
      if (a) { e.preventDefault(); location.hash = a.getAttribute('href'); }
    }
  },
};

const ctx = demarrer(vue);

// Survol ou focus : l'index allume les arcs de la photo ; la fiche, l'arc de la parution.
const scene = $('#scene');
function eclairer(e) {
  const v = e.target.closest && e.target.closest('.vue[data-cle], .notice[data-usage]');
  if (!v) { if (e.type === 'mouseout' || e.type === 'focusout') { surbrillance = null; const index = scene.dataset.vue === 'index' && !etroit.matches; lots.forEach((l) => { l.attenue = false; if (index) l.montre = true; }); } return; }
  if (v.dataset.cle && scene.dataset.vue === 'index') {
    const p = parId[v.dataset.cle];
    if (e.type === 'mouseover' || e.type === 'focusin') {
      surbrillance = (x) => x.p === p;
      if (!etroit.matches) { // les étiquettes ne nomment plus que les destinations de cette photo
        const noms = p.usages.map((u) => pays(u) || 'En ligne');
        lots.forEach((l) => { l.montre = l.type === 'raconte' ? p.usages.some((u) => u.raconte && u.raconte.nom === l.nom) : noms.includes(l.nom); });
      }
    }
  }
  if (v.dataset.usage) {
    const id = v.dataset.usage;
    if (e.type === 'mouseover' || e.type === 'focusin') { surbrillance = (x) => x.u.id === id; lots.forEach((l) => { l.attenue = l.usages ? !l.usages.includes(id) : (l.usage && l.usage !== id); }); }
  }
}
['mouseover', 'focusin', 'mouseout', 'focusout'].forEach((t) => scene.addEventListener(t, eclairer));
scene.addEventListener('click', (e) => {
  const l = e.target.closest('a.vue[data-cle]');
  if (l && scene.dataset.vue === 'index') { posIndex = ctx.monde.scrollTop; posPour = l.dataset.cle; }
});
