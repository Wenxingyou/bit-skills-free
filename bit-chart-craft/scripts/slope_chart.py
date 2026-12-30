# -*- coding: utf-8 -*-
"""斜率变化图模板（chart-craft §12）——两期市值/排名洗牌。

用法：改 ITEMS / PERIODS / OUTPUT，运行即可。
数据形状：每项 = (名称, 旧期值, 新期值, 是否焦点, 是否逆势)
数值须已排好序（从大到小），脚本按序绘制左右两列。

为什么用它而不是双柱图：
- 关注"谁在逆势跃升、谁在掉队"时，双柱图要求读者逐行比对两柱高度；
  斜率图把变化方向变成斜率的陡峭与颜色，一眼看出穿越。

视觉契约（编辑式）：
- 纯白纸面，无网格，无图例
- 只有逆势上升的焦点线用深蓝加粗，其余线统一浅灰弱化
- 左右两列直标公司名 + 排名 + 数值
- 变化率标在右端数值后
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

from _editorial_theme import (
    BEAR, FOCUS, FS_LABEL, FS_SUB, FS_TICK, FS_VALUE, INK, INK_SOFT,
    MUTED, OLD, OLD_LINE,
    clean_axes, footer, new_figure, save, title_block,
)

# ---------- 数据 ----------
# (名称, 旧期值, 新期值, 焦点?, 逆势?)
# 单位十亿美元。示例数据，数值内部自洽（变化率由脚本按 (新−旧)/旧 实时计算，
# 不硬编码百分比，避免标题与图形口径打架）。
ITEMS = [
    ('英伟达', 1236, 2979, True, False),   # 焦点：+141%，从末位跃至第四
    ('苹果', 2967, 4838, False, False),      # +63%，稳居第一
    ('谷歌', 1778, 3259, False, False),      # +83%，升至第二
    ('微软', 2098, 3108, False, False),      # +48%，退至第三
    ('亚马逊', 1335, 2739, False, False),    # +105%
    ('Meta', 9318, 1685, False, False),      # −82%，从第一掉至末位
]

LEFT_NAME = '2023 年末'
RIGHT_NAME = '2026-12-14'

OUTPUT = 'output/slope_chart.png'
FIGSIZE = (11.6, 5.6)

L, R = 0.115, 0.955
T, B = 0.80, 0.135

fig = new_figure(FIGSIZE, dpi=200)
ax = fig.add_axes([L, B, R - L, T - B])
clean_axes(ax)

# ---------- 坐标：左右两列各占一端 ----------
# 关键：斜率图的纵向位置表示「排名」而非绝对值——两期市值量级不同
# （左列最高 9318、右列最高 4838），若按同一数值轴映射，所有标签会挤在底部。
# 故两列各自按自身排序映射到 0–1 纵向槽位。
n = len(ITEMS)
SLOT = 1.0 / max(n, 1)

left_sorted = sorted(ITEMS, key=lambda r: -r[1])
right_sorted = sorted(ITEMS, key=lambda r: -r[2])

# 每个公司在左列 / 右列的槽位序号（0 = 最高）
left_rank = {r[0]: i for i, r in enumerate(left_sorted)}
right_rank = {r[0]: i for i, r in enumerate(right_sorted)}

# 纵向：槽位 0 在顶部。用 1 - idx/n 映射。
TOP_PAD = 0.86
BOT_PAD = 0.06


def ypos_left(name):
    return TOP_PAD - left_rank[name] * SLOT


def ypos_right(name):
    return TOP_PAD - right_rank[name] * SLOT


ax.set_xlim(-0.62, 2.10)
ax.set_ylim(0, 1)

# 两端竖轴基线
ax.plot([0, 0], [BOT_PAD - 0.04, TOP_PAD + 0.06], color='#E8E8E8', lw=1.0, zorder=1)
ax.plot([1, 1], [BOT_PAD - 0.04, TOP_PAD + 0.06], color='#E8E8E8', lw=1.0, zorder=1)

# 端点标题
ax.text(0, TOP_PAD + 0.06, LEFT_NAME, ha='center', va='bottom',
        fontsize=FS_LABEL, fontweight='bold', color=INK)
ax.text(1, TOP_PAD + 0.06, RIGHT_NAME, ha='center', va='bottom',
        fontsize=FS_LABEL, fontweight='bold', color=INK)

# ---------- 连线 ----------
for name, old_v, new_v, focal, inverse in ITEMS:
    y0, y1 = ypos_left(name), ypos_right(name)
    if focal:
        ax.plot([0, 1], [y0, y1], color=FOCUS, lw=2.6, zorder=3,
                solid_capstyle='round')
    else:
        ax.plot([0, 1], [y0, y1], color=OLD_LINE, lw=1.4, zorder=2,
                solid_capstyle='round')

# ---------- 左列标签：排名 + 名称 + 数值 ----------
for i, (name, old_v, new_v, focal, inverse) in enumerate(left_sorted, 1):
    y = ypos_left(name)
    c = FOCUS if focal else INK
    # 排名在名称左侧，间距拉开，避免与名称贴合
    ax.text(-0.030, y, f'#{i}', ha='right', va='center',
            fontsize=FS_TICK, color=MUTED)
    ax.text(-0.085, y, name, ha='right', va='center',
            fontsize=FS_LABEL, fontweight='bold' if focal else 'normal', color=c)
    ax.text(-0.085, y - 0.042, f'{old_v:,}', ha='right', va='center',
            fontsize=FS_TICK, color=MUTED)

# ---------- 右列标签：排名 + 名称 + 数值 + 变化率 ----------
for i, (name, old_v, new_v, focal, inverse) in enumerate(right_sorted, 1):
    y = ypos_right(name)
    pct_chg = (new_v - old_v) / old_v
    c = FOCUS if focal else INK
    chg_color = BEAR if pct_chg < 0 else (FOCUS if focal else MUTED)
    ax.text(1.045, y, f'#{i}', ha='left', va='center',
            fontsize=FS_TICK, color=MUTED)
    ax.text(1.115, y, name, ha='left', va='center',
            fontsize=FS_LABEL, fontweight='bold' if focal else 'normal', color=c)
    ax.text(1.115, y - 0.042, f'{new_v:,}', ha='left', va='center',
            fontsize=FS_TICK, color=MUTED)
    sign = '+' if pct_chg >= 0 else ''
    ax.text(1.42, y, f'({sign}{pct_chg:.0%})', ha='left', va='center',
            fontsize=FS_TICK, fontweight='bold', color=chg_color)

title_block(fig, '三年市值洗牌：英伟达 +141% 跃居第四，Meta 从第一掉至末位',
            '2023 年末 → 2026-12-14 · 单位：十亿美元')
footer(fig, '数据截至：2023-12-29 收盘市值 vs 2026-12-14 市值；市值口径见各公司披露，示例数据仅用于演示图型')

save(fig, OUTPUT)
