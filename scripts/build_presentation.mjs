import fs from 'fs';
import path from 'path';
import vm from 'vm';
import { fileURLToPath } from 'url';
import PptxGenJS from 'pptxgenjs';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, '..');

// Load real single-source-of-truth solar terms & encyclopedia data
function loadWindowGlobal(relPath, globalKey) {
  const code = fs.readFileSync(path.join(ROOT, relPath), 'utf8');
  const ctx = { window: {} };
  vm.runInNewContext(code, ctx);
  return ctx.window[globalKey];
}

const SOLAR_TERMS = loadWindowGlobal('js/solar-terms-data.js', 'SOLAR_TERMS_DATA');
const ENCYCLOPEDIA = loadWindowGlobal('js/solar-terms-encyclopedia.js', 'SOLAR_TERMS_ENCYCLOPEDIA');

// Paths
const P_BG = (name) => path.join(ROOT, 'presentation', 'backdrops', name);
const P_SHOT = (name) => path.join(ROOT, 'presentation', 'shots', name);
const P_CARD = (name) => path.join(ROOT, 'presentation', 'cards', name);
const P_MODEL = (name) => path.join(ROOT, 'assets', 'models', name);
const OUT_PPTX = path.join(ROOT, 'presentation', '物候立体_二十四节气3D沉浸数字特展_项目汇报.pptx');

// Design Tokens — Song-Dynasty Obsidian Ink & Antique Gold Museum System
const C = {
  obsidian: '070B14',
  panel: '0D1424',
  panelDeep: '0A101D',
  panelTint: '131C30',
  gold: 'DFC798',
  goldDim: 'B29E78',
  goldLine: '524530',
  goldLineSoft: '2E2920',
  ivory: 'F5F1E8',
  body: 'DCD6CA',
  muted: 'ABA59B',
  vermilion: 'A82E2A',
  vermilionText: 'E06A60',
  spring: '63A871',
  summer: '389578',
  autumn: 'D99B3B',
  winter: '5B87B8',
  winterText: '74AEEB',
};

const F = {
  serif: 'STSong',
  sans: 'Microsoft YaHei',
  kaiti: 'STKaiti',
  latin: 'Georgia',
};

const SEASON_HEX = {
  spring: C.spring,
  summer: C.summer,
  autumn: C.autumn,
  winter: C.winter,
};

const TOTAL_SLIDES = 13;

const pptx = new PptxGenJS();
pptx.layout = 'LAYOUT_WIDE'; // 13.333" x 7.5"
pptx.author = '物候立体项目组';
pptx.company = '二十四节气 3D 沉浸数字特展';
pptx.subject = '二十四节气 3D 立体可视与微缩场景数字展厅项目汇报';
pptx.title = '物候立体 · 二十四节气 3D 沉浸数字特展项目汇报';

// ---------- Shared Editorial Helpers ----------

function applyBackdrop(slide, fileName) {
  slide.background = { color: C.obsidian };
  slide.addImage({
    path: P_BG(fileName),
    x: 0,
    y: 0,
    w: 13.333,
    h: 7.5,
  });
}

function addMuseumChrome(slide, { idx, chapterEn, titleCn, rightTag }) {
  // Left vermilion chop accent bar
  slide.addShape(pptx.ShapeType.rect, {
    x: 0.65,
    y: 0.36,
    w: 0.065,
    h: 0.60,
    fill: { color: C.vermilion },
    line: { type: 'none' },
  });

  // Eyebrow English chapter label
  slide.addText(`${String(idx - 1).padStart(2, '0')}  /  ${chapterEn}`, {
    x: 0.84,
    y: 0.30,
    w: 7.8,
    h: 0.24,
    fontFace: F.latin,
    fontSize: 9,
    bold: true,
    color: C.goldDim,
    charSpace: 2.2,
    margin: 0,
    valign: 'middle',
  });

  // Main Chinese Songti slide title
  slide.addText(titleCn, {
    x: 0.84,
    y: 0.54,
    w: 8.8,
    h: 0.46,
    fontFace: F.serif,
    fontSize: 22.5,
    bold: true,
    color: C.ivory,
    margin: 0,
    valign: 'middle',
  });

  // Right museum tag
  if (rightTag) {
    slide.addText(rightTag, {
      x: 9.45,
      y: 0.60,
      w: 3.23,
      h: 0.34,
      fontFace: F.sans,
      fontSize: 9.5,
      color: C.goldDim,
      align: 'right',
      valign: 'middle',
      margin: 0,
    });
  }

  // Header gold hairline
  slide.addShape(pptx.ShapeType.line, {
    x: 0.65,
    y: 1.12,
    w: 12.033,
    h: 0,
    line: { color: C.goldLine, width: 0.75 },
  });

  // Footer subtle hairline
  slide.addShape(pptx.ShapeType.line, {
    x: 0.65,
    y: 7.04,
    w: 12.033,
    h: 0,
    line: { color: C.goldLineSoft, width: 0.6 },
  });

  // Footer left brand
  slide.addText('物候立体  ·  二十四节气 3D 沉浸数字特展', {
    x: 0.65,
    y: 7.11,
    w: 6.5,
    h: 0.26,
    fontFace: F.sans,
    fontSize: 8.5,
    color: C.goldDim,
    margin: 0,
    valign: 'middle',
  });

  // Footer right page counter
  slide.addText(`${String(idx).padStart(2, '0')} / ${TOTAL_SLIDES}`, {
    x: 11.4,
    y: 7.11,
    w: 1.28,
    h: 0.26,
    fontFace: F.latin,
    fontSize: 9,
    color: C.goldDim,
    align: 'right',
    margin: 0,
    valign: 'middle',
  });
}

function addFramedImage(slide, { imgPath, x, y, w, h, caption, borderColor = C.goldLine }) {
  // Subtle dark gold-rimmed backing frame (0.04" breathing border)
  const pad = 0.045;
  slide.addShape(pptx.ShapeType.rect, {
    x: x - pad,
    y: y - pad,
    w: w + pad * 2,
    h: h + pad * 2,
    fill: { color: C.panelDeep },
    line: { color: borderColor, width: 0.9 },
  });

  slide.addImage({
    path: imgPath,
    x,
    y,
    w,
    h,
  });

  if (caption) {
    slide.addText(caption, {
      x: x - pad,
      y: y + h + pad + 0.10,
      w: w + pad * 2,
      h: 0.28,
      fontFace: F.sans,
      fontSize: 8.8,
      color: C.goldDim,
      margin: 0,
      valign: 'top',
    });
  }
}

function addFeatureCard(slide, { x, y, w, h, num, title, body, accent = C.gold, numColor = null }) {
  slide.addShape(pptx.ShapeType.rect, {
    x,
    y,
    w,
    h,
    fill: { color: C.panel, transparency: 12 },
    line: { color: C.goldLineSoft, width: 0.75 },
  });

  // Left vertical highlight accent
  slide.addShape(pptx.ShapeType.rect, {
    x,
    y: y + 0.14,
    w: 0.045,
    h: h - 0.28,
    fill: { color: accent },
    line: { type: 'none' },
  });

  const titleX = num ? x + 0.56 : x + 0.20;
  const titleW = num ? w - 0.72 : w - 0.36;

  if (num) {
    slide.addText(num, {
      x: x + 0.16,
      y: y + 0.13,
      w: 0.36,
      h: 0.30,
      fontFace: F.latin,
      fontSize: 13,
      bold: true,
      color: numColor || accent,
      margin: 0,
      valign: 'middle',
    });
  }

  slide.addText(title, {
    x: titleX,
    y: y + 0.13,
    w: titleW,
    h: 0.30,
    fontFace: F.sans,
    fontSize: 11.8,
    bold: true,
    color: C.ivory,
    margin: 0,
    valign: 'middle',
  });

  slide.addText(body, {
    x: x + 0.20,
    y: y + 0.46,
    w: w - 0.36,
    h: h - 0.54,
    fontFace: F.sans,
    fontSize: 9.8,
    color: C.body,
    lineSpacingMultiple: 1.32,
    margin: 0,
    valign: 'top',
  });
}

function addKpiCard(slide, { x, y, w, h, value, unit, label, sub, accent = C.gold, valueColor = null, transparency = 14 }) {
  slide.addShape(pptx.ShapeType.rect, {
    x,
    y,
    w,
    h,
    fill: { color: C.panel, transparency },
    line: { color: C.goldLineSoft, width: 0.75 },
  });
  slide.addShape(pptx.ShapeType.rect, {
    x,
    y,
    w,
    h: 0.04,
    fill: { color: accent },
    line: { type: 'none' },
  });

  slide.addText(
    [
      { text: value, options: { fontFace: F.latin, fontSize: 22, bold: true, color: valueColor || accent } },
      ...(unit ? [{ text: ` ${unit}`, options: { fontFace: F.sans, fontSize: 10.5, bold: true, color: C.ivory } }] : []),
    ],
    {
      x: x + 0.14,
      y: y + 0.12,
      w: w - 0.28,
      h: 0.42,
      margin: 0,
      valign: 'middle',
    }
  );

  slide.addText(label, {
    x: x + 0.14,
    y: y + 0.54,
    w: w - 0.28,
    h: 0.24,
    fontFace: F.sans,
    fontSize: 10,
    bold: true,
    color: C.ivory,
    margin: 0,
    valign: 'middle',
  });

  if (sub) {
    slide.addText(sub, {
      x: x + 0.14,
      y: y + 0.78,
      w: w - 0.28,
      h: h - 0.84,
      fontFace: F.sans,
      fontSize: 8.4,
      color: C.muted,
      margin: 0,
      valign: 'top',
    });
  }
}

// =========================================================================
// SLIDE 1 — COVER (物候立体 · 二十四节气 3D 沉浸数字特展)
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-cover.jpg');

  // Subtle vertical gold rule on far left edge
  s.addShape(pptx.ShapeType.line, {
    x: 0.62,
    y: 0.90,
    w: 0,
    h: 5.75,
    line: { color: C.goldLine, width: 0.75 },
  });

  // Eyebrow English header (compact inside left obsidian zone)
  s.addText('TWENTY-FOUR SOLAR TERMS  ·  3D EXHIBITION', {
    x: 0.92,
    y: 0.96,
    w: 5.0,
    h: 0.28,
    fontFace: F.latin,
    fontSize: 9.0,
    bold: true,
    color: C.gold,
    charSpace: 1.8,
    margin: 0,
  });

  // Vermilion square seal chop ("物候" stacked)
  s.addShape(pptx.ShapeType.rect, {
    x: 0.92,
    y: 1.44,
    w: 0.52,
    h: 0.92,
    fill: { color: C.vermilion },
    line: { color: 'D15A55', width: 0.6 },
  });
  s.addText('物\n候', {
    x: 0.92,
    y: 1.44,
    w: 0.52,
    h: 0.92,
    fontFace: F.serif,
    fontSize: 16,
    bold: true,
    color: C.ivory,
    align: 'center',
    valign: 'middle',
    lineSpacingMultiple: 1.0,
    margin: 0,
  });

  // Hero Display Title
  s.addText('物候立体', {
    x: 1.62,
    y: 1.36,
    w: 4.5,
    h: 1.02,
    fontFace: F.serif,
    fontSize: 46,
    bold: true,
    color: C.ivory,
    charSpace: 4,
    margin: 0,
    valign: 'middle',
  });

  // Subtitle
  s.addText('二十四节气 3D 沉浸数字特展', {
    x: 0.92,
    y: 2.50,
    w: 5.0,
    h: 0.52,
    fontFace: F.serif,
    fontSize: 21.5,
    bold: true,
    color: C.gold,
    charSpace: 1.2,
    margin: 0,
    valign: 'middle',
  });

  // Gold short divider
  s.addShape(pptx.ShapeType.rect, {
    x: 0.92,
    y: 3.16,
    w: 2.0,
    h: 0.03,
    fill: { color: C.gold },
    line: { type: 'none' },
  });

  // Executive description (kept strictly inside x <= 43% obsidian zone)
  s.addText(
    '融合 24 幅 2K 立体微景观原画、24 套 Blender 微缩\nQ 版纯景 3D 模型、WebGL 柔墨切镜着色器与错落\n逐字诗词编排的宋韵东方美学数字展厅。',
    {
      x: 0.92,
      y: 3.36,
      w: 4.85,
      h: 1.08,
      fontFace: F.sans,
      fontSize: 11.2,
      color: C.body,
      lineSpacingMultiple: 1.46,
      margin: 0,
      valign: 'top',
    }
  );

  // 2x2 sleek highlight stat grid strictly inside left dark zone (right edge x = 5.36" = 40.2%)
  const pills = [
    { v: '24 幅', l: '2K 立体微景观原画' },
    { v: '24 套', l: 'Blender Q 版微缩 3D' },
    { v: '48 首', l: '完整古诗词典籍赏析' },
    { v: '0 报错', l: '本地全离线多端实测' },
  ];
  pills.forEach((p, i) => {
    const col = i % 2;
    const row = Math.floor(i / 2);
    const px = 0.92 + col * 2.26;
    const py = 4.60 + row * 0.84;
    s.addShape(pptx.ShapeType.rect, {
      x: px,
      y: py,
      w: 2.12,
      h: 0.72,
      fill: { color: C.panel, transparency: 10 },
      line: { color: C.goldLine, width: 0.7 },
    });
    s.addText(p.v, {
      x: px + 0.14,
      y: py + 0.06,
      w: 1.84,
      h: 0.34,
      fontFace: F.serif,
      fontSize: 16,
      bold: true,
      color: C.gold,
      margin: 0,
      valign: 'middle',
    });
    s.addText(p.l, {
      x: px + 0.14,
      y: py + 0.40,
      w: 1.84,
      h: 0.24,
      fontFace: F.sans,
      fontSize: 8.6,
      color: C.body,
      margin: 0,
      valign: 'middle',
    });
  });

  // Bottom project date & edition line
  s.addText('项目成果综合汇报  ·  2026 年 12 月  ·  全离线高精交互版', {
    x: 0.92,
    y: 6.46,
    w: 5.2,
    h: 0.30,
    fontFace: F.sans,
    fontSize: 9.8,
    color: C.goldDim,
    margin: 0,
    valign: 'middle',
  });
}

// =========================================================================
// SLIDE 2 — 项目立意与美学转型
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 2,
    chapterEn: 'PROJECT VISION & EVOLUTION',
    titleCn: '项目立意与宋韵美学转型',
    rightTag: '从信息面板到数字博物展厅',
  });

  // Left thesis banner
  s.addText('以“一景一诗一器物”为纲，重塑东方节气交互范式', {
    x: 0.65,
    y: 1.34,
    w: 4.75,
    h: 0.56,
    fontFace: F.serif,
    fontSize: 14.5,
    bold: true,
    color: C.gold,
    lineSpacingMultiple: 1.25,
    margin: 0,
    valign: 'middle',
  });

  const pillars = [
    {
      num: '01',
      title: '主舞台极简去噪，突出诗景合一',
      body: '移除早期遮挡画面的卡片面板与悬浮 3D 小窗，主界面仅保留全幅 2K 立体微景观、大气错落竖排诗词与无框宋韵题款，实现博物馆级沉浸留白。',
      accent: C.gold,
      numColor: C.gold,
    },
    {
      num: '02',
      title: '微缩 Q 版纯景 3D 收纳至专属子界面',
      body: '拒绝人形玩偶与豆豆眼手办，以“青瓷鎏金圆台 + 饱满圆角建筑地貌”重制全部 24 套纯景 3D 模型，按需于「微缩 3D」与「详情」中赏玩。',
      accent: C.vermilion,
      numColor: C.vermilionText,
    },
    {
      num: '03',
      title: '柔光缓动切镜与全周期典籍闭环',
      body: '放弃刺眼炫光转场，打造 1.45s 柔墨/轻纱 WebGL 着色器，并完整补齐 24 节气天文三候、民俗食养、农谚与 48 首完整古诗词鉴赏体系。',
      accent: C.spring,
      numColor: C.spring,
    },
  ];
  pillars.forEach((item, i) => {
    addFeatureCard(s, {
      x: 0.65,
      y: 2.02 + i * 1.64,
      w: 4.72,
      h: 1.50,
      num: item.num,
      title: item.title,
      body: item.body,
      accent: item.accent,
      numColor: item.numColor,
    });
  });

  // Right live screenshot (exact 1.600 ratio: 6.96 x 4.35 -> bottom 5.75, caption at 5.90, bar 6.26..6.80 flush with Card 03 6.80!)
  addFramedImage(s, {
    imgPath: P_SHOT('shot-main-daxue.png'),
    x: 5.72,
    y: 1.40,
    w: 6.96,
    h: 4.35,
    caption: '主舞台实景截图 · 「大雪」1440×900 — 全幅 2K 雪阁灯笼微景观、错落逐字诗词与底部 24 节气胶片坞',
    borderColor: C.goldDim,
  });

  // Bottom-right subtle highlight strip (bottom at 6.80" flush with left Card 03)
  s.addShape(pptx.ShapeType.rect, {
    x: 5.68,
    y: 6.26,
    w: 7.04,
    h: 0.54,
    fill: { color: C.panel, transparency: 14 },
    line: { color: C.goldLineSoft, width: 0.7 },
  });
  s.addText(
    '核心视觉基调：玄墨宣云 #070B14  ·  古鎏香槟金 #DFC798  ·  朱砂印泥 #A82E2A  ·  宣纸象牙白 #F5F1E8',
    {
      x: 5.82,
      y: 6.26,
      w: 6.76,
      h: 0.54,
      fontFace: F.sans,
      fontSize: 9.1,
      color: C.gold,
      valign: 'middle',
      margin: 0,
    }
  );
}

// =========================================================================
// SLIDE 3 — 四时色彩与 2K 超清视觉体系
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 3,
    chapterEn: 'FOUR SEASONS & 2K VISUAL SYSTEM',
    titleCn: '四时中国传统色与 2K 超清视觉体系',
    rightTag: '2560×1440 Lanczos3 + YCbCr 高清化',
  });

  // Top 4 seasonal palette cards
  const seasons = [
    { name: '春生 · 苍绿青瓷', sub: '立春 → 谷雨 · 青釉与新绿', hex: C.spring, tags: '315° – 30°' },
    { name: '夏长 · 碧荷流萤', sub: '立夏 → 大暑 · 翠荷与暖莲', hex: C.summer, tags: '45° – 120°' },
    { name: '秋收 · 鎏金丹枫', sub: '立秋 → 霜降 · 霜枫与金稻', hex: C.autumn, tags: '135° – 210°' },
    { name: '冬藏 · 霁雪暖灯', sub: '立冬 → 大寒 · 冰蓝与烛红', hex: C.winter, tags: '225° – 300°' },
  ];
  seasons.forEach((se, i) => {
    const sx = 0.65 + i * 3.05;
    s.addShape(pptx.ShapeType.rect, {
      x: sx,
      y: 1.30,
      w: 2.88,
      h: 0.84,
      fill: { color: C.panel, transparency: 14 },
      line: { color: C.goldLineSoft, width: 0.7 },
    });
    s.addShape(pptx.ShapeType.rect, {
      x: sx + 0.14,
      y: 1.48,
      w: 0.16,
      h: 0.48,
      fill: { color: se.hex },
      line: { type: 'none' },
    });
    s.addText(se.name, {
      x: sx + 0.40,
      y: 1.38,
      w: 1.78,
      h: 0.30,
      fontFace: F.sans,
      fontSize: 10.5,
      bold: true,
      color: C.ivory,
      margin: 0,
      valign: 'middle',
    });
    s.addText(se.tags, {
      x: sx + 2.08,
      y: 1.38,
      w: 0.70,
      h: 0.30,
      fontFace: F.latin,
      fontSize: 8.3,
      color: C.goldDim,
      align: 'right',
      margin: 0,
      valign: 'middle',
    });
    s.addText(se.sub, {
      x: sx + 0.40,
      y: 1.72,
      w: 2.38,
      h: 0.30,
      fontFace: F.sans,
      fontSize: 8.6,
      color: C.muted,
      margin: 0,
      valign: 'middle',
    });
  });

  // 8 curated hero 2K artworks in crisp 4x2 grid (exact 16:9 images)
  const heroSlugs = [
    '01-lichun', '05-qingming', '10-xiazhi', '12-dashu',
    '16-qiufen', '18-shuangjiang', '21-daxue', '24-dahan',
  ];
  const heroTerms = heroSlugs.map((slug) => SOLAR_TERMS.find((t) => t.slug === slug));

  const cardW = 2.872;
  const imgH = +(cardW / (16 / 9)).toFixed(4); // 1.6155" exact 16:9
  const labelH = 0.44;
  const gapX = 0.18;
  const gapY = 0.22;

  heroTerms.forEach((t, idx) => {
    const col = idx % 4;
    const row = Math.floor(idx / 4);
    const x = 0.65 + col * (cardW + gapX);
    const y = 2.32 + row * (imgH + labelH + gapY);
    const sHex = SEASON_HEX[t.seasonKey] || C.gold;

    // Backing frame
    s.addShape(pptx.ShapeType.rect, {
      x,
      y,
      w: cardW,
      h: imgH + labelH,
      fill: { color: C.panelDeep },
      line: { color: C.goldLineSoft, width: 0.75 },
    });

    // Crisp 16:9 image
    s.addImage({
      path: P_CARD(`${t.slug}.jpg`),
      x,
      y,
      w: cardW,
      h: imgH,
    });

    // Tiny season color bar on bottom label
    s.addShape(pptx.ShapeType.rect, {
      x: x + 0.10,
      y: y + imgH + 0.12,
      w: 0.055,
      h: 0.20,
      fill: { color: sHex },
      line: { type: 'none' },
    });

    // Term name + solar longitude
    s.addText(`${t.name}`, {
      x: x + 0.22,
      y: y + imgH + 0.05,
      w: 0.90,
      h: 0.34,
      fontFace: F.serif,
      fontSize: 12.5,
      bold: true,
      color: C.ivory,
      margin: 0,
      valign: 'middle',
    });

    const shortMat = t.materials.split('·')[0].trim();
    s.addText(`黄经 ${t.deg}°  ·  ${shortMat}`, {
      x: x + 0.88,
      y: y + imgH + 0.05,
      w: cardW - 0.98,
      h: 0.34,
      fontFace: F.sans,
      fontSize: 8.2,
      color: C.goldDim,
      align: 'right',
      margin: 0,
      valign: 'middle',
    });
  });

  // Concise technical pipeline footer note
  s.addText(
    '高清化工艺：全 24 幅原生立体原画统一经 Lanczos3 重采样与 YCbCr 亮度通道微锐化升级至 2560×1440 (2K)，总容量 17.09 MB，兼顾大屏细腻纹理与 WebGL 流畅帧率。',
    {
      x: 0.65,
      y: 6.68,
      w: 12.03,
      h: 0.28,
      fontFace: F.sans,
      fontSize: 8.8,
      color: C.muted,
      margin: 0,
      valign: 'middle',
    }
  );
}

// =========================================================================
// SLIDE 4 — 全 24 节气 2K 立体视觉典藏全卷 (6×4 MATRIX)
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 4,
    chapterEn: 'COMPLETE 24-TERM ARCHIVE',
    titleCn: '全 24 节气 2K 立体原画全卷总览',
    rightTag: '一节一景 · 太阳黄经 315° 至 300° 全覆盖',
  });

  // Compact season legend row above matrix
  const rowLabels = [
    { label: '春生六气 (立春 — 谷雨)', color: C.spring },
    { label: '夏长六气 (立夏 — 大暑)', color: C.summer },
    { label: '秋收六气 (立秋 — 霜降)', color: C.autumn },
    { label: '冬藏六气 (立冬 — 大寒)', color: C.winter },
  ];
  rowLabels.forEach((rl, i) => {
    const lx = 0.65 + i * 3.04;
    s.addShape(pptx.ShapeType.rect, {
      x: lx,
      y: 1.24,
      w: 0.13,
      h: 0.13,
      fill: { color: rl.color },
      line: { type: 'none' },
    });
    s.addText(rl.label, {
      x: lx + 0.21,
      y: 1.18,
      w: 2.70,
      h: 0.25,
      fontFace: F.sans,
      fontSize: 8.8,
      color: C.body,
      margin: 0,
      valign: 'middle',
    });
  });

  // 6 columns x 4 rows exact 16:9 tiles with generous 0.24" clearance above footer hairline (7.04")
  const cols = 6;
  const gapX = 0.18;
  const gapY = 0.08;
  const tileW = +((12.033 - gapX * (cols - 1)) / cols).toFixed(4); // 1.8555"
  const imgH = +(tileW / (16 / 9)).toFixed(4); // 1.0437" exact 16:9
  const capH = 0.21;
  const startY = 1.52;

  SOLAR_TERMS.forEach((t, idx) => {
    const col = idx % cols;
    const row = Math.floor(idx / cols);
    const x = 0.65 + col * (tileW + gapX);
    const y = startY + row * (imgH + capH + gapY);
    const sHex = SEASON_HEX[t.seasonKey] || C.gold;

    s.addShape(pptx.ShapeType.rect, {
      x,
      y,
      w: tileW,
      h: imgH + capH,
      fill: { color: C.panelDeep },
      line: { color: C.goldLineSoft, width: 0.55 },
    });

    s.addImage({
      path: P_CARD(`${t.slug}.jpg`),
      x,
      y,
      w: tileW,
      h: imgH,
    });

    // Tiny season color indicator dot
    s.addShape(pptx.ShapeType.rect, {
      x: x + 0.06,
      y: y + imgH + 0.06,
      w: 0.045,
      h: 0.10,
      fill: { color: sHex },
      line: { type: 'none' },
    });

    s.addText(`${String(t.id).padStart(2, '0')} ${t.name}`, {
      x: x + 0.14,
      y: y + imgH,
      w: 1.04,
      h: capH,
      fontFace: F.sans,
      fontSize: 8.2,
      bold: true,
      color: C.ivory,
      margin: 0,
      valign: 'middle',
    });

    s.addText(`${t.deg}°`, {
      x: x + 1.24,
      y: y + imgH,
      w: tileW - 1.30,
      h: capH,
      fontFace: F.latin,
      fontSize: 7.8,
      color: C.goldDim,
      align: 'right',
      margin: 0,
      valign: 'middle',
    });
  });
}

// =========================================================================
// SLIDE 5 — Blender 4.3 全 24 套微缩 Q 版 3D 场景建模
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 5,
    chapterEn: '3D SCENE MODELING · BLENDER 4.3',
    titleCn: 'Blender 4.3 全 24 套微缩 Q 版纯景 3D 建模',
    rightTag: '全场景程序化建模 · 拒绝粗糙低模与玩偶',
  });

  // Left hero: cycles_qmini_24sheet.png (1800x1200 exact 1.500 ratio -> 7.65 x 5.10)
  addFramedImage(s, {
    imgPath: P_MODEL('cycles_qmini_24sheet.png'),
    x: 0.65,
    y: 1.40,
    w: 7.65,
    h: 5.10,
    caption: 'Blender 4.3 Cycles 棚拍 24 节气全景图谱 — 每款均为独立微缩景观圆台，统一青瓷鎏金基座语言',
    borderColor: C.goldDim,
  });

  // Right spec column
  const rx = 8.56;
  const rw = 4.12;

  // 2 compact KPI cards side by side
  addKpiCard(s, {
    x: rx,
    y: 1.36,
    w: 1.98,
    h: 1.12,
    value: '24',
    unit: '套独立模型',
    label: '全节气 GLB 资产',
    sub: '单件 121–302 KB',
    accent: C.gold,
  });
  addKpiCard(s, {
    x: rx + 2.14,
    y: 1.36,
    w: 1.98,
    h: 1.12,
    value: '4.46',
    unit: 'MB',
    label: '全套 3D 总容量',
    sub: 'Web 端毫秒级加载',
    accent: C.spring,
  });

  const modelPoints = [
    {
      num: '01',
      title: '纯景微缩 Q 版美学规范',
      body: '严格遵循纯景审美：零人物玩偶、零豆豆眼与腮红，将 Q 版圆润饱满比例全部倾注于亭台、古桥、霜树与青瓷圆台之中。',
      accent: C.gold,
      numColor: C.gold,
    },
    {
      num: '02',
      title: '1,317 行参数化精修脚本',
      body: '依托 build_qmini_scenes.py 调用 Blender 4.3 倒角细分、车削与放样，彻底告别早期粗糙低模观感。',
      accent: C.autumn,
      numColor: C.autumn,
    },
    {
      num: '03',
      title: '工程源码与运行时双交付',
      body: '完整保留 SolarTerms_24_QMini_Master.blend 可编辑工程总档，并标准化导出 24 份 PBR 材质完备的 .glb 运行时模型。',
      accent: C.winter,
      numColor: C.winterText,
    },
  ];
  modelPoints.forEach((mp, i) => {
    addFeatureCard(s, {
      x: rx,
      y: 2.64 + i * 1.40,
      w: rw,
      h: 1.28,
      num: mp.num,
      title: mp.title,
      body: mp.body,
      accent: mp.accent,
      numColor: mp.numColor,
    });
  });
}

// =========================================================================
// SLIDE 6 — 3D 微缩场景精细度近景品鉴
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 6,
    chapterEn: 'CLOSE-UP CRAFT & PBR MATERIALS',
    titleCn: '微缩 Q 版 3D 场景精细度近景品鉴',
    rightTag: 'Cycles 棚拍 2×2 四时代表作微距审计',
  });

  // Left hero: cycles_qmini_4hero_closeup.png (1400x1120 exact 1.250 ratio -> 6.45 x 5.16)
  addFramedImage(s, {
    imgPath: P_MODEL('cycles_qmini_4hero_closeup.png'),
    x: 0.65,
    y: 1.38,
    w: 6.45,
    h: 5.16,
    caption: '四时代表节气 Cycles 近景微距 · 左上清明 / 右上夏至 / 左下秋分 / 右下大雪（含二次精修覆雪冠与柔柳带）',
    borderColor: C.goldDim,
  });

  // Right 4 craft breakdown cards (100% pixel-accurate to visible 2x2 Cycles close-ups)
  const crafts = [
    {
      num: '春',
      title: '清明 · 弧形柔柳与乌篷石桥台',
      body: '以平滑曲面柳丝带取代僵硬三角片，搭配微拱石桥、乌篷小舟与汝窑清漆高光，还原江南清明细雨润物之境。',
      accent: C.spring,
      numColor: C.spring,
    },
    {
      num: '夏',
      title: '夏至 · 鎏金日晷与果冻青荷池',
      body: '采用高透射果冻碧水（Roughness 0.08）、重瓣粉莲与圆润卷边荷叶，托举中央拉丝鎏金日晷，凝练仲夏正午光影。',
      accent: C.summer,
      numColor: C.summer,
    },
    {
      num: '秋',
      title: '秋分 · 鎏金浑仪与玉璧秋月台',
      body: '拉丝香槟金同心浑仪环（Metallic 0.88）怀抱温润玉璧圆月，拾级金阶与微霜青台相映，尽显昼夜平分仪典感。',
      accent: C.autumn,
      numColor: C.autumn,
    },
    {
      num: '冬',
      title: '大雪 · 悬垂覆雪飞檐与暖光赤灯',
      body: '专项精修屋脊覆雪厚度与悬垂弧度（零穿模），屋檐下悬挂自发光暖红宫灯，与寒蓝雪溪构成冷暖视觉焦点。',
      accent: C.winter,
      numColor: C.winterText,
    },
  ];
  crafts.forEach((cr, i) => {
    addFeatureCard(s, {
      x: 7.38,
      y: 1.36 + i * 1.36,
      w: 5.30,
      h: 1.24,
      num: cr.num,
      title: cr.title,
      body: cr.body,
      accent: cr.accent,
      numColor: cr.numColor,
    });
  });
}

// =========================================================================
// SLIDE 7 — 主界面核心亮点：大气错落竖排与逐字墨晕诗词
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 7,
    chapterEn: 'POETRY CHOREOGRAPHY ENGINE',
    titleCn: '主舞台核心亮点：大气错落竖排与逐字墨晕诗词',
    rightTag: 'poetry-choreo.js · 韵律动态排版系统',
  });

  // Left live screenshot: shot-main-qingming.png (exact 1.600 ratio -> 7.04 x 4.40)
  addFramedImage(s, {
    imgPath: P_SHOT('shot-main-qingming.png'),
    x: 0.65,
    y: 1.40,
    w: 7.04,
    h: 4.40,
    caption: '主舞台实景截图 · 「清明」1440×900 — 四列右起竖排，每句落位高低起伏，主次字号与诗眼错落有致',
    borderColor: C.goldDim,
  });

  // Poetic callout bar underneath screenshot
  s.addShape(pptx.ShapeType.rect, {
    x: 0.61,
    y: 6.22,
    w: 7.12,
    h: 0.62,
    fill: { color: C.panel, transparency: 14 },
    line: { color: C.goldLineSoft, width: 0.7 },
  });
  s.addText('“清明时节雨纷纷，路上行人欲断魂。借问酒家何处有，牧童遥指杏花村。”', {
    x: 0.78,
    y: 6.26,
    w: 6.78,
    h: 0.30,
    fontFace: F.kaiti,
    fontSize: 12,
    color: C.gold,
    margin: 0,
    valign: 'middle',
  });
  s.addText('逐字墨晕演进：96ms/字节奏  ·  175ms 列间停顿  ·  诗眼关键词自动提亮放大至 1.24×', {
    x: 0.78,
    y: 6.54,
    w: 6.78,
    h: 0.24,
    fontFace: F.sans,
    fontSize: 8.4,
    color: C.muted,
    margin: 0,
    valign: 'middle',
  });

  // Right 4 technical choreography cards (bottom 6.84" flush with left callout box)
  const choreo = [
    {
      num: '01',
      title: '句句高低起伏，告别齐平呆板',
      body: '每句独立编排 0px – 86px 阶梯式垂直起势，相邻诗列无一平齐，形成宛如远山眉黛、烟水起伏的东方题画长卷构图。',
      accent: C.gold,
      numColor: C.gold,
    },
    {
      num: '02',
      title: '大气主次字阶与诗眼微光',
      body: '正文字号放大至 23–30px（焦点句达 35px+），依据意象权重分配 0.86× – 1.18× 比例，并对「雨、杏、雪、月」等诗眼加施鎏金光晕。',
      accent: C.vermilion,
      numColor: C.vermilionText,
    },
    {
      num: '03',
      title: '严格逐字墨晕淡入与清风呼吸',
      body: '摒弃杂乱飞散动效，每一字从宣纸暗处以 96ms 节律由上至下缓缓沁润显形，落定后保留极轻微的垂向气息律动。',
      accent: C.spring,
      numColor: C.spring,
    },
    {
      num: '04',
      title: '错落 / 平齐双模式一键切换',
      body: '底部工具栏提供「切至平齐 / 错落」（P 键）与「重演」（Space），随时对比古典卷轴韵律与端庄规整排版。',
      accent: C.winter,
      numColor: C.winterText,
    },
  ];
  choreo.forEach((ch, i) => {
    addFeatureCard(s, {
      x: 7.98,
      y: 1.36 + i * 1.40,
      w: 4.70,
      h: 1.28,
      num: ch.num,
      title: ch.title,
      body: ch.body,
      accent: ch.accent,
      numColor: ch.numColor,
    });
  });
}

// =========================================================================
// SLIDE 8 — WebGL 柔和切镜与 60fps 物候粒子系统
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 8,
    chapterEn: 'WEBGL SHADERS & ATMOSPHERE',
    titleCn: 'WebGL 柔和切镜着色器与 60fps 物候粒子',
    rightTag: 'webgl-stage.js + particles.js + 2K 东方纹样',
  });

  // Top section label
  s.addText('四套定制柔和 GLSL 片段着色器（1.45s Quintic 五次方缓动 · 零刺眼闪白 · 伴随微视差与宣纸胶片微粒）', {
    x: 0.65,
    y: 1.26,
    w: 12.03,
    h: 0.28,
    fontFace: F.sans,
    fontSize: 10,
    bold: true,
    color: C.gold,
    margin: 0,
    valign: 'middle',
  });

  // 4 horizontal shader cards
  const shaders = [
    {
      code: 'INK',
      name: '柔墨 · 水墨晕染',
      desc: '基于多频 FBM 噪声构建宣纸水墨前沿，边缘柔光微透而不泛白，如古画卷缓缓洇开。',
      accent: C.gold,
    },
    {
      code: 'SCROLL',
      name: '轻纱 · 画卷轻启',
      desc: '模拟素绫轻纱自右向左舒展揭幕，伴随柔羽化暗边过渡，致敬中国古典手卷观画礼仪。',
      accent: C.spring,
    },
    {
      code: 'VORTEX',
      name: '云移 · 轻风旋雾',
      desc: '极克制的低幅流云微旋与径向羽化叠加，彻底取消刺眼强光脉冲，带来清风拂面般的时令轮转。',
      accent: C.autumn,
    },
    {
      code: 'PRISM',
      name: '玉雾 · 琉璃薄岚',
      desc: '微距玉石折光与极淡色散柔雾过渡，凸显青瓷与冰晶质感，同时严格压控峰值亮度保障护眼观感。',
      accent: C.winter,
    },
  ];
  shaders.forEach((sh, i) => {
    const sx = 0.65 + i * 3.05;
    s.addShape(pptx.ShapeType.rect, {
      x: sx,
      y: 1.60,
      w: 2.88,
      h: 1.94,
      fill: { color: C.panel, transparency: 12 },
      line: { color: C.goldLineSoft, width: 0.75 },
    });
    s.addShape(pptx.ShapeType.rect, {
      x: sx,
      y: 1.60,
      w: 2.88,
      h: 0.045,
      fill: { color: sh.accent },
      line: { type: 'none' },
    });
    s.addText(sh.code, {
      x: sx + 0.16,
      y: 1.72,
      w: 1.20,
      h: 0.24,
      fontFace: F.latin,
      fontSize: 8.8,
      bold: true,
      color: sh.accent === C.winter ? C.winterText : sh.accent,
      charSpace: 2,
      margin: 0,
    });
    s.addText(sh.name, {
      x: sx + 0.16,
      y: 1.98,
      w: 2.56,
      h: 0.34,
      fontFace: F.serif,
      fontSize: 13.5,
      bold: true,
      color: C.ivory,
      margin: 0,
      valign: 'middle',
    });
    s.addText(sh.desc, {
      x: sx + 0.16,
      y: 2.38,
      w: 2.56,
      h: 1.04,
      fontFace: F.sans,
      fontSize: 9.2,
      color: C.body,
      lineSpacingMultiple: 1.35,
      margin: 0,
      valign: 'top',
    });
  });

  // Bottom Left Panel: 6-mode 60fps Particle System + Pentatonic Audio
  s.addShape(pptx.ShapeType.rect, {
    x: 0.65,
    y: 3.76,
    w: 6.18,
    h: 3.04,
    fill: { color: C.panel, transparency: 14 },
    line: { color: C.goldLineSoft, width: 0.75 },
  });
  s.addText('60fps 六态物候粒子引擎 & 五声音阶听觉氛围', {
    x: 0.85,
    y: 3.92,
    w: 5.80,
    h: 0.34,
    fontFace: F.sans,
    fontSize: 11.5,
    bold: true,
    color: C.gold,
    margin: 0,
    valign: 'middle',
  });

  const pModes = [
    { t: '花瓣 petals', s: '立春 / 惊蛰 / 谷雨', c: C.spring },
    { t: '细雨 rain', s: '雨水 / 清明 / 芒种', c: '64A9BA' },
    { t: '流萤 fireflies', s: '立夏 / 夏至 / 大暑', c: C.summer },
    { t: '霜叶 leaves', s: '立秋 / 秋分 / 霜降', c: C.autumn },
    { t: '飞雪 snow', s: '小雪 / 大雪 / 小寒', c: C.winter },
    { t: '暖烬 embers', s: '冬至 / 大寒 / 围炉', c: C.vermilion },
  ];
  pModes.forEach((pm, idx) => {
    const col = idx % 2;
    const row = Math.floor(idx / 2);
    const px = 0.85 + col * 2.94;
    const py = 4.38 + row * 0.58;
    s.addShape(pptx.ShapeType.rect, {
      x: px,
      y: py,
      w: 2.78,
      h: 0.46,
      fill: { color: C.panelDeep },
      line: { color: C.goldLineSoft, width: 0.6 },
    });
    s.addShape(pptx.ShapeType.rect, {
      x: px + 0.08,
      y: py + 0.13,
      w: 0.06,
      h: 0.20,
      fill: { color: pm.c },
      line: { type: 'none' },
    });
    s.addText(pm.t, {
      x: px + 0.22,
      y: py,
      w: 1.24,
      h: 0.46,
      fontFace: F.sans,
      fontSize: 9.0,
      bold: true,
      color: C.ivory,
      margin: 0,
      valign: 'middle',
    });
    s.addText(pm.s, {
      x: px + 1.34,
      y: py,
      w: 1.36,
      h: 0.46,
      fontFace: F.sans,
      fontSize: 8.2,
      color: C.muted,
      align: 'right',
      margin: 0,
      valign: 'middle',
    });
  });

  s.addText('原生 Web Audio API 实时合成「宫·商·角·徵·羽」五声音阶清音，随黄经递增，零音频体积开销。', {
    x: 0.85,
    y: 6.24,
    w: 5.80,
    h: 0.36,
    fontFace: F.sans,
    fontSize: 8.6,
    color: C.body,
    margin: 0,
    valign: 'middle',
  });

  // Bottom Right Panel: Bespoke 2K Oriental UI Textures
  s.addShape(pptx.ShapeType.rect, {
    x: 7.05,
    y: 3.76,
    w: 5.63,
    h: 3.04,
    fill: { color: C.panel, transparency: 14 },
    line: { color: C.goldLineSoft, width: 0.75 },
  });
  s.addText('专属定制 2K 东方 UI 纹样材质 (assets/ui/)', {
    x: 7.25,
    y: 3.92,
    w: 5.25,
    h: 0.34,
    fontFace: F.sans,
    fontSize: 11.5,
    bold: true,
    color: C.gold,
    margin: 0,
    valign: 'middle',
  });

  // Left square texture: astrolabe-halo (exact 1:1 -> 1.72 x 1.72)
  addFramedImage(s, {
    imgPath: P_CARD('ui-astrolabe.jpg'),
    x: 7.30,
    y: 4.42,
    w: 1.72,
    h: 1.72,
    borderColor: C.goldLine,
  });
  s.addText('古铜星盘金晕 (2048×2048)\nCSS mix-blend-mode: screen', {
    x: 7.24,
    y: 6.24,
    w: 1.86,
    h: 0.44,
    fontFace: F.sans,
    fontSize: 8.0,
    color: C.muted,
    align: 'center',
    lineSpacingMultiple: 1.25,
    margin: 0,
  });

  // Right 16:9 texture: xuan-cloud-bg (exact 16:9 -> 3.06 x 1.721)
  addFramedImage(s, {
    imgPath: P_CARD('ui-xuan.jpg'),
    x: 9.34,
    y: 4.42,
    w: 3.06,
    h: 1.721,
    borderColor: C.goldLine,
  });
  s.addText('玄墨宣纸云气底纹 (2560×1440)\n贯穿全站子界面、典籍详情与 PPT 视觉底色', {
    x: 9.28,
    y: 6.24,
    w: 3.18,
    h: 0.44,
    fontFace: F.sans,
    fontSize: 8.0,
    color: C.muted,
    align: 'center',
    lineSpacingMultiple: 1.25,
    margin: 0,
  });
}

// =========================================================================
// SLIDE 9 — 子界面一：专属「微缩 Q 版 3D 景匣」
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 9,
    chapterEn: 'SUBPAGE I · Q-MINIATURE 3D VIEWER',
    titleCn: '子界面一：专属「微缩 Q 版 3D 景匣」互动鉴赏',
    rightTag: '快捷键 3  ·  离线本地 Three.js PBR 渲染',
  });

  // Left live screenshot: shot-mini3d.png (exact 1.600 ratio -> 7.28 x 4.55)
  addFramedImage(s, {
    imgPath: P_SHOT('shot-mini3d.png'),
    x: 0.65,
    y: 1.44,
    w: 7.28,
    h: 4.55,
    caption: '子界面实景截图 · 「微缩 Q 版景匣 · 大雪」1440×900 — 暖阳柔棚 PBR 影棚实时渲染与 360° 轨道交互',
    borderColor: C.goldDim,
  });

  // Subtle bottom badge under screenshot
  s.addShape(pptx.ShapeType.rect, {
    x: 0.61,
    y: 6.38,
    w: 7.36,
    h: 0.44,
    fill: { color: C.panel, transparency: 14 },
    line: { color: C.goldLineSoft, width: 0.65 },
  });
  s.addText('架构原则：主界面零 3D 遮挡 · 点击「微缩3D」或按「3」即时唤起独立景匣，兼顾诗意与可玩性', {
    x: 0.78,
    y: 6.38,
    w: 7.02,
    h: 0.44,
    fontFace: F.sans,
    fontSize: 9.0,
    color: C.gold,
    valign: 'middle',
    margin: 0,
  });

  // Right 4 breakdown cards
  const viewerPts = [
    {
      num: '01',
      title: '100% 本地离线 Three.js ESM',
      body: '内置本地 Three.js、GLTFLoader、OrbitControls 与 RoomEnvironment，彻底消除外网 CDN 断连与白屏隐患。',
      accent: C.gold,
    },
    {
      num: '02',
      title: '电影级 ACESFilmic PBR 影棚',
      body: '实时计算环境反射、青瓷釉面清漆、香槟金金属度与灯笼暖光，让微缩 Q 版模型在浏览器中呈现逼真手办级质感。',
      accent: C.autumn,
    },
    {
      num: '03',
      title: '三档光影 + 线框拓扑检视',
      body: '支持「暖阳柔棚 / 玉月清辉 / 博物白棚」三套影棚光一键切换，并配备线框检视、自动慢旋与双指/滚轮视角缩放。',
      accent: C.winter,
      numColor: C.winterText,
    },
    {
      num: '04',
      title: '原生 .glb 模型文件一键下载',
      body: '景匣内直接提供当前节气 3D 原件下载，便于二次创作、AR 展示或切片打印实体桌面微景观文创。',
      accent: C.spring,
      numColor: C.spring,
    },
  ];
  viewerPts.forEach((vp, i) => {
    addFeatureCard(s, {
      x: 8.20,
      y: 1.40 + i * 1.38,
      w: 4.48,
      h: 1.28,
      num: vp.num,
      title: vp.title,
      body: vp.body,
      accent: vp.accent,
      numColor: vp.numColor || vp.accent,
    });
  });
}

// =========================================================================
// SLIDE 10 — 子界面二：二十四节气知识与诗词典籍详情页
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 10,
    chapterEn: 'SUBPAGE II · ENCYCLOPEDIA & ANTHOLOGY',
    titleCn: '子界面二：二十四节气知识与诗词典籍详情页',
    rightTag: '快捷键 D  ·  完整涵盖 24 节气文化与文学体系',
  });

  // Top 5 KPI metric cards spanning 12.03"
  const kpis = [
    { v: '24', u: '节气', l: '天文黄经综述', s: '公历时令与太阳视位置', c: C.gold, vc: C.gold },
    { v: '72', u: '物候', l: '传统三候详释', s: '每节气三候白话精解', c: C.spring, vc: C.spring },
    { v: '72', u: '民俗', l: '非遗与时令食俗', s: '节气传统礼俗与养生', c: C.summer, vc: C.summer },
    { v: '48', u: '农谚', l: '农事气象谚语', s: '民间农耕经验精华', c: C.autumn, vc: C.autumn },
    { v: '48', u: '古诗', l: '完整名篇赏析', s: '每节气精选双诗及评注', c: C.vermilion, vc: C.vermilionText },
  ];
  const kw = 2.27;
  const kgap = 0.17;
  kpis.forEach((k, i) => {
    addKpiCard(s, {
      x: 0.65 + i * (kw + kgap),
      y: 1.30,
      w: kw,
      h: 1.06,
      value: k.v,
      unit: k.u,
      label: k.l,
      sub: k.s,
      accent: k.c,
      valueColor: k.vc,
    });
  });

  // Dual side-by-side 16:10 live screenshots (exact 1.600 ratio -> 5.84 x 3.65 each!)
  addFramedImage(s, {
    imgPath: P_SHOT('shot-detail-top.png'),
    x: 0.65,
    y: 2.58,
    w: 5.84,
    h: 3.65,
    caption: '上半卷实景 · 2K 节气头图 + 嵌入式可交互 3D 景匣 + 天文历法与物候三候卡片',
    borderColor: C.goldDim,
  });

  addFramedImage(s, {
    imgPath: P_SHOT('shot-detail-poetry.png'),
    x: 6.84,
    y: 2.58,
    w: 5.84,
    h: 3.65,
    caption: '下半卷实景 · 传统民俗与非遗、四时养生食俗、节气农谚与两首完整古诗词深度鉴赏',
    borderColor: C.goldDim,
  });

  // Bottom engineering note
  s.addText(
    '体验细节：详情页内置上一/下一节气连读翻卷导航，并通过独立 Three.js 实例安全隔离渲染上下文，进出切换零闪烁、零 WebGL 资源泄漏。',
    {
      x: 0.65,
      y: 6.66,
      w: 12.03,
      h: 0.28,
      fontFace: F.sans,
      fontSize: 8.8,
      color: C.muted,
      margin: 0,
      valign: 'middle',
    }
  );
}

// =========================================================================
// SLIDE 11 — 全站交互导航与零构建技术架构
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 11,
    chapterEn: 'INTERACTION & ARCHITECTURE',
    titleCn: '三维黄道星盘导航与零构建工程架构',
    rightTag: '全端自适应实测 · 0 控制台报错',
  });

  // Left top: shot-wheel.png (exact 1.600 ratio -> 6.16 x 3.85)
  addFramedImage(s, {
    imgPath: P_SHOT('shot-wheel.png'),
    x: 0.65,
    y: 1.42,
    w: 6.16,
    h: 3.85,
    caption: '实景截图 · 「黄道二十四星盘」三维倾角浑仪交互（悬停实时预览、点击直达对应节气）',
    borderColor: C.goldDim,
  });

  // Left bottom: Keyboard shortcuts panel
  s.addShape(pptx.ShapeType.rect, {
    x: 0.61,
    y: 5.72,
    w: 6.24,
    h: 1.12,
    fill: { color: C.panel, transparency: 14 },
    line: { color: C.goldLineSoft, width: 0.75 },
  });
  s.addText('全站快捷键与多模态导航体系', {
    x: 0.80,
    y: 5.82,
    w: 5.86,
    h: 0.28,
    fontFace: F.sans,
    fontSize: 10.2,
    bold: true,
    color: C.gold,
    margin: 0,
    valign: 'middle',
  });
  s.addText(
    '← / →  前后切换节气    ·    P  诗词错落/平齐    ·    Space  重演逐字淡入\n3  微缩 Q 版 3D 景匣    ·    D  知识诗词详情    ·    W  黄道星盘    ·    G  全卷    ·    F  全屏',
    {
      x: 0.80,
      y: 6.14,
      w: 5.86,
      h: 0.62,
      fontFace: F.sans,
      fontSize: 9.0,
      color: C.body,
      lineSpacingMultiple: 1.45,
      margin: 0,
      valign: 'top',
    }
  );

  // Right: Styled Technical Architecture & Verification Table
  s.addText('核心技术栈与全端质量审计清单', {
    x: 7.12,
    y: 1.34,
    w: 5.56,
    h: 0.34,
    fontFace: F.sans,
    fontSize: 11.5,
    bold: true,
    color: C.gold,
    margin: 0,
    valign: 'middle',
  });

  const tableRows = [
    [
      { text: '架构维度', options: { bold: true, color: C.gold, fill: { color: '151F33' }, fontSize: 9.4 } },
      { text: '实现方案与实测指标', options: { bold: true, color: C.gold, fill: { color: '151F33' }, fontSize: 9.4 } },
    ],
    ['前端工程形态', '零打包原生 HTML5 + CSS3 + JS/ESM（12 文件，6,798 行）'],
    ['本地服务层', 'Node.js 零依赖静态服务 (server.mjs)，支持 .glb/.mjs MIME'],
    ['视觉双引擎', 'WebGL GLSL 柔墨切镜 + 本地离线 Three.js PBR (ACESFilmic)'],
    ['首屏极速优化', '24 节气缩略图 320×180 仅 221 KB，2K 图与 GLB 按需加载'],
    ['创作者藏品坞', '支持 2K 原画 / GLB 下载、自传背景图与生图提示词复制'],
    ['多分辨率实测', '1440×900 / 1280×800 / 760×800 全尺寸回归，无遮挡裁切'],
    ['稳定性与健康', '全流程 QA 实测：0 Console 报错 · 0 失败请求（全 200）'],
  ].map((row, rIdx) => {
    if (rIdx === 0) return row;
    const bg = rIdx % 2 === 1 ? C.panel : C.panelDeep;
    return [
      {
        text: row[0],
        options: {
          fontFace: F.sans,
          fontSize: 9.0,
          bold: true,
          color: C.ivory,
          fill: { color: bg },
          valign: 'middle',
        },
      },
      {
        text: row[1],
        options: {
          fontFace: F.sans,
          fontSize: 8.5,
          color: C.body,
          fill: { color: bg },
          valign: 'middle',
        },
      },
    ];
  });

  s.addTable(tableRows, {
    x: 7.12,
    y: 1.76,
    w: 5.56,
    colW: [1.26, 4.30],
    rowH: [0.42, 0.66, 0.66, 0.66, 0.66, 0.66, 0.66, 0.70],
    border: { type: 'solid', pt: 0.6, color: C.goldLineSoft },
    margin: [0.06, 0.08, 0.06, 0.08],
    fontFace: F.sans,
  });
}

// =========================================================================
// SLIDE 12 — 项目开源托管与 GitHub 上云交付
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-content-dark.jpg');
  addMuseumChrome(s, {
    idx: 12,
    chapterEn: 'OPEN SOURCE & GITHUB HOSTING',
    titleCn: '项目已正式开源上传至 GitHub',
    rightTag: 'Public 公开仓库 · 全量源码与资产同步上云',
  });

  const REPO_URL = 'https://github.com/lqt2006/solar-terms-3d';

  // ---- Left Column (x = 0.65", w = 6.95") ----
  // 1. Hero GitHub Identity Card (y = 1.38 .. 3.04)
  s.addShape(pptx.ShapeType.rect, {
    x: 0.65,
    y: 1.38,
    w: 6.95,
    h: 1.66,
    fill: { color: C.panel, transparency: 10 },
    line: { color: C.goldLine, width: 0.85 },
  });
  s.addShape(pptx.ShapeType.rect, {
    x: 0.65,
    y: 1.54,
    w: 0.055,
    h: 1.34,
    fill: { color: C.gold },
    line: { type: 'none' },
  });

  // Public status badge (top-right inside identity card)
  s.addShape(pptx.ShapeType.rect, {
    x: 5.74,
    y: 1.56,
    w: 1.66,
    h: 0.30,
    fill: { color: '12281F' },
    line: { color: C.spring, width: 0.7 },
  });
  s.addText('●  PUBLIC · 公开托管', {
    x: 5.74,
    y: 1.56,
    w: 1.66,
    h: 0.30,
    fontFace: F.sans,
    fontSize: 8.4,
    bold: true,
    color: C.spring,
    align: 'center',
    valign: 'middle',
    margin: 0,
  });

  // Repo owner / name
  s.addText('lqt2006 / solar-terms-3d', {
    x: 0.90,
    y: 1.50,
    w: 4.70,
    h: 0.42,
    fontFace: F.latin,
    fontSize: 19.5,
    bold: true,
    color: C.ivory,
    margin: 0,
    valign: 'middle',
  });

  // Clickable GitHub URL
  s.addText(
    [
      {
        text: REPO_URL,
        options: {
          fontFace: F.latin,
          fontSize: 11.5,
          color: C.gold,
          underline: { style: 'sng', color: C.gold },
          hyperlink: { url: REPO_URL, tooltip: '点击打开 GitHub 仓库主页' },
        },
      },
    ],
    {
      x: 0.90,
      y: 1.98,
      w: 6.45,
      h: 0.32,
      margin: 0,
      valign: 'middle',
    }
  );

  // Repo short summary
  s.addText(
    '已将完整展厅代码、24 幅 2K 原画、24 套 Blender 微缩 3D 模型及本套汇报 PPT 全部同步至 GitHub 公开仓库，支持随时在线查阅、复现与分享。',
    {
      x: 0.90,
      y: 2.34,
      w: 6.48,
      h: 0.58,
      fontFace: F.sans,
      fontSize: 9.2,
      color: C.body,
      lineSpacingMultiple: 1.35,
      margin: 0,
      valign: 'top',
    }
  );

  // 2. 4 Compact Repo Stats Row (y = 3.20 .. 4.16)
  const ghStats = [
    { v: 'main', l: '默认主分支', c: C.gold },
    { v: '134+', l: '全量托管文件', c: C.spring },
    { v: 'Public', l: '全球开源访问', c: C.autumn },
    { v: 'README', l: '含完整图文文档', c: C.winterText },
  ];
  const sw = 1.63;
  const sgap = 0.143;
  ghStats.forEach((st, i) => {
    const sx = 0.65 + i * (sw + sgap);
    s.addShape(pptx.ShapeType.rect, {
      x: sx,
      y: 3.20,
      w: sw,
      h: 0.96,
      fill: { color: C.panel, transparency: 14 },
      line: { color: C.goldLineSoft, width: 0.7 },
    });
    s.addShape(pptx.ShapeType.rect, {
      x: sx,
      y: 3.20,
      w: sw,
      h: 0.035,
      fill: { color: st.c },
      line: { type: 'none' },
    });
    s.addText(st.v, {
      x: sx + 0.08,
      y: 3.32,
      w: sw - 0.16,
      h: 0.40,
      fontFace: F.latin,
      fontSize: 15.5,
      bold: true,
      color: st.c,
      align: 'center',
      valign: 'middle',
      margin: 0,
    });
    s.addText(st.l, {
      x: sx + 0.08,
      y: 3.76,
      w: sw - 0.16,
      h: 0.28,
      fontFace: F.sans,
      fontSize: 8.6,
      color: C.body,
      align: 'center',
      valign: 'middle',
      margin: 0,
    });
  });

  // 3. Dark Code Terminal Card: Quick Start (y = 4.34 .. 6.84)
  s.addShape(pptx.ShapeType.rect, {
    x: 0.65,
    y: 4.34,
    w: 6.95,
    h: 2.50,
    fill: { color: C.panelDeep },
    line: { color: C.goldLine, width: 0.8 },
  });
  // Terminal title bar
  s.addShape(pptx.ShapeType.rect, {
    x: 0.65,
    y: 4.34,
    w: 6.95,
    h: 0.36,
    fill: { color: '131C30' },
    line: { color: C.goldLineSoft, width: 0.5 },
  });
  [C.vermilionText, C.gold, C.spring].forEach((dotCol, dIdx) => {
    s.addShape(pptx.ShapeType.ellipse, {
      x: 0.84 + dIdx * 0.18,
      y: 4.46,
      w: 0.10,
      h: 0.10,
      fill: { color: dotCol },
      line: { type: 'none' },
    });
  });
  s.addText('QUICK START  ·  两步克隆与本地一键运行', {
    x: 1.48,
    y: 4.34,
    w: 5.80,
    h: 0.36,
    fontFace: F.sans,
    fontSize: 8.8,
    bold: true,
    color: C.gold,
    valign: 'middle',
    margin: 0,
  });

  s.addText(
    [
      { text: '# 1. 从 GitHub 克隆完整项目仓库', options: { color: C.muted, breakLine: true, paraSpaceAfter: 2 } },
      { text: 'git clone https://github.com/lqt2006/solar-terms-3d.git', options: { color: C.gold, bold: true, breakLine: true, paraSpaceAfter: 8 } },
      { text: '# 2. 安装运行依赖并启动零构建展厅（npm run ppt 可重建汇报）', options: { color: C.muted, breakLine: true, paraSpaceAfter: 2 } },
      { text: 'cd solar-terms-3d && npm install && npm start', options: { color: C.ivory, bold: true, breakLine: true, paraSpaceAfter: 8 } },
      { text: '# 3. 浏览器访问本地展厅地址，全离线 60fps 沉浸赏析', options: { color: C.muted, breakLine: true, paraSpaceAfter: 2 } },
      { text: 'http://127.0.0.1:4173', options: { color: C.spring, bold: true } },
    ],
    {
      x: 0.90,
      y: 4.84,
      w: 6.48,
      h: 1.88,
      fontFace: 'Consolas',
      fontSize: 9.6,
      lineSpacingMultiple: 1.28,
      margin: 0,
      valign: 'top',
    }
  );

  // ---- Right Column (x = 7.86", w = 4.82") ----
  // 1. Top Card: Scannable GitHub QR Code (y = 1.38 .. 4.16)
  s.addShape(pptx.ShapeType.rect, {
    x: 7.86,
    y: 1.38,
    w: 4.82,
    h: 2.78,
    fill: { color: C.panel, transparency: 10 },
    line: { color: C.goldLine, width: 0.85 },
  });

  // Framed 1:1 Scannable QR Code (2.22" x 2.22")
  addFramedImage(s, {
    imgPath: P_CARD('github-qr.png'),
    x: 8.12,
    y: 1.66,
    w: 2.22,
    h: 2.22,
    borderColor: C.gold,
  });

  s.addText('扫码直达仓库', {
    x: 10.54,
    y: 1.66,
    w: 1.98,
    h: 0.38,
    fontFace: F.serif,
    fontSize: 15,
    bold: true,
    color: C.gold,
    margin: 0,
    valign: 'middle',
  });
  s.addText(
    '手机相机或微信扫码，即可直达本项目 GitHub 主页，随时浏览全部代码、2K 原画、微缩 3D 模型与汇报文稿。',
    {
      x: 10.54,
      y: 2.10,
      w: 1.98,
      h: 1.36,
      fontFace: F.sans,
      fontSize: 9.0,
      color: C.body,
      lineSpacingMultiple: 1.42,
      margin: 0,
      valign: 'top',
    }
  );
  s.addShape(pptx.ShapeType.rect, {
    x: 10.54,
    y: 3.58,
    w: 1.92,
    h: 0.30,
    fill: { color: C.panelDeep },
    line: { color: C.goldLineSoft, width: 0.65 },
  });
  s.addText('lqt2006/solar-terms-3d', {
    x: 10.54,
    y: 3.58,
    w: 1.92,
    h: 0.30,
    fontFace: F.latin,
    fontSize: 8.0,
    color: C.goldDim,
    align: 'center',
    valign: 'middle',
    margin: 0,
  });

  // 2. Bottom Card: Uploaded Assets Verification Checklist (y = 4.34 .. 6.84)
  s.addShape(pptx.ShapeType.rect, {
    x: 7.86,
    y: 4.34,
    w: 4.82,
    h: 2.50,
    fill: { color: C.panel, transparency: 12 },
    line: { color: C.goldLineSoft, width: 0.75 },
  });
  s.addText('GitHub 上云同步资产清单', {
    x: 8.08,
    y: 4.48,
    w: 4.40,
    h: 0.34,
    fontFace: F.serif,
    fontSize: 13.2,
    bold: true,
    color: C.gold,
    margin: 0,
    valign: 'middle',
  });
  s.addText(
    [
      { text: '✓  ', options: { bold: true, color: C.spring } },
      { text: '全栈零构建源码（HTML / CSS / JS / server.mjs）', options: { color: C.body, breakLine: true, paraSpaceAfter: 6 } },
      { text: '✓  ', options: { bold: true, color: C.spring } },
      { text: '24 幅 2K 立体原画、缩略图与定制 2K 东方纹样', options: { color: C.body, breakLine: true, paraSpaceAfter: 6 } },
      { text: '✓  ', options: { bold: true, color: C.spring } },
      { text: '24 套微缩 Q 版 .glb、.blend 总工程与棚拍图', options: { color: C.body, breakLine: true, paraSpaceAfter: 6 } },
      { text: '✓  ', options: { bold: true, color: C.spring } },
      { text: '图文 README.md 与规范 .gitignore（零冗余缓存）', options: { color: C.body, breakLine: true, paraSpaceAfter: 6 } },
      { text: '✓  ', options: { bold: true, color: C.spring } },
      { text: '本套 13 页汇报 PPTX 及自动化生成脚本同步入库', options: { color: C.ivory, bold: true } },
    ],
    {
      x: 8.08,
      y: 4.90,
      w: 4.44,
      h: 1.82,
      fontFace: F.sans,
      fontSize: 8.8,
      lineSpacingMultiple: 1.24,
      margin: 0,
      valign: 'top',
    }
  );
}

// =========================================================================
// SLIDE 13 — 项目交付总览与未来演进 · 致谢
// =========================================================================
{
  const s = pptx.addSlide();
  applyBackdrop(s, 'bg-closing.jpg');
  addMuseumChrome(s, {
    idx: 13,
    chapterEn: 'DELIVERABLES & ROADMAP',
    titleCn: '项目完整交付清单与未来演进展望',
    rightTag: '四时流转 · 已同步开源至 GitHub',
  });

  // Top 4 executive KPI cards (consistent numeral+unit styling & high opacity over astrolabe backdrop)
  const finalKpis = [
    { v: '24', u: '幅', l: '2K 立体原画 + 缩略图', s: '2560×1440 · 总计 17.3 MB', c: C.gold, vc: C.gold },
    { v: '24', u: '套', l: 'Blender 微缩 Q 版 3D', s: 'GLB 4.46 MB + .blend 工程', c: C.spring, vc: C.spring },
    { v: '6,798', u: '行', l: '全栈零构建项目源码', s: 'WebGL + Three.js + 百科典籍', c: C.autumn, vc: C.autumn },
    { v: '100%', u: '', l: '本地离线实测通过', s: '0 报错 · 0 失联 · 多端适配', c: C.vermilion, vc: C.vermilionText },
  ];
  finalKpis.forEach((fk, i) => {
    addKpiCard(s, {
      x: 0.65 + i * 3.05,
      y: 1.34,
      w: 2.88,
      h: 1.12,
      value: fk.v,
      unit: fk.u,
      label: fk.l,
      sub: fk.s,
      accent: fk.c,
      valueColor: fk.vc,
      transparency: 4,
    });
  });

  // Middle two refined cards (high opacity 96% to eliminate astrolabe bleed-through behind dense text)
  // Left Card: Deliverables
  s.addShape(pptx.ShapeType.rect, {
    x: 0.65,
    y: 2.66,
    w: 5.86,
    h: 2.72,
    fill: { color: C.panel, transparency: 4 },
    line: { color: C.goldLine, width: 0.8 },
  });
  s.addText('完整交付文件结构 (solar-terms-3d/)', {
    x: 0.88,
    y: 2.80,
    w: 5.40,
    h: 0.34,
    fontFace: F.serif,
    fontSize: 13.5,
    bold: true,
    color: C.gold,
    margin: 0,
    valign: 'middle',
  });
  s.addText(
    [
      { text: '• 交互展厅源码：', options: { bold: true, color: C.ivory } },
      { text: 'index.html、styles/main.css、js/*.js、server.mjs', options: { color: C.body, breakLine: true, paraSpaceAfter: 7 } },
      { text: '• 2K 视觉与纹样：', options: { bold: true, color: C.ivory } },
      { text: 'assets/images/01..24.jpg、thumbs/、assets/ui/', options: { color: C.body, breakLine: true, paraSpaceAfter: 7 } },
      { text: '• 3D 模型与总档：', options: { bold: true, color: C.ivory } },
      { text: 'assets/models/01..24.glb、SolarTerms_24_QMini_Master.blend', options: { color: C.body, breakLine: true, paraSpaceAfter: 7 } },
      { text: '• 棚拍渲染与脚本：', options: { bold: true, color: C.ivory } },
      { text: '24sheet / 4hero_closeup.png、build_qmini_scenes.py', options: { color: C.body, breakLine: true, paraSpaceAfter: 7 } },
      { text: '• 项目成果汇报：', options: { bold: true, color: C.ivory } },
      { text: 'presentation/物候立体_二十四节气3D沉浸数字特展_项目汇报.pptx', options: { color: C.gold, breakLine: true, paraSpaceAfter: 6 } },
      { text: '• GitHub 仓库：', options: { bold: true, color: C.ivory } },
      {
        text: 'https://github.com/lqt2006/solar-terms-3d (Public)',
        options: {
          color: C.spring,
          underline: { style: 'sng', color: C.spring },
          hyperlink: { url: 'https://github.com/lqt2006/solar-terms-3d' },
        },
      },
    ],
    {
      x: 0.88,
      y: 3.22,
      w: 5.42,
      h: 2.08,
      fontFace: F.sans,
      fontSize: 8.6,
      lineSpacingMultiple: 1.20,
      margin: 0,
      valign: 'top',
    }
  );

  // Right Card: Future Roadmap (even vertical paragraph rhythm)
  s.addShape(pptx.ShapeType.rect, {
    x: 6.82,
    y: 2.66,
    w: 5.86,
    h: 2.72,
    fill: { color: C.panel, transparency: 4 },
    line: { color: C.goldLine, width: 0.8 },
  });
  s.addText('未来演进与东方文创拓展方向', {
    x: 7.05,
    y: 2.80,
    w: 5.40,
    h: 0.34,
    fontFace: F.serif,
    fontSize: 13.5,
    bold: true,
    color: C.gold,
    margin: 0,
    valign: 'middle',
  });
  s.addText(
    [
      { text: '01  实体桌摆与全彩 3D 打印衍生：', options: { bold: true, color: C.ivory } },
      { text: '基于现有 24 套微缩纯景 .blend/.glb 资产，直接落地博物文创微景摆件与磁吸日历盲盒。', options: { color: C.body, breakLine: true, paraSpaceAfter: 11 } },
      { text: '02  移动端陀螺仪与 AR 书桌投射：', options: { bold: true, color: C.ivory } },
      { text: '借助 WebXR / USDZ 将节气微缩景匣投射至真实书桌，配合实时农历日期自动流转。', options: { color: C.body, breakLine: true, paraSpaceAfter: 11 } },
      { text: '03  双语古诗诵读与海外数字特展：', options: { bold: true, color: C.ivory } },
      { text: '拓展中英双语导览及名家古琴诗词诵读音轨，打造面向全球传播的东方节气文化名片。', options: { color: C.body } },
    ],
    {
      x: 7.05,
      y: 3.24,
      w: 5.42,
      h: 2.04,
      fontFace: F.sans,
      fontSize: 9.4,
      lineSpacingMultiple: 1.38,
      margin: 0,
      valign: 'top',
    }
  );

  // Poetic Closing Signature
  s.addShape(pptx.ShapeType.rect, {
    x: 4.86,
    y: 5.66,
    w: 3.60,
    h: 0.025,
    fill: { color: C.gold },
    line: { type: 'none' },
  });

  s.addText('四时流转  ·  物候生息  ·  感谢聆听', {
    x: 1.5,
    y: 5.82,
    w: 10.333,
    h: 0.56,
    fontFace: F.serif,
    fontSize: 25,
    bold: true,
    color: C.ivory,
    charSpace: 3,
    align: 'center',
    valign: 'middle',
    margin: 0,
  });

  s.addText('TWENTY-FOUR SOLAR TERMS 3D IMMERSIVE EXHIBITION   ·   2026', {
    x: 1.5,
    y: 6.42,
    w: 10.333,
    h: 0.28,
    fontFace: F.latin,
    fontSize: 9.5,
    color: C.gold,
    charSpace: 2.2,
    align: 'center',
    valign: 'middle',
    margin: 0,
  });
}

// Write final PPTX
await pptx.writeFile({ fileName: OUT_PPTX });
const stats = fs.statSync(OUT_PPTX);
console.log(`SUCCESS: Generated ${OUT_PPTX}`);
console.log(`Slides: ${TOTAL_SLIDES} | Size: ${(stats.size / 1024 / 1024).toFixed(2)} MB`);
