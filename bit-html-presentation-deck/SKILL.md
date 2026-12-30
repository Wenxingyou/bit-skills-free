---
slug: bit-html-presentation-deck
version: 1.0.0
displayName: BIT · 会动的PPT·视频动效全能装
summary: 会动的网页演示：单文件 HTML 直接嵌视频、动效、可互动图表，传统 PPT 装不下的内容这里都装得下。免费版含基础路线与生成流程。
license: MIT
description: "会动的网页演示：单文件 HTML 直接嵌视频、动效、可互动图表，传统 PPT 装不下的内容这里都装得下。免费版含基础路线与生成流程。"
name: bit-html-presentation-deck
author: BIT Skills
---
# 会动的 PPT —— 用 HTML 承载视频、动效与不限量的内容

> **完整版**：含键盘翻页、HUD 页码进度条、五种翻页控制全集（滚轮节流/触摸/点击分区/深链 #sN）、章节导航、路线 A 自适应与 Edge 无头逐页截图导出。


## 快速开始（拿到就能做演示）

**前置**：文本编辑器 + 浏览器（Chrome/Edge），无需安装依赖。

**最短路径**：复制本文"二、路线 B 核心代码"的 HTML 骨架 → 每个 `.slide` div 填一页内容 → 保存为 `slides.html` → 双击用浏览器打开，方向键翻页。

**典型场景**：长报告/大纲做成可翻页演示 → 路线 B（定尺缩放，版式不跑偏）；页数少布局简单 → 路线 A；要深链到某页 → `#page=N` 锚点；要导出截图 → "六、生成流程"的 Edge 无头截图命令。

**懒人路径**：把每页内容塞进 `<div class="slide">`，其余 CSS/JS 直接抄本文代码块，不用自己写翻页逻辑。


## 一、两条实现路线（按需求选）

| 路线 | 缩放方式 | 适用 |
|---|---|---|
| **A. `aspect-ratio` 自适应** | CSS 计算宽度，内部用 `vw/vh` 单位 | 页数少、布局简单 |
| **B. `transform: scale()` 定尺缩放** | 舞台固定 1280×720px，整体缩放 | 页数多、需要精确版式 |

**默认选 B**：内部所有尺寸按 1280×720 像素写死，改屏幕只改 `scale`，**版式绝不会错位**。

## 二、路线 B 核心代码（推荐）

### 1. 舞台与页面

```css
:root{ --stage-w:1280px; --stage-h:720px; }
#stage{
  width:var(--stage-w); height:var(--stage-h);
  position:fixed; left:50%; top:50%;       /* 屏幕几何中心 */
  transform:translate(-50%,-50%);          /* 真居中：先平移后缩放 */
  background:#fff;
  transform-origin:center center;
  box-shadow:0 12px 48px rgba(20,28,50,.16);
}
.slide{
  position:absolute; inset:0;
  padding:44px 56px 56px;                  /* 用 px，不用 % */
  display:none; flex-direction:column; background:#fff;
}
.slide.active{display:flex}
```

**要点**：
- 内部**全部用 px**（因为舞台是定尺的），不要混用 `vw/vh`
- `transform-origin:center center` 必须写，否则缩放后位置会偏
- `inset:0` 让页面铺满舞台

### 2. 等比缩放（核心函数）

```js
function fit(){
  const pad = 48;                                  // 四周留白
  const k = Math.min(
    (innerWidth  - pad) / 1280,
    (innerHeight - pad) / 720,
    1.42                                           // 上限，避免大屏过度放大
  );
  stage.style.transform = 'translate(-50%,-50%) scale(' + k + ')';  // 保留 translate 居中
}
addEventListener('resize', fit);
```

**要点**：
- `Math.min` 取两个方向的**较小值** → 保证完整显示不裁切
- **上限 1.42** 是经验值：超过后文字边缘发虚、线框变粗
- 每次翻页后**也要调 `fit()`**（页面内容高度不同会影响重排）

### 3. 翻页状态机

```js
let cur = 0;
const S = document.querySelectorAll('.slide');

function show(n){
  if(n < 0) n = 0;
  if(n > S.length - 1) n = S.length - 1;
  if(n === cur && S[cur].classList.contains('active')){ fit(); return; }

  S.forEach(s => s.classList.remove('active', 'anim-in'));
  cur = n;
  const el = S[cur];
  el.classList.add('active');
  void el.offsetWidth;                             // 强制重排，重启动画
  el.classList.add('anim-in');

  pager.textContent = (cur+1) + ' / ' + S.length;
  bar.style.width = ((cur+1) / S.length * 100) + '%';

  // 章节圆点联动
  const ci = CH.filter(c => c.first <= cur).length - 1;
  dots.forEach((d,i) => d.classList.toggle('on', i === ci));

  location.hash = 's' + (cur+1);                   // 深链
  fit();
}
```

**要点**：
- **`void el.offsetWidth` 是关键**：不加这句，连续切页时入场动画不会重播（浏览器会合并重排）
- 页码/进度条/章节圆点三处状态在 `show()` 里统一更新，不要分散
- 深链写入用 `location.hash`，格式 `#sN`（1-based）

### 4. 五种翻页控制

```js
// ① 键盘
addEventListener('keydown', e => {
  if(['ArrowRight','ArrowDown',' ','PageDown'].includes(e.key)){ e.preventDefault(); show(cur+1); }
  else if(['ArrowLeft','ArrowUp','PageUp'].includes(e.key)){ e.preventDefault(); show(cur-1); }
  else if(e.key === 'Home'){ show(0); }
  else if(e.key === 'End'){ show(S.length-1); }
  else if(e.key === 'f' || e.key === 'F'){
    document.fullscreenElement ? document.exitFullscreen()
                               : document.documentElement.requestFullscreen();
  }
});

// ② 点击（避开交互元素）
stage.addEventListener('click', e => {
  if(e.target.closest('a,button,table')) return;    // 关键：别抢链接和按钮
  show(e.clientX < innerWidth * 0.28 ? cur-1 : cur+1);   // 左 28% 退，其余进
});

// ③ 滚轮（节流）
let lock = false;
addEventListener('wheel', e => {
  if(lock) return;
  if(Math.abs(e.deltaY) < 18) return;               // 过滤触摸板微抖
  lock = true; setTimeout(() => lock = false, 420); // 420ms 节流
  show(e.deltaY > 0 ? cur+1 : cur-1);
}, {passive:true});

// ④ 触摸
let tx = 0, ty = 0;
addEventListener('touchstart', e => {
  tx = e.touches[0].clientX; ty = e.touches[0].clientY;
}, {passive:true});
addEventListener('touchend', e => {
  const dx = e.changedTouches[0].clientX - tx;
  const dy = e.changedTouches[0].clientY - ty;
  if(Math.abs(dx) > 52 && Math.abs(dx) > Math.abs(dy)) show(dx < 0 ? cur+1 : cur-1);
}, {passive:true});

// ⑤ 深链起始页
const m = location.hash.match(/^#s(\d+)$/);
show(m ? parseInt(m[1],10) - 1 : 0);
fit();
```

**要点**：
- **滚轮必须节流**（420ms）：不节流时一次滑动会跳好几页
- **`deltaY` 阈值 18**：触摸板惯性会产生大量微小滚动
- **点击区间用 28%**：左侧窄、右侧宽，避免误触后退
- **`closest('a,button,table')`** 必须排除，否则点表格/链接会同时翻页
- 触摸判定要求**横向位移 > 52px 且大于纵向**，防止纵向滚动误触

### 5. HUD（页码与进度条）

```css
#hud{
  position:fixed; left:50%; bottom:16px; transform:translateX(-50%);
  display:flex; align-items:center; gap:12px; z-index:50;
  background:rgba(22,26,34,.86); backdrop-filter:blur(8px);
  padding:7px 14px; border-radius:22px;
  opacity:0; transition:opacity .25s;
}
#hud.show{opacity:1}
#bar{position:fixed; left:0; top:0; height:3px; z-index:60;
  background:linear-gradient(90deg,#3260E1,#FFC61A); transition:width .28s ease}
```

```js
// 自动隐藏：移动鼠标显示 2.2s，初始显示 2.6s
const hud = document.getElementById('hud');
addEventListener('mousemove', () => {
  hud.classList.add('show');
  clearTimeout(hidT);
  hidT = setTimeout(() => hud.classList.remove('show'), 2200);
});
hud.classList.add('show');
setTimeout(() => hud.classList.remove('show'), 2600);
```

## 三、路线 A（简单版，页数少时用）

```css
.stage{
  width:min(96vw, calc(92vh * 16 / 9));    /* 宽取两者较小 */
  height:min(54vw, 92vh);
  aspect-ratio:16/9;
}
```

内部尺寸用 `vw/vh` 或 `%`，如 `font-size:1.24vw`、`padding:3.2% 3.6%`。

**取舍**：省事，但**字号用 vw 会随窗口变化，小屏时可能过小**。页数一多版式容易失控 → 换路线 B。

## 五、踩坑清单

| 症状 | 根因 | 修法 |
|---|---|---|
| 缩放后位置偏移 | 缺 `transform-origin:center center` | 补上 |
| 连续切页动画不播 | 浏览器合并重排 | `void el.offsetWidth` 强制重排 |
| 滚轮一次跳多页 | 未节流 | `lock` + 420ms |
| 触摸板乱翻 | `deltaY` 太小也算 | 阈值 ≥18 |
| 点表格同时翻页 | 未排除交互元素 | `closest('a,button,table')` |
| 大屏文字发虚 | `scale` 无上限 | `Math.min(..., 1.42)` |
| 刷新后回到第一页 | 未读 hash | 起始调 `show(parseInt(m[1])-1)` |
| 小屏字太小 | 路线 A 用 vw | 换路线 B（定尺缩放） |
| 点章节圆点连翻两页 | 事件冒泡到 stage | `stopPropagation()` |
| 打印/导出空白 | 只有 `.active` 页可见 | 加 `@media print{.slide{display:flex}}` |

## 六、生成流程（把报告变成翻页演示）

```
1. 定页数与章节划分（CH 数组）
2. 页面内容按 1280×720 定尺设计（用 px）
3. 写 stage + slide CSS（路线 B）
4. 写 show() 状态机 + fit() 缩放
5. 加五种控制 + HUD
6. 截图验证：逐页截取（用 #sN 深链），检查越界与溢出
7. 交付单文件 HTML（图片可 base64 内嵌，或外链 assets 目录）
```

**截图验证**（本机可用）：
```bash
# Edge 无头截图，用深链逐页抓
msedge.exe --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --window-size=1400,800 --screenshot=OUT.png --virtual-time-budget=3500 \
  --user-data-dir=<独立目录> "file:///...html#s3"
```
**注意**：① 必须**每页独立 `user-data-dir`**（共用会抢占，只有第一页成功）；② **不要 `taskkill /F` 强杀浏览器**（会打坏无头模式，需重启恢复）。

## 七、与 PPT 的关系

| 场景 | 用哪个 |
|---|---|
| 正式汇报、要 PowerPoint 可编辑 | `ppt-toolkit`（python-pptx） |
| 快速分享、要链接直接打开 | **本技能（HTML 翻页）** |
| 两者都要 | 先做 pptx，再导出图片做 HTML 版（或双轨并行） |

**HTML 翻页的优势**：单文件、免安装、深链可定位、手机能看。
**劣势**：内容不可在 PowerPoint 里二次编辑。


## 八、附：资产内附可跑范本

- `references/gallery-30-charts.html` —— 30 图型动态画廊（5×6 网格 = 18 咨询图型 + 12 社区流行动态图型：水球/词云/日历热力/K线/雷达/漏斗/仪表盘/力导向/涟漪散点/旭日/箱线/甘特）。ECharts 5.5 引用同包 `assets/echarts.min.js`，解压后离线可用。
- `references/demo-interactive-deck.html` —— 四页完整演示 deck：封面/可互动柱线图（年度季度切换+dataZoom）/赛跑+玫瑰双图/总结页；**内含四套配色主题**（右上角色板或 C 键切换，`?theme=t1..t4` 直达）。ECharts 5.5 引用同包 `assets/echarts.min.js`，解压后离线可用。

> **免费版说明**：本包含基础路线（舞台、缩放、翻页、HUD）与生成流程。PRO 版另解锁 5 个专属章节（可互动图表、交互增量信息原则、四套配色方案、动态图表库、章节导航）与 3 个 QA 脚本。免费版：`bit-html-presentation-deck`。
