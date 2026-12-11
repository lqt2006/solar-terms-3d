/**
 * 四季物候 60fps 动态氛围粒子引擎
 * 支持：落樱花瓣(petals) / 江南细雨(rain) / 夏夜流萤(fireflies) / 鎏金秋叶(leaves) / 立体飞雪(snow) / 暖炉星火(embers)
 */
(function () {
  const canvas = document.getElementById('particleCanvas');
  if (!canvas) return;
  const ctx = canvas.getContext('2d');

  let width = 0;
  let height = 0;
  let dpr = 1;
  let mode = 'snow';
  let palette = { primary: '#59829c', secondary: '#9ac6db', accent: '#e3f4fc' };
  let windTarget = 0;
  let windCurrent = 0;
  let time = 0;

  const COUNT = 56;
  const particles = [];

  function hexToRgb(hex) {
    const clean = hex.replace('#', '');
    const num = parseInt(clean.length === 3 ? clean.split('').map(c => c + c).join('') : clean, 16);
    return { r: (num >> 16) & 255, g: (num >> 8) & 255, b: num & 255 };
  }

  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    width = window.innerWidth;
    height = window.innerHeight;
    canvas.width = Math.round(width * dpr);
    canvas.height = Math.round(height * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
  }

  function spawnParticle(randomY) {
    const z = 0.35 + Math.random() * 0.95; // depth multiplier for stereoscopic feel
    return {
      x: Math.random() * (width || 1440),
      y: randomY ? Math.random() * (height || 900) : (mode === 'embers' || mode === 'fireflies' ? height + 20 : -20),
      z,
      size: (2.2 + Math.random() * 4.2) * z,
      vx: (Math.random() - 0.5) * 0.65 * z,
      vy: (0.45 + Math.random() * 1.15) * z,
      rot: Math.random() * Math.PI * 2,
      vrot: (Math.random() - 0.5) * 0.035,
      phase: Math.random() * Math.PI * 2,
      alpha: 0.25 + Math.random() * 0.55
    };
  }

  function init() {
    resize();
    particles.length = 0;
    for (let i = 0; i < COUNT; i++) {
      particles.push(spawnParticle(true));
    }
  }

  function drawPetal(p, rgb) {
    ctx.save();
    ctx.translate(p.x, p.y);
    ctx.rotate(p.rot);
    ctx.scale(1, 0.55 + Math.sin(time * 0.03 + p.phase) * 0.3);
    ctx.fillStyle = `rgba(${rgb.r},${rgb.g},${rgb.b},${p.alpha * 0.78})`;
    ctx.beginPath();
    ctx.moveTo(0, -p.size);
    ctx.bezierCurveTo(p.size * 0.9, -p.size * 0.5, p.size * 0.75, p.size * 0.85, 0, p.size);
    ctx.bezierCurveTo(-p.size * 0.75, p.size * 0.85, -p.size * 0.9, -p.size * 0.5, 0, -p.size);
    ctx.fill();
    ctx.restore();
  }

  function drawLeaf(p, rgb) {
    ctx.save();
    ctx.translate(p.x, p.y);
    ctx.rotate(p.rot);
    ctx.scale(1, 0.6 + Math.cos(time * 0.025 + p.phase) * 0.3);
    ctx.fillStyle = `rgba(${rgb.r},${rgb.g},${rgb.b},${p.alpha * 0.82})`;
    ctx.beginPath();
    ctx.moveTo(0, p.size * 1.2);
    ctx.quadraticCurveTo(p.size * 1.4, -p.size * 0.3, p.size * 0.5, -p.size * 1.1);
    ctx.quadraticCurveTo(0, -p.size * 0.7, -p.size * 0.5, -p.size * 1.1);
    ctx.quadraticCurveTo(-p.size * 1.4, -p.size * 0.3, 0, p.size * 1.2);
    ctx.fill();
    ctx.restore();
  }

  function drawRain(p, rgb) {
    const len = 14 + p.size * 4.5;
    ctx.strokeStyle = `rgba(${rgb.r},${rgb.g},${rgb.b},${p.alpha * 0.45})`;
    ctx.lineWidth = Math.max(0.8, p.z * 1.1);
    ctx.beginPath();
    ctx.moveTo(p.x, p.y);
    ctx.lineTo(p.x - 3.5 + windCurrent * 6, p.y + len);
    ctx.stroke();
  }

  function drawGlowOrb(p, rgb, pulseSpeed) {
    const pulse = 0.45 + 0.55 * Math.sin(time * pulseSpeed + p.phase);
    const r = p.size * (0.9 + pulse * 0.45);
    const grad = ctx.createRadialGradient(p.x, p.y, 0, p.x, p.y, r * 2.8);
    grad.addColorStop(0, `rgba(${rgb.r},${rgb.g},${rgb.b},${p.alpha * pulse})`);
    grad.addColorStop(0.45, `rgba(${rgb.r},${rgb.g},${rgb.b},${p.alpha * pulse * 0.32})`);
    grad.addColorStop(1, `rgba(${rgb.r},${rgb.g},${rgb.b},0)`);
    ctx.fillStyle = grad;
    ctx.beginPath();
    ctx.arc(p.x, p.y, r * 2.8, 0, Math.PI * 2);
    ctx.fill();
  }

  function frame() {
    time++;
    windCurrent += (windTarget - windCurrent) * 0.04;
    ctx.clearRect(0, 0, width, height);

    const accentRgb = hexToRgb(palette.accent);
    const secRgb = hexToRgb(palette.secondary);

    for (let i = 0; i < particles.length; i++) {
      const p = particles[i];
      p.rot += p.vrot;

      if (mode === 'rain') {
        p.x += (-0.8 + windCurrent * 2.2) * p.z;
        p.y += (8.5 + p.vy * 4.2) * p.z;
        drawRain(p, accentRgb);
      } else if (mode === 'fireflies') {
        p.x += Math.sin(time * 0.015 + p.phase) * 0.75 * p.z + windCurrent * 0.9;
        p.y += Math.cos(time * 0.013 + p.phase) * 0.55 * p.z - 0.18 * p.z;
        drawGlowOrb(p, secRgb, 0.055);
      } else if (mode === 'embers') {
        p.x += Math.sin(time * 0.025 + p.phase) * 0.65 * p.z + windCurrent * 1.1;
        p.y -= (0.65 + p.vy * 0.95) * p.z;
        drawGlowOrb(p, secRgb, 0.08);
      } else if (mode === 'petals') {
        p.x += (Math.sin(time * 0.018 + p.phase) * 0.85 + 0.35 + windCurrent * 1.6) * p.z;
        p.y += (0.55 + p.vy * 0.65) * p.z;
        drawPetal(p, accentRgb);
      } else if (mode === 'leaves') {
        p.x += (Math.sin(time * 0.016 + p.phase) * 1.1 + 0.55 + windCurrent * 1.9) * p.z;
        p.y += (0.75 + p.vy * 0.8) * p.z;
        drawLeaf(p, i % 2 === 0 ? accentRgb : secRgb);
      } else {
        // snow
        p.x += (Math.sin(time * 0.014 + p.phase) * 0.6 + windCurrent * 1.5) * p.z;
        p.y += (0.55 + p.vy * 0.75) * p.z;
        drawGlowOrb(p, accentRgb, 0.02);
      }

      // Wrap seamlessly across viewport edges
      if (p.y > height + 36) {
        p.y = -24;
        p.x = Math.random() * width;
      } else if (p.y < -36) {
        p.y = height + 24;
        p.x = Math.random() * width;
      }
      if (p.x > width + 40) p.x = -30;
      if (p.x < -40) p.x = width + 30;
    }

    requestAnimationFrame(frame);
  }

  window.addEventListener('resize', resize);
  window.addEventListener('pointermove', e => {
    windTarget = (e.clientX / Math.max(1, width) - 0.5) * 1.4;
  });

  window.SeasonalParticles = {
    setTerm(term) {
      mode = term.particleType || 'snow';
      palette = term.colors || palette;
    }
  };

  init();
  requestAnimationFrame(frame);
})();
