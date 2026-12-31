# chart-patterns — Complete Chart Pattern Library Specification

> Expansion of SKILL.md Section 3. For each chart type: when to use, data shape, three-carrier adaptation, full parameters (coordinates / colors / font sizes / anti-overlap).
> Defaults follow Palette Scheme B (deep navy system, primary `1B2A45`); for Scheme A (bright blue system), swap colors per the SKILL.md Section 4 palette mapping — structure stays the same.
> Runnable templates live in `scripts/`; parameters here map 1:1 to the scripts.

---

## 0. Chart Selection Table (consult before you draw)

| Your data | Chart | Do NOT use |
|---|---|---|
| Positioning multiple objects on two **qualitative** dimensions (leadership × crowding, innovation × market) | Positioning scatter (§1) | Bar chart (implies precise measurement) |
| Two dimensions, quadrant semantics only, few or unimportant points | Simplified quadrant (§2) | — |
| Composition shares, ≤5 categories, with absolute values (amount / headcount) | Pie chart (§3) | ≥6 categories (use horizontal bars); share gaps <5% (unreadable) |
| Anchored narrative: left "fact" → right "forecast" (approved sales → market space) | Horizontal anchor bar (§4) | Mixing fact and forecast in one coordinate system |
| Two/three-set overlap (target co-expression, mechanism intersection, capability overlap) | Venn diagram (§5) | Four sets (cannot draw cleanly) |
| Population size / subgroup share illustration (patient counts, coverage) | Human icons (§6) | Encoding counts by area (area is not linear in count; exaggerates) |
| Pathway / structure / process, no original literature figure available | Mechanism schematic (§7) | Turning the schematic into a chart with data axes |
| Stock → incremental decomposition → peak (market sizing, cost breakdown) | Waterfall (§8) | ≤3 increments (harder to read); precise splits without a source |
| Time progress and heat of multiple paths / solutions | Frameless timeline / swimlane (§9) | White background boxes on events (the #1 aesthetic killer); single path (use a plain timeline) |

**General disclaimer**: qualitative ranking data must carry a disclaimer line inside or beside the chart, e.g. `Points are qualitative rankings, not precise measurements`. Forecast data must be labeled "analyst estimate, not fact".

---

## 1. Positioning Scatter

**When to use**: position multiple objects on two qualitative dimensions, with one protagonist that must stand out. Typical: competitive positioning (generational leadership × competitive crowding).

**Data shape**: one point per object `(x, y, main label, sub label, group color, label position)`. x/y are 0–10 qualitative scales with **no physical units** — hence no axis ticks and a mandatory disclaimer.

**Full matplotlib parameters** (template: `scripts/positioning_scatter.py`):

```
fig      figsize=(10, 7), dpi=200
axes     fig.add_axes([0.085, 0.16, 0.905, 0.80])   # left 8.5% reserved for y-axis labels
xlim/ylim (0, 10), ax.set_xticks([]) ax.set_yticks([])  # qualitative axes, no ticks
spines   all set_color('#DDE2E4')
grid     axvline/axhline every 1 unit, color='#e3e9f5', lw=0.6, zorder=1
```

**Quadrant tints** (alpha=0.55, zorder=0, draw tints before points):

| Zone | Semantics | Color |
|---|---|---|
| Top-right (high leadership × high crowding) | Red-ocean competition | `#fdecec` + quadrant text `#a03c34` |
| Bottom-right (high leadership × low crowding) | Target zone / blue ocean | `#eef7ee` + quadrant text `#2c7a3f` |
| Other two zones | Neutral | `#f4f7fa` |

Quadrant text sits just inside the corner (e.g. `ax.text(5.15, 9.55, ...)` fontsize=11), one line stating "dimension combination → conclusion".

**Point drawing**:

```
Ordinary object  ax.scatter([x],[y], s=200, color=group color, edgecolors='white', linewidths=1.5, zorder=5)
Protagonist      two stacked layers:
                 ① s=340, color=NAVY, edgecolors='white', linewidths=2, zorder=5
                 ② s=340, color='none', edgecolors=GOLD(EC8C1C), linewidths=2.2, zorder=6
```

Group colors (Scheme B, deep navy): protagonist NAVY `1B2A45`, secondary group light blue `7FB3E8`, reference group gray `9AA7B5`.

**Label anti-overlap**: each point carries `label_pos ∈ {above, below, right}`:

```
above: ax.text(x, y+0.30, main label, fontsize=12, bold, ha='center', va='bottom')
       ax.text(x, y+0.70, sub label, fontsize=9, color='#6B7A8C')
below: ax.text(x, y-0.30, main label, fontsize=11.5, bold, va='top')
       ax.text(x, y-0.68, sub label, fontsize=9)
right: ax.text(x+0.30, y+0.10, main label, fontsize=11.5, bold, ha='left')
       ax.text(x+0.30, y-0.28, sub label, fontsize=9)
```

Layout rule: point in the left half → `right`; upper half → `below`; lower half / protagonist → `above`. **After drawing, visually check neighboring labels for collisions**; change position if they collide.

**Protagonist callout**: `ax.annotate('', xy=(protagonist x, protagonist y), xytext=(offset point), arrowprops=dict(arrowstyle='->', color=GOLD, lw=1.6))` + a short conclusion (GOLD, bold, fontsize=11) placed on the callout origin side.

**Legend**: hand-laid out with `fig.text` below the axes (leg_y≈-0.135 in axes-relative position), one row: `■ Protagonist`, `● Group 1`, `● Group 2`. Disclaimer line directly below the legend (fontsize=9, gray `#6B7A8C`): `Points are qualitative rankings, not precise measurements; … (data as of …)`.

**HTML adaptation**: same structure as inline SVG — quadrant tints as `<rect>`, points as `<circle>` (protagonist gets a gold stroke ring), labels as `<text>`. Suggested viewBox 800×560. Font conversion: matplotlib 12pt ≈ SVG 15–16px (rendered at 10in width).

---

## 2. Quadrant Chart (Simplified)

**When to use**: you only need the quadrant semantics ("we are in the blue ocean"), points are few or unimportant, no per-object labels needed.

Method: the §1 trio of tint + axis labels + quadrant text; place only 2–4 points (protagonist + a few references), omit sub labels and callouts. All other parameters as §1.

**Carrier note**: on slides a quadrant chart often shares the page with the text conclusion — chart occupies the left 60%, conclusion text the right 40%; the chart carries no large title (the page title covers it).

---

## 3. Pie Chart (PIL)

**When to use**: composition shares, ≤5 categories (with three or more categories, every slice's absolute value must be readable from the legend).

**Full PIL parameters** (template: `scripts/pie_chart.py`):

```
Supersampling SS=2, draw at logical W×H × SS, final resize((W,H), LANCZOS)
White bg     Image.new("RGB", (W*SS, H*SS), (255,255,255))
Fonts        msyhbd.ttc (bold) / msyh.ttc (regular); font sizes must be × SS
Pie area     center (210*SS, 200*SS), R=150*SS (example for 1000×400 canvas)
Start angle  start=-90 (12 o'clock), per-slice pieslice
Labels       slice mid-angle mid=radians(start+sweep/2), percentage at radius R*0.62
             white or dark text by slice background brightness (dark bg → white text,
             light bg → dark text 1B2A45)
Stroke       final d.ellipse ring width=3*SS white stroke, leaving white gaps between slices
Legend       from x=430*SS on the right, row height 56*SS, group vertically centered:
             ly0 = (H*SS - n*row_h) // 2
             each row: 20*SS color chip + "Name  absolute (percentage)", fontsize 15.5*SS
```

**Palette order** (Scheme B deep navy, largest share first): `1B2A45 → 0B6E99 → 5B9BD5 → 9FB4CC` (dark to light). Scheme A bright blue: `3260E1 → 1A3A8F → 7A9BE0 → E3E6EB`.

**Forbidden**: 3D pies, exploded slices, more than 5 categories, pure-percentage pies without absolute values (readers cannot judge magnitude).

**HTML adaptation**: prefer a horizontal bar chart (§4 variant); if a pie is truly needed use SVG `<path>` arcs or conic-gradient — no canvas (poor readability in offline single-file HTML).

---

## 4. Horizontal Anchor Bar (Left Fact + Right Forecast)

**When to use**: the narrative is "what already happened (anchor) → forecast space", fits one screen as an extra-wide horizontal bar. Typical: approved product sales → target market space.

**Full matplotlib parameters** (template: `scripts/sales_anchor.py`):

```
fig       figsize=(11.6, 2.0), dpi=200, facecolor='white'  # extra-wide bar, full slide width
left ax   fig.add_axes([0.175, 0.06, 0.33, 0.78])
          barh: ys=[n-1,...,0] top-down, height=0.5
          value at bar end: ax.text(v+1.0, yy, value, fontsize=12, bold, va='center')
          yticklabels fontsize=9.5; xlim leaves 25% headroom for end values; drop all xticks
          hide all spines; tick_params(axis='y', length=0)
          subplot title fig.text(0.02, 0.93, ...) fontsize=11.5 bold
divider   fig.add_artist(plt.Line2D([0.545, 0.545], [0.08, 0.92], color='#DDE2E4', lw=1))
right ax  fig.add_axes([0.575, 0.05, 0.41, 0.82]) + axis('off'), pure text layout:
          subtitle (bold 11.5, NAVY) → current-state line (10, gray 6B7A8C)
          → forecast headline number (16, bold, accent 00A3E0) → CAGR side note (10.5 bold same color)
          → footnote (10, 2B3138)
```

**Semantic split**: the left zone holds **only facts that already happened** (deep-navy bars, at most one accent-blue bar allowed); the right zone **must** carry the words "analyst estimate, not fact" in its subtitle.

**Forbidden**: sharing one coordinate system between left and right; precise unsourced numbers in the forecast zone (forecasts must cite a source or a range).
---

## 5. Venn Diagram (drawn directly in slidep DSL)

**When to use**: two/three-set overlap (target co-expression, mechanism intersection). Few elements (≤3 circles + labels + footnote) — direct DSL drawing beats exporting an image.

**Full slidep DSL parameters** (from a real project P12):

```
Container  <Box style={{position:'relative', width:'100%', height:150}}>
Circle A   position:absolute, top:6, left:115, width:120, height:120,
           borderRadius:60 (= half the diameter → true circle), background:'#0B6E99', opacity:0.55
Circle B   same size, left:190 (overlaps A by 45 = 37.5% of diameter, overlap stays readable),
           background:'#1B2A45', opacity:0.55
Labels     position:absolute on each circle's non-overlapping side (A left half, B right half),
           fontSize:16, bold; white text on dark circle, dark text on light circle
Side notes "Single target misses X" on both sides (fontSize:12.5, color:'#6B7A8C')
Footnote   MUST be outside the canvas (below the container): "Mechanism schematic,
           not a measured joint-expression profile"
           — a Venn is a schematic; without the footnote readers take it for data
```

**Three-circle variant**: triangular vertex layout, overlap ratio kept at 30–40%, core label in the central intersection; beyond 3 circles give up and use a table.

**PPT/HTML adaptation**: if there are >8 elements or you need exact overlap areas, export PNG via matplotlib/PIL; for pure schematics prefer DSL (editable, no bitmap blur).

---

## 6. Human Icons (PIL)

**When to use**: population-size illustration — total patients, subgroup share, coverage rate. One "person" = fixed headcount (stated in the legend, e.g. 1 person = 1 million).

**Full PIL parameters**:

```
Supersampling SS=4 (small shapes need crisp edges)
Single icon  head: d.ellipse diameter ≈ 0.30× unit height
             body: d.rounded_rectangle width ≈ 0.52× unit height, radius ≈ 0.18× unit height
             ⚠ no arms (field feedback: arms look bad)
Layout       row-major grid, row pitch = unit height × 1.25; fill = target group accent color,
             unselected groups = light gray #E3E6EB
Highlight    target group in primary color, control group light gray — no red/green contrast
Annotation   state "1 person = XX" conversion inside or beside the chart, or the
             area encoding will be misread
```

**Forbidden**: partially filled icons for fractions (half a circle is unreadable — use numbers); more than 50 icons (switch to a bar chart).

---

## 7. Mechanism Schematic

**When to use**: pathway / structure / process, with no original literature figure available (passes the third "no-figure" criterion of the general rules: self-built comparison/mechanism frameworks get a self-drawn concept diagram, not an original figure).

**Rules**:
1. **Draw relationships, not data** — no axes, no ticks, no precise numbers; the moment a number appears it becomes a data chart and must follow §1–§4.
2. **Numbered steps**: processes use circled numbers ①②③ (DSL: 24×24 Box + borderRadius 12 + white text), one sentence per step.
3. **Scope footnote is mandatory**: "Mechanism schematic" or "Schematic, not measured", placed outside the canvas.
4. ≤8 elements → DSL direct drawing; >8 elements or curved arrows → export PNG via matplotlib/PIL.
5. Color semantics: protagonist / main pathway in the project primary color (NAVY / brand blue), inhibition / negative feedback in gray, **no red/green**.

---

## 8. Waterfall (Stock → Incremental Breakdown → Peak)

**When to use**: the narrative is "one stock anchor + several incremental drivers = one peak", letting readers see which optimistic assumptions build the peak. Typical: market sizing (existing sales → substitution → expansion → pricing → peak).

**Data shape**: ordered list `(label, value, type)`, type ∈ {anchor, up, down, total}; optional reference band `(lo, hi, annotation)`.

**Full matplotlib parameters** (template: `scripts/waterfall_chart.py`):

```
fig       figsize=(11.6, 5.4) full page / (6.2, 4.8) half page, dpi=100, bg #FBFCFE
Layout    GAP=0.30 bar spacing, BAR_W=0.62 bar width; axes fig.add_axes([0.06, 0.14, 0.91, 0.76])
Coords    bar centers x advance from 0.5 by (1+GAP); xmax = last center; span = xmax+0.5
          ⚠ total bar and increment bars MUST advance in the same coordinate system,
          xlim=(0, span) — total bar overflowing the canvas is the #1 bug
Colors    anchor gray #5D6972 / positive increment blue (#00A3E0 or #0B6E99) /
          negative increment red #B8452F / total deep navy #1B2A45
Value labels above-outside the bar top (b0+h0+2%), fontsize=12 bold — never inside the bar
          (narrow bars cannot hold text)
Connector dotted line from increment bar top to the next bar's starting cumulative level
          (LGRAY lw=0.9 ls=':', zorder=2)
Reference band axhspan low-saturation fill (#E8EDF4 alpha 0.7) + right-side annotation;
          reference line axhline dashed
Axis style drop all ticks and spines; y grid #E3E9f5 lw=0.6
Below-bar labels hand-laid fig.text, mapping fx = L + (cx+0.30)/span*(R-L) —
          MUST share span with the data layer
```

**Three field lessons (all learned the hard way)**:
1. **Total bar overflow**: if the total bar's x advances extra (e.g. `x += 0.30` then computing xlim), the total bar lands outside the canvas — only the number remains. Rule: the total bar is simply the last item of the sequence; it shares the same advance logic and the same span.
2. **fig-layer vs data-layer coordinate mismatch**: when hand-laying labels with fig.text, the divisor must match the span of `set_xlim`, or all labels shift left/right.
3. **Incremental splits must cite a source**: if a three-way split (like 3.65/5.50/6.50) comes from a self-built allocation model, the page footer / chart side must state "self-built allocation model, no external source" — a waterfall puts assumptions on display; the disclaimer is not optional.

**Forbidden**: more than 5 increments (unreadable — use a table); green for negative increments (semantic confusion); light-colored total bar (the total is the protagonist and must be the darkest).

---

## 9. Frameless Timeline / Swimlane Progress Chart (Multi-Path Exploration)

**When to use**: the time progress and heat of different solution paths to the same problem — e.g. dual-toxin vs single novel toxin for resistance solutions. Two or more paths, each with 3–6 key events.

**Core iron rule (user's own words, verbatim-level requirement)**:
> Text must always be **frameless**, transparent background, floating directly on the curves. Any white/colored background box covers the curves and other content — the #1 aesthetic killer for this chart type.

**Full matplotlib parameters** (template: `scripts/timeline_frameless.py`):

```
Canvas    W×H = 1600×660 px (dpi=100), embedded in slides at ~785×452; bg #FBFCFE
Swimlanes upper lane baseline y≈0.68, lower lane y≈0.30 (fig fractions);
          dotted divider between (ls=':', no solid frame)
Heat curve composite Gaussian bumps (bump(x,cx,w,h)=h·exp(−(x−cx)²/2w²)) expressing
          "exploration heat", not real data
          fill_between to chart bottom, alpha only 0.04–0.05 (very low, never fights text);
          curve lw=2.2
Event markers ordinary dot s=90; peak solid dot s=150; trough red cross marker='x' ms=11;
          our own marker: gold-ring double layer (outer #EC8C1C, inner NAVY)
Event labels title fontsize=11 bold + subtitle 8.5 gray #6B7A8C, all frameless
          position: adjacent events in the same lane alternate up/down;
          lower lane defaults to downward (avoid pressing the upper lane)
          offsets: title ey±0.045, subtitle ey±0.085 (va bottom/top accordingly)
Lane labels frameless fig-layer text above the left end of each lane (12 bold, lane primary color)
Time scale bottom row of frameless text (9.5 gray) with one #E3E9F5 hairline
```

**Four presentation variants from Western consulting decks** (same content, four drafts to choose from; field-verified 2026-12):
1. **McKinsey swimlane heat map**: dual-lane composite curves + frameless event dots, highest information density;
2. **BCG comparison matrix**: three rows (path × solution idea × key events × current state) color-bar matrix; fits ≤3 paths when you must show "where each path is stuck";
3. **FT / Economist dual-baseline timeline**: two baselines compared top/bottom, events alternate labels above/below — strongest narrative feel;
4. **Bain minimal slope chart**: two crossing curves (one falling, one rising), only start/end conclusion labels — most restrained.

**Post-draw checklist**: ① no text carries a background box; ② adjacent event labels do not overlap (switch up/down or shorten subtitle); ③ no element truncates a curve; ④ swimlane paths ≤3 (more → use a matrix).

**Forbidden**: white Rectangle/FancyBboxPatch event boxes; large solid borders; more than 6 events per lane (move to an appendix table).
---

# Part II · Editorial Advanced Chart Types (§10–§14)

> Source: 5 consulting-grade chart screenshots supplied externally on 2026-12-19 (real-world chart set from PaWork AI PPT).
> The value of these 5 charts lies not in the chart types themselves but in the **single visual contract** they share — see §9.5.
> The 5 chart types in this Part share the theme layer `scripts/_editorial_theme.py`; do not hardcode color values per script.

## 9.5 Editorial Visual Contract (runs through §10–§14)

This is the most valuable thing to codify from that chart set. **It is a separate system from `plotly-chart-builder`'s `theme.py` — do not mix them**: plotly is the interactive-HTML route (8-color categorical palette + legend); this contract is the static-PPT export route.

| Dimension | This contract (editorial) |
|---|---|
| Background | Pure white paper `#FFFFFF`, **no grid background, no gradients, no shadows** |
| Ink | Charcoal `#1A1A1A` (title/body), `#4A4A4A` (secondary), `#8A8A8A` (footnotes) |
| Focus color | **The page's only dark blue `#1F3A93`**. Everything else de-emphasized to gray scale |
| Semantic colors | Only two, when directions oppose: bearish `#8C2F26` dark red / bullish `#1F3A93` dark blue. **No green** |
| Legend | **No separate legend**. Names and values are labeled directly next to the marks |
| Decoration | **Forbidden**: colored rounded cards, gradient shadows, decorative icons, 3D effects |
| Title | A conclusion sentence + number. Subtitle states unit and basis; never repeats the title |
| Footer | **Mandatory**: data source + statistical basis (data date, forecast or not, self-built-model disclosure) |
| Per page | Exactly one chart type |

**Footer — one of three mandatory disclaimers**: forecast data → "analyst estimate, not fact"; self-built splits → "self-built allocation model, no external source"; fictional examples → "all values simulated; not corresponding to any real company".

**Three layout iron rules (field-learned)**:
1. **Labels must not sit on top of marks**. Multi-node rows with insufficient line pitch will inevitably collide — learned on Sankey, learned on bullet and dumbbell charts.
2. **Left/right margins are computed from measured text width**, never estimated as "character count × factor". Mixed CJK/English (`$117B (cash)`, `Alphabet`) underestimates and gets clipped. Use `_editorial_theme.label_column_width()`.
3. **Title / subtitle / footer must not overlap the plot area**. Leave enough top margin (title block + endpoint headers + band names — three layers).

---

## 10. Bullet Chart

**When to use**: verify multiple KPIs on one screen. **Replaces inefficient gauges** — a gauge reads one KPI at a time with low precision.

**Data shape**: each row `(name, sub note, actual, target, attainment text, risk text, risk color)`; three bands `(start, end, color)` shared across all rows.

**Full parameters** (template: `scripts/bullet_chart.py`):

```
fig       figsize=(11.6, 5.2), dpi=200, facecolor='#FFFFFF'
Plot area L=0.185 (left for name + sub note) R=0.79 (right for attainment readout)
          T=0.80 B=0.13
Row pitch ROW_GAP=0.92, ys=[(n-1-i)*ROW_GAP]
Bands     three light-gray segments #F2F2F2 / #E4E4E4 / #D6D6D6, drawn once as a Rectangle
          (not per row); band names labeled on one row above the plot area instead of a legend
Actual bar deep blue #1F3A93 thick Rectangle, height BAR_H=0.42
Target line black short vertical line '#111111' lw=2.0, zorder above the bar, drawn on the bar
Right readout attainment (13 bold) + risk status (9.5), labeled directly, no legend
Bottom scale one hairline + 0/50/125% numbers; the 100% slot is given to the
          "target 100%" note to avoid overlapping text
```

**Key points**:
- The three bands are **one shared ruler** for every row. Per-row bands destroy horizontal comparison.
- Attainment = actual ÷ target × 100%; bar length follows the same ratio; the x-axis unit is "percent of budget target".
- Risk status text (on track / warning) is labeled directly under the readout, no separate legend.

**Forbidden**: per-row different bands; target line in deep blue (confuses with the actual bar); gauges (use bullet); >8 rows (use a table).

---

## 11. Dumbbell Gap Chart

**When to use**: two-period value comparison of the same set of objects. **An elegant replacement for clunky paired bars** — paired bars make readers compare bar heights; a dumbbell draws the "gap" as one line.

**Data shape**: each row `(name, sub note, old value, new value, delta text)`, sorted by new value descending.

**Full parameters** (template: `scripts/dumbbell_chart.py`):

```
fig       figsize=(11.6, 5.4), dpi=200
Plot area L=label_column_width() measured  R=1−right margin  T=0.845 B=0.145
Connector light gray #D2D2D2 lw=2.0, zorder=2; focus row dark blue lw=2.6, zorder=3
Old dot   light gray #BFBFBF s=110
New dot   deep blue #1F3A93 s=110
End labels old 9.5 gray / new 13 bold dark blue, both 0.24 directly below the dot
Delta note centered +0.20 above the connector, 9.5 bold ink, e.g. "+$137B / +165% (2.7×)"
Legend    one hand-laid row on top: gray dot+line segment + text, blue dot+line segment + text
          (not a color-chip legend)
Bottom scale $0B/$50B/$100B/$150B/$200B
```

**Key points**:
- **Rows sorted by new value descending**; the eye reads top to bottom.
- Delta note goes **directly above the connector** (not to the right), so the reader sees "how much it changed" at a glance.
- Left/right labels anchor outside the plot area with `transform=ax.get_yaxis_transform()`, strictly tied to the plot area width.

**Forbidden**: alphabetical sorting (old-value sorting is acceptable, but never mix the two periods); rainbow-colored connectors; end values stuffed into the legend.
---

## 12. Slope Chart

**When to use**: two-period rank reshuffling or share migration. **Skips complex grids — see at a glance who leaps against the trend and who falls behind**.

**Data shape**: each item `(name, old value, new value, is focus)`.

**Full parameters** (template: `scripts/slope_chart.py`):

```
fig       figsize=(11.6, 5.6), dpi=200
Plot area L=0.115 R=0.955 T=0.80 B=0.135; xlim=(-0.62, 2.10)
Vertical position ★ key: vertical axis encodes RANK, not absolute value
          each column maps its own sort order to slots SLOT=1/n
          TOP_PAD=0.86, BOT_PAD=0.06, ypos = TOP_PAD - rank*SLOT
          ⚠ when the two periods differ in magnitude (left max 9318 vs right 4838),
            mapping both onto one value axis squeezes all labels into overlapping
            pileup at the bottom
End axes  light gray #E8E8E8 lw=1.0
Endpoint headers on top, 12 bold ink
Connectors focus: deep blue lw=2.6; others: light gray #D2D2D2 lw=1.4
Left labels #rank (9.5 gray) + name (12, focus bold deep blue) + value (9.5 gray),
          all ha='right' left of the vertical axis
Right labels #rank + name + value + change rate (+63%), all ha='left' right of the axis
```

**Key points**:
- **Only one (or two) focus lines** — highlight only "the thing you are talking about"; gray out everything else. This is exactly the "page's only focus color" rule.
- Change rates are **computed live** by the script as `(new−old)/old` — never hardcode percentages; hardcoded values inevitably clash with the chart's basis.
- Declines in dark red, focus in deep blue, everything else gray.

**Forbidden**: coloring every line (loses focus); absolute values on the vertical axis (labels collide); >3 time points (use a line chart or bump chart).

---

## 13. Tornado Sensitivity Chart

**When to use**: financial modeling and IC stress testing — sorted by swing magnitude from largest to smallest, **directly pinning down the most fragile assumption**.

**Data shape**: each row `(variable name, swing note, low value, high value)`; all rows share the same baseline valuation `BASE`.

**Full parameters** (template: `scripts/tornado_chart.py`):

```
fig       figsize=(11.6, 5.4), dpi=200
Plot area L=label_column_width() measured  R=1−right margin  T=0.845 B=0.135
Coords    x-axis = value per share (VMIN=360, VMAX=520), y-axis without ticks
Baseline  center black line '#111111' lw=1.8 zorder=4, "Baseline value per share $437" on top
Bars      left segment barh(lo-BASE, left=BASE) dark red #8C2F26
          right segment barh(hi-BASE, left=BASE) deep blue #1F3A93
          BAR_H=0.46, both segments share the same origin (center axis) extending outward
Bar ends  extreme value 9.5 bold (dark red / deep blue) + percent vs baseline 9.5 gray
Left side variable name 12 bold + swing note 9.5 gray
Bottom scale includes BASE itself as a tick (otherwise readers cannot locate the center
          axis); BASE tick in bold ink
Direction cues bottom-left "← Bearish assumption" dark red, bottom-right "Bullish assumption →" deep blue
```

**Key points**:
- **Sort strictly by swing magnitude (bar length), largest first** — not by variable name or alphabet. **An unsorted tornado is not a tornado.**
- Left and right segments must share **the same origin (center axis)** via `left=BASE`.
- The bottom scale must include the baseline value itself. If it only appears on top and not in the scale, readers cannot locate the center axis.
- **Write the title in terms of "swing multiple"**, not one-sided percentages. One-sided percentages mislead — PoS one-sided +27% and share one-sided +30% look close, yet the swings <value A> vs <value B> differ by 44%.

**★ Complete variable set for sensitivity analysis (biopharma valuation scenario)**:

| Variable | Typical swing | Note |
|---|---|---|
| Peak share / market penetration | ±2–5pp | Usually the #1 driver |
| Launch timing | delay 1–2 years | Valuation loss per year of delay |
| Clinical PoS | 9–18% | Read by indication (orphan vs non-orphan) |
| Patent protection / PTE | cliff ±2–4 years | Often missed in early biotech, yet swing can rank top three |
| WACC / discount rate | ±2pp | Longer duration → more sensitive; **an internal assumption, not a diligence item** |
| Net price | ±20–50% | When China share <10%, it is noise, not a driver |
| R&D cost | ±50% | Secondary when its share is low |
| CAPEX / in-house capacity | 5–8% of peak revenue | Early biotech can usually defend near zero |

**★ Hard rule for endpoint values (real-project lesson)**:
- Endpoints must come from **the interval the model itself declares**, not the tiers of another worksheet.
  In one project's AD model, `Assumptions!E25` said "NRDD small-cap 8–12.6%, take the middle", `B25=10%`;
  I once wrongly used 17.7% from another worksheet — 5.1pp above the upper bound — and both indication A/B rNPV turned negative at that tier.
- **Out-of-range criterion**: if at an endpoint at least one indication's rNPV turns negative or becomes non-monotonic → that tier is not a sensitivity endpoint, it is a breakage tier.
- Sensitivity endpoints use **the two ends of the model's own stated interval**; middle tiers can be supplements.

**★ Exogenous risk vs internal assumption (must be annotated on the chart)**:

| Category | Variables | Communication meaning |
|---|---|---|
| Exogenous risk | launch timing, market share, approval probability, patent term, penetration | has an external counterparty; diligenceable, negotiable |
| Internal assumption | WACC, discount rate, terminal multiple, margin structure | chosen by the valuer; **not a diligence item** |

If the largest swing belongs to an internal assumption, say so in the title (e.g. "The discount-rate assumption is an internal variable chosen by the valuer; its $140M swing ranks first; the genuinely exogenous risks are launch timing and share").

**★ Large swing ≠ unfair assumption**: first back out the effective duration `D ≈ −(ΔPV/PV) × (1+W) / ΔW`.
If the cash-flow center of gravity sits 15 years out, D≈15 years makes ±2.6pp produce ±35%~+40% — a mathematical necessity.
Put that duration number in the footer and readers will not question fairness.

**★ Data-source priority (established after the 2026-12-19 real-project work)**:

```
Original Excel model (Assumptions/Sensitivity/DCF sheets)   ← highest priority
   ↓ when unavailable
Tables in PPT/reports (secondhand restatement)              ← may use a different basis; label it
   ↓ when neither exists
Extrapolate from first principles yourself                  ← state every premise line by line
```

**★ Multi-indication platform-level aggregation (mandatory for pipeline valuation)**:

Pipeline-level rNPV sensitivity must be **aggregated to the platform layer before drawing**; never let one indication represent the whole platform:

| Step | Practice | Verified on a real project |
|---|---|---|
| ① Find the platform roll-up sheet | usually in one of the models, `C10 = SUM(C6:C9)` | the "Platform Roll-up" sheet |
| ② Baseline reconciliation | sum of indications must match the roll-up | $186.15M vs $186.09M ($0.06M rounding) |
| ③ Endpoint summation | variable endpoint = sum of each indication's value at that variable | launch timing $129M→$252M |
| ④ Variables move in sync | every indication moves to worst/best, **not just the biggest one** | four indications delayed/advanced together |
| ⑤ Basis separation | orphan-drug two-layer weighting vs flat 12%; in PoS sensitivity orphan drugs need two separate lines then weighted | T1D 12%/18% two lines |
| ⑥ Baseline params differ per indication | WACC, PoS, launch year, patent-cliff year all vary by indication | launch years 2032/2034/2036/2036 |

**★ Conclusions change after aggregation (real-project example)**:
- AD alone → ranking was "share $110M > PoS $67M > PTE $52M > WACC $47M > penetration $43M"
- Aggregated to platform → ranking becomes "**launch timing $123M** > share $110M > PoS $101M > WACC $70M > PTE $56M > penetration $43M"
- Reason: launch timing and WACC affect all four indications; share/penetration affect only AD

**Handling secondhand restatements that conflict with the original model (real-project example)**:
- PPT three-scenario table: share 2%/5%/7% → platform $171M/$307M/$398M
- Original model Sensitivity ②: share 3%/5%/7% → AD $79M/$134M/$189M
- Original model Assumptions: WACC 10%, AD PoS 12% flat
- **Conflict**: at the same 5% share, the implied AD values differ by $121M ($255M vs $134M); the PPT's stated "+1pp ≈ $65M" also conflicts with the original model's $27.5M/pp
- **Handling**: redraw from the original model as baseline (note the difference in a footnote on the three-scenario table); **never silently pick one, never present both side by side**

**★ Three traps when reading xlsx**:
1. **Discounted vs undiscounted columns**: in a DCF sheet, FCFF / risk-adjusted FCFF / present value are three columns; grabbing the wrong one double-discounts (real example: $741M vs correct $134M). Check the summation formula (e.g. `=SUM(P5:P38)`) before adding up.
2. **Formula cached values**: in xlsx, `<v>` is the last result Excel computed. Recomputing after parameter changes needs Excel/LibreOffice; otherwise you can only "copy the annual series + recompute with new parameters".
3. **Basis hierarchy**: within one model, the AD layer / platform layer / equity layer are three separate number sets; slopes (like $/pp) must not be mixed across layers.

**★ Basis-grade tagging (tag every variable so readers know how much to trust it)**:

| Tag | Meaning | Handling |
|---|---|---|
| `[Original]` | the report directly gives both endpoint values | draw directly |
| `[Measured]` | derived from a measured matrix (interpolation/scaling within the same model) | drawable; footnote the source |
| `[Extrapolated]` | linear extrapolation | drawable; footnote must state the premises |
| `[Missing]` | the report gives no valuation mapping | **do not draw a bar**; use a gray block labeled "valuation mapping not done" |

**★ Switching discount-rate tiers = switching baselines (easily missed)**:
When WACC moves from 10% to 13.6% (or any tier change), **the baseline value itself must be re-anchored through the discount factor** — total bar and increment bars share the center axis; if the center stays put while one end switches discount rate, the chart becomes internally inconsistent.

Operating order:
1. First ask: was the original baseline **given by the materials**, or **assumed by me** in a previous round?
   - Given by materials → recompute after the tier change; if the materials provide multiple bases, first determine which is the current model's baseline
   - Assumed by me → after the tier change, state the assumption on the chart and mark the results of alternative bases as well
2. Each indication computes its discount factor by **its own launch year** (different durations, different sensitivities) — never scale all with one coefficient
3. After the tier change, every variable anchored on absolute values (share, PoS, launch delay) must be converted in sync; the center axis moves accordingly

**★ Version awareness when cross-validating anchors**: different model versions (e.g. worksheet v3b vs the 2026-08-07 version) may produce opposite valuations even with identical parameter names (higher discount rate yet higher valuation means peak/patient-flow assumptions changed). **Never back out parameters from the ratio of two versions' values.**

**★ Three hard rules when adding variables (verified while adding PoS/WACC on 2026-12-19)**:
1. **First check whether the variable's baseline value actually exists in the materials.** If it is only "mentioned somewhere" without a real number → treat as "not given"; never borrow values from another project or indication.
2. **Verify premises before transferring elasticity coefficients across indications.** Same PoS 12% but different launch years (AD 2034 vs T1D 2032) → WACC sensitivity necessarily differs; do not copy over.
3. **PoS bases differ by indication** (orphan-weighted 16.8% vs 12% without orphan weighting); never scale them by one ratio. Multiply the **elasticity ratio** from the measured matrix onto each reported baseline instead of using the matrix's absolute values directly.

**Forbidden**: unsorted bars; left/right segments with different origins (visually no longer a tornado); >8 variables (use a table); green for downside; footnotes with hand-written y coordinates (adjacent lines easily collide — use an evenly spaced row list).

---

## 14. Bezier Sankey Flow Diagram

**When to use**: P&L step-by-step breakdown, capital flows, or energy loss — **see at a glance how every 100 units of revenue flow into costs, expenses, and net profit**.

**Data shape**:
```
NODES = [(name, sub note, level)]     level 0=source 1=middle 2=breakdown 3=result
FLOWS = [(source name, target name, value, is focus)]
```

**Full parameters** (template: `scripts/sankey_flow.py`):

```
fig       figsize=(12.0, 5.6), dpi=200
Plot area ax=[0.115, B, 0.875, T-B] (fixed label column on the left)
Node height = node in/out flow × UNIT_H(0.0040)
Grouping  by level; within a level sorted by flow descending
Layer height = max(sum of bar heights + gaps, label row height × node count)  ← both must fit
Layer positions top-down, LAYER_GAP=0.06 between layers
Horizontal  one column per level lv_x = 0.02 + i*0.235, node bar width NODE_W=0.007
Flow ribbons MplPath Bezier: verts=[(x0,y0),(mid,y0),(mid,y1),(x1,y1),
                                   (x1,y1+h),(mid,y1+h),(mid,y0+h),(x0,y0+h),(x0,y0)]
          codes=[MOVETO,CURVE4×3,LINETO,CURVE4×3,CLOSEPOLY]
          focus deep blue #1F3A93, others light gray #DCDCDC
Label y   ★ key: label_y laid out by FIXED row height LABEL_ROW=0.088, decoupled from bar centers
          when bars are thin (e.g. 1.7B operating expense), bar-center spacing is too small
          → labels inevitably collide
Leader lines thin elbow lines '#E0E0E0' lw=0.8 from label anchor to bar center
```

**Key points (field-learned)**:
1. **Vertical layout must be algorithmic — never hand-fill y coordinates.** Hand layout yields colliding labels connected to the wrong nodes.
2. **Label positions decoupled from bar positions**: bars stack by flow; labels lay out at fixed row height; leader lines connect the two. Reason: the smallest bar is only 1.7B; bar-center spacing is far smaller than label height.
3. **Layer height takes the larger of "bar height" and "label row height"**. Count bars only and labels overflow into adjacent layers.
4. Level 2 (breakdown layer) has the most nodes; scale row height per level (`LABEL_ROW_BY_LV`).

**Forbidden**: hand-laid vertical coordinates; labels following bar centers; ribbon widths not proportional to amounts; more than 30 nodes (crossing ribbons become unreadable).
---

## Appendix: Cross-Chart Common Checks

1. Specify all CJK fonts explicitly (Microsoft YaHei / msyh*.ttc); never rely on system defaults.
2. Minus signs: `axes.unicode_minus=False` (matplotlib); not an issue for PIL.
2b. **Text containing `$` must disable mathtext**: `plt.rcParams['text.parse_math'] = False`. Otherwise `$137B` is parsed as a math formula and the CJK part turns into tofu blocks (already set globally in `_editorial_theme.py`).
3. Uniform output `dpi=200, facecolor='white'`; for PIL, visually check dimensions and four-side margins after export.
4. Multiple charts in one deck: keep primary color, accent color, and font-size hierarchy consistent (title 11.5–12 bold, body 10–10.5, footnote 9).
5. After every chart is saved: open and inspect → no clipping, no label overlap, no black frame (the WPS empty-solidFill lesson) → then embed.
6. **Left/right margins computed from measured text width** (`label_column_width()`), never estimated from character count — mixed CJK/English underestimates.

---

## 15. Football Field Chart — Valuation Summary Page

Template: `scripts/football_field.py`

**When to use**: a valuation page aggregating implied value ranges from multiple methods (52-week range / comparables / precedents / DCF / LBO) — see the overlap zone and where the current price sits at a glance.

**Data shape**: each row = (method name, lower bound, upper bound, basis note).

**Key techniques**:
1. Draw range bars with `ax.barh(hi-lo, left=lo)` — the transparent-origin trick: bars float from lo to hi, not from zero.
2. The current-price vertical line `axvline` spans the full chart, labeled at the top; this is the chart's anchor.
3. Basis must be uniform: EV and equity value must not share one chart; precedent transactions include control premium — mark with a dashed border + footnote "not applicable to minority stakes".
4. Row order: market evidence (52-week) on top → relative valuation → intrinsic value (DCF) at the bottom; the eye walks from "what is" to "what should be".
5. Label upper/lower values directly at each bar's right/left side; basis notes after the method name or in the footer.

**Forbidden**: hardcoding ranges to the desired result (cherry-picking); mixing EV and per-share; a single method (that is not a football field).

## 16. Mekko Market Map (Marimekko) — Size × Share

Template: `scripts/mekko_market.py`

**When to use**: market map. Column width = segment market size, column height = share composition. Find "big but low-share" white space. A signature consulting chart; Excel cannot produce it natively.

**Data shape**: each row = (segment name, size weight, [(company, share %), ...]); shares per column sum to 100.

**Key techniques**:
1. Each block's area = size weight × share; **area is proportional to real share** — that is the entire point of a Mekko.
2. Focus company in deep blue, others in gray scale; the focus color goes to exactly one protagonist.
3. Label segment name + size share at the column base; label company names inside blocks (only ≥13%; small blocks fold into "Other").
4. Columns ≤6–7; blocks <5% merge into "Other", otherwise the chart is unreadable.

**Forbidden**: equal column widths (that is just a 100% stacked bar); shares not normalized; forcing more than 7 columns.

## 17. Pareto Chart — Find the Vital Few

Template: `scripts/pareto_chart.py`

**When to use**: loss drivers, customer concentration, complaint types — "which few factors dominate". 80/20 analysis.

**Data shape**: each row = (factor name, value), sorted descending.

**Key techniques**:
1. Bars sorted descending — the precondition of a Pareto: unsorted, "how many items reach 80% cumulative" is meaningless.
2. Cumulative percentage line (0–100%) on the secondary axis, with every cumulative point labeled.
3. An 80% reference dashed line (dark red); where the line crosses it is the "count of key factors".
4. Title states the conclusion: "Top two already account for 70%, near the 80% threshold".

**Forbidden**: no sorting; confusing the two axes' units; more than 8 factors without merging into "Other".

## 18. Small Multiples — Multi-Series Trends

Template: `scripts/small_multiples.py`

**When to use**: trend comparison across multiple entities (8 products/industries/names). Solves "8 lines in one chart become spaghetti"; also the correct answer to "I want a second y-axis" — split into panels, never dual axes.

**Data shape**: each element = (title, [values...]); all series equal length, sharing the y-axis.

**Key techniques**:
1. All panels share the y-axis range (`sharey=True`), or trends are incomparable.
2. Focus series deep blue + dot markers; others thin light-gray lines — one protagonist highlighted per chart.
3. Panel titles left-aligned; the focus panel bold.
4. Panels in 3 columns; hide surplus axes.
5. Do not mix different dimensions into one chart — small multiples suit different entities of the same dimension.

**Forbidden**: per-panel independent scaling (misleading); more than 12 panels (won't fit a page); dual y-axes to express different dimensions.
