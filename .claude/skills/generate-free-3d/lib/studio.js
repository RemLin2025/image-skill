// Studio helpers for photographic still renders. Scenes import from '/lib/studio.js'.
// The heavy lifting: image-based lighting, a long-lens camera, and renderStill(), which
// averages N jittered frames (sub-pixel camera jitter + area-light jitter) into one
// noise-free, anti-aliased frame with soft shadows, then tone-maps once at the end.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
export { THREE };

const rand = mulberry32(7); // deterministic: same scene → same image
function mulberry32(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export const random = rand;

const TONE = { neutral: THREE.NeutralToneMapping, agx: THREE.AgXToneMapping, aces: THREE.ACESFilmicToneMapping };

/** Renderer + scene with studio IBL. toneMapping: 'neutral' (true colours, products) | 'agx' (filmic, moody). */
export function createStudio({ toneMapping = 'neutral', exposure = 1, environmentIntensity = 0.8, background = '#e9e5df' } = {}) {
  const renderer = new THREE.WebGLRenderer({ antialias: false, preserveDrawingBuffer: true });
  if (!renderer.capabilities.isWebGL2) throw new Error('WebGL2 unavailable');
  renderer.setPixelRatio(devicePixelRatio);
  renderer.setSize(innerWidth, innerHeight);
  renderer.outputColorSpace = THREE.SRGBColorSpace;
  renderer.toneMapping = TONE[toneMapping];
  renderer.toneMappingExposure = exposure;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.type = THREE.PCFShadowMap; // softness comes from light jitter, not filtering
  document.body.appendChild(renderer.domElement);

  const scene = new THREE.Scene();
  scene.background = new THREE.Color(background);
  scene.environment = new THREE.PMREMGenerator(renderer).fromScene(new RoomEnvironment(), 0.04).texture;
  scene.environmentIntensity = environmentIntensity;
  return { THREE, renderer, scene };
}

/** PerspectiveCamera with a real focal length (35mm-equivalent). 70–100mm = product, 35–50mm = scenes. */
export function lensCamera(focalLength = 85) {
  const cam = new THREE.PerspectiveCamera(30, innerWidth / innerHeight, 0.05, 500);
  cam.setFocalLength(focalLength);
  return cam;
}

/** Aim the camera at `object`, from azimuth/elevation (degrees), so it fills `fill` of the frame height. */
export function frame(camera, object, { azimuth = -30, elevation = 20, fill = 0.62, lookOffsetY = 0 } = {}) {
  const box = new THREE.Box3().setFromObject(object);
  const size = box.getSize(new THREE.Vector3()), center = box.getCenter(new THREE.Vector3());
  center.y += lookOffsetY;
  const vfov = THREE.MathUtils.degToRad(camera.fov);
  const extent = Math.max(size.y, size.x / camera.aspect, size.z * 0.6);
  const dist = extent / fill / (2 * Math.tan(vfov / 2)) + size.z / 2;
  const az = THREE.MathUtils.degToRad(azimuth), el = THREE.MathUtils.degToRad(elevation);
  camera.position.set(center.x + dist * Math.cos(el) * Math.sin(az), center.y + dist * Math.sin(el), center.z + dist * Math.cos(el) * Math.cos(az));
  camera.lookAt(center);
  camera.updateMatrixWorld();
}

/**
 * Shadow-casting key light that behaves like a softbox of radius `size` once renderStill() jitters it.
 * Bigger size = softer shadow. Place it 30–60° to the side and 35–60° up.
 */
export function keyLight(scene, { azimuth = -45, elevation = 50, distance = 8, intensity = 2.5, color = '#fff6ec', size = 1.2, target = [0, 0, 0], shadowSpan = 4 } = {}) {
  const l = new THREE.DirectionalLight(color, intensity);
  const az = THREE.MathUtils.degToRad(azimuth), el = THREE.MathUtils.degToRad(elevation);
  l.position.set(distance * Math.cos(el) * Math.sin(az), distance * Math.sin(el), distance * Math.cos(el) * Math.cos(az)).add(new THREE.Vector3(...target));
  l.target.position.set(...target);
  l.castShadow = true;
  l.shadow.mapSize.set(2048, 2048);
  l.shadow.bias = -0.0004; l.shadow.normalBias = 0.02;
  Object.assign(l.shadow.camera, { left: -shadowSpan, right: shadowSpan, top: shadowSpan, bottom: -shadowSpan, near: 0.1, far: distance * 3 });
  l.userData.softbox = size;
  scene.add(l, l.target);
  return l;
}

/** Invisible floor that only shows shadows, so the object sits on the seamless background. */
export function shadowCatcher(scene, { y = 0, opacity = 0.35, size = 40 } = {}) {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(size, size), new THREE.ShadowMaterial({ opacity }));
  m.rotation.x = -Math.PI / 2; m.position.y = y; m.receiveShadow = true;
  scene.add(m);
  return m;
}

/** Dark, tight ambient-occlusion blob where an object touches the floor; without it things look like they float. */
export function contactShadow(scene, { radius = 1, x = 0, z = 0, y = 0.001, opacity = 0.55, scaleZ = 1 } = {}) {
  const c = document.createElement('canvas'); c.width = c.height = 256;
  const g = c.getContext('2d'), grd = g.createRadialGradient(128, 128, 0, 128, 128, 128);
  grd.addColorStop(0, 'rgba(0,0,0,1)'); grd.addColorStop(0.55, 'rgba(0,0,0,0.45)'); grd.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = grd; g.fillRect(0, 0, 256, 256);
  const m = new THREE.Mesh(new THREE.PlaneGeometry(radius * 2, radius * 2 * scaleZ),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, opacity, depthWrite: false, color: '#000' }));
  m.rotation.x = -Math.PI / 2; m.position.set(x, y, z); m.renderOrder = -1;
  scene.add(m);
  return m;
}

/** Seamless backdrop texture: soft radial falloff from `inner` (centre) to `outer` (edges). Assign to scene.background. */
export function gradientBackdrop(inner = '#f1ede7', outer = '#d9d3ca', center = [0.5, 0.42]) {
  const c = document.createElement('canvas'); c.width = c.height = 1024;
  const g = c.getContext('2d'), grd = g.createRadialGradient(center[0] * 1024, center[1] * 1024, 0, 512, 512, 760);
  grd.addColorStop(0, inner); grd.addColorStop(1, outer);
  g.fillStyle = grd; g.fillRect(0, 0, 1024, 1024);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace;
  return t;
}

/** Tileable value-noise DataTexture (NoColorSpace) for roughnessMap / bumpMap, so nothing is perfect CG plastic. */
export function noiseTexture({ size = 256, repeat = 4 } = {}) {
  const grid = 32, v = Array.from({ length: grid * grid }, rand), data = new Uint8Array(size * size * 4);
  const at = (x, y) => v[((y % grid + grid) % grid) * grid + ((x % grid + grid) % grid)];
  for (let y = 0; y < size; y++) for (let x = 0; x < size; x++) {
    const fx = x / size * grid, fy = y / size * grid, ix = Math.floor(fx), iy = Math.floor(fy);
    const sx = (fx - ix) ** 2 * (3 - 2 * (fx - ix)), sy = (fy - iy) ** 2 * (3 - 2 * (fy - iy));
    const n = THREE.MathUtils.lerp(THREE.MathUtils.lerp(at(ix, iy), at(ix + 1, iy), sx), THREE.MathUtils.lerp(at(ix, iy + 1), at(ix + 1, iy + 1), sx), sy);
    data.fill(Math.round(n * 255), (y * size + x) * 4, (y * size + x) * 4 + 3); data[(y * size + x) * 4 + 3] = 255;
  }
  const t = new THREE.DataTexture(data, size, size);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(repeat, repeat); t.colorSpace = THREE.NoColorSpace; t.needsUpdate = true;
  return t;
}

/**
 * Render the final still. Averages `frames` renders with sub-pixel camera jitter and softbox-jittered
 * shadow lights in linear HDR, then tone-maps once with a subtle vignette and film grain.
 * Sets window.RENDER_DONE when the canvas holds the final image.
 */
export async function renderStill(renderer, scene, camera, { frames = 64, vignette = 0.18, grain = 0.018 } = {}) {
  const size = renderer.getDrawingBufferSize(new THREE.Vector2()), W = size.x, H = size.y;
  const opts = { type: THREE.HalfFloatType, colorSpace: THREE.LinearSRGBColorSpace };
  const frameRT = new THREE.WebGLRenderTarget(W, H, { ...opts, samples: 4 }), accRT = new THREE.WebGLRenderTarget(W, H, opts);
  const quadCam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1), quadScene = new THREE.Scene();
  const addMat = new THREE.MeshBasicMaterial({ map: frameRT.texture, transparent: true, opacity: 1 / frames, blending: THREE.AdditiveBlending, depthTest: false, toneMapped: false });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), addMat); quadScene.add(quad);

  const lights = []; scene.traverse(o => o.isLight && o.castShadow && lights.push([o, o.position.clone()]));
  renderer.setRenderTarget(accRT); renderer.setClearColor(0x000000, 0); renderer.clear();
  for (let i = 0; i < frames; i++) {
    const jx = rand() - 0.5, jy = rand() - 0.5;
    camera.setViewOffset(W, H, jx, jy, W, H);
    for (const [l, p] of lights) { // jitter on a disk → area-light penumbra
      const r = (l.userData.softbox ?? 0.5) * Math.sqrt(rand()), a = rand() * Math.PI * 2;
      l.position.set(p.x + r * Math.cos(a), p.y + r * Math.sin(a) * 0.5, p.z + r * Math.sin(a));
    }
    renderer.setRenderTarget(frameRT); renderer.render(scene, camera);
    renderer.setRenderTarget(accRT); renderer.autoClear = false; renderer.render(quadScene, quadCam); renderer.autoClear = true;
    if (i % 8 === 7) await new Promise(r => setTimeout(r));
  }
  camera.clearViewOffset(); for (const [l, p] of lights) l.position.copy(p);

  quad.material = new THREE.ShaderMaterial({
    uniforms: { tMap: { value: accRT.texture }, vignette: { value: vignette }, grain: { value: grain } },
    vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0., 1.); }',
    fragmentShader: `uniform sampler2D tMap; uniform float vignette, grain; varying vec2 vUv;
      float h(vec2 p){ return fract(sin(dot(p, vec2(12.9898, 78.233))) * 43758.5453); }
      void main(){
        vec3 c = texture2D(tMap, vUv).rgb;
        c *= 1.0 - vignette * smoothstep(0.35, 1.0, length(vUv - 0.5) * 1.414);
        gl_FragColor = vec4(c, 1.0);
        #include <tonemapping_fragment>
        #include <colorspace_fragment>
        gl_FragColor.rgb += (h(gl_FragCoord.xy) - 0.5) * grain;
      }`,
    toneMapped: true, depthTest: false,
  });
  renderer.setRenderTarget(null); renderer.render(quadScene, quadCam);
  console.log(`renderStill: ${frames} frames, ${W}x${H}, ${renderer.getContext().getParameter(renderer.getContext().VERSION)}`);
  window.RENDER_DONE = true;
}
