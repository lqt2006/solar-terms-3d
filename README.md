# 物候立体 · 二十四节气 3D 沉浸数字特展

> 融合 **24 幅 2K 立体微景观原画**、**24 套 Blender 4.3 微缩 Q 版纯景 3D 模型**、**WebGL 柔和切镜着色器**、**错落逐字墨晕诗词排版** 与 **全周期节气典籍百科** 的宋韵东方美学沉浸式数字展厅。

![大雪 2K 立体微景观](assets/images/21-daxue.jpg)

---

## 核心特性

- **全 24 节气 2K 超清立体视觉体系**：覆盖太阳黄经 `315°`（立春）至 `300°`（大寒），全部 `2560×1440` Lanczos3 + YCbCr 锐化高清呈现，并配套 `320×180` 极速胶片缩略图（全套仅 `221 KB`）。
- **Blender 4.3 全 24 套微缩 Q 版纯景 3D 建模**：严格遵循纯景器物美学（无玩偶人物、无豆豆眼），由 `scripts/build_qmini_scenes.py`（1,317 行）参数化批量精修，导出 24 件轻量化 `.glb`（总计 `4.46 MB`）及完整可编辑 `.blend` 总工程。
- **大气错落竖排与逐字墨晕诗词 (`js/poetry-choreo.js`)**：主舞台纯粹保留全幅 2K 场景与四列右起竖排诗词，句句高低起伏（`0–86px`）、诗眼鎏金放大、`96ms` 逐字沁润淡入，支持「错落 / 平齐」一键切换与「重演」。
- **WebGL 柔和切镜与 60fps 物候粒子 (`js/webgl-stage.js` / `js/particles.js`)**：内置 `柔墨 / 轻纱 / 云移 / 玉雾` 四套 `1.45s` 五次方缓动着色器、六态四季粒子（花瓣、细雨、流萤、霜叶、飞雪、暖烬）及 Web Audio 五声音阶清音。
- **双核心沉浸子界面 + 黄道三维星盘**：
  - **微缩 3D 景匣（`3` 键）**：本地离线 Three.js PBR 影棚（`ACESFilmic` + `RoomEnvironment`），支持三档影棚光切换、360° 阻尼旋转、线框检视与 `.glb` 下载。
  - **知识与诗词典籍详情（`D` 键）**：收录 24 节气天文黄经、72 物候白话详释、72 项传统民俗、时令养生食俗、48 条农谚及 **48 首完整古典名篇深度赏析**。
  - **黄道二十四星盘（`W` 键）**：三维倾角浑仪交互导航，悬停预览、点击瞬切。

### 微缩 Q 版 3D 场景棚拍近景（清明 / 夏至 / 秋分 / 大雪）

![Blender Cycles 四时代表作微距特写](assets/models/cycles_qmini_4hero_closeup.png)

---

## 快速运行（零构建，本地离线即开）

确保本机已安装 [Node.js](https://nodejs.org/)（v18+）：

```bash
git clone https://github.com/lqt2006/solar-terms-3d.git
cd solar-terms-3d
npm install
npm start
```

随后浏览器访问：`http://127.0.0.1:4173`

### 常用快捷键

| 按键 | 功能 |
| :---: | :--- |
| `←` / `→` | 切换上一 / 下一节气 |
| `P` | 切换诗词「错落有致 / 规整平齐」排版 |
| `Space` | 重演当前节气逐字墨晕诗词动效 |
| `3` | 打开「微缩 Q 版 3D 景匣」子界面 |
| `D` | 打开「二十四节气知识与诗词典籍」详情页 |
| `W` | 打开「黄道二十四星盘」三维导航 |
| `G` | 打开全 24 节气总览卷轴 |
| `F` | 切换全屏沉浸展厅模式 |

---

## 项目目录结构

```text
solar-terms-3d/
├── index.html                                  # 主展厅与全部子界面入口
├── server.mjs                                  # 零依赖 Node.js 静态预览服务（支持 .glb/.mjs MIME）
├── styles/main.css                             # 宋韵玄墨鎏金美学样式体系
├── js/
│   ├── app.js                                  # 全站主控制器与快捷键调度
│   ├── solar-terms-data.js                     # 24 节气天文黄经、传统色与物候元数据
│   ├── solar-terms-encyclopedia.js             # 24 节气百科、民俗食养与 48 首古诗词赏析库
│   ├── poetry-choreo.js                        # 错落竖排与逐字墨晕诗词编排引擎
│   ├── webgl-stage.js                          # WebGL 柔和 GLSL 转场与微视差引擎
│   ├── particles.js                            # 60fps 六态四季粒子画布
│   ├── three-viewer.js                         # 离线 Three.js PBR 微缩 3D 景匣引擎
│   └── celestial-wheel.js                      # 三维黄道二十四星盘导航
├── assets/
│   ├── images/01-lichun.jpg .. 24-dahan.jpg    # 24 幅 2K (2560×1440) 立体微景观原画
│   ├── thumbs/01-lichun.jpg .. 24-dahan.jpg    # 24 幅 320×180 极速胶片缩略图
│   ├── ui/                                     # 定制 2K 古铜星盘金晕 & 玄墨宣云底纹
│   └── models/                                 # 24 套 .glb 微缩 3D 模型、.blend 总工程及 Cycles 渲染图
├── scripts/
│   ├── build_qmini_scenes.py                   # Blender 4.3 全 24 套微缩 Q 版纯景建模脚本
│   └── build_presentation.mjs                  # 项目成果汇报 PPTX 自动化构建脚本
└── presentation/
    └── 物候立体_二十四节气3D沉浸数字特展_项目汇报.pptx  # 宋韵博物级项目成果汇报 PPT
```

---

## 重新生成汇报 PPT

```bash
npm run ppt
```

---

> 四时流转 · 物候生息
