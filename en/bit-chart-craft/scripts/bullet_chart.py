# -*- coding: utf-8 -*-
"""子弹图模板（chart-craft §10）——多 KPI 达成度 vs 目标线。

用法：改 ITEMS / ZONES / OUTPUT，运行即可。
数据形状：每行一个 KPI = (名称, 副说明, 实际值, 目标值, 达成率文本, 风险文本)

为什么用它而不是仪表盘：
- 仪表盘一次只能读一个 KPI，精确度低；子弹图一屏核验多个 KPI，每个 KPI 占一行。
- 每行背景三段浅灰 = 预警 / 达标 / 优秀区间，深蓝粗条 = 实际完成值，
  黑色短竖线 = 预算目标线，右侧直标达成率与风险状态。

视觉契约（编辑式）：
- 纯白纸面，无网格，无图例
- 全页唯一深蓝焦点色，其余灰阶
- 达成率与风险状态直标右侧，不另设图例
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

from _editorial_theme import (
    BEAR, FOCUS, FS_LABEL, FS_SUB, FS_TICK, FS_VALUE, INK, INK_SOFT,
    MUTED, OLD, PAPER, RULE, ZONE_1, ZONE_2, ZONE_3,
    clean_axes, footer, new_figure, no_legend, save, title_block,
)

# ---------- 数据 ----------
# (名称, 副说明, 实际值, 目标值, 达成率文本, 风险文本, 风险色)
ITEMS = [
    ('年度营收', '全年 6.9 亿元 · 目标 9.5 亿元', 92, 100, '92%', '达成', MUTED),
    ('在手订单', '实际 12.9 亿元 · 目标 10.5 亿元', 128, 100, '128%', '达成', FOCUS),
    ('客户续约', '实际 91.5% · 目标 95.0%', 96, 100, '96%', '达成', MUTED),
    ('头部客户数', '实际 7 家 · 目标 6 家', 117, 100, '117%', '达成', FOCUS),
    ('现金跑道', '实际 14 个月 · 目标 18 个月', 78, 100, '78%', '预警', BEAR),
]

# 三段区间 (起点, 终点, 色)。按行统一，或给每个 KPI 一组。
ZONES = [(0, 60, ZONE_1), (60, 85, ZONE_2), (85, 125, ZONE_3)]
TARGET_X = 100          # 目标线位置（横轴值）
AXIS_MAX = 140         # 横轴上限，留出右侧读数空间
ZONE_LABELS = ['预警 <60%', '达标 60–85%', '优秀 >85%']

OUTPUT = 'output/bullet_chart.png'
FIGSIZE = (11.6, 5.2)   # PPT 全宽

# ---------- 布局 ----------
L, R = 0.185, 0.79     # 绘图区左右（左侧给名称，右侧给读数）
T, B = 0.80, 0.13      # 绘图区上下
BAR_H = 0.42           # 条厚
ROW_GAP = 0.92         # 行距系数

fig = new_figure(FIGSIZE, dpi=200)
ax = fig.add_axes([L, B, R - L, T - B])
clean_axes(ax)

n = len(ITEMS)
ys = [(n - 1 - i) * ROW_GAP for i in range(n)]
BAND_TOP = ys[0] + 0.85      # 区间底色上沿
BAND_BOT = ys[-1] - 0.55     # 区间底色下沿
TICK_Y = ys[-1] - 0.62       # 刻度线
TICK_TXT_Y = ys[-1] - 0.72   # 刻度数字
TARGET_TXT_Y = ys[-1] - 1.08 # 目标线说明（单独一行，不与 100% 刻度重叠）
ax.set_xlim(0, AXIS_MAX)
ax.set_ylim(TARGET_TXT_Y - 0.25, BAND_TOP + 0.55)

# ---------- 三段区间底（每行同一套区间，读起来像一把共用的尺） ----------
for z0, z1, col in ZONES:
    ax.add_patch(Rectangle((z0, BAND_BOT), z1 - z0, BAND_TOP - BAND_BOT,
                           facecolor=col, edgecolor='none', zorder=0))

# 区间名称标在绘图区上方（替代图例）
for (z0, z1, _), lab in zip(ZONES, ZONE_LABELS):
    ax.text((z0 + z1) / 2, ys[0] + 1.05, lab, ha='center', va='bottom',
            fontsize=FS_TICK, color=MUTED)

# ---------- 每行：实际值条 + 目标线 + 右侧读数 ----------
for (name, sub, actual, target, rate_txt, risk_txt, risk_color), yy in zip(ITEMS, ys):
    # 实际值深蓝粗条
    ax.add_patch(Rectangle((0, yy - BAR_H / 2), actual, BAR_H,
                           facecolor=FOCUS, edgecolor='none', zorder=3))
    # 目标线：黑色短竖线（画在条上，zorder 高于条）
    ax.plot([TARGET_X, TARGET_X], [yy - BAR_H / 2 - 0.10, yy + BAR_H / 2 + 0.10],
            color='#111111', lw=2.0, zorder=5, solid_capstyle='butt')
    # 左侧名称与副说明
    ax.text(-AXIS_MAX * 0.012, yy + 0.10, name, ha='right', va='center',
            fontsize=FS_LABEL, fontweight='bold', color=INK)
    ax.text(-AXIS_MAX * 0.012, yy - 0.20, sub, ha='right', va='center',
            fontsize=FS_TICK, color=MUTED)
    # 右侧读数：达成率 + 风险状态
    ax.text(AXIS_MAX * 1.035, yy + 0.08, rate_txt, ha='left', va='center',
            fontsize=FS_VALUE, fontweight='bold', color=risk_color)
    ax.text(AXIS_MAX * 1.035, yy - 0.22, risk_txt, ha='left', va='center',
            fontsize=FS_TICK, color=risk_color)

# ---------- 底部刻度（仅一条细刻度线 + 数字，不做网格） ----------
ax.plot([0, AXIS_MAX], [TICK_Y, TICK_Y], color=RULE, lw=0.8, zorder=1)
for t in (0, 50, 125):
    ax.text(t, TICK_TXT_Y, f'{t}%', ha='center', va='top',
            fontsize=FS_TICK, color=MUTED)
# 100% 刻度位让给"目标 100%"说明，避免两串文字叠在一起
ax.text(TARGET_X, TICK_TXT_Y, '目标 100%', ha='center', va='top',
        fontsize=FS_TICK, color=INK_SOFT)

title_block(fig, '投后示范：订单与送样超额完成，现金跑道仅达目标 78%，是下一轮融资前的首要风险',
            '单位：占预算目标百分比（实际 ÷ 目标）')
footer(fig, '投资管理示例数据：虚构的硬件科技项目公司 2026 年度投后评审（数值均模拟，不对应任何真实公司）')

save(fig, OUTPUT)
