# -*- coding: utf-8 -*-
"""龙卷风敏感性图模板（chart-craft §13）——DCF / rNPV 单因素压测。

用法：改 FACTORS / BASE / OUTPUT，运行即可。
数据形状：每行 = (变量名, 变动幅度说明, 下界值, 上界值)
所有行共用同一个基准估值 BASE；条形从基准值向左右两侧伸展。

为什么用它：
- 单因素敏感性分析的核心问题是"哪个假设最要命"。龙卷风图把每个变量的
  摆动幅度按对估值的影响排序，一眼锁定最脆弱的假设。
- 排序必须按「影响幅度」从大到小，不按变量名或字母序——不排序的龙卷风图不是龙卷风。

视觉契约（编辑式）：
- 纯白纸面，无网格，无图例
- 中轴为基准估值线（黑），左侧悲观暗红、右侧乐观深蓝
- 条端直标极值与相对基准的百分比
- 变量名与幅度说明在左侧，不在图内
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _editorial_theme import (
    BEAR, BULL, FOCUS, FS_LABEL, FS_SUB, FS_TICK, FS_VALUE, INK, INK_SOFT,
    MUTED, RULE,
    clean_axes, footer, label_column_width, measure_text_width,
    new_figure, save, title_block,
)

# ---------- 数据 ----------
# (变量名, 幅度说明, 下界值, 上界值)
FACTORS = [
    ('WACC ±0.5pct', '变动 0.5% · 基准 136', 394, 490),
    ('永续增长率 ±0.5pct', '基准 1.5% · 基准 136', 401, 481),
    ('管线增速 ±2pct', '变动 20%/年 · 基准 171', 403, 474),
    ('营业利润率 ±2pct', '变动 40% · 基准 160', 407, 467),
    ('资本开支/营收 ±1pct', '变动 35% · 基准 117', 419, 455),
]

BASE = 437          # 基准估值
OUTPUT = 'output/tornado_chart.png'
FIGSIZE = (11.6, 5.4)

T, B = 0.845, 0.135
ROW_H = 1.0

fig = new_figure(FIGSIZE, dpi=200)

n = len(FACTORS)
ys = [(n - 1 - i) * ROW_H for i in range(n)]

# 左侧标签区宽度（实测）
L = label_column_width(fig, FACTORS, name_idx=0, sub_idx=1)

# 右侧留白：容下条端数值标签（如 $490）
_right_lbl = max(measure_text_width(fig, f'${f[3]}', FS_TICK) for f in FACTORS)
RIGHT_PAD = _right_lbl + 0.02
R = 1 - RIGHT_PAD

ax = fig.add_axes([L, B, R - L, T - B])
clean_axes(ax)

# ---------- 坐标：横轴为每股价值 ----------
VMIN, VMAX = 360, 520
ax.set_xlim(VMIN, VMAX)
ax.set_ylim(-0.75, ys[0] + 0.9)

# 基准估值中轴（黑色竖线）
ax.plot([BASE, BASE], [ys[-1] - 0.55, ys[0] + 0.55], color='#111111', lw=1.8, zorder=4)
ax.text(BASE, ys[0] + 0.72, f'基准每股价值 ${BASE}', ha='center', va='bottom',
        fontsize=FS_TICK, fontweight='bold', color=INK)

# ---------- 每行 ----------
BAR_H = 0.46
for (name, sub, lo, hi), yy in zip(FACTORS, ys):
    # 左侧悲观段（暗红），右侧乐观段（深蓝）
    ax.barh(yy, lo - BASE, left=BASE, height=BAR_H,
            color=BEAR, edgecolor='none', zorder=3)
    ax.barh(yy, hi - BASE, left=BASE, height=BAR_H,
            color=FOCUS, edgecolor='none', zorder=3)
    # 条端极值与相对基准幅度
    ax.text(lo - 4, yy, f'${lo}', ha='right', va='center',
            fontsize=FS_TICK, fontweight='bold', color=BEAR)
    ax.text(hi + 4, yy, f'${hi}', ha='left', va='center',
            fontsize=FS_TICK, fontweight='bold', color=FOCUS)
    lo_pct = (lo - BASE) / BASE
    hi_pct = (hi - BASE) / BASE
    ax.text(lo - 4, yy - 0.30, f'{lo_pct:.0%}', ha='right', va='center',
            fontsize=FS_TICK, color=MUTED)
    ax.text(hi + 4, yy - 0.30, f'+{hi_pct:.0%}', ha='left', va='center',
            fontsize=FS_TICK, color=MUTED)
    # 左侧变量名与幅度说明
    ax.text(-0.012, yy + 0.10, name, transform=ax.get_yaxis_transform(),
            ha='right', va='center', fontsize=FS_LABEL, fontweight='bold', color=INK)
    ax.text(-0.012, yy - 0.20, sub, transform=ax.get_yaxis_transform(),
            ha='right', va='center', fontsize=FS_TICK, color=MUTED)

# ---------- 底部刻度 ----------
TICK_Y = ys[-1] - 0.62
ax.plot([VMIN, VMAX], [TICK_Y, TICK_Y], color=RULE, lw=0.8, zorder=1)
# 基准值本身也作为一个刻度，读者才能把条形和刻度对上
for t in (380, 400, BASE, 480, 500):
    ax.text(t, TICK_Y - 0.10, f'${t}', ha='center', va='top',
            fontsize=FS_TICK, color=INK_SOFT if t == BASE else MUTED)

# ---------- 方向提示 ----------
ax.text(VMIN + 4, ys[-1] - 1.02, '← 悲观假设', ha='left', va='center',
        fontsize=FS_TICK, color=BEAR)
ax.text(VMAX - 4, ys[-1] - 1.02, '乐观假设 →', ha='right', va='center',
        fontsize=FS_TICK, color=FOCUS)

title_block(fig, '折现率是微软示意 DCF 的第一敏感变量：WACC ±0.5pct 撬动每股价值 <数值>',
            '单位：美元/股；单因素压测，其余变量保持基准')
footer(fig, '示意模型基准：微软 FY26 营收 $331.8B 起算，5 年显性期 + 永续；净债务 $113.7B、稀释股本 74.5 亿股（非投资建议）')

save(fig, OUTPUT)
