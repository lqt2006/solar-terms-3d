/**
 * 物候立体 · WebGL 实时 60fps 温润切镜着色器引擎
 * 四种温和舒缓的东方意境过渡（去除刺眼强光与剧烈闪烁）：
 *   0. ink    — 柔墨化境 (Soft Xuan-paper Ink-Mist Diffusion)
 *   1. scroll — 轻纱展卷 (Gentle Silk Veil Horizontal Glide)
 *   2. vortex — 云光漫移 (Serene Breath Zoom & Cloud Drift)
 *   3. prism  — 玉雾微漾 (Translucent Jade-Water Soft Ripple)
 */
(function () {
  const VERT_SRC = `
    attribute vec2 aPos;
    varying vec2 vUv;
    void main() {
      vUv = aPos * 0.5 + 0.5;
      gl_Position = vec4(aPos, 0.0, 1.0);
    }
  `;

  const FRAG_SRC = `
    precision highp float;
    varying vec2 vUv;

    uniform sampler2D uTexFrom;
    uniform sampler2D uTexTo;
    uniform vec2 uRes;
    uniform vec2 uImgResFrom;
    uniform vec2 uImgResTo;
    uniform float uProgress;
    uniform float uTime;
    uniform int uEffect;       // 0=ink, 1=scroll, 2=vortex, 3=prism
    uniform float uDir;        // +1.0 next, -1.0 prev
    uniform vec2 uParallax;    // normalized mouse parallax (-1..1)
    uniform vec2 uMouse;       // normalized mouse (0..1)
    uniform vec3 uAccent;      // active term accent RGB (0..1)
    uniform float uZoom;       // subtle breathing zoom
    uniform float uBlurDim;    // 0..1 softens backdrop when 3D solid focus mode is active

    float hash(vec2 p) {
      p = fract(p * vec2(123.34, 456.21));
      p += dot(p, p + 45.32);
      return fract(p.x * p.y);
    }

    float noise(vec2 p) {
      vec2 i = floor(p);
      vec2 f = fract(p);
      f = f * f * (3.0 - 2.0 * f);
      return mix(
        mix(hash(i), hash(i + vec2(1.0, 0.0)), f.x),
        mix(hash(i + vec2(0.0, 1.0)), hash(i + vec2(1.0, 1.0)), f.x),
        f.y
      );
    }

    float fbm(vec2 p) {
      float v = 0.0;
      float amp = 0.52;
      mat2 rot = mat2(0.80, -0.60, 0.60, 0.80);
      for (int i = 0; i < 4; i++) {
        v += amp * noise(p);
        p = rot * p * 2.02 + vec2(11.3, 7.8);
        amp *= 0.5;
      }
      return v;
    }

    vec2 getCoverUv(vec2 uv, vec2 imgRes, vec2 extraOffset, float scaleMult) {
      float canvasAspect = uRes.x / max(uRes.y, 1.0);
      float imgAspect = imgRes.x / max(imgRes.y, 1.0);
      vec2 scale = vec2(1.0);
      if (canvasAspect > imgAspect) {
        scale.y = imgAspect / canvasAspect;
      } else {
        scale.x = canvasAspect / imgAspect;
      }
      vec2 centered = uv - 0.5;
      float radial = length(centered);
      vec2 stereoOffset = -uParallax * (0.014 + radial * 0.010);

      vec2 p = centered * scale / (1.035 * uZoom * scaleMult);
      p += stereoOffset + extraOffset;
      vec2 finalUv = p + 0.5;
      return clamp(vec2(finalUv.x, 1.0 - finalUv.y), 0.002, 0.998);
    }

    void main() {
      float p = clamp(uProgress, 0.0, 1.0);
      // Quintic smootherstep for buttery, serene easing
      float ep = p * p * p * (p * (p * 6.0 - 15.0) + 10.0);
      float peak = sin(ep * 3.14159265);
      vec2 aspectUv = vec2((vUv.x - 0.5) * (uRes.x / max(uRes.y, 1.0)), vUv.y - 0.5);

      vec3 finalRgb;

      if (uEffect == 0) {
        // ===== 0: 柔墨化境 (Soft Song Ink-Mist Dissolve, Zero Harsh Rim) =====
        float n = fbm(aspectUv * 2.4 + vec2(uTime * 0.03, -uTime * 0.02));
        float dirBias = mix(vUv.x, 1.0 - vUv.x, step(0.0, -uDir)) * 0.22;
        float field = dirBias + length(aspectUv) * 0.36 + n * 0.42;

        float threshold = mix(-0.34, 1.44, ep);
        float mixFactor = 1.0 - smoothstep(threshold - 0.36, threshold + 0.26, field);

        vec2 mistDrift = vec2(n - 0.5, 0.5 - n) * 0.009 * peak;
        vec2 uvFrom = getCoverUv(vUv, uImgResFrom, mistDrift * (1.0 - mixFactor), 1.0 + 0.018 * ep);
        vec2 uvTo   = getCoverUv(vUv, uImgResTo,  -mistDrift * mixFactor, 1.022 - 0.022 * ep);

        vec3 colFrom = texture2D(uTexFrom, uvFrom).rgb;
        vec3 colTo   = texture2D(uTexTo, uvTo).rgb;
        finalRgb = mix(colFrom, colTo, mixFactor);

        // Whisper-soft warm paper breath along edge (barely 5%)
        float softMist = exp(-pow((field - threshold) * 3.6, 2.0)) * peak;
        finalRgb += uAccent * softMist * 0.048;

      } else if (uEffect == 1) {
        // ===== 1: 轻纱展卷 (Gossamer Silk Veil Horizontal Glide) =====
        float sweep = mix(-0.36, 1.36, ep);
        float coord = uDir > 0.0 ? vUv.x : (1.0 - vUv.x);
        float silkWave = sin(vUv.y * 4.5 + uTime * 1.1) * 0.022;
        float d = coord - (sweep + silkWave);
        float mixFactor = 1.0 - smoothstep(-0.34, 0.34, d);

        float glide = exp(-d * d * 8.0) * peak;
        vec2 shift = vec2(uDir * glide * 0.014, 0.0);

        vec2 uvFrom = getCoverUv(vUv, uImgResFrom, shift + vec2(-uDir * ep * 0.022, 0.0), 1.0);
        vec2 uvTo   = getCoverUv(vUv, uImgResTo, -shift + vec2(uDir * (1.0 - ep) * 0.022, 0.0), 1.0);

        finalRgb = mix(texture2D(uTexFrom, uvFrom).rgb, texture2D(uTexTo, uvTo).rgb, mixFactor);
        float veilGlow = exp(-d * d * 18.0) * peak;
        finalRgb += mix(vec3(0.95, 0.90, 0.78), uAccent, 0.5) * veilGlow * 0.055;

      } else if (uEffect == 2) {
        // ===== 2: 云光漫移 (Serene Breath Zoom & Gentle Cloud Drift) =====
        float radius = length(aspectUv);
        float angleFrom = uDir * peak * 0.14 * exp(-radius * 1.4);
        float angleTo   = -uDir * peak * 0.14 * exp(-radius * 1.4);
        mat2 rF = mat2(cos(angleFrom), -sin(angleFrom), sin(angleFrom), cos(angleFrom));
        mat2 rT = mat2(cos(angleTo), -sin(angleTo), sin(angleTo), cos(angleTo));

        vec2 cUv = vUv - 0.5;
        vec2 uvFrom = getCoverUv(rF * cUv + 0.5, uImgResFrom, vec2(0.0), 1.0 + ep * 0.036);
        vec2 uvTo   = getCoverUv(rT * cUv + 0.5, uImgResTo,   vec2(0.0), 1.036 - ep * 0.036);

        float softRadial = smoothstep(ep * 1.4 - 0.55, ep * 1.4 + 0.35, radius);
        float mixFactor = mix(ep, 1.0 - softRadial, 0.35);
        finalRgb = mix(texture2D(uTexFrom, uvFrom).rgb, texture2D(uTexTo, uvTo).rgb, clamp(mixFactor, 0.0, 1.0));
        finalRgb += uAccent * exp(-radius * 3.0) * peak * 0.04;

      } else {
        // ===== 3: 玉雾微漾 (Translucent Jade-Water Soft Ripple) =====
        float wave = sin(vUv.x * 10.0 - uDir * ep * 4.5 + sin(vUv.y * 5.0)) * 0.5 + 0.5;
        float ripple = (wave - 0.5) * 0.012 * peak;
        float mixFactor = smoothstep(0.0, 1.0, clamp(ep * 1.25 - (1.0 - wave) * 0.25, 0.0, 1.0));

        vec2 uvFrom = getCoverUv(vUv, uImgResFrom, vec2(ripple, ripple * 0.5), 1.0);
        vec2 uvTo   = getCoverUv(vUv, uImgResTo,   vec2(-ripple, -ripple * 0.5), 1.0);

        finalRgb = mix(texture2D(uTexFrom, uvFrom).rgb, texture2D(uTexTo, uvTo).rgb, mixFactor);
        finalRgb += uAccent * wave * peak * 0.038;
      }

      // Gentle cursor studio warmth (toned down for calm viewing)
      float lightDist = length((vUv - uMouse) * vec2(uRes.x / max(uRes.y, 1.0), 1.0));
      finalRgb += uAccent * exp(-lightDist * lightDist * 4.2) * 0.032;

      // Dim smoothly when inspecting the centered 3D solid sculpture
      finalRgb *= mix(1.0, 0.28, clamp(uBlurDim, 0.0, 1.0));

      // Ultra-fine grain prevents gradient banding on 2K monitors
      finalRgb += (hash(vUv * uRes + fract(uTime * 0.25)) - 0.5) * 0.012;

      gl_FragColor = vec4(clamp(finalRgb, 0.0, 1.0), 1.0);
    }
  `;

  const EFFECT_MAP = { ink: 0, scroll: 1, vortex: 2, prism: 3 };
  const EFFECT_ORDER = ['ink', 'scroll', 'vortex', 'prism'];

  class WebGLStage {
    constructor(canvas) {
      this.canvas = canvas;
      this.gl = canvas.getContext('webgl', { alpha: false, antialias: true, powerPreference: 'high-performance' })
             || canvas.getContext('experimental-webgl');
      this.fallback = !this.gl;

      this.texCache = new Map();
      this.currentSlug = null;
      this.fromEntry = null;
      this.toEntry = null;

      this.effectMode = 'ink';
      this.activeEffectIdx = 0;
      this.autoCounter = 0;

      this.progress = 1.0;
      this.transStart = 0;
      this.transDuration = 1450;
      this.dir = 1.0;

      this.targetParallax = { x: 0, y: 0 };
      this.curParallax = { x: 0, y: 0 };
      this.targetMouse = { x: 0.5, y: 0.5 };
      this.curMouse = { x: 0.5, y: 0.5 };
      this.targetAccent = [0.89, 0.94, 0.98];
      this.curAccent = [0.89, 0.94, 0.98];
      this.targetDim = 0.0;
      this.curDim = 0.0;
      this.startTime = performance.now();

      if (!this.fallback) this._initGL();
      else this.ctx2d = canvas.getContext('2d');

      this.resize();
      window.addEventListener('resize', () => this.resize());
      this._loop = this._loop.bind(this);
      requestAnimationFrame(this._loop);
    }

    _compile(type, src) {
      const gl = this.gl;
      const sh = gl.createShader(type);
      gl.shaderSource(sh, src);
      gl.compileShader(sh);
      if (!gl.getShaderParameter(sh, gl.COMPILE_STATUS)) {
        console.warn('WebGL shader error:', gl.getShaderInfoLog(sh));
        gl.deleteShader(sh);
        return null;
      }
      return sh;
    }

    _initGL() {
      const gl = this.gl;
      const vs = this._compile(gl.VERTEX_SHADER, VERT_SRC);
      const fs = this._compile(gl.FRAGMENT_SHADER, FRAG_SRC);
      if (!vs || !fs) {
        this.fallback = true;
        this.ctx2d = this.canvas.getContext('2d');
        return;
      }
      const prog = gl.createProgram();
      gl.attachShader(prog, vs);
      gl.attachShader(prog, fs);
      gl.linkProgram(prog);
      if (!gl.getProgramParameter(prog, gl.LINK_STATUS)) {
        this.fallback = true;
        this.ctx2d = this.canvas.getContext('2d');
        return;
      }
      this.prog = prog;
      gl.useProgram(prog);

      const buf = gl.createBuffer();
      gl.bindBuffer(gl.ARRAY_BUFFER, buf);
      gl.bufferData(gl.ARRAY_BUFFER, new Float32Array([-1, -1, 1, -1, -1, 1, 1, 1]), gl.STATIC_DRAW);
      const aPos = gl.getAttribLocation(prog, 'aPos');
      gl.enableVertexAttribArray(aPos);
      gl.vertexAttribPointer(aPos, 2, gl.FLOAT, false, 0, 0);

      this.u = {
        texFrom: gl.getUniformLocation(prog, 'uTexFrom'),
        texTo: gl.getUniformLocation(prog, 'uTexTo'),
        res: gl.getUniformLocation(prog, 'uRes'),
        imgResFrom: gl.getUniformLocation(prog, 'uImgResFrom'),
        imgResTo: gl.getUniformLocation(prog, 'uImgResTo'),
        progress: gl.getUniformLocation(prog, 'uProgress'),
        time: gl.getUniformLocation(prog, 'uTime'),
        effect: gl.getUniformLocation(prog, 'uEffect'),
        dir: gl.getUniformLocation(prog, 'uDir'),
        parallax: gl.getUniformLocation(prog, 'uParallax'),
        mouse: gl.getUniformLocation(prog, 'uMouse'),
        accent: gl.getUniformLocation(prog, 'uAccent'),
        zoom: gl.getUniformLocation(prog, 'uZoom'),
        blurDim: gl.getUniformLocation(prog, 'uBlurDim')
      };

      this.blankEntry = this._createPlaceholderTexture();
      this.fromEntry = this.blankEntry;
      this.toEntry = this.blankEntry;
    }

    _createPlaceholderTexture() {
      const gl = this.gl;
      const tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, 1, 1, 0, gl.RGBA, gl.UNSIGNED_BYTE, new Uint8Array([8, 12, 20, 255]));
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      return { tex, width: 16, height: 9, img: null };
    }

    _uploadImage(img) {
      if (this.fallback) {
        return { tex: null, width: img.naturalWidth || 2560, height: img.naturalHeight || 1440, img };
      }
      const gl = this.gl;
      const tex = gl.createTexture();
      gl.bindTexture(gl.TEXTURE_2D, tex);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_S, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_WRAP_T, gl.CLAMP_TO_EDGE);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MIN_FILTER, gl.LINEAR);
      gl.texParameteri(gl.TEXTURE_2D, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
      gl.texImage2D(gl.TEXTURE_2D, 0, gl.RGBA, gl.RGBA, gl.UNSIGNED_BYTE, img);
      return { tex, width: img.naturalWidth || 2560, height: img.naturalHeight || 1440, img };
    }

    loadImage(slug, url) {
      if (this.texCache.has(slug)) return Promise.resolve(this.texCache.get(slug));
      return new Promise((resolve, reject) => {
        const img = new Image();
        img.decoding = 'async';
        img.onload = () => {
          const entry = this._uploadImage(img);
          this.texCache.set(slug, entry);
          resolve(entry);
        };
        img.onerror = reject;
        img.src = url;
      });
    }

    setCustomImage(slug, img) {
      const entry = this._uploadImage(img);
      this.texCache.set(slug, entry);
      if (this.currentSlug === slug) {
        this.fromEntry = this.toEntry || entry;
        this.toEntry = entry;
        this.progress = 0.0;
        this.transStart = performance.now();
      }
    }

    setEffectMode(mode) {
      this.effectMode = mode;
      if (mode !== 'auto' && EFFECT_MAP[mode] !== undefined) {
        this.activeEffectIdx = EFFECT_MAP[mode];
      }
    }

    setBackdropDim(dim) {
      this.targetDim = dim ? 1.0 : 0.0;
    }

    setPointer(nx, ny, ux, uy) {
      this.targetParallax.x = nx;
      this.targetParallax.y = ny;
      this.targetMouse.x = ux;
      this.targetMouse.y = 1.0 - uy;
    }

    setAccentHex(hex) {
      const clean = hex.replace('#', '');
      const n = parseInt(clean.length === 3 ? clean.split('').map(c => c + c).join('') : clean, 16);
      if (!isNaN(n)) {
        this.targetAccent = [((n >> 16) & 255) / 255, ((n >> 8) & 255) / 255, (n & 255) / 255];
      }
    }

    transitionTo(slug, url, dir, instant) {
      const requestId = ++this._reqToken || (this._reqToken = 1);
      this.currentSlug = slug;
      this.dir = dir === 'prev' ? -1.0 : 1.0;

      if (this.effectMode === 'auto') {
        const key = EFFECT_ORDER[this.autoCounter % EFFECT_ORDER.length];
        this.activeEffectIdx = EFFECT_MAP[key];
        this.autoCounter++;
      } else {
        this.activeEffectIdx = EFFECT_MAP[this.effectMode] ?? 0;
      }

      return this.loadImage(slug, url).then(entry => {
        if (requestId !== this._reqToken) return;
        if (instant || !this.toEntry || this.toEntry === this.blankEntry) {
          this.fromEntry = entry;
          this.toEntry = entry;
          this.progress = 1.0;
        } else {
          this.fromEntry = this.toEntry;
          this.toEntry = entry;
          this.progress = 0.0;
          this.transStart = performance.now();
        }
      });
    }

    resize() {
      const dpr = Math.min(window.devicePixelRatio || 1, 2);
      this.canvas.width = Math.round(window.innerWidth * dpr);
      this.canvas.height = Math.round(window.innerHeight * dpr);
      this.width = this.canvas.width;
      this.height = this.canvas.height;
      if (this.gl) this.gl.viewport(0, 0, this.width, this.height);
    }

    _loop(now) {
      const elapsedSec = (now - this.startTime) * 0.001;
      if (this.progress < 1.0) {
        this.progress = Math.min(1.0, (now - this.transStart) / this.transDuration);
      }

      const driftX = Math.sin(elapsedSec * 0.35) * 0.12;
      const driftY = Math.cos(elapsedSec * 0.28) * 0.09;
      this.curParallax.x += (this.targetParallax.x + driftX - this.curParallax.x) * 0.055;
      this.curParallax.y += (this.targetParallax.y + driftY - this.curParallax.y) * 0.055;
      this.curMouse.x += (this.targetMouse.x - this.curMouse.x) * 0.06;
      this.curMouse.y += (this.targetMouse.y - this.curMouse.y) * 0.06;
      this.curDim += (this.targetDim - this.curDim) * 0.08;
      for (let i = 0; i < 3; i++) {
        this.curAccent[i] += (this.targetAccent[i] - this.curAccent[i]) * 0.04;
      }

      if (!this.fallback && this.fromEntry && this.toEntry) {
        const gl = this.gl;
        gl.useProgram(this.prog);
        gl.activeTexture(gl.TEXTURE0);
        gl.bindTexture(gl.TEXTURE_2D, this.fromEntry.tex);
        gl.uniform1i(this.u.texFrom, 0);
        gl.activeTexture(gl.TEXTURE1);
        gl.bindTexture(gl.TEXTURE_2D, this.toEntry.tex);
        gl.uniform1i(this.u.texTo, 1);

        gl.uniform2f(this.u.res, this.width, this.height);
        gl.uniform2f(this.u.imgResFrom, this.fromEntry.width, this.fromEntry.height);
        gl.uniform2f(this.u.imgResTo, this.toEntry.width, this.toEntry.height);
        gl.uniform1f(this.u.progress, this.progress);
        gl.uniform1f(this.u.time, elapsedSec);
        gl.uniform1i(this.u.effect, this.activeEffectIdx);
        gl.uniform1f(this.u.dir, this.dir);
        gl.uniform2f(this.u.parallax, this.curParallax.x, this.curParallax.y);
        gl.uniform2f(this.u.mouse, this.curMouse.x, this.curMouse.y);
        gl.uniform3f(this.u.accent, this.curAccent[0], this.curAccent[1], this.curAccent[2]);
        gl.uniform1f(this.u.zoom, 1.0 + Math.sin(elapsedSec * 0.28) * 0.008);
        gl.uniform1f(this.u.blurDim, this.curDim);

        gl.drawArrays(gl.TRIANGLE_STRIP, 0, 4);
      }
      requestAnimationFrame(this._loop);
    }
  }

  window.WebGLStage = WebGLStage;
})();
