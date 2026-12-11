/**
 * 物候立体 · Three.js 实时 PBR 微缩 Q 版 3D 场景渲染引擎 (全 24 套独立 Blender .glb)
 * 仅隐藏渲染于子界面（不干扰主界面 2K 场景与流动诗词）：
 *   1) 「节气详情页」首屏交互式 360° 微缩 Q 版 3D 场景展台 (#threeDetailCanvasHost)
 *   2) 专属「微缩 Q 版 3D 景匣」子界面 (#threeMiniModalHost)，支持暖阳/玉月/柔棚三套灯效与线框切换
 */
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';

const loader = new GLTFLoader();
const rawModelCache = new Map();

const LIGHT_PRESETS = {
  warm: { key: 0xfff0d4, keyInt: 2.35, rim: 0xaad4f5, rimInt: 1.45, hemiSky: 0xfff5e4, hemiGnd: 0x1a2638, exp: 1.20 },
  moon: { key: 0xdcecff, keyInt: 2.05, rim: 0x8cc0f0, rimInt: 1.85, hemiSky: 0xd8eaff, hemiGnd: 0x0e1828, exp: 1.12 },
  soft: { key: 0xffffff, keyInt: 2.15, rim: 0xf7e3c4, rimInt: 1.35, hemiSky: 0xffffff, hemiGnd: 0x222c3c, exp: 1.24 }
};

function loadGlbNormalized(slug) {
  if (rawModelCache.has(slug)) {
    return rawModelCache.get(slug).then(base => base.clone(true));
  }
  const url = `assets/models/${slug}.glb`;
  const promise = new Promise((resolve, reject) => {
    loader.load(
      url,
      gltf => {
        const root = gltf.scene;
        const box = new THREE.Box3().setFromObject(root);
        const center = box.getCenter(new THREE.Vector3());
        const size = box.getSize(new THREE.Vector3());
        const maxDim = Math.max(size.x, size.y, size.z, 0.001);
        const scale = 2.12 / maxDim;

        const wrapper = new THREE.Group();
        root.position.sub(center);
        root.scale.setScalar(scale);
        wrapper.add(root);
        resolve(wrapper);
      },
      undefined,
      err => {
        console.warn('GLB load failed:', url, err);
        reject(err);
      }
    );
  });
  rawModelCache.set(slug, promise);
  return promise.then(base => base.clone(true));
}

class QMiniatureCanvas {
  constructor(containerEl, opts = {}) {
    this.container = containerEl;
    this.disposed = false;
    this.active = false;
    this.wireframe = false;
    this.currentGroup = null;
    this.loadToken = 0;
    this.enterAnim = 1;

    this.scene = new THREE.Scene();
    this.camera = new THREE.PerspectiveCamera(33, 1, 0.1, 40);
    this.camera.position.set(0.25, 1.65, 3.65);

    this.renderer = new THREE.WebGLRenderer({
      antialias: true,
      alpha: true,
      powerPreference: 'high-performance'
    });
    this.renderer.setPixelRatio(Math.min(window.devicePixelRatio || 1, 2));
    this.renderer.toneMapping = THREE.ACESFilmicToneMapping;
    this.renderer.toneMappingExposure = 1.20;
    this.renderer.outputColorSpace = THREE.SRGBColorSpace;
    this.renderer.domElement.className = 'three-canvas';
    this.container.appendChild(this.renderer.domElement);

    const pmrem = new THREE.PMREMGenerator(this.renderer);
    this.envTex = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    this.scene.environment = this.envTex;
    this.scene.environmentIntensity = 0.68;
    pmrem.dispose();

    this.hemiLight = new THREE.HemisphereLight(0xfff5e4, 0x1a2638, 0.92);
    this.scene.add(this.hemiLight);

    this.keyLight = new THREE.DirectionalLight(0xfff0d4, 2.35);
    this.keyLight.position.set(3.4, 5.2, 4.2);
    this.scene.add(this.keyLight);

    this.rimLight = new THREE.DirectionalLight(0xaad4f5, 1.45);
    this.rimLight.position.set(-3.8, 2.8, -3.2);
    this.scene.add(this.rimLight);

    this.accentLight = new THREE.PointLight(0xdfc798, 1.25, 8.5);
    this.accentLight.position.set(0.0, 1.5, 2.0);
    this.scene.add(this.accentLight);

    // Delicate golden exhibition base ring floating softly beneath the Q-miniature
    const ringGeo = new THREE.RingGeometry(0.96, 0.995, 64);
    const ringMat = new THREE.MeshBasicMaterial({
      color: 0xdfc798,
      transparent: true,
      opacity: 0.26,
      side: THREE.DoubleSide
    });
    this.baseHalo = new THREE.Mesh(ringGeo, ringMat);
    this.baseHalo.rotation.x = -Math.PI / 2;
    this.baseHalo.position.y = -0.84;
    this.scene.add(this.baseHalo);

    this.modelPivot = new THREE.Group();
    this.scene.add(this.modelPivot);

    this.controls = new OrbitControls(this.camera, this.renderer.domElement);
    this.controls.enableDamping = true;
    this.controls.dampingFactor = 0.06;
    this.controls.enablePan = false;
    this.controls.minDistance = 2.0;
    this.controls.maxDistance = 6.0;
    this.controls.maxPolarAngle = Math.PI * 0.66;
    this.controls.minPolarAngle = Math.PI * 0.14;
    this.controls.autoRotate = true;
    this.controls.autoRotateSpeed = opts.autoRotateSpeed ?? 0.95;
    this.controls.target.set(0, 0.05, 0);

    this.resize();
    this._ro = new ResizeObserver(() => {
      if (!this.disposed) requestAnimationFrame(() => this.resize());
    });
    this._ro.observe(this.container);

    this._clock = new THREE.Clock();
    this._animate = this._animate.bind(this);
    requestAnimationFrame(this._animate);
  }

  resize() {
    if (!this.container) return;
    const w = this.container.clientWidth || 360;
    const h = this.container.clientHeight || 360;
    this.camera.aspect = w / Math.max(1, h);
    this.camera.updateProjectionMatrix();
    this.renderer.setSize(w, h, false);
  }

  setActive(flag) {
    this.active = flag;
    if (flag) requestAnimationFrame(() => this.resize());
  }

  setLightingPreset(key) {
    const p = LIGHT_PRESETS[key] || LIGHT_PRESETS.warm;
    this.keyLight.color.setHex(p.key);
    this.keyLight.intensity = p.keyInt;
    this.rimLight.color.setHex(p.rim);
    this.rimLight.intensity = p.rimInt;
    this.hemiLight.color.setHex(p.hemiSky);
    this.hemiLight.groundColor.setHex(p.hemiGnd);
    this.renderer.toneMappingExposure = p.exp;
  }

  setWireframe(flag) {
    this.wireframe = flag;
    if (!this.currentGroup) return;
    this.currentGroup.traverse(obj => {
      if (obj.isMesh && obj.material) {
        const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
        mats.forEach(m => { m.wireframe = flag; });
      }
    });
  }

  resetCamera() {
    this.camera.position.set(0.25, 1.65, 3.65);
    this.controls.target.set(0, 0.05, 0);
    this.controls.update();
  }

  async loadTerm(term) {
    if (!term) return;
    const token = ++this.loadToken;
    const accentColor = new THREE.Color(term.colors.accent || '#dfc798');
    const primaryColor = new THREE.Color(term.colors.primary || '#59829c');

    this.accentLight.color.copy(accentColor);
    this.rimLight.color.copy(primaryColor).lerp(new THREE.Color(0xffffff), 0.4);
    this.baseHalo.material.color.copy(accentColor);

    try {
      const group = await loadGlbNormalized(term.slug);
      if (token !== this.loadToken) return;

      while (this.modelPivot.children.length) {
        this.modelPivot.remove(this.modelPivot.children[0]);
      }

      if (this.wireframe) {
        group.traverse(obj => {
          if (obj.isMesh && obj.material) {
            const mats = Array.isArray(obj.material) ? obj.material : [obj.material];
            mats.forEach(m => { m.wireframe = true; });
          }
        });
      }

      this.currentGroup = group;
      this.modelPivot.add(group);
      this.enterAnim = 0;
    } catch (_) {}
  }

  _animate() {
    if (this.disposed) return;
    requestAnimationFrame(this._animate);
    if (!this.active) return;

    const dt = Math.min(this._clock.getDelta(), 0.05);
    const t = this._clock.elapsedTime;

    if (this.currentGroup) {
      if (this.enterAnim < 1) {
        this.enterAnim = Math.min(1, this.enterAnim + dt * 2.2);
        const ease = 1 - Math.pow(1 - this.enterAnim, 3);
        this.modelPivot.scale.setScalar(0.86 + 0.14 * ease);
      }
      this.modelPivot.position.y = Math.sin(t * 1.1) * 0.038;
    }
    this.baseHalo.rotation.z = t * 0.14;

    this.controls.update();
    this.renderer.render(this.scene, this.camera);
  }
}

const detailHost = document.getElementById('threeDetailCanvasHost');
const miniModalHost = document.getElementById('threeMiniModalHost');

const detailViewer = detailHost ? new QMiniatureCanvas(detailHost, { autoRotateSpeed: 0.9 }) : null;
const modalViewer = miniModalHost ? new QMiniatureCanvas(miniModalHost, { autoRotateSpeed: 1.0 }) : null;

let lastTerm = null;

window.Solar3DViewer = {
  loadTerm(term) {
    lastTerm = term;
    if (detailViewer && detailViewer.active) detailViewer.loadTerm(term);
    if (modalViewer && modalViewer.active) modalViewer.loadTerm(term);
  },
  preloadTerm(slug) {
    loadGlbNormalized(slug).catch(() => {});
  },
  setDetailActive(flag) {
    if (detailViewer) {
      detailViewer.setActive(flag);
      if (flag && lastTerm) {
        detailViewer.loadTerm(lastTerm);
        detailViewer.resetCamera();
      }
    }
  },
  setMiniModalActive(flag) {
    if (modalViewer) {
      modalViewer.setActive(flag);
      if (flag && lastTerm) {
        modalViewer.loadTerm(lastTerm);
        modalViewer.resetCamera();
      }
    }
  },
  setLightingPreset(preset) {
    if (detailViewer) detailViewer.setLightingPreset(preset);
    if (modalViewer) modalViewer.setLightingPreset(preset);
  },
  toggleWireframe() {
    const cur = detailViewer ? detailViewer.wireframe : (modalViewer ? modalViewer.wireframe : false);
    const next = !cur;
    if (detailViewer) detailViewer.setWireframe(next);
    if (modalViewer) modalViewer.setWireframe(next);
    return next;
  },
  resetAllCameras() {
    if (detailViewer) detailViewer.resetCamera();
    if (modalViewer) modalViewer.resetCamera();
  }
};

if (window.__PENDING_3D_TERM__) {
  lastTerm = window.__PENDING_3D_TERM__;
}
