
// The agent character: the Abstraxn mark (triangle breaking into tiles) made soft and alive.
// window.render(t, {talk, look, mood}) draws one deterministic frame; ?w=&h=&bg= set the canvas.
import * as THREE from './three.module.min.js';
import { RoomEnvironment } from './RoomEnvironment.js';
import { RoundedBoxGeometry } from './RoundedBoxGeometry.js';

export function createMascot(canvas, cfg = {}) {
const W = cfg.w || 1080, H = cfg.h || 1080;
const BG = cfg.bg || 'transparent';

const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, preserveDrawingBuffer: true, alpha: BG === 'transparent' });
renderer.setPixelRatio(1);
renderer.setSize(W, H);
renderer.toneMapping = THREE.NeutralToneMapping;
renderer.toneMappingExposure = 0.92;
renderer.outputColorSpace = THREE.SRGBColorSpace;
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
if (BG !== 'transparent') renderer.setClearColor(BG); else renderer.setClearColor(0x000000, 0);

const scene = new THREE.Scene();
const pmrem = new THREE.PMREMGenerator(renderer);
scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
scene.environmentIntensity = 0.55;

const camera = new THREE.PerspectiveCamera(30, W / H, 0.1, 100);
camera.position.set(0, 0.1, 10.5);
camera.lookAt(-0.2, -0.3, 0);

const key = new THREE.DirectionalLight(0xffffff, 2.2);
key.position.set(3, 6, 5);
key.castShadow = true;
key.shadow.mapSize.set(2048, 2048);
key.shadow.radius = 8;
key.shadow.camera.left = -4; key.shadow.camera.right = 4; key.shadow.camera.top = 4; key.shadow.camera.bottom = -4;
scene.add(key);
scene.add(new THREE.HemisphereLight(0xffffff, 0xdfe7e2, 0.6));

// floor that only receives a soft shadow
const floor = new THREE.Mesh(new THREE.PlaneGeometry(20, 20), new THREE.ShadowMaterial({ opacity: 0.16 }));
floor.rotation.x = -Math.PI / 2;
floor.position.y = -1.75;
if (cfg.noFloor) floor.visible = false;
floor.receiveShadow = true;
scene.add(floor);

// ---- body: a rounded, inflated triangle (the mark's main facet) ----
function roundedTriangle(r) {
  // equilateral-ish triangle pointing up-right like the mark, corners rounded by r
  const P = [new THREE.Vector2(-1.55, -1.15), new THREE.Vector2(1.6, -1.25), new THREE.Vector2(0.55, 1.65)];
  const s = new THREE.Shape();
  for (let i = 0; i < 3; i++) {
    const a = P[(i + 2) % 3], b = P[i], c = P[(i + 1) % 3];
    const ba = a.clone().sub(b).normalize(), bc = c.clone().sub(b).normalize();
    const p1 = b.clone().add(ba.multiplyScalar(r)), p2 = b.clone().add(bc.multiplyScalar(r));
    if (i === 0) s.moveTo(p1.x, p1.y); else s.lineTo(p1.x, p1.y);
    s.quadraticCurveTo(b.x, b.y, p2.x, p2.y);
  }
  s.closePath();
  return s;
}
const bodyGeo = new THREE.ExtrudeGeometry(roundedTriangle(0.55), {
  depth: 0.55, bevelEnabled: true, bevelThickness: 0.42, bevelSize: 0.38, bevelSegments: 14, curveSegments: 28,
});
bodyGeo.center();
const green = new THREE.MeshPhysicalMaterial({ color: 0x2FBF7F, roughness: 0.5, clearcoat: 0.25, clearcoatRoughness: 0.4 });
const body = new THREE.Mesh(bodyGeo, green);
body.castShadow = true;

// lighter facet on the right, like the mark's #68F4B5 half
const facetGeo = new THREE.ExtrudeGeometry((() => { const s = new THREE.Shape(); s.moveTo(0.15, -0.2); s.lineTo(1.25, -1.0); s.lineTo(0.55, 1.25); s.closePath(); return s; })(),
  { depth: 0.02, bevelEnabled: true, bevelThickness: 0.02, bevelSize: 0.18, bevelSegments: 6 });
const facet = new THREE.Mesh(facetGeo, new THREE.MeshPhysicalMaterial({ color: 0x5DE8A6, roughness: 0.42, clearcoat: 0.3, transparent: true, opacity: 0.7 }));
facet.position.set(0.0, 0.05, 0.69);

// ---- eyes: dark rounded capsules that blink and look around ----
const eyeMat = new THREE.MeshPhysicalMaterial({ color: 0x101413, roughness: 0.18, clearcoat: 1 });
const eyeGeo = new THREE.CapsuleGeometry(0.11, 0.2, 8, 20);
const eyeL = new THREE.Mesh(eyeGeo, eyeMat), eyeR = new THREE.Mesh(eyeGeo, eyeMat);
const shine = new THREE.Mesh(new THREE.SphereGeometry(0.035, 12, 12), new THREE.MeshBasicMaterial({ color: 0xffffff }));
const shine2 = shine.clone();
eyeL.add(shine); eyeR.add(shine2); shine.position.set(0.04, 0.09, 0.1); shine2.position.set(0.04, 0.09, 0.1);

// ---- tiles: the mark's tiles trailing from the lower-left edge ----
const tileMat = new THREE.MeshPhysicalMaterial({ color: 0x2FBF7F, roughness: 0.5, clearcoat: 0.25 });
const tiles = [];
const tileSpots = [];
for (let row = 0; row < 4; row++) for (let k = 0; k < 5 - row; k++) tileSpots.push([row, k]);
tileSpots.forEach(([row, k], i) => {
  const s = 0.3 - row * 0.055;
  const m = new THREE.Mesh(new RoundedBoxGeometry(s, s, s, 3, s * 0.25), tileMat);
  m.castShadow = true;
  m.userData = { row, k, s, i };
  tiles.push(m);
});

const rig = new THREE.Group();
rig.add(body, facet, eyeL, eyeR, ...tiles);
scene.add(rig);

function placeTiles(t, talk) {
  tiles.forEach((m) => {
    const { row, k, i } = m.userData;
    // along the bottom-left edge, each row further out and smaller, like the mark
    const bx = -2.05 + k * 0.46 - row * 0.34, by = -1.42 - row * 0.4 - k * 0.1;
    const wob = Math.sin(t * 2.2 + i * 0.9) * 0.04 + talk * Math.sin(t * 18 + i) * 0.035;
    m.position.set(bx, by + wob, 0.55 - row * 0.05);
    m.rotation.set(0.3 + Math.sin(t + i) * 0.1, 0.4 + i * 0.2, 0.1 * Math.sin(t * 1.3 + i));
  });
}

// ---- deterministic frame ----
// opts: talk 0..1 (voice amplitude), look [-1..1, -1..1], blink 0..1, hop 0..1, scale
const render = (t, opts = {}) => {
  const talk = opts.talk || 0, look = opts.look || [0, 0];
  const breathe = Math.sin(t * 1.6) * 0.025;
  const squash = 1 + talk * 0.06 + (opts.hop || 0) * 0.12;
  rig.position.y = 0.1 + Math.sin(t * 1.1) * 0.06 + (opts.hop || 0) * 0.35;
  rig.rotation.y = -0.38 + look[0] * 0.25 + Math.sin(t * 0.7) * 0.04;
  rig.rotation.x = 0.06 - look[1] * 0.12;
  rig.rotation.z = Math.sin(t * 0.9) * 0.025;
  body.scale.set(1 / Math.sqrt(squash), squash + breathe, 1);
  facet.scale.copy(body.scale);
  const blink = opts.blink != null ? opts.blink : (((t % 3.7) < 0.12) ? 1 : 0);
  const ex = 0.32 + look[0] * 0.18, ey = 0.12 + look[1] * 0.1;
  eyeL.position.set(ex - 0.42, ey, 0.92); eyeR.position.set(ex + 0.12, ey + 0.02, 0.92);
  const lid = Math.max(0.08, 1 - blink);
  eyeL.scale.set(1, lid, 1); eyeR.scale.set(1, lid, 1);
  placeTiles(t, talk);
  rig.scale.setScalar(opts.scale || 1);
  renderer.render(scene, camera);
  return true;
};
render(0);
return { render };
}
