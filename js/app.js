/**
 * 物候立体 · 二十四节气 3D 沉浸数字特展主控制器
 * 主界面：2K 超清场景 + 随场景而动的古典诗词编排 + 柔和切镜 + 24 节气胶片带
 * 子界面：微缩 Q 版 3D 场景景匣子馆 (#miniatureModal) + 百科诗词详情页 (#detailPage)
 */
(function () {
  const TERMS = window.SOLAR_TERMS_DATA || [];
  const ENCY = window.SOLAR_TERMS_ENCYCLOPEDIA || {};
  if (!TERMS.length) return;

  const ORDINALS_CN = [
    '一', '二', '三', '四', '五', '六', '七', '八', '九', '十',
    '十一', '十二', '十三', '十四', '十五', '十六', '十七', '十八', '十九', '二十',
    '廿一', '廿二', '廿三', '廿四'
  ];

  const FX_LABELS = {
    ink: '柔墨化境',
    scroll: '轻纱展卷',
    vortex: '云光漫移',
    prism: '玉雾微漾',
    auto: '随季轮换'
  };

  // DOM References
  const root = document.documentElement;
  const webglCanvas = document.getElementById('webglStage');
  const astrolabeHalo = document.getElementById('astrolabeHalo');
  const editorialStage = document.getElementById('editorialStage');

  const coordText = document.getElementById('coordText');
  const verticalTitle = document.getElementById('verticalTitle');
  const seasonSeal = document.getElementById('seasonSeal');
  const verticalPinyin = document.getElementById('verticalPinyin');
  const sceneWhisper = document.getElementById('sceneWhisper');

  const filmstripDock = document.getElementById('filmstripDock');
  const seasonLinks = document.querySelectorAll('.season-link');
  const fxChips = document.querySelectorAll('.fx-chip');
  const prevBtn = document.getElementById('prevBtn');
  const nextBtn = document.getElementById('nextBtn');

  const detailBtn = document.getElementById('detailBtn');
  const enterDetailCta = document.getElementById('enterDetailCta');
  const enterMini3dCta = document.getElementById('enterMini3dCta');
  const miniatureBtn = document.getElementById('miniatureBtn');

  const tourBtn = document.getElementById('tourBtn');
  const tourHairline = document.getElementById('tourHairline');
  const tourHairlineFill = document.getElementById('tourHairlineFill');
  const soundBtn = document.getElementById('soundBtn');
  const pureBtn = document.getElementById('pureBtn');
  const museumToast = document.getElementById('museumToast');

  // Subpage 1: Q-Miniature 3D Scene Gallery (#miniatureModal)
  const miniatureModal = document.getElementById('miniatureModal');
  const miniModalTitle = document.getElementById('miniModalTitle');
  const miniSceneName = document.getElementById('miniSceneName');
  const miniSceneDesc = document.getElementById('miniSceneDesc');
  const miniTermList = document.getElementById('miniTermList');
  const miniWireBtn = document.getElementById('miniWireBtn');
  const miniResetBtn = document.getElementById('miniResetBtn');
  const miniGlbDlBtn = document.getElementById('miniGlbDlBtn');
  const miniCloseBtn = document.getElementById('miniCloseBtn');
  const lightPresetBtns = document.querySelectorAll('.light-preset-btn');

  // Subpage 2: Full Knowledge & Poetry Detail Page (#detailPage)
  const detailPage = document.getElementById('detailPage');
  const detailScroll = document.getElementById('detailScroll');
  const detailBackBtn = document.getElementById('detailBackBtn');
  const detailTopCrumb = document.getElementById('detailTopCrumb');
  const detailPrevBtn = document.getElementById('detailPrevBtn');
  const detailNextBtn = document.getElementById('detailNextBtn');
  const detailWireBtn = document.getElementById('detailWireBtn');
  const detailReset3dBtn = document.getElementById('detailReset3dBtn');
  const detailModelCaption = document.getElementById('detailModelCaption');
  const detailMetaLine = document.getElementById('detailMetaLine');
  const detailTitle = document.getElementById('detailTitle');
  const detailSubTitle = document.getElementById('detailSubTitle');
  const detailSeal = document.getElementById('detailSeal');
  const detailHdImg = document.getElementById('detailHdImg');
  const detailMaterials = document.getElementById('detailMaterials');
  const detailDownloadBtn = document.getElementById('detailDownloadBtn');
  const detailOverview = document.getElementById('detailOverview');
  const detailAstronomy = document.getElementById('detailAstronomy');
  const detailPentadsGrid = document.getElementById('detailPentadsGrid');
  const detailCustomsList = document.getElementById('detailCustomsList');
  const detailWellness = document.getElementById('detailWellness');
  const detailProverbs = document.getElementById('detailProverbs');
  const detailPoemsGrid = document.getElementById('detailPoemsGrid');
  const footPrevCard = document.getElementById('footPrevCard');
  const footPrevImg = document.getElementById('footPrevImg');
  const footPrevName = document.getElementById('footPrevName');
  const footNextCard = document.getElementById('footNextCard');
  const footNextImg = document.getElementById('footNextImg');
  const footNextName = document.getElementById('footNextName');

  // Other Modals
  const wheelBtn = document.getElementById('wheelBtn');
  const wheelCloseBtn = document.getElementById('wheelCloseBtn');
  const galleryBtn = document.getElementById('galleryBtn');
  const galleryModal = document.getElementById('galleryModal');
  const galleryCloseBtn = document.getElementById('galleryCloseBtn');
  const galleryGrid = document.getElementById('galleryGrid');
  const galleryFilterBtns = document.querySelectorAll('.gallery-filter-btn');

  const studioBtn = document.getElementById('studioBtn');
  const studioDrawer = document.getElementById('studioDrawer');
  const studioCloseBtn = document.getElementById('studioCloseBtn');
  const studioTitle = document.getElementById('studioTitle');
  const studioPreviewImg = document.getElementById('studioPreviewImg');
  const studioDownloadLink = document.getElementById('studioDownloadLink');
  const studioGlbDownloadLink = document.getElementById('studioGlbDownloadLink');
  const studioPromptText = document.getElementById('studioPromptText');
  const copyPromptBtn = document.getElementById('copyPromptBtn');
  const customImgInput = document.getElementById('customImgInput');
  const parallaxRange = document.getElementById('parallaxRange');
  const haloRange = document.getElementById('haloRange');

  const stage = new window.WebGLStage(webglCanvas);

  let currentIdx = detectCurrentSolarTermIndex();
  let hasMountedFirst = false;
  let parallaxScale = 1.0;
  let tourActive = false;
  let tourStart = 0;
  const TOUR_DURATION = 9200;
  let soundEnabled = false;
  let audioCtx = null;
  let toastTimer = null;
  const customImageUrls = new Map();

  function imgUrl(term) { return customImageUrls.get(term.slug) || `assets/images/${term.slug}.jpg`; }
  function thumbUrl(term) { return customImageUrls.get(term.slug) || `assets/thumbs/${term.slug}.jpg`; }

  function showToast(msg) {
    museumToast.textContent = msg;
    museumToast.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => museumToast.classList.remove('show'), 2100);
  }

  function detectCurrentSolarTermIndex() {
    const now = new Date();
    const md = (now.getMonth() + 1) * 100 + now.getDate();
    const starts = [
      [204, 0], [219, 1], [305, 2], [320, 3], [404, 4], [420, 5],
      [505, 6], [521, 7], [605, 8], [621, 9], [707, 10], [722, 11],
      [807, 12], [823, 13], [907, 14], [923, 15], [1008, 16], [1023, 17],
      [1107, 18], [1122, 19], [1207, 20], [1221, 21], [105, 22], [120, 23]
    ];
    if (md < 105) return 21;
    if (md < 120) return 22;
    if (md < 204) return 23;
    let best = 0;
    for (let i = 0; i < 22; i++) {
      if (md >= starts[i][0]) best = starts[i][1];
    }
    return best;
  }

  function playChime(freq) {
    if (!soundEnabled) return;
    try {
      if (!audioCtx) {
        const AC = window.AudioContext || window.webkitAudioContext;
        audioCtx = new AC();
      }
      if (audioCtx.state === 'suspended') audioCtx.resume();
      const now = audioCtx.currentTime;
      const osc = audioCtx.createOscillator();
      const over = audioCtx.createOscillator();
      const g = audioCtx.createGain();
      const og = audioCtx.createGain();
      osc.type = 'sine'; osc.frequency.setValueAtTime(freq, now);
      over.type = 'triangle'; over.frequency.setValueAtTime(freq * 2, now);
      g.gain.setValueAtTime(0.0001, now); g.gain.exponentialRampToValueAtTime(0.068, now + 0.025); g.gain.exponentialRampToValueAtTime(0.0001, now + 1.55);
      og.gain.setValueAtTime(0.0001, now); og.gain.exponentialRampToValueAtTime(0.016, now + 0.018); og.gain.exponentialRampToValueAtTime(0.0001, now + 0.68);
      osc.connect(g); over.connect(og); g.connect(audioCtx.destination); og.connect(audioCtx.destination);
      osc.start(now); over.start(now); osc.stop(now + 1.6); over.stop(now + 0.72);
    } catch (_) {}
  }

  function buildPromptForTerm(term) {
    return `中国二十四节气之「${term.name} (${term.en})」，新中式 3D 立体微缩浮岛景观：${term.motif} 材质采用${term.materials}，八角汝窑青瓷与玄石悬浮底座，影棚轮廓光与微距浅景深，柔和体积雾，极简深邃中国传统色背景，Octane / Blender Cycles 2K 电影级 3D 渲染，16:9，无文字水印。`;
  }

  function applyTheme(term) {
    root.style.setProperty('--tone-primary', term.colors.primary);
    root.style.setProperty('--tone-secondary', term.colors.secondary);
    root.style.setProperty('--tone-accent', term.colors.accent);
    root.style.setProperty('--tone-glow', term.colors.glow);
    stage.setAccentHex(term.colors.accent);
    if (window.SeasonalParticles) window.SeasonalParticles.setTerm(term);
  }

  function syncSubpage3D(term) {
    window.__PENDING_3D_TERM__ = term;
    if (window.Solar3DViewer) window.Solar3DViewer.loadTerm(term);
    miniModalTitle.textContent = `微缩 Q 版景匣 · ${term.name}`;
    miniSceneName.textContent = `${term.name} · 微缩 Q 版立体场景`;
    miniSceneDesc.textContent = `${term.motif} · 拖拽 360° 旋转 · 滚轮缩放`;
    miniGlbDlBtn.href = `assets/models/${term.slug}.glb`;
    miniGlbDlBtn.setAttribute('download', `${term.slug}-${term.name}-QMini3D.glb`);
  }

  function renderDetailPage(idx) {
    const term = TERMS[idx];
    const info = ENCY[term.slug];
    const ord = ORDINALS_CN[term.id - 1] || term.numCn;
    const prevTerm = TERMS[(idx - 1 + TERMS.length) % TERMS.length];
    const nextTerm = TERMS[(idx + 1) % TERMS.length];
    const hdSrc = imgUrl(term);

    detailTopCrumb.textContent = `第${ord}节气 · ${term.name} · 太阳黄经 ${term.deg}°`;
    detailModelCaption.textContent = `${term.name}微缩 Q 版 3D 场景 (${term.slug}.glb) · 拖拽 360° 旋转 · 滚轮缩放`;
    detailMetaLine.textContent = `${term.seasonName} · ${term.seasonSub} · ${term.dateRange} · 太阳黄经 ${term.deg}°`;
    detailTitle.textContent = term.name;
    detailSubTitle.textContent = `${term.pinyin}  ·  ${term.en}`;
    detailSeal.textContent = term.numCn;

    detailHdImg.src = hdSrc;
    detailHdImg.alt = `${term.name} 2K 超清立体画卷`;
    detailMaterials.textContent = `2K 2560×1440 · ${term.materials}`;
    detailDownloadBtn.href = hdSrc;
    detailDownloadBtn.setAttribute('download', `${term.slug}-${term.name}-2K.jpg`);

    if (info) {
      detailOverview.textContent = info.overview;
      detailAstronomy.textContent = info.astronomy;
      detailPentadsGrid.innerHTML = term.pentads
        .map((p, i) => {
          const parts = p.split(' ');
          const desc = (info.pentadDetails && info.pentadDetails[i]) || '';
          const cleanDesc = desc.includes('：') ? desc.split('：').slice(1).join('：') : desc;
          return `
            <article class="detail-pentad-card">
              <span class="detail-pentad-tag">${parts[0]} · 第${i * 5 + 1}–${(i + 1) * 5}日</span>
              <h4 class="detail-pentad-title">${parts.slice(1).join(' ')}</h4>
              <p class="detail-pentad-desc">${cleanDesc}</p>
            </article>
          `;
        })
        .join('');
      detailCustomsList.innerHTML = info.customs.map(c => `<div class="custom-item"><strong>${c.title}</strong><p>${c.desc}</p></div>`).join('');
      detailWellness.textContent = info.wellness;
      detailProverbs.innerHTML = info.proverbs.map(pr => `<li>“${pr}”</li>`).join('');
      detailPoemsGrid.innerHTML = info.poems
        .map(pm => `
          <article class="poem-anthology-card">
            <div class="poem-card-head"><h4>《${pm.title}》</h4><span>${pm.author}</span></div>
            <div class="poem-verses">${pm.lines.map(l => `<div>${l}</div>`).join('')}</div>
            <p class="poem-appreciation">${pm.note}</p>
          </article>
        `).join('');
    }

    footPrevImg.src = thumbUrl(prevTerm); footPrevImg.alt = prevTerm.name; footPrevName.textContent = prevTerm.name;
    footNextImg.src = thumbUrl(nextTerm); footNextImg.alt = nextTerm.name; footNextName.textContent = nextTerm.name;
  }

  function updateMainEditorial(term, animate) {
    const fill = () => {
      const ord = ORDINALS_CN[term.id - 1] || term.numCn;
      coordText.textContent = `第${ord}节气 · 黄经 ${term.deg}° · ${term.dateRange}`;
      verticalTitle.textContent = term.name;
      seasonSeal.textContent = term.seasonSub;
      verticalPinyin.textContent = `${term.pinyin} · ${term.en}`;
      sceneWhisper.textContent = term.motif;

      const url = imgUrl(term);
      studioTitle.textContent = `藏品工坊 · ${term.name}`;
      studioPreviewImg.src = url;
      studioPreviewImg.alt = `${term.name} 2K 立体微缩景`;
      studioDownloadLink.href = url;
      studioDownloadLink.setAttribute('download', `${term.slug}-${term.name}-2K.jpg`);
      studioGlbDownloadLink.href = `assets/models/${term.slug}.glb`;
      studioGlbDownloadLink.setAttribute('download', `${term.slug}-${term.name}-QMini3D.glb`);
      studioPromptText.textContent = buildPromptForTerm(term);
    };

    if (!animate) {
      fill();
      return;
    }
    editorialStage.classList.add('fading');
    setTimeout(() => {
      fill();
      editorialStage.classList.remove('fading');
    }, 220);
  }

  function preloadNeighbors(idx) {
    [1, -1, 2, -2].forEach(offset => {
      const t = TERMS[(idx + offset + TERMS.length) % TERMS.length];
      stage.loadImage(t.slug, imgUrl(t)).catch(() => {});
    });
  }

  function warmAllInBackground() {
    let i = 0;
    function step() {
      if (i >= TERMS.length) return;
      const t = TERMS[i++];
      stage.loadImage(t.slug, imgUrl(t)).catch(() => {});
      if ('requestIdleCallback' in window) requestIdleCallback(step, { timeout: 1400 });
      else setTimeout(step, 260);
    }
    setTimeout(step, 900);
  }

  function syncActiveControls(idx) {
    const term = TERMS[idx];
    seasonLinks.forEach(btn => btn.classList.toggle('active', btn.dataset.season === term.seasonKey));
    filmstripDock.querySelectorAll('.film-card').forEach((card, i) => {
      const act = i === idx;
      card.classList.toggle('active', act);
      card.setAttribute('aria-selected', act ? 'true' : 'false');
      if (act) card.scrollIntoView({ behavior: 'smooth', block: 'nearest', inline: 'center' });
    });
    galleryGrid.querySelectorAll('.gallery-card').forEach(card => card.classList.toggle('current', Number(card.dataset.idx) === idx));
    miniTermList.querySelectorAll('.mini-term-btn').forEach((btn, i) => {
      const act = i === idx;
      btn.classList.toggle('active', act);
      if (act && miniatureModal.classList.contains('open')) btn.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
    });
  }

  function goToTerm(newIdx, explicitDir) {
    const normalized = (newIdx + TERMS.length) % TERMS.length;
    if (normalized === currentIdx && hasMountedFirst) return;

    let dir = explicitDir;
    if (!dir) {
      const diff = (normalized - currentIdx + TERMS.length) % TERMS.length;
      dir = diff <= TERMS.length / 2 ? 'next' : 'prev';
    }

    const isInitial = !hasMountedFirst;
    hasMountedFirst = true;
    currentIdx = normalized;
    const term = TERMS[currentIdx];

    applyTheme(term);
    stage.transitionTo(term.slug, imgUrl(term), dir, isInitial);
    updateMainEditorial(term, !isInitial);
    syncSubpage3D(term);
    syncActiveControls(currentIdx);

    // Trigger scene-synced living poetry animation -> settles & aligns neatly together!
    if (window.PoetryChoreo) {
      if (isInitial) {
        requestAnimationFrame(() => window.PoetryChoreo.play(term, ENCY[term.slug], false));
      } else {
        window.PoetryChoreo.play(term, ENCY[term.slug], false);
      }
    }

    if (detailPage.classList.contains('open')) {
      renderDetailPage(currentIdx);
      detailScroll.scrollTo({ top: 0, behavior: 'smooth' });
    }
    preloadNeighbors(currentIdx);
    if (!isInitial) playChime(term.noteFreq);
    if (tourActive) tourStart = performance.now();
  }

  // Subpage Open / Close Controllers
  function closeAllSubpages() {
    closeDetailPage();
    closeMiniatureSubpage();
    closeGallery();
    closeStudio();
    if (window.CelestialWheel && window.CelestialWheel.isOpen()) window.CelestialWheel.close();
  }

  function openMiniatureSubpage() {
    if (document.activeElement && typeof document.activeElement.blur === 'function') document.activeElement.blur();
    closeDetailPage();
    closeGallery();
    closeStudio();
    if (window.CelestialWheel && window.CelestialWheel.isOpen()) window.CelestialWheel.close();

    syncSubpage3D(TERMS[currentIdx]);
    syncActiveControls(currentIdx);
    miniatureModal.classList.add('open');
    miniatureModal.setAttribute('aria-hidden', 'false');
    miniatureBtn.classList.add('active');
    if (window.Solar3DViewer) {
      window.Solar3DViewer.setDetailActive(false);
      window.Solar3DViewer.setMiniModalActive(true);
    }
  }

  function closeMiniatureSubpage() {
    miniatureModal.classList.remove('open');
    miniatureModal.setAttribute('aria-hidden', 'true');
    miniatureBtn.classList.remove('active');
    if (window.Solar3DViewer) window.Solar3DViewer.setMiniModalActive(false);
  }

  function openDetailPage() {
    if (document.activeElement && typeof document.activeElement.blur === 'function') document.activeElement.blur();
    closeMiniatureSubpage();
    closeGallery();
    closeStudio();
    if (window.CelestialWheel && window.CelestialWheel.isOpen()) window.CelestialWheel.close();

    renderDetailPage(currentIdx);
    detailPage.classList.add('open');
    detailPage.setAttribute('aria-hidden', 'false');
    detailBtn.classList.add('active');
    detailScroll.scrollTop = 0;
    if (window.Solar3DViewer) {
      window.Solar3DViewer.setMiniModalActive(false);
      window.Solar3DViewer.setDetailActive(true);
    }
  }

  function closeDetailPage() {
    detailPage.classList.remove('open');
    detailPage.setAttribute('aria-hidden', 'true');
    detailBtn.classList.remove('active');
    if (window.Solar3DViewer) window.Solar3DViewer.setDetailActive(false);
  }

  function openGallery() {
    if (document.activeElement && typeof document.activeElement.blur === 'function') document.activeElement.blur();
    closeDetailPage(); closeMiniatureSubpage(); closeStudio();
    if (window.CelestialWheel && window.CelestialWheel.isOpen()) window.CelestialWheel.close();
    galleryModal.classList.add('open');
    galleryModal.setAttribute('aria-hidden', 'false');
    galleryBtn.classList.add('active');
  }

  function closeGallery() {
    galleryModal.classList.remove('open');
    galleryModal.setAttribute('aria-hidden', 'true');
    galleryBtn.classList.remove('active');
  }

  function openStudio() {
    if (document.activeElement && typeof document.activeElement.blur === 'function') document.activeElement.blur();
    closeDetailPage(); closeMiniatureSubpage(); closeGallery();
    if (window.CelestialWheel && window.CelestialWheel.isOpen()) window.CelestialWheel.close();
    studioDrawer.classList.add('open');
    studioDrawer.setAttribute('aria-hidden', 'false');
    studioBtn.classList.add('active');
  }

  function closeStudio() {
    studioDrawer.classList.remove('open');
    studioDrawer.setAttribute('aria-hidden', 'true');
    studioBtn.classList.remove('active');
  }

  function buildFilmstripDock() {
    filmstripDock.innerHTML = '';
    TERMS.forEach((term, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'film-card';
      btn.setAttribute('role', 'tab');
      btn.setAttribute('title', `${term.name} · 黄经 ${term.deg}° (${term.dateRange})`);
      btn.innerHTML = `
        <div class="film-thumb"><img data-slug="${term.slug}" src="${thumbUrl(term)}" alt="${term.name}" decoding="async" /></div>
        <span class="film-name">${term.name}</span>
      `;
      btn.addEventListener('click', () => goToTerm(idx));
      filmstripDock.appendChild(btn);
    });
  }

  function buildMiniTermList() {
    miniTermList.innerHTML = '';
    TERMS.forEach((term, idx) => {
      const btn = document.createElement('button');
      btn.type = 'button';
      btn.className = 'mini-term-btn';
      btn.innerHTML = `<strong>${term.name}</strong><span>${term.seasonName} · ${term.deg}°</span>`;
      btn.addEventListener('click', () => goToTerm(idx));
      miniTermList.appendChild(btn);
    });
  }

  function buildGallery(filter = 'all') {
    galleryGrid.innerHTML = '';
    TERMS.forEach((term, idx) => {
      if (filter !== 'all' && term.seasonKey !== filter) return;
      const url = imgUrl(term);
      const card = document.createElement('article');
      card.className = `gallery-card${idx === currentIdx ? ' current' : ''}`;
      card.dataset.idx = String(idx);
      card.innerHTML = `
        <div class="gallery-thumb-wrap">
          <img data-slug="${term.slug}" src="${thumbUrl(term)}" alt="${term.name} 2K 立体图" loading="lazy" decoding="async" />
          <a class="gallery-dl-btn" href="${url}" download="${term.slug}-${term.name}-2K.jpg" title="下载 2K 高清原图">
            <svg width="14" height="14" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8">
              <path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4" />
              <polyline points="7 10 12 15 17 10" />
              <line x1="12" y1="15" x2="12" y2="3" />
            </svg>
          </a>
        </div>
        <div class="gallery-card-body">
          <div class="gallery-card-top">
            <span class="gallery-card-name">${term.name}</span>
            <span class="gallery-card-deg">${term.seasonName} · ${term.deg}°</span>
          </div>
          <p class="gallery-card-poem">${term.poem}</p>
        </div>
      `;
      card.querySelector('.gallery-dl-btn').addEventListener('click', e => e.stopPropagation());
      card.addEventListener('click', () => { closeGallery(); goToTerm(idx); });
      galleryGrid.appendChild(card);
    });
  }

  function syncWireBtns(isWire) {
    [miniWireBtn, detailWireBtn].forEach(b => b && b.classList.toggle('active', isWire));
    showToast(isWire ? '已切换为 3D 网格线框视角' : '已恢复微缩 Q 版 PBR 材质');
  }

  // Pointer Tracking — Couples 2K WebGL Scene, Astrolabe Halo & Settled Poetry!
  window.addEventListener('pointermove', e => {
    const ux = e.clientX / Math.max(1, window.innerWidth);
    const uy = e.clientY / Math.max(1, window.innerHeight);
    const nx = (ux - 0.5) * 2 * parallaxScale;
    const ny = (uy - 0.5) * 2 * parallaxScale;
    stage.setPointer(nx, ny, ux, uy);
    if (window.PoetryChoreo) window.PoetryChoreo.setSceneParallax(nx, ny);
    if (astrolabeHalo) {
      astrolabeHalo.style.marginLeft = `${(-nx * 12).toFixed(1)}px`;
      astrolabeHalo.style.marginTop = `${(-ny * 8).toFixed(1)}px`;
    }
  });

  // Touch Swipe Navigation on Main Stage
  let swipeX = 0, swipeY = 0, swiping = false;
  window.addEventListener('pointerdown', e => {
    if (e.target.closest('button, a, input, .filmstrip-dock, .overlay-modal, .studio-drawer, .detail-page')) return;
    swiping = true; swipeX = e.clientX; swipeY = e.clientY;
  });
  window.addEventListener('pointerup', e => {
    if (!swiping) return;
    swiping = false;
    const dx = e.clientX - swipeX, dy = e.clientY - swipeY;
    if (Math.abs(dx) > 65 && Math.abs(dx) > Math.abs(dy) * 1.4) {
      goToTerm(currentIdx + (dx < 0 ? 1 : -1), dx < 0 ? 'next' : 'prev');
    }
  });

  // Wheel Switch on Main Stage
  let wheelLock = 0;
  window.addEventListener('wheel', e => {
    if (
      detailPage.classList.contains('open') ||
      miniatureModal.classList.contains('open') ||
      galleryModal.classList.contains('open') ||
      studioDrawer.classList.contains('open') ||
      (window.CelestialWheel && window.CelestialWheel.isOpen())
    ) return;
    if (e.target.closest('.filmstrip-dock')) return;
    const now = performance.now();
    if (now - wheelLock < 560) return;
    const delta = Math.abs(e.deltaY) > Math.abs(e.deltaX) ? e.deltaY : e.deltaX;
    if (Math.abs(delta) > 26) {
      wheelLock = now;
      goToTerm(currentIdx + (delta > 0 ? 1 : -1), delta > 0 ? 'next' : 'prev');
    }
  }, { passive: true });

  // Events
  fxChips.forEach(chip => {
    chip.addEventListener('click', () => {
      const fx = chip.dataset.fx;
      fxChips.forEach(c => c.classList.toggle('active', c === chip));
      stage.setEffectMode(fx);
      showToast(`柔和切镜已切换为「${FX_LABELS[fx] || fx}」`);
    });
  });

  prevBtn.addEventListener('click', () => goToTerm(currentIdx - 1, 'prev'));
  nextBtn.addEventListener('click', () => goToTerm(currentIdx + 1, 'next'));

  detailBtn.addEventListener('click', () => detailPage.classList.contains('open') ? closeDetailPage() : openDetailPage());
  enterDetailCta.addEventListener('click', openDetailPage);
  detailBackBtn.addEventListener('click', closeDetailPage);
  detailPrevBtn.addEventListener('click', () => goToTerm(currentIdx - 1, 'prev'));
  detailNextBtn.addEventListener('click', () => goToTerm(currentIdx + 1, 'next'));
  footPrevCard.addEventListener('click', () => goToTerm(currentIdx - 1, 'prev'));
  footNextCard.addEventListener('click', () => goToTerm(currentIdx + 1, 'next'));

  miniatureBtn.addEventListener('click', () => miniatureModal.classList.contains('open') ? closeMiniatureSubpage() : openMiniatureSubpage());
  enterMini3dCta.addEventListener('click', openMiniatureSubpage);
  miniCloseBtn.addEventListener('click', closeMiniatureSubpage);
  miniResetBtn.addEventListener('click', () => window.Solar3DViewer && window.Solar3DViewer.resetAllCameras());
  detailReset3dBtn.addEventListener('click', () => window.Solar3DViewer && window.Solar3DViewer.resetAllCameras());

  [miniWireBtn, detailWireBtn].forEach(btn => {
    btn.addEventListener('click', () => {
      if (!window.Solar3DViewer) return;
      syncWireBtns(window.Solar3DViewer.toggleWireframe());
    });
  });

  lightPresetBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      lightPresetBtns.forEach(b => b.classList.toggle('active', b === btn));
      if (window.Solar3DViewer) window.Solar3DViewer.setLightingPreset(btn.dataset.light);
    });
  });

  seasonLinks.forEach(link => {
    link.addEventListener('click', () => {
      const idx = TERMS.findIndex(t => t.seasonKey === link.dataset.season);
      if (idx >= 0) goToTerm(idx);
    });
  });

  tourBtn.addEventListener('click', () => {
    tourActive = !tourActive;
    tourBtn.classList.toggle('active', tourActive);
    tourHairline.classList.toggle('active', tourActive);
    if (tourActive) { tourStart = performance.now(); showToast('已开启四时温和巡游'); }
    else tourHairlineFill.style.width = '0%';
  });

  soundBtn.addEventListener('click', () => {
    soundEnabled = !soundEnabled;
    soundBtn.classList.toggle('active', soundEnabled);
    if (soundEnabled) { playChime(TERMS[currentIdx].noteFreq); showToast('已开启五声雅乐清音'); }
  });

  pureBtn.addEventListener('click', () => {
    const active = document.body.classList.toggle('pure-mode');
    pureBtn.classList.toggle('active', active);
  });

  galleryBtn.addEventListener('click', () => galleryModal.classList.contains('open') ? closeGallery() : openGallery());
  galleryCloseBtn.addEventListener('click', closeGallery);
  galleryFilterBtns.forEach(btn => {
    btn.addEventListener('click', () => {
      galleryFilterBtns.forEach(b => b.classList.remove('active'));
      btn.classList.add('active');
      buildGallery(btn.dataset.filter);
    });
  });

  wheelBtn.addEventListener('click', () => {
    closeAllSubpages();
    if (window.CelestialWheel) window.CelestialWheel.open(currentIdx);
  });
  wheelCloseBtn.addEventListener('click', () => window.CelestialWheel && window.CelestialWheel.close());

  studioBtn.addEventListener('click', () => studioDrawer.classList.contains('open') ? closeStudio() : openStudio());
  studioCloseBtn.addEventListener('click', closeStudio);

  copyPromptBtn.addEventListener('click', async () => {
    try { await navigator.clipboard.writeText(studioPromptText.textContent); showToast('已复制 AI 3D 出图提示词'); }
    catch (_) { showToast('请手动选中上方提示词复制'); }
  });

  customImgInput.addEventListener('change', e => {
    const file = e.target.files && e.target.files[0];
    if (!file) return;
    const term = TERMS[currentIdx];
    const objectUrl = URL.createObjectURL(file);
    const img = new Image();
    img.onload = () => {
      customImageUrls.set(term.slug, objectUrl);
      stage.setCustomImage(term.slug, img);
      studioPreviewImg.src = objectUrl;
      studioDownloadLink.href = objectUrl;
      document.querySelectorAll(`img[data-slug="${term.slug}"]`).forEach(el => { el.src = objectUrl; });
      showToast(`已替换「${term.name}」为自定义生成图`);
    };
    img.src = objectUrl;
    customImgInput.value = '';
  });

  parallaxRange.addEventListener('input', e => { parallaxScale = Number(e.target.value) / 100; });
  haloRange.addEventListener('input', e => { root.style.setProperty('--halo-opacity', (Number(e.target.value) / 100).toFixed(2)); });

  window.addEventListener('keydown', e => {
    if (e.key === 'Escape') {
      closeAllSubpages();
      document.body.classList.remove('pure-mode');
      pureBtn.classList.remove('active');
      return;
    }
    if (galleryModal.classList.contains('open') || studioDrawer.classList.contains('open')) return;
    if (window.CelestialWheel && window.CelestialWheel.isOpen()) return;

    if (e.key === 'ArrowRight') { e.preventDefault(); goToTerm(currentIdx + 1, 'next'); }
    else if (e.key === 'ArrowLeft') { e.preventDefault(); goToTerm(currentIdx - 1, 'prev'); }
    else if (e.key.toLowerCase() === 'd') { detailPage.classList.contains('open') ? closeDetailPage() : openDetailPage(); }
    else if (e.key === '3') { miniatureModal.classList.contains('open') ? closeMiniatureSubpage() : openMiniatureSubpage(); }
    else if (e.key === ' ' && !detailPage.classList.contains('open') && !miniatureModal.classList.contains('open')) { e.preventDefault(); tourBtn.click(); }
    else if (e.key.toLowerCase() === 'p' && !detailPage.classList.contains('open')) {
      if (window.PoetryChoreo) window.PoetryChoreo.toggleMode();
    }
    else if (e.key.toLowerCase() === 'g' && !detailPage.classList.contains('open')) openGallery();
    else if (e.key.toLowerCase() === 'w' && !detailPage.classList.contains('open')) wheelBtn.click();
    else if (e.key.toLowerCase() === 'f' && !detailPage.classList.contains('open')) pureBtn.click();
  });

  function tourLoop(now) {
    if (
      tourActive &&
      !detailPage.classList.contains('open') &&
      !miniatureModal.classList.contains('open') &&
      !galleryModal.classList.contains('open') &&
      !studioDrawer.classList.contains('open') &&
      !(window.CelestialWheel && window.CelestialWheel.isOpen())
    ) {
      const elapsed = now - tourStart;
      tourHairlineFill.style.width = `${Math.min(100, (elapsed / TOUR_DURATION) * 100).toFixed(2)}%`;
      if (elapsed >= TOUR_DURATION) {
        tourStart = now;
        goToTerm(currentIdx + 1, 'next');
      }
    }
    requestAnimationFrame(tourLoop);
  }

  buildFilmstripDock();
  buildMiniTermList();
  buildGallery('all');
  if (window.CelestialWheel) window.CelestialWheel.init(TERMS, idx => goToTerm(idx));
  goToTerm(currentIdx, 'initial');
  warmAllInBackground();
  requestAnimationFrame(tourLoop);
})();
