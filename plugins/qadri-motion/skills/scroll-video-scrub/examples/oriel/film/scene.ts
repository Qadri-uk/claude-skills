// Oriel films: one procedural world, every state a pure function of (film, f).
import * as THREE from 'three';
import { EffectComposer } from 'three/examples/jsm/postprocessing/EffectComposer.js';
import { RenderPass } from 'three/examples/jsm/postprocessing/RenderPass.js';
import { UnrealBloomPass } from 'three/examples/jsm/postprocessing/UnrealBloomPass.js';
import { OutputPass } from 'three/examples/jsm/postprocessing/OutputPass.js';

// ---------- noise ----------
function hash2(x: number, y: number) {
  const s = Math.sin(x * 127.1 + y * 311.7) * 43758.5453;
  return s - Math.floor(s);
}
function grad(ix: number, iy: number, x: number, y: number) {
  const a = hash2(ix, iy) * Math.PI * 2;
  return Math.cos(a) * (x - ix) + Math.sin(a) * (y - iy);
}
const fade = (t: number) => t * t * t * (t * (t * 6 - 15) + 10);
function noise(x: number, y: number) {
  const x0 = Math.floor(x), y0 = Math.floor(y);
  const sx = fade(x - x0), sy = fade(y - y0);
  const n0 = grad(x0, y0, x, y) + (grad(x0 + 1, y0, x, y) - grad(x0, y0, x, y)) * sx;
  const n1 = grad(x0, y0 + 1, x, y) + (grad(x0 + 1, y0 + 1, x, y) - grad(x0, y0 + 1, x, y)) * sx;
  return (n0 + (n1 - n0) * sy) * 1.4; // ~[-1,1]
}
const smooth = (a: number, b: number, x: number) => {
  const t = Math.min(1, Math.max(0, (x - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
const mix = (a: number, b: number, t: number) => a + (b - a) * t;

// Dunes: domain-warped ridges elongated across the wind, plus mid ridges and ripples.
const PLATEAU = 26;
function dune(x: number, z: number) {
  const wx = x + 180 * noise(x / 1400, z / 1400);
  const wz = z + 180 * noise(x / 1400 + 7, z / 1400 + 3);
  const ridge = (u: number, v: number) => {
    const n = noise(u, v);
    return Math.pow(1 - Math.abs(n), 2.2);
  };
  let h = 70 * ridge(wx / 1100, wz / 520) - 30;
  h += 18 * ridge(wx / 300 + 3, wz / 170 + 1);
  h += 2.5 * noise(x / 45, z / 45);
  const r = Math.hypot(x, z);
  return mix(PLATEAU, h, smooth(70, 190, r)) + (r < 70 ? 0 : 0);
}

// ---------- sky ----------
const skyVert = /* glsl */ `
varying vec3 vDir;
void main() {
  vDir = normalize((modelMatrix * vec4(position, 1.0)).xyz - cameraPosition);
  gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(position, 1.0);
  gl_Position.z = gl_Position.w; // far plane
}`;
const skyFrag = /* glsl */ `
uniform vec3 uSun; uniform float uNight; uniform float uMilky; uniform vec3 uFog;
varying vec3 vDir;
float h3(vec3 p){ p = fract(p*0.3183099+.1); p*=17.0; return fract(p.x*p.y*p.z*(p.x+p.y+p.z)); }
float n3(vec3 x){ vec3 i=floor(x), f=fract(x); f=f*f*(3.-2.*f);
  return mix(mix(mix(h3(i),h3(i+vec3(1,0,0)),f.x),mix(h3(i+vec3(0,1,0)),h3(i+vec3(1,1,0)),f.x),f.y),
             mix(mix(h3(i+vec3(0,0,1)),h3(i+vec3(1,0,1)),f.x),mix(h3(i+vec3(0,1,1)),h3(i+vec3(1,1,1)),f.x),f.y),f.z); }
float fbm(vec3 p){ float a=.5,s=0.; for(int i=0;i<5;i++){ s+=a*n3(p); p*=2.03; a*=.5; } return s; }
vec3 stars(vec3 d, float scale, float thresh){
  vec3 p = d*scale; vec3 c = floor(p); float h = h3(c);
  if (h < thresh) return vec3(0.);
  vec3 sp = c + vec3(h3(c+1.7), h3(c+3.1), h3(c+5.3));
  float dist = length(p - sp);
  float b = smoothstep(0.16, 0.0, dist) * pow((h-thresh)/(1.-thresh), 0.6);
  vec3 tint = mix(vec3(0.75,0.85,1.0), vec3(1.0,0.85,0.7), h3(c+9.1));
  return tint * b;
}
void main(){
  vec3 d = normalize(vDir);
  float e = d.y;
  vec3 s = normalize(uSun);
  float cosS = max(dot(d, s), 0.0);
  float az = max(dot(normalize(d.xz+1e-4), normalize(s.xz+1e-4)), 0.0);
  float sunUp = smoothstep(-0.12, 0.08, s.y);

  // golden hour
  vec3 gZen = vec3(0.16,0.28,0.55), gHor = vec3(0.92,0.50,0.27), gGlow = vec3(1.0,0.78,0.5);
  // blue hour
  vec3 bZen = vec3(0.035,0.06,0.16), bHor = vec3(0.30,0.27,0.45), bGlow = vec3(0.95,0.48,0.40);
  // night
  vec3 nZen = vec3(0.004,0.007,0.02), nHor = vec3(0.025,0.035,0.075);

  float t1 = smoothstep(0.0, 0.55, uNight), t2 = smoothstep(0.5, 1.0, uNight);
  vec3 zen = mix(mix(gZen,bZen,t1), nZen, t2);
  vec3 hor = mix(mix(gHor,bHor,t1), nHor, t2);
  vec3 glow = mix(gGlow, bGlow, t1) * (1.0 - t2);

  float hz = pow(1.0 - clamp(e, 0.0, 1.0), 5.0);
  vec3 col = mix(zen, hor, hz);
  col += glow * pow(az, 6.0) * pow(1.0 - clamp(e,0.,1.), 9.0) * 0.45;  // warm band under the sun
  col += gGlow * smoothstep(0.99985, 0.99995, cosS) * 2.2 * sunUp * (1.0-t1); // sun disk
  col += gGlow * pow(cosS, 60.0) * 0.18 * sunUp;                       // halo

  // night sky
  float above = smoothstep(-0.02, 0.12, e);
  float starVis = smoothstep(0.35, 1.0, uNight) * above;
  vec3 st = stars(d, 320.0, 0.945) + stars(d, 700.0, 0.97) * 0.7 + stars(d, 140.0, 0.98) * 2.4;
  col += st * starVis * (1.0 - hz*0.7);

  vec3 mwN = normalize(vec3(0.695, -0.521, -0.497));
  float band = dot(d, mwN);
  float core = exp(-pow(band / 0.12, 2.0));
  float dust = fbm(d * 7.0 + 3.0);
  float lanes = smoothstep(0.35, 0.75, fbm(d * 14.0 + 11.0));
  float bulge = pow(max(dot(d, normalize(vec3(-0.39, 0.31, -0.87))), 0.0), 8.0);
  float dark = 1.0 - 0.85*lanes*smoothstep(0.2, 0.9, core);
  vec3 mw = mix(vec3(0.30,0.36,0.58), vec3(0.95,0.78,0.58), bulge) * core * (0.15 + 0.6*dust*dust) * dark * 0.35;
  vec3 fine = stars(d, 1400.0, 0.80) * 0.55 + stars(d, 800.0, 0.88) * 0.8 + stars(d, 450.0, 0.93);
  mw += mix(vec3(0.7,0.78,1.0), vec3(1.0,0.86,0.7), bulge) * fine * smoothstep(0.05, 0.8, core) * dark;
  col += mw * uMilky * above;

  col = mix(col, uFog, pow(1.0 - clamp(abs(e) * 6.0, 0.0, 1.0), 2.0));
  if (e < 0.0) col = uFog;
  gl_FragColor = vec4(col, 1.0);
  #include <tonemapping_fragment>
  #include <colorspace_fragment>
}`;

export interface Film {
  setSize(w: number, h: number): void;
  render(film: 1 | 2, f: number): void;
  canvas: HTMLCanvasElement;
}

export function createFilm(): Film {
  const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: true });
  renderer.toneMapping = THREE.ACESFilmicToneMapping;
  renderer.toneMappingExposure = 0.85;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFSoftShadowMap;
  document.body.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  const fog = new THREE.FogExp2(0x000000, 0.00042);
  scene.fog = fog;
  const camera = new THREE.PerspectiveCamera(36, 16 / 9, 1, 20000);

  // sky
  const skyMat = new THREE.ShaderMaterial({
    vertexShader: skyVert, fragmentShader: skyFrag, side: THREE.BackSide, depthWrite: false, fog: false,
    uniforms: { uSun: { value: new THREE.Vector3() }, uNight: { value: 0 }, uMilky: { value: 0 }, uFog: { value: new THREE.Color() } },
  });
  const sky = new THREE.Mesh(new THREE.SphereGeometry(10000, 64, 32), skyMat);
  sky.renderOrder = -1;
  scene.add(sky);

  // terrain
  const SIZE = 6000, SEG = 600;
  const tg = new THREE.PlaneGeometry(SIZE, SIZE, SEG, SEG);
  tg.rotateX(-Math.PI / 2);
  const pos = tg.attributes.position as THREE.BufferAttribute;
  for (let i = 0; i < pos.count; i++) pos.setY(i, dune(pos.getX(i), pos.getZ(i)));
  tg.computeVertexNormals();
  const sand = new THREE.MeshStandardMaterial({ color: 0xc48a5c, roughness: 0.93, metalness: 0 });
  sand.onBeforeCompile = (sh) => {
    sh.vertexShader = sh.vertexShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWP;')
      .replace('#include <worldpos_vertex>', '#include <worldpos_vertex>\nvWP = (modelMatrix * vec4(transformed,1.0)).xyz;');
    sh.fragmentShader = sh.fragmentShader
      .replace('#include <common>', '#include <common>\nvarying vec3 vWP;')
      .replace('#include <normal_fragment_maps>', `#include <normal_fragment_maps>
        // wind ripples, fading with distance
        float rp = vWP.x*0.9 + vWP.z*0.35 + sin(vWP.z*0.11)*3.0;
        float fadeR = smoothstep(260.0, 30.0, length(vWP - cameraPosition));
        vec3 rippleN = vec3(cos(rp)*0.18*fadeR, 0.0, 0.0);
        normal = normalize(normal + (viewMatrix * vec4(rippleN,0.0)).xyz);`)
      .replace('#include <color_fragment>', `#include <color_fragment>
        float tone = sin(vWP.x*0.013+vWP.z*0.007)*0.5+0.5;
        diffuseColor.rgb *= mix(0.86, 1.06, tone);`);
  };
  const terrain = new THREE.Mesh(tg, sand);
  terrain.receiveShadow = true;
  terrain.castShadow = true;
  scene.add(terrain);
  // far apron so the terrain edge never shows against the sky
  const apron = new THREE.Mesh(new THREE.CircleGeometry(40000, 64).rotateX(-Math.PI / 2), sand);
  apron.position.y = -24;
  scene.add(apron);

  // rocks for scale near the house
  const rockGeo = new THREE.DodecahedronGeometry(1, 0);
  const rocks = new THREE.InstancedMesh(rockGeo, new THREE.MeshStandardMaterial({ color: 0x5a4436, roughness: 1, flatShading: true }), 260);
  const m = new THREE.Matrix4(), q = new THREE.Quaternion(), v = new THREE.Vector3(), sc = new THREE.Vector3();
  for (let i = 0; i < 260; i++) {
    const a = hash2(i, 1) * Math.PI * 2, r = 45 + Math.pow(hash2(i, 2), 0.7) * 260;
    const x = Math.cos(a) * r, z = Math.sin(a) * r;
    const s = 0.4 + Math.pow(hash2(i, 3), 3) * 3.2;
    q.setFromEuler(new THREE.Euler(hash2(i, 4) * 3, hash2(i, 5) * 3, hash2(i, 6) * 3));
    m.compose(v.set(x, dune(x, z) + s * 0.25, z), q, sc.set(s * 1.3, s * 0.7, s));
    rocks.setMatrixAt(i, m);
  }
  rocks.castShadow = rocks.receiveShadow = true;
  scene.add(rocks);

  // ---------- the house ----------
  const house = new THREE.Group();
  house.position.y = PLATEAU;
  scene.add(house);
  const stone = new THREE.MeshStandardMaterial({ color: 0x3a302a, roughness: 0.88 });
  const pale = new THREE.MeshStandardMaterial({ color: 0xd9d2c6, roughness: 0.55, metalness: 0.15 });
  const glass = new THREE.MeshStandardMaterial({ color: 0x1a1512, roughness: 0.15, metalness: 0.4, emissive: 0xffa75e, emissiveIntensity: 0 });
  const add = (g: THREE.BufferGeometry, mat: THREE.Material, y: number) => {
    const mesh = new THREE.Mesh(g, mat);
    mesh.position.y = y;
    mesh.castShadow = mesh.receiveShadow = true;
    house.add(mesh);
    return mesh;
  };
  add(new THREE.CylinderGeometry(38, 40, 2.4, 96), stone, -0.6);
  add(new THREE.CylinderGeometry(32, 32, 2.6, 128, 1, true), stone, 1.9);
  add(new THREE.CylinderGeometry(31.6, 31.6, 3.4, 128, 1, true), glass, 4.9);
  add(new THREE.CylinderGeometry(34, 34, 1.1, 128), pale, 7.15);
  // mullions
  const mull = new THREE.InstancedMesh(new THREE.BoxGeometry(0.35, 3.4, 0.5), stone, 96);
  for (let i = 0; i < 96; i++) {
    const a = (i / 96) * Math.PI * 2;
    m.compose(v.set(Math.cos(a) * 31.8, 4.9, Math.sin(a) * 31.8), q.setFromEuler(new THREE.Euler(0, -a, 0)), sc.set(1, 1, 1));
    mull.setMatrixAt(i, m);
  }
  house.add(mull);
  // drum and dome
  add(new THREE.CylinderGeometry(15, 15.5, 5, 96), pale, 10.2);
  const domeL = new THREE.Group(), domeR = new THREE.Group();
  const domeWrap = new THREE.Group();
  domeWrap.position.y = 12.7;
  domeWrap.rotation.y = -0.87;
  house.add(domeWrap);
  const halfGeo = (start: number) => new THREE.SphereGeometry(15, 64, 32, start, Math.PI * 0.94, 0, Math.PI / 2);
  for (const [g, start] of [[domeL, Math.PI * 0.03], [domeR, Math.PI * 1.03]] as const) {
    const d = new THREE.Mesh(halfGeo(start), pale);
    d.castShadow = d.receiveShadow = true;
    g.add(d);
    domeWrap.add(g);
  }
  // inner glow and the telescope pier, seen when the dome opens
  const inner = new THREE.Mesh(new THREE.SphereGeometry(14.6, 48, 24, 0, Math.PI * 2, 0, Math.PI / 2),
    new THREE.MeshBasicMaterial({ color: 0xff8a4a, side: THREE.BackSide }));
  inner.position.y = 12.7;
  house.add(inner);
  const scope = add(new THREE.CylinderGeometry(1.3, 1.6, 9, 24), new THREE.MeshStandardMaterial({ color: 0x222222, roughness: 0.4, metalness: 0.6 }), 18);
  scope.rotation.z = 0.55;
  scope.rotation.x = -0.35;
  // the astronomer's laser
  const laser = new THREE.Mesh(new THREE.CylinderGeometry(0.32, 0.32, 2400, 8, 1, true),
    new THREE.MeshBasicMaterial({ color: 0x7dff9a, transparent: true, opacity: 0, blending: THREE.AdditiveBlending, depthWrite: false, fog: false }));
  laser.geometry.translate(0, 1200, 0);
  laser.position.set(0, 20, 0);
  laser.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), new THREE.Vector3(-0.4, 0.6, -0.85).normalize());
  house.add(laser);

  // path lights
  const bollards = new THREE.InstancedMesh(new THREE.CylinderGeometry(0.22, 0.22, 0.9, 8), new THREE.MeshBasicMaterial({ color: 0xffb070 }), 44);
  const pathPts: THREE.Vector3[] = [];
  for (let i = 0; i < 44; i++) {
    const t = i / 43;
    const side = i % 2 ? 2.4 : -2.4;
    const px = mix(40, 210, t) + Math.sin(t * 4) * 18, pz = mix(18, 300, t);
    const ang = Math.atan2(300 - 18, 210 - 40);
    const x = px + Math.cos(ang + Math.PI / 2) * side, z = pz + Math.sin(ang + Math.PI / 2) * side;
    pathPts.push(new THREE.Vector3(x, dune(x, z) + 0.45, z));
    m.compose(pathPts[i], q.identity(), sc.set(1, 1, 1));
    bollards.setMatrixAt(i, m);
  }
  scene.add(bollards);
  const bollardMat = bollards.material as THREE.MeshBasicMaterial;

  // light
  const hemi = new THREE.HemisphereLight(0x8aa0d8, 0x6b4a33, 0.6);
  scene.add(hemi);
  const sun = new THREE.DirectionalLight(0xffb070, 3);
  sun.castShadow = true;
  sun.shadow.mapSize.set(4096, 4096);
  Object.assign(sun.shadow.camera, { left: -900, right: 900, top: 900, bottom: -900, near: 10, far: 6000 });
  sun.shadow.bias = -0.0004;
  sun.shadow.normalBias = 1.2;
  scene.add(sun, sun.target);
  const warm = new THREE.PointLight(0xff9a55, 0, 140, 1.6);
  warm.position.set(0, PLATEAU + 5, 0);
  scene.add(warm);

  // post
  const composer = new EffectComposer(renderer);
  composer.addPass(new RenderPass(scene, camera));
  const bloom = new UnrealBloomPass(new THREE.Vector2(1600, 900), 0.55, 0.7, 0.82);
  composer.addPass(bloom);
  composer.addPass(new OutputPass());

  // camera rigs: centripetal Catmull-Rom through key positions, eased look targets
  const curve = (pts: number[][]) => new THREE.CatmullRomCurve3(pts.map((p) => new THREE.Vector3(...p)), false, 'centripetal');
  const Y = PLATEAU;
  const rig1 = curve([[-300, 460, 1650], [-170, 280, 1050], [10, 120, 560], [70, Y + 34, 260], [84, Y + 15, 150]]);
  const rig2 = curve([[66, Y + 3.5, 78], [64, Y + 9, 88], [57, Y + 17, 100], [50, Y + 24, 112]]);
  const look = new THREE.Vector3(), la = new THREE.Vector3(), lb = new THREE.Vector3();

  const sunDir = new THREE.Vector3();
  const ease = (x: number) => mix(x, 0.5 - 0.5 * Math.cos(Math.PI * x), 0.6);
  const sky0 = new THREE.Color(), tmp = new THREE.Color();

  function setSun(elevDeg: number, azDeg: number) {
    const e = THREE.MathUtils.degToRad(elevDeg), a = THREE.MathUtils.degToRad(azDeg);
    sunDir.set(Math.sin(a) * Math.cos(e), Math.sin(e), -Math.cos(a) * Math.cos(e));
    skyMat.uniforms.uSun.value.copy(sunDir);
    sun.position.copy(sunDir).multiplyScalar(3000);
    sun.target.position.set(0, 0, 0);
  }

  return {
    canvas: renderer.domElement,
    setSize(w, h) {
      renderer.setPixelRatio(1);
      renderer.setSize(w, h);
      composer.setSize(w, h);
      bloom.resolution.set(w, h);
      camera.aspect = w / h;
      camera.updateProjectionMatrix();
    },
    render(film, f) {
      let night: number, lights: number, milky: number, open = 0, laserA = 0;
      if (film === 1) {
        setSun(mix(6, -5.5, f), 28);
        night = mix(0.0, 0.62, smooth(0.25, 1, f));
        lights = smooth(0.38, 0.85, f);
        milky = 0;
        const c = ease(f);
        rig1.getPointAt(c, camera.position);
        la.set(-60, 210, -1600);                // the horizon, under the sun
        lb.set(0, Y + 6, 0);                    // the house
        look.lerpVectors(la, lb, smooth(0.12, 0.92, c));
        camera.fov = mix(40, 30, smooth(0, 1, c));
      } else {
        setSun(-9, 28);
        night = mix(0.72, 1.0, smooth(0, 0.7, f));
        lights = 1;
        milky = smooth(0.05, 0.8, f);
        open = smooth(0.12, 0.6, f);
        laserA = smooth(0.62, 0.9, f);
        const c = ease(f);
        rig2.getPointAt(c, camera.position);
        la.set(0, Y + 12, 0);
        lb.set(-145, Y + 132, -325);
        look.lerpVectors(la, lb, smooth(0.45, 1.0, c));
        camera.fov = mix(34, 50, smooth(0.3, 1, c));
      }
      camera.lookAt(look);
      camera.updateProjectionMatrix();
      sky.position.copy(camera.position);

      skyMat.uniforms.uNight.value = night;
      skyMat.uniforms.uMilky.value = milky;
      const dayAmt = smooth(-5, 6, THREE.MathUtils.radToDeg(Math.asin(sunDir.y)));
      sun.intensity = 3.2 * dayAmt;
      sun.color.setRGB(1, mix(0.45, 0.72, dayAmt), mix(0.25, 0.48, dayAmt));
      hemi.intensity = mix(0.05, 0.75, 1 - smooth(0, 1, night));
      hemi.color.set(night > 0.5 ? 0x5a6aa8 : 0x8aa0d8);
      glass.emissiveIntensity = 2.6 * lights;
      bollardMat.color.setRGB(1, 0.69, 0.44).multiplyScalar(0.15 + 2.2 * lights);
      warm.intensity = 900 * lights;
      (inner.material as THREE.MeshBasicMaterial).color.setRGB(1, 0.54, 0.29).multiplyScalar(0.18 + 0.55 * lights);
      domeL.position.z = open * 7.5;
      domeR.position.z = -open * 7.5;
      domeL.rotation.x = -open * 0.12;
      domeR.rotation.x = open * 0.12;
      (laser.material as THREE.MeshBasicMaterial).opacity = 0.5 * laserA;

      // fog follows the horizon colour
      sky0.setRGB(1.0, 0.6, 0.36);
      tmp.setRGB(0.22, 0.2, 0.33);
      sky0.lerp(tmp, smooth(0, 0.55, night));
      tmp.setRGB(0.02, 0.028, 0.06);
      sky0.lerp(tmp, smooth(0.5, 1, night));
      fog.color.copy(sky0);
      skyMat.uniforms.uFog.value.copy(sky0);
      fog.density = mix(0.00042, 0.0006, night);

      composer.render();
    },
  };
}
