---
slug: bit-chart-craft-en
version: 1.0.0
displayName: BIT · Chart Craft
summary: "Hand-drawn consulting charts as PNG: football field, Mekko, Pareto, small multiples, tornado, Sankey, bullet, dumbbell, slope, frameless timeline + 8 preset palettes and custom JSON palette injection."
license: MIT
description: "Hand-drawn consulting charts as PNG: football field, Mekko, Pareto, small multiples, tornado, Sankey, bullet, dumbbell, slope, frameless timeline + 8 preset palettes and custom JSON palette injection."
name: bit-chart-craft-en
author: BIT Skills
---

# chart-craft — Hand-drawn Consulting Charts

## Quick start (charts in one command)

**Prerequisite**: `pip install matplotlib pillow`.

**One command per chart**: every script is a self-contained template. Replace the `DATA` constants at the top and run:

```bash
python scripts/pie_chart.py            # pie → output/pie_chart.png
python scripts/football_field.py       # football field valuation
python scripts/mekko_market.py         # market map
python scripts/pareto_chart.py         # Pareto chart
python scripts/tornado_chart.py        # tornado sensitivity
```

**Palettes**: add one line after the imports to reskin:

```python
from _theme_pro import apply_palette
apply_palette('emerald')               # 8 presets available
```

Presets: `default` (navy) / `emerald` / `crimson` / `slate` / `royal` / `amber` / `teal` / `mono`.

**Custom palette**: put it in a JSON file and inject without touching the script:

```json
// my_palette.json
{"FOCUS": "#0A4D8C", "FOCUS_SOFT": "#4A88C8", "BEAR": "#A04030", "ACCENT": "#D9A404", "BG_TINT": "#F2F8FD", "INK": "#14212B"}
```

```python
from _theme_pro import load_palette_file
load_palette_file('my_palette.json')   # call once before plotting
```

Six palette slots: `FOCUS` (primary) / `FOCUS_SOFT` (secondary) / `BEAR` (downside) / `ACCENT` (highlight) / `BG_TINT` (paper tint) / `INK` (text). The output contract stays fixed: values labelled directly on the chart, no redundant legends, clean white canvas.

**When to use which**: positioning map → `positioning_scatter.py`; valuation summary → `football_field.py`; market share × size → `mekko_market.py`; key drivers → `pareto_chart.py`; multi-series trends → `small_multiples.py`; bullet / dumbbell / slope / tornado / Sankey → the matching advanced script. Every script writes a PNG that drops straight into slides or HTML.

**Fastest path**: swap the data constants at the top, leave the rest alone, collect the PNG from `output/`. One line `apply_palette('name')` recolors everything.

> **Free edition**: includes the base and advanced consulting charts (football field / Mekko / Pareto / small multiples / tornado / Sankey / bullet / dumbbell / slope) plus 8 palettes. The PRO edition adds nine dynamic charts (radar / funnel / K-line / box plot / gauge / Gantt / word cloud / calendar heatmap / liquid fill) with scripts and sample data. Free edition: `bit-chart-craft`.
