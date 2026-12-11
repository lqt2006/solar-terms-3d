/**
 * 黄道二十四节气 · 3D 浑天星盘交互导航器
 * 支持 3D 拖拽旋转、深度排序节点、悬停实时预览图与点击直达
 */
(function () {
  const modal = document.getElementById('wheelModal');
  const canvas = document.getElementById('wheelCanvas');
  if (!modal || !canvas) return;
  const ctx = canvas.getContext('2d');

  const centerImg = document.getElementById('wheelPreviewImg');
  const centerName = document.getElementById('wheelPreviewName');
  const centerSub = document.getElementById('wheelPreviewSub');

  let isOpen = false;
  let terms = [];
  let activeIdx = 0;
  let hoveredIdx = -1;
  let onSelectCb = null;

  let yaw = 0;
  let targetYaw = 0;
  let pitch = 0.56;
  let targetPitch = 0.56;
  let dragging = false;
  let draggedDist = 0;
  let lastX = 0;
  let lastY = 0;
  let projectedNodes = [];
  let animId = null;
  let tick = 0;

  function resize() {
    const rect = canvas.getBoundingClientRect();
    const dpr = Math.min(window.devicePixelRatio || 1, 2);
    if (canvas.width !== Math.round(rect.width * dpr) || canvas.height !== Math.round(rect.height * dpr)) {
      canvas.width = Math.round(rect.width * dpr);
      canvas.height = Math.round(rect.height * dpr);
    }
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    return { w: rect.width, h: rect.height };
  }

  function project(x, y, z, cx, cy, fov) {
    const cosY = Math.cos(yaw), sinY = Math.sin(yaw);
    const x1 = x * cosY - z * sinY;
    const z1 = x * sinY + z * cosY;
    const cosP = Math.cos(pitch), sinP = Math.sin(pitch);
    const y2 = y * cosP - z1 * sinP;
    const z2 = y * sinP + z1 * cosP;
    const scale = fov / (fov + z2 + 380);
    return { sx: cx + x1 * scale, sy: cy + y2 * scale, scale, z: z2 };
  }

  function updateCenterCard(idx) {
    const t = terms[idx];
    if (!t) return;
    const imgPath = `assets/images/${t.slug}.jpg`;
    if (centerImg.getAttribute('src') !== imgPath) {
      centerImg.src = imgPath;
      centerImg.alt = t.name;
    }
    centerName.textContent = `${t.name} · ${t.seasonName}`;
    centerSub.textContent = `太阳黄经 ${t.deg}° · ${t.dateRange}`;
  }

  function draw() {
    if (!isOpen) return;
    tick++;
    if (!dragging && hoveredIdx === -1) {
      targetYaw += 0.0022;
    }
    yaw += (targetYaw - yaw) * 0.1;
    pitch += (targetPitch - pitch) * 0.1;

    const { w, h } = resize();
    ctx.clearRect(0, 0, w, h);

    const cx = w * 0.5;
    const cy = h * 0.47;
    const R = Math.min(w * 0.4, h * 0.46, 390);
    const fov = 760;
    const focusIdx = hoveredIdx >= 0 ? hoveredIdx : activeIdx;
    const current = terms[focusIdx] || terms[0];

    // Inner ornamental meridian circles
    [0.52, 0.78, 1.0].forEach((mult, idx) => {
      ctx.beginPath();
      for (let i = 0; i <= 96; i++) {
        const a = (i / 96) * Math.PI * 2;
        const p = project(Math.cos(a) * R * mult, 0, Math.sin(a) * R * mult, cx, cy, fov);
        i === 0 ? ctx.moveTo(p.sx, p.sy) : ctx.lineTo(p.sx, p.sy);
      }
      ctx.strokeStyle = idx === 2
        ? 'rgba(245, 224, 178, 0.42)'
        : 'rgba(255, 255, 255, 0.13)';
      ctx.lineWidth = idx === 2 ? 1.8 : 1;
      ctx.stroke();
    });

    // Crossing vertical celestial armillary arches
    [0, Math.PI / 2].forEach(rot => {
      ctx.beginPath();
      for (let i = 0; i <= 72; i++) {
        const a = (i / 72) * Math.PI * 2;
        const rx = Math.cos(a) * R * 0.46 * Math.cos(rot);
        const ry = Math.sin(a) * R * 0.46;
        const rz = Math.cos(a) * R * 0.46 * Math.sin(rot);
        const p = project(rx, ry, rz, cx, cy, fov);
        i === 0 ? ctx.moveTo(p.sx, p.sy) : ctx.lineTo(p.sx, p.sy);
      }
      ctx.strokeStyle = 'rgba(245, 224, 178, 0.16)';
      ctx.lineWidth = 1.1;
      ctx.stroke();
    });

    // Central luminous solar-jade celestial sphere
    const coreP = project(0, 0, 0, cx, cy, fov);
    const coreR = 28 * coreP.scale;
    const coreGlow = ctx.createRadialGradient(coreP.sx - coreR * 0.25, coreP.sy - coreR * 0.25, 2, coreP.sx, coreP.sy, coreR * 2.4);
    coreGlow.addColorStop(0, current ? current.colors.accent : '#f5e0b2');
    coreGlow.addColorStop(0.4, current ? current.colors.primary : '#59829c');
    coreGlow.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.fillStyle = coreGlow;
    ctx.beginPath();
    ctx.arc(coreP.sx, coreP.sy, coreR * 2.4, 0, Math.PI * 2);
    ctx.fill();

    // Project and depth-sort all 24 solar term nodes
    projectedNodes = terms.map((t, idx) => {
      const a = (idx / 24) * Math.PI * 2;
      const x = Math.cos(a) * R;
      const z = Math.sin(a) * R;
      const y = Math.sin(a * 4 + tick * 0.015) * 4;
      const p = project(x, y, z, cx, cy, fov);
      return { idx, t, p };
    }).sort((a, b) => b.p.z - a.p.z);

    projectedNodes.forEach(({ idx, t, p }) => {
      const isAct = idx === activeIdx;
      const isHov = idx === hoveredIdx;
      const isFocus = idx === focusIdx;
      const isCardinal = idx % 3 === 0;
      const baseR = isHov ? 11.5 : isAct ? 10 : isCardinal ? 6.5 : 4.6;
      const r = baseR * p.scale;

      // Golden pointer beam from celestial core to focused node
      if (isFocus) {
        ctx.beginPath();
        ctx.moveTo(coreP.sx, coreP.sy);
        ctx.lineTo(p.sx, p.sy);
        ctx.strokeStyle = t.colors.accent;
        ctx.globalAlpha = 0.5;
        ctx.lineWidth = 1.6;
        ctx.stroke();
        ctx.globalAlpha = 1;
      }

      // Highlight aura for active or hovered node
      if (isAct || isHov) {
        const pulse = 1 + Math.sin(tick * 0.08) * 0.16;
        ctx.beginPath();
        ctx.arc(p.sx, p.sy, r * 2.2 * pulse, 0, Math.PI * 2);
        ctx.fillStyle = t.colors.glow;
        ctx.fill();
      }

      // Node sphere
      ctx.beginPath();
      ctx.arc(p.sx, p.sy, r, 0, Math.PI * 2);
      ctx.fillStyle = isHov || isAct ? t.colors.accent : t.colors.primary;
      ctx.fill();
      ctx.lineWidth = isHov || isAct ? 2 : 1;
      ctx.strokeStyle = 'rgba(255, 255, 255, 0.75)';
      ctx.stroke();

      // Label
      const alpha = (isAct || isHov) ? 1 : Math.max(0.28, Math.min(0.92, p.scale * 0.95));
      ctx.font = (isAct || isHov)
        ? '600 15px "Songti SC","STSong","Noto Serif SC",serif'
        : '500 13px "Songti SC","STSong","Noto Serif SC",serif';
      ctx.textAlign = 'center';
      ctx.fillStyle = (isAct || isHov) ? t.colors.accent : `rgba(243,241,234,${alpha})`;
      ctx.fillText(t.name, p.sx, p.sy - r - 8);
    });

    if (current) {
      updateCenterCard(hoveredIdx >= 0 ? hoveredIdx : activeIdx);
    }

    animId = requestAnimationFrame(draw);
  }

  function findHitNode(clientX, clientY) {
    const rect = canvas.getBoundingClientRect();
    const mx = clientX - rect.left;
    const my = clientY - rect.top;
    // Check front-to-back (reverse of painter's sort)
    for (let i = projectedNodes.length - 1; i >= 0; i--) {
      const item = projectedNodes[i];
      const dx = mx - item.p.sx;
      const dy = my - item.p.sy;
      if (dx * dx + dy * dy <= 24 * 24) {
        return item.idx;
      }
    }
    return -1;
  }

  canvas.addEventListener('pointerdown', e => {
    dragging = true;
    draggedDist = 0;
    lastX = e.clientX;
    lastY = e.clientY;
    canvas.setPointerCapture(e.pointerId);
  });

  canvas.addEventListener('pointermove', e => {
    if (dragging) {
      const dx = e.clientX - lastX;
      const dy = e.clientY - lastY;
      draggedDist += Math.hypot(dx, dy);
      lastX = e.clientX;
      lastY = e.clientY;
      targetYaw += dx * 0.008;
      targetPitch = Math.max(-0.2, Math.min(1.05, targetPitch + dy * 0.007));
      return;
    }
    const hit = findHitNode(e.clientX, e.clientY);
    hoveredIdx = hit;
    canvas.style.cursor = hit >= 0 ? 'pointer' : 'grab';
  });

  canvas.addEventListener('pointerup', e => {
    if (!dragging) return;
    dragging = false;
    if (draggedDist < 8) {
      const hit = findHitNode(e.clientX, e.clientY);
      if (hit >= 0 && typeof onSelectCb === 'function') {
        onSelectCb(hit);
        window.CelestialWheel.close();
      }
    }
  });

  canvas.addEventListener('pointerleave', () => {
    hoveredIdx = -1;
    dragging = false;
  });

  window.addEventListener('keydown', e => {
    if (!isOpen || !terms.length) return;
    if (e.key === 'ArrowRight' || e.key === 'ArrowDown') {
      e.preventDefault();
      activeIdx = (activeIdx + 1) % terms.length;
      hoveredIdx = -1;
      targetYaw = -((activeIdx / 24) * Math.PI * 2) + Math.PI * 0.5;
      updateCenterCard(activeIdx);
    } else if (e.key === 'ArrowLeft' || e.key === 'ArrowUp') {
      e.preventDefault();
      activeIdx = (activeIdx - 1 + terms.length) % terms.length;
      hoveredIdx = -1;
      targetYaw = -((activeIdx / 24) * Math.PI * 2) + Math.PI * 0.5;
      updateCenterCard(activeIdx);
    } else if (e.key === 'Enter') {
      e.preventDefault();
      e.stopPropagation();
      if (typeof onSelectCb === 'function') {
        onSelectCb(activeIdx);
      }
      window.CelestialWheel.close();
    }
  });

  window.CelestialWheel = {
    init(data, onSelect) {
      terms = data;
      onSelectCb = onSelect;
    },
    open(currentIdx) {
      if (document.activeElement && typeof document.activeElement.blur === 'function') {
        document.activeElement.blur();
      }
      activeIdx = currentIdx;
      hoveredIdx = -1;
      targetYaw = -((currentIdx / 24) * Math.PI * 2) + Math.PI * 0.5;
      isOpen = true;
      modal.classList.add('open');
      modal.setAttribute('aria-hidden', 'false');
      updateCenterCard(currentIdx);
      cancelAnimationFrame(animId);
      animId = requestAnimationFrame(draw);
    },
    close() {
      isOpen = false;
      modal.classList.remove('open');
      modal.setAttribute('aria-hidden', 'true');
      cancelAnimationFrame(animId);
    },
    isOpen() {
      return isOpen;
    }
  };
})();
