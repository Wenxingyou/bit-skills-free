# -*- coding: utf-8 -*-
"""哑铃差距图模板（chart-craft §11）——两期数值对比。

用法：改 ROWS / OUTPUT，运行即可。
数据形状：每行 = (名称, 副说明, 旧期值, 新期值, 增量文本, 顶部注释文本)

为什么用它而不是并列双柱图：
- 并列双柱要读者自己比两个柱子的高低，基线对齐才成立；哑铃图把"差"直接画成一条线。
- 每行按最新一期降序排列，视线从上往下读。

视觉契约（编辑式）：
- 纯白纸面，无网格，无图例
- 旧期点浅灰、新期点深蓝，只有逆势那一条用深蓝加粗高亮
- 增量与倍数标在连线正上方，不放进图例
- 两端直标具体金额
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _editorial_theme import (
    FOCUS, FS_LABEL, FS_SUB, FS_TICK, FS_VALUE, INK, INK_SOFT, MUTED,
    OLD, OLD_LINE, RULE,
    clean_axes, footer, label_column_width, measure_text_width,
    new_figure, save, title_block,
)

# ---------- 数据 ----------
# (名称, 副说明, 旧期值, 新期值, 增量文本, 注释文本)
ROWS = [
    ('亚马逊', '2026 年报：约 $220B（现金口径）', 83, 220,
     '+$137B / +165%（2.7×）', '+137B / +165%（2.7×）'),
    ('谷歌 Alphabet', '2026 年报：$300–350B 现金中', 53, 200,
     '+$147B / +281%（3.8×）', '+147B / +281%（3.8×）'),
    ('微软', '2026 年报：约 $117B（现金、短期投资）', 56, 170,
     '+$114B / +206%（3.1×）', '+114B / +206%（3.1×）'),
    ('Meta', '2026 年报：$135–145B 现金中', 37, 140,
     '+$103B / +276%（3.8×）', '+103B / +276%（3.8×）'),
]

OLD_NAME = '2024 末期'
NEW_NAME = '2026 预计'

OUTPUT = 'output/dumbbell_chart.png'
FIGSIZE = (11.6, 5.4)

# ---------- 布局 ----------
# 左侧标签区宽度必须实测文本渲染宽度：中文副说明是整页最长的横向文本，
# 用"字符数 × 系数"估宽会因中英混排（$117B、Alphabet）算小，导致裁切。
T, B = 0.845, 0.145
ROW_H = 1.0

fig = new_figure(FIGSIZE, dpi=200)

n = len(ROWS)
ys = [(n - 1 - i) * ROW_H for i in range(n)]

L = label_column_width(fig, ROWS, name_idx=0, sub_idx=1)
# 右侧留白必须容下末端金额标签（居中放置，向右扩半个标签宽）
_right_lbl = max(measure_text_width(fig, f'${r[3]}B', FS_VALUE, bold=True)
                 for r in ROWS)
RIGHT_PAD = _right_lbl / 2 + 0.02
R = 1 - RIGHT_PAD

ax = fig.add_axes([L, B, R - L, T - B])
clean_axes(ax)

ax.set_ylim(-0.75, ys[0] + 0.9)

XMIN, XMAX = 0, 240
ax.set_xlim(XMIN, XMAX)

# ---------- 顶部图例（用文字，不用色块图例） ----------
ax.plot([XMIN + 4, XMIN + 10], [ys[0] + 0.78, ys[0] + 0.78],
        color=OLD_LINE, lw=1.4, zorder=2)
ax.scatter([XMIN + 4], [ys[0] + 0.78], s=60, color=OLD, edgecolors='none', zorder=3)
ax.text(XMIN + 13, ys[0] + 0.78, OLD_NAME, ha='left', va='center',
        fontsize=FS_TICK, color=MUTED)
ax.plot([XMIN + 46, XMIN + 52], [ys[0] + 0.78, ys[0] + 0.78],
        color=FOCUS, lw=1.4, zorder=2)
ax.scatter([XMIN + 46], [ys[0] + 0.78], s=60, color=FOCUS, edgecolors='none', zorder=3)
ax.text(XMIN + 55, ys[0] + 0.78, NEW_NAME, ha='left', va='center',
        fontsize=FS_TICK, color=MUTED)

# ---------- 每行 ----------
for (name, sub, old_v, new_v, delta_txt, _), yy in zip(ROWS, ys):
    # 连线：浅灰（旧期→末期 的轴线感）
    ax.plot([old_v, new_v], [yy, yy], color=OLD_LINE, lw=2.0, zorder=2,
            solid_capstyle='round')
    # 旧期点：浅灰
    ax.scatter([old_v], [yy], s=110, color=OLD, edgecolors='none', zorder=3)
    # 新期点：深蓝
    ax.scatter([new_v], [yy], s=110, color=FOCUS, edgecolors='none', zorder=4)
    # 两端直标金额：旧期标在点下方，新期标在点下方但字号更大
    ax.text(old_v, yy - 0.24, f'${old_v}B', ha='center', va='top',
            fontsize=FS_TICK, color=MUTED)
    ax.text(new_v, yy - 0.24, f'${new_v}B', ha='center', va='top',
            fontsize=FS_VALUE, fontweight='bold', color=FOCUS)
    # 增量标注：连线正上方
    mid = (old_v + new_v) / 2
    ax.text(mid, yy + 0.20, delta_txt, ha='center', va='bottom',
            fontsize=FS_TICK, fontweight='bold', color=INK)
    # 左侧名称与副说明：锚在绘图区左边界外侧
    ax.text(-0.012, yy + 0.10, name, transform=ax.get_yaxis_transform(),
            ha='right', va='center', fontsize=FS_LABEL, fontweight='bold', color=INK)
    ax.text(-0.012, yy - 0.22, sub, transform=ax.get_yaxis_transform(),
            ha='right', va='center', fontsize=FS_TICK, color=MUTED)

# ---------- 底部刻度 ----------
TICK_Y = ys[-1] - 0.58
ax.plot([XMIN, XMAX], [TICK_Y, TICK_Y], color=RULE, lw=0.8, zorder=1)
for t in (0, 50, 100, 150, 200):
    ax.text(t, TICK_Y - 0.10, f'${t}B', ha='center', va='top',
            fontsize=FS_TICK, color=MUTED)

title_block(fig, '四大云巨头资本开支两年扩张 3.2 倍，从 $228B 升至约 $730B',
            '单位：十亿美元；按 2024 末期 → 2026 预计对比')
footer(fig, '数据来源：2024 年各公司财报现金流量表资本开支（自然年口径）；2026 年为 2026 年 10 月三季度电话会指引')

save(fig, OUTPUT)
