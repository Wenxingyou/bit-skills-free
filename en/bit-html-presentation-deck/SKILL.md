---
slug: bit-html-presentation-deck-en
version: 1.0.0
displayName: BIT · Living Slides
summary: "Web presentations that move: single-file HTML with embedded video, motion and interactive charts — everything a slide deck can't hold. Free edition ships the core routes and the build workflow."
license: MIT
description: "Web presentations that move: single-file HTML with embedded video, motion and interactive charts — everything a slide deck can't hold. Free edition ships the core routes and the build workflow."
name: bit-html-presentation-deck-en
author: BIT Skills
---
# Living Slides — video, motion and unlimited content in HTML

> **Pro edition** adds keyboard paging, HUD page counter and progress bar, the full five-way paging set (throttled wheel / touch / click zones / deep links #sN), section navigation, Route A responsive layout and headless per-page screenshot export.


## Quick start (deck in minutes)

**Prerequisite**: a text editor + a browser (Chrome/Edge). No dependencies.

**Shortest path**: copy the Route B HTML skeleton from section 2 below → fill one `.slide` div per page → save as `slides.html` → double-click to open, arrow keys to page.

**Typical use**: long report or outline into a pageable deck → Route B (fixed-size scaling, layout never drifts); few pages, simple layout → Route A; deep-link to a page → `#page=N` anchors; export screenshots → the Edge headless command in section 6.

**Fastest path**: drop each page's content into `<div class="slide">`, copy the CSS/JS from the code blocks below as-is. No need to write paging logic yourself.


## 1. Two implementation routes (pick by need)

| Route | Scaling | Fits |
|---|---|---|
| **A. `aspect-ratio` responsive** | CSS-computed width, `vw/vh` units inside | few pages, simple layout |
| **B. `transform: scale()` fixed-size** | stage locked to 1280×720px, scaled as a whole | many pages, precise layout |

**Default to B**: all internal sizes are hard px on a 1280×720 canvas; only `scale` changes with the screen, so **layout never breaks**.

## 2. Route B core code (recommended)

### 2.1 Stage and slides

```css
:root{ --stage-w:1280px; --stage-h:720px; }
#stage{
  width:var(--stage-w); height:var(--stage-h);
  position:fixed; left:50%; top:50%;       /* geometric center of screen */
  transform:translate(-50%,-50%);          /* true centering: translate first */
  background:#fff;
  transform-origin:center center;
  box-shadow:0 12px 48px rgba(20,28,50,.16);
}
.slide{
  position:absolute; inset:0;
  padding:44px 56px 56px;                  /* px, not % */
  display:none; flex-direction:column; background:#fff;
}
.slide.active{display:flex}
```

**Notes**:
- Use **px everywhere inside** (the stage is fixed-size); never mix in `vw/vh`
- `transform-origin:center center` is mandatory, or the scaled stage shifts off-center
- `inset:0` makes each slide fill the stage

### 2.2 Uniform scaling (core function)

```js
function fit(){
  const pad = 48;                                  // outer margin
  const k = Math.min(
    (innerWidth  - pad) / 1280,
    (innerHeight - pad) / 720,
    1.42                                           // cap: avoid blur on big screens
  );
  stage.style.transform = 'translate(-50%,-50%) scale(' + k + ')';  // keep translate for centering
}
addEventListener('resize', fit);
```

**Notes**:
- `Math.min` takes the **smaller** of both axes → nothing gets cropped
- **The 1.42 cap** is empirical: past it, text edges blur and strokes thicken
- Call `fit()` **after every page change** too (different content heights trigger reflow)

### 2.3 Paging state machine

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
  void el.offsetWidth;                             // force reflow, restart animation
  el.classList.add('anim-in');

  pager.textContent = (cur+1) + ' / ' + S.length;
  bar.style.width = ((cur+1) / S.length * 100) + '%';

  // section dots
  const ci = CH.filter(c => c.first <= cur).length - 1;
  dots.forEach((d,i) => d.classList.toggle('on', i === ci));

  location.hash = 's' + (cur+1);                   // deep link
  fit();
}
```

**Notes**:
- **`void el.offsetWidth` is the key**: without it, entry animations don't replay on rapid paging (the browser batches reflows)
- Keep page counter / progress bar / section dots updated in one place — inside `show()`
- Deep links go through `location.hash`, format `#sN` (1-based)

### 2.4 Five ways to page

```js
// (1) keyboard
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

// (2) click (skip interactive elements)
stage.addEventListener('click', e => {
  if(e.target.closest('a,button,table')) return;    // key: don't steal links/buttons
  show(e.clientX < innerWidth * 0.28 ? cur-1 : cur+1);   // left 28% = back, rest = forward
});

// (3) wheel (throttled)
let lock = false;
addEventListener('wheel', e => {
  if(lock) return;
  if(Math.abs(e.deltaY) < 18) return;               // filter trackpad jitter
  lock = true; setTimeout(() => lock = false, 420); // 420ms throttle
  show(e.deltaY > 0 ? cur+1 : cur-1);
}, {passive:true});

// (4) touch
let tx = 0, ty = 0;
addEventListener('touchstart', e => {
  tx = e.touches[0].clientX; ty = e.touches[0].clientY;
}, {passive:true});
addEventListener('touchend', e => {
  const dx = e.changedTouches[0].clientX - tx;
  const dy = e.changedTouches[0].clientY - ty;
  if(Math.abs(dx) > 52 && Math.abs(dx) > Math.abs(dy)) show(dx < 0 ? cur+1 : cur-1);
}, {passive:true});

// (5) deep-linked start page
const m = location.hash.match(/^#s(\d+)$/);
show(m ? parseInt(m[1],10) - 1 : 0);
fit();
```

**Notes**:
- **Throttle the wheel** (420ms): without it one flick skips several pages
- **`deltaY` threshold 18**: trackpad inertia produces a flood of tiny scrolls
- **28% click zone**: narrow on the left, wide on the right, so back-swipes are rare
- **`closest('a,button,table')`** must be excluded or clicking a table/link flips the page too
- Touch needs **horizontal travel > 52px and larger than vertical**, so vertical scrolls don't page

### 2.5 HUD (page counter and progress bar)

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
// auto-hide: show for 2.2s on mouse move, 2.6s on load
const hud = document.getElementById('hud');
addEventListener('mousemove', () => {
  hud.classList.add('show');
  clearTimeout(hidT);
  hidT = setTimeout(() => hud.classList.remove('show'), 2200);
});
hud.classList.add('show');
setTimeout(() => hud.classList.remove('show'), 2600);
```

## 3. Route A (simple, for short decks)

```css
.stage{
  width:min(96vw, calc(92vh * 16 / 9));    /* take the smaller width */
  height:min(54vw, 92vh);
  aspect-ratio:16/9;
}
```

Internal sizes use `vw/vh` or `%`, e.g. `font-size:1.24vw`, `padding:3.2% 3.6%`.

**Trade-off**: less setup, but **vw font sizes drift with the window and can get tiny on small screens**. Once pages multiply, layout runs away → switch to Route B.

## 5. Pitfall list

| Symptom | Root cause | Fix |
|---|---|---|
| Scaled stage shifts off-center | missing `transform-origin:center center` | add it |
| Entry animation doesn't replay | browser batches reflows | `void el.offsetWidth` forces reflow |
| One wheel flick skips pages | no throttle | `lock` + 420ms |
| Trackpad flips pages randomly | tiny `deltaY` counts | threshold ≥ 18 |
| Clicking a table also flips | interactive elements not excluded | `closest('a,button,table')` |
| Blurry text on big screens | uncapped `scale` | `Math.min(..., 1.42)` |
| Refresh resets to page one | hash not read | start with `show(parseInt(m[1])-1)` |
| Text too small on small screens | Route A with vw | switch to Route B (fixed-size) |
| Section dots flip two pages | event bubbles to stage | `stopPropagation()` |
| Print/export is blank | only `.active` is visible | add `@media print{.slide{display:flex}}` |

## 6. Build workflow (report → pageable deck)

```
1. Decide page count and section splits (CH array)
2. Design each page on the 1280×720 canvas (px units)
3. Write stage + slide CSS (Route B)
4. Write the show() state machine + fit() scaling
5. Add the five controls + HUD
6. Screenshot-verify per page (use #sN deep links), check overflow and clipping
7. Deliver a single HTML file (images base64-inlined, or an assets folder)
```

**Screenshot verification** (local):
```bash
# headless Edge, one capture per deep link
msedge.exe --headless=new --disable-gpu --no-sandbox --hide-scrollbars \
  --window-size=1400,800 --screenshot=OUT.png --virtual-time-budget=3500 \
  --user-data-dir=<unique-dir> "file:///...html#s3"
```
**Notes**: (1) give **every page its own `user-data-dir`** (a shared one gets locked and only page one succeeds); (2) **never `taskkill /F` the browser** (it corrupts headless mode until restart).

## 7. When to use this vs PowerPoint

| Scenario | Use |
|---|---|
| Formal reporting, editable PowerPoint needed | `ppt-toolkit` (python-pptx) |
| Quick sharing, open-from-link | **this skill (HTML deck)** |
| Both | build the pptx first, export images for the HTML edition (or run both tracks) |

**HTML deck strengths**: single file, no install, deep-linkable, works on phones.
**Limitation**: content can't be re-edited inside PowerPoint.


## 8. Runnable references bundled

- `references/gallery-30-charts.html` — 30-chart dynamic gallery (5×6 grid = 18 consulting charts + 12 community favorites: liquid fill / word cloud / calendar heatmap / K-line / radar / funnel / gauge / force graph / ripple scatter / sunburst / box plot / Gantt). ECharts 5.5 loads from the bundled `assets/echarts.min.js`; works offline after unzip.
- `references/demo-interactive-deck.html` — a four-page demo deck: cover / interactive bar+line (annual-quarterly toggle + dataZoom) / bar race + rose dual chart / wrap-up. **Includes four color themes** (top-right swatches or the C key, `?theme=t1..t4` to deep-link). ECharts 5.5 loads from the bundled `assets/echarts.min.js`.

> **Free edition**: includes the core routes (stage, scaling, paging, HUD) and the build workflow. The PRO edition adds five exclusive chapters (interactive charts, the incremental-information principle for interactions, four color schemes, dynamic chart library, section navigation) and 3 QA scripts. Free edition: `bit-html-presentation-deck`.
