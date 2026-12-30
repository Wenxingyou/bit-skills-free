---
slug: bit-chart-craft
version: 1.0.0
displayName: BIT · 跨媒介自绘图
summary: 跨媒介自绘图：基础图型 + 高阶咨询图型 10 种（足球场/Mekko/帕累托/小倍数/龙卷风/桑基/子弹/哑铃/斜率/无框时间线）+ 8 套预设色板与自定义 JSON 色板注入。
license: MIT
description: "跨媒介自绘图：基础图型 + 高阶咨询图型 10 种（足球场/Mekko/帕累托/小倍数/龙卷风/桑基/子弹/哑铃/斜率/无框时间线）+ 8 套预设色板与自定义 JSON 色板注入。"
name: bit-chart-craft
author: BIT Skills
---


# chart-craft — 跨媒介自绘图

## 快速开始（拿到就能出图）

**前置**：`pip install matplotlib pillow`。中文字体脚本会自动找系统字体，找不到时改用英文标签。

**一条命令出图**：每个脚本是独立模板，改顶部 `DATA` 常量后直接跑：

```bash
python scripts/pie_chart.py            # 饼图 → output/pie_chart.png
python scripts/football_field.py       # 足球场估值图
python scripts/mekko_market.py         # 市场地图
python scripts/pareto_chart.py         # 帕累托图
python scripts/tornado_chart.py        # 龙卷风敏感性图
```

**配色定制**：在脚本 import 之后加一行即可换肤：

```python
from _theme_pro import apply_palette
apply_palette('emerald')               # 8 套预设任选
```

可用预设：`default`(深蓝) / `emerald`(墨绿) / `crimson`(绛红) / `slate`(青灰) / `royal`(紫金) / `amber`(琥珀) / `teal`(青蓝) / `mono`(黑白)。

**自定义色板**：写一个 JSON 文件，不改脚本注入：

```json
// my_palette.json
{"FOCUS": "#0A4D8C", "FOCUS_SOFT": "#4A88C8", "BEAR": "#A04030", "ACCENT": "#D9A404", "BG_TINT": "#F2F8FD", "INK": "#14212B"}
```

```python
from _theme_pro import load_palette_file
load_palette_file('my_palette.json')   # 在绘图前调用一次
```

色板 6 槽位：`FOCUS`(焦点色) / `FOCUS_SOFT`(次级焦点) / `BEAR`(悲观侧) / `ACCENT`(点缀强调) / `BG_TINT`(纸面底色) / `INK`(墨字)。灰阶体系保持契约默认，"数值直标、无图例、白纸面"不破。

**典型场景**：画定位图用 `positioning_scatter.py`；估值总结用 `football_field.py`；市场份额×规模用 `mekko_market.py`；找关键因素用 `pareto_chart.py`；多序列趋势用 `small_multiples.py`；子弹/哑铃/斜率/龙卷风/桑基用对应高阶脚本；多维评分用 radar_chart；转化漏斗用 funnel_chart；股价走势用 kline_chart；估值分布用 boxplot_chart；KPI 进度用 gauge_chart；项目排期用 gantt_chart；高频词用 wordcloud_chart；打卡节奏用 calendar_heatmap；完成率用 liquid_chart。所有脚本输出 PNG，可直接嵌进 PPT/HTML。


**懒人路径**：只把顶部数据常量换成自己的数据，脚本其余部分不用动，跑完在 `output/` 拿图。换色只加一行 `apply_palette('名字')`。

> **免费版说明**：本包含基础图型与高阶咨询图型（足球场/Mekko/帕累托/小倍数/龙卷风/桑基/子弹/哑铃/斜率）与 8 套配色。PRO 版另解锁动态叙事九图（雷达/漏斗/K线/箱线/仪表盘/甘特/词云/日历热力/水球）及其 9 个脚本与数据样例。免费版：`bit-chart-craft`。
