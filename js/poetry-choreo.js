/**
 * 物候立体 · 「每一句高低起伏 · 错落大气 · 逐字墨晕淡入」竖排书法引擎
 * 全部 24 节气四句均设独立的大幅列首高低落差 (0px ~ 86px，绝无相邻平齐)
 * 搭配恢弘展馆级字势层级 (0.86x ~ 1.18x) 与诗眼提亮，严格逐字柔润淡入。
 */
(function () {
  const layerEl = document.getElementById('poetrySceneLayer');
  const phrasesHost = document.getElementById('poetryPhrasesHost');
  const titleEl = document.getElementById('poetryChoreoTitle');
  const authorEl = document.getElementById('poetryChoreoAuthor');
  const metaEl = document.getElementById('poetryChoreoMeta');
  const modeToggleBtn = document.getElementById('poetryModeToggleBtn');
  const replayBtn = document.getElementById('replayPoetryBtn');
  if (!layerEl || !phrasesHost) return;

  /**
   * 24 节气恢弘错落韵律：每句高度互异、大开大合，字势层级分明
   * offsets: 4 列列首纵向落差 (px)，右起第1列 -> 最左第4列
   * scales:  4 列字势大小层级，突出起句或诗眼结句
   */
  const CALLIGRAPHY_SPECS = {
    '01-lichun':      { tag: '春芽拔节', offsets: [68, 22, 0, 52],  scales: [0.92, 1.14, 0.90, 1.10], focus: '春冰草木东风绿' },
    '02-yushui':      { tag: '春雨垂珠', offsets: [0, 72, 18, 86],  scales: [1.10, 0.90, 0.98, 1.18], focus: '好雨春潜夜润无声' },
    '03-jingzhe':     { tag: '云雷破空', offsets: [4, 58, 84, 28],  scales: [0.94, 1.18, 0.88, 1.04], focus: '微雨新雷惊蛰耕' },
    '04-chunfen':     { tag: '昼夜流弧', offsets: [54, 0, 26, 74],  scales: [0.92, 1.16, 1.02, 0.94], focus: '仲春分绿月晴云' },
    '05-qingming':    { tag: '烟柳起伏', offsets: [14, 72, 0, 56],  scales: [1.12, 0.88, 0.96, 1.18], focus: '清明雨魂酒杏花村' },
    '06-guyu':        { tag: '茶梯凌云', offsets: [82, 54, 26, 0],  scales: [1.14, 1.02, 0.90, 1.06], focus: '谷雨春晓黛青萍' },
    '07-lixia':       { tag: '竹亭疏影', offsets: [18, 76, 0, 48],  scales: [1.12, 0.90, 0.98, 1.16], focus: '绿阴夏长楼池薇香' },
    '08-xiaoman':     { tag: '麦浪斜倾', offsets: [0, 28, 60, 84],  scales: [0.92, 1.04, 1.16, 0.98], focus: '夜莺绿月麦风笑红' },
    '09-mangzhong':   { tag: '金芒翻波', offsets: [8, 64, 86, 26],  scales: [1.14, 0.90, 1.06, 0.96], focus: '时雨芒种秧麦菱歌' },
    '10-xiazhi':      { tag: '荷风日晷', offsets: [58, 0, 28, 78],  scales: [1.16, 0.96, 0.88, 1.08], focus: '昼晷极宵漏长炎凉' },
    '11-xiaoshu':     { tag: '修竹参差', offsets: [0, 68, 20, 86],  scales: [0.92, 1.04, 1.16, 1.08], focus: '温风小暑竹雨山雷' },
    '12-dashu':       { tag: '夏云骤雨', offsets: [12, 74, 30, 84], scales: [1.10, 0.90, 0.98, 1.16], focus: '赤日清风经书瓜李' },
    '13-liqiu':       { tag: '秋叶斜降', offsets: [0, 32, 66, 20],  scales: [0.92, 1.12, 0.90, 1.18], focus: '玉新凉风秋梧叶月' },
    '14-chushu':      { tag: '云水舒卷', offsets: [48, 0, 74, 24],  scales: [1.12, 1.06, 0.90, 1.04], focus: '暑云散凉风秋荷子' },
    '15-bailu':       { tag: '蒹葭垂露', offsets: [16, 70, 0, 82],  scales: [1.16, 1.06, 0.88, 1.00], focus: '蒹葭苍白露霜伊水' },
    '16-qiufen':      { tag: '抱月登辉', offsets: [56, 0, 24, 78],  scales: [1.14, 0.92, 1.10, 1.04], focus: '金秋分清露凉蟾桂香' },
    '17-hanlu':       { tag: '登高石阶', offsets: [84, 56, 28, 0],  scales: [0.94, 1.16, 0.92, 1.08], focus: '凉风寒露零兰白荷青' },
    '18-shuangjiang': { tag: '霜峰错落', offsets: [22, 78, 0, 52],  scales: [0.94, 0.88, 1.06, 1.18], focus: '寒山白云枫晚霜红花' },
    '19-lidong':      { tag: '炉烟袅升', offsets: [82, 54, 24, 0],  scales: [0.92, 1.12, 0.98, 1.16], focus: '冻诗寒炉美酒墨月雪' },
    '20-xiaoxue':     { tag: '月窗飞雪', offsets: [52, 0, 32, 76],  scales: [1.06, 1.16, 1.04, 0.94], focus: '绿蚁酒红泥火炉雪饮' },
    '21-daxue':       { tag: '双峰寒江', offsets: [16, 82, 0, 56],  scales: [0.94, 0.88, 1.08, 1.18], focus: '千山绝万径孤舟寒江雪' },
    '22-dongzhi':     { tag: '星坛阳生', offsets: [54, 0, 26, 74],  scales: [0.92, 1.18, 0.90, 1.06], focus: '天时冬至阳生春来线灰' },
    '23-xiaohan':     { tag: '飞檐冰凌', offsets: [0, 66, 22, 84],  scales: [0.96, 1.16, 0.92, 1.14], focus: '墙梅凌寒独开雪暗香' },
    '24-dahan':       { tag: '红墙岁朝', offsets: [44, 0, 72, 22],  scales: [1.00, 1.16, 0.92, 1.10], focus: '旧雪新户银床冰钟乳' }
  };

  let curTerm = null;
  let curPoem = null;
  let steppedMode = true;
  let renderToken = 0;
  let phaseTimer = null;

  function extractQuatrain(term, encyEntry) {
    if (encyEntry && encyEntry.poems && encyEntry.poems.length) {
      const p0 = encyEntry.poems[0];
      let lines = [];
      p0.lines.forEach(raw => {
        const clean = raw.trim();
        if (clean.length > 10 && /[，。？！；]/.test(clean)) {
          const parts = clean.split(/(?<=[，。？！；])/).map(s => s.trim()).filter(Boolean);
          lines.push(...parts);
        } else if (clean) {
          lines.push(clean);
        }
      });
      return { title: `《${p0.title}》`, author: p0.author, lines: lines.slice(0, 4) };
    }
    const lines = term.poem.split(/(?<=[，。？！；])/).map(s => s.trim()).filter(Boolean).slice(0, 4);
    return { title: '', author: term.poemAuthor || '', lines };
  }

  function applyLayoutStyle(term) {
    const spec = CALLIGRAPHY_SPECS[term.slug] || {
      tag: '错落起伏',
      offsets: [16, 80, 0, 56],
      scales: [0.94, 0.88, 1.08, 1.18],
      focus: ''
    };
    const isSevenChar = curPoem && curPoem.lines.some(l => l.length >= 7);
    // Keep 7-char quatrains grand yet comfortably clear of bottom dock
    const heightScale = isSevenChar ? 0.78 : 1.0;

    const cols = phrasesHost.querySelectorAll('.v-poem-col');
    cols.forEach((col, idx) => {
      const rawY = steppedMode ? (spec.offsets[idx] || 0) : 0;
      const yOff = Math.round(rawY * heightScale);
      const colScale = steppedMode ? (spec.scales[idx] || 1.0) : 1.0;
      col.style.setProperty('--col-y', `${yOff}px`);
      col.style.setProperty('--col-scale', colScale.toFixed(2));
      col.classList.toggle('is-uniform', !steppedMode);
    });
    phrasesHost.classList.toggle('is-long-verse', Boolean(isSevenChar));

    if (metaEl) {
      metaEl.textContent = steppedMode ? `${spec.tag} · 逐字墨韵` : '平齐古卷 · 逐字墨韵';
    }
    if (modeToggleBtn) {
      modeToggleBtn.textContent = steppedMode ? '切至平齐' : '切至错落';
    }
  }

  function renderPoem(term, encyEntry, immediate) {
    const token = ++renderToken;
    curTerm = term;
    curPoem = extractQuatrain(term, encyEntry);
    const spec = CALLIGRAPHY_SPECS[term.slug] || {
      tag: '错落起伏',
      offsets: [16, 80, 0, 56],
      scales: [0.94, 0.88, 1.08, 1.18],
      focus: ''
    };
    const focusSet = new Set(Array.from(spec.focus || ''));

    clearTimeout(phaseTimer);

    const build = () => {
      if (token !== renderToken) return;
      layerEl.classList.remove('settled', 'dispersing');
      phrasesHost.innerHTML = '';

      if (titleEl) titleEl.textContent = curPoem.title;
      if (authorEl) authorEl.textContent = curPoem.author;

      const anims = [];
      let cursorMs = 80;

      curPoem.lines.forEach((lineStr, colIdx) => {
        const colDiv = document.createElement('div');
        colDiv.className = 'v-poem-col';
        colDiv.style.setProperty('--col-idx', String(colIdx));

        const chars = Array.from(lineStr);
        chars.forEach((ch, charIdx) => {
          const span = document.createElement('span');
          const isPunct = /[，。？！、；：]/.test(ch);
          const isFocus = !isPunct && focusSet.has(ch);
          const isLead = charIdx === 0 && !isPunct;

          // Calligraphic micro-scale rhythm: stately opening & focal chars, airy flow across the stroke
          const wave = Math.sin(colIdx * 2.9 + charIdx * 1.35) * 0.06;
          const charScale = isPunct ? 0.68 : isFocus ? 1.14 : isLead ? 1.08 : (0.96 + wave);

          span.className = isPunct
            ? 'v-glyph is-punct'
            : isFocus
              ? 'v-glyph is-focus'
              : 'v-glyph';
          span.textContent = ch;
          span.style.setProperty('--g-scale', charScale.toFixed(3));
          colDiv.appendChild(span);

          if (!immediate && typeof span.animate === 'function') {
            const delay = cursorMs;
            const duration = isPunct ? 520 : 820;
            const anim = span.animate(
              [
                {
                  opacity: 0,
                  transform: 'translate3d(0, 8px, 0) scale(0.94)',
                  filter: 'blur(4px)'
                },
                {
                  opacity: 1,
                  transform: 'translate3d(0, 0, 0) scale(1)',
                  filter: 'blur(0px)'
                }
              ],
              {
                duration,
                delay,
                easing: 'cubic-bezier(0.22, 0.9, 0.32, 1)',
                fill: 'both'
              }
            );
            anims.push(anim.finished.catch(() => {}));
            cursorMs += isPunct ? 60 : 96;
          }
        });

        cursorMs += 175;
        phrasesHost.appendChild(colDiv);
      });

      applyLayoutStyle(term);

      if (immediate || !anims.length) {
        layerEl.classList.add('settled');
        return;
      }

      Promise.all(anims).then(() => {
        if (token !== renderToken) return;
        layerEl.classList.add('settled');
      });
    };

    if (!immediate && phrasesHost.children.length > 0) {
      layerEl.classList.remove('settled');
      layerEl.classList.add('dispersing');
      phaseTimer = setTimeout(build, 220);
    } else {
      build();
    }
  }

  function toggleMode() {
    if (!curTerm) return;
    steppedMode = !steppedMode;
    applyLayoutStyle(curTerm);
    if (modeToggleBtn) modeToggleBtn.blur();
  }

  let px = 0, py = 0, tx = 0, ty = 0;
  function loopParallax() {
    px += (tx - px) * 0.06;
    py += (ty - py) * 0.06;
    layerEl.style.setProperty('--scene-px', `${px.toFixed(2)}px`);
    layerEl.style.setProperty('--scene-py', `${py.toFixed(2)}px`);
    requestAnimationFrame(loopParallax);
  }
  requestAnimationFrame(loopParallax);

  if (modeToggleBtn) modeToggleBtn.addEventListener('click', toggleMode);
  if (replayBtn) {
    replayBtn.addEventListener('click', () => {
      if (!curTerm) return;
      const ency = window.SOLAR_TERMS_ENCYCLOPEDIA || {};
      renderPoem(curTerm, ency[curTerm.slug], false);
    });
  }

  window.PoetryChoreo = {
    play(term, encyEntry, immediate) {
      renderPoem(term, encyEntry, Boolean(immediate));
    },
    toggleMode,
    setSceneParallax(nx, ny) {
      tx = nx * 8;
      ty = ny * 5;
    }
  };
})();
