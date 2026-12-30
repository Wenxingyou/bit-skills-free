# -*- coding: utf-8 -*-
"""定位散点图模板（chart-craft §1）——两个定性维度给对象定位，主角金环高亮。
用法：改 POINTS / QUADRANTS / LEGEND / OUTPUT 四处，运行即可。
泛化自某项目 PPT 竞争定位图（2026-12 实战）。
"""
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.family'] = 'Microsoft YaHei'
plt.rcParams['axes.unicode_minus'] = False

# ---------- 色板（方案 B 深藏青系；换 方案 A 亮蓝系按 SKILL.md 第四节映射） ----------
NAVY = '#1B2A45'   # 主角
LBLUE = '#7FB3E8'  # 次级分组
GREY = '#9AA7B5'   # 参考组
GOLD = '#EC8C1C'   # 高亮（金环/引线/结论）
GRID = '#e3e9f5'
SPINE = '#DDE2E4'
SUB = '#6B7A8C'    # 副标签/免责行
TXT = '#2B3138'

# ---------- 象限底色：(x0, y0, w, h, fill) ----------
# 右上=红海 #fdecec，右下=目标区 #eef7ee，其余中性 #f4f7fa
QUADRANTS = [
    (0, 5, 5, 5, '#f4f7fa'),
    (5, 5, 5, 5, '#fdecec'),
    (0, 0, 5, 5, '#f4f7fa'),
    (5, 0, 5, 5, '#eef7ee'),
]
# 象限文字：(x, y, 文字, 颜色)
QUAD_TEXTS = [
    (5.15, 9.55, '高领先×高拥挤 → 红海竞争', '#a03c34'),
    (5.15, 0.30, '高领先×低拥挤 → 目标区', '#2c7a3f'),
]

# ---------- 点位：(x, y, 主标签, 副标签, 颜色, 方位 above/below/right) ----------
# 布局规则：左半区→right；上半区→below；下半区/主角→above；画完目检防重叠
POINTS = [
    (1.2, 9.2, '传统大厂', '参考组', GREY, 'below'),
    (2.4, 7.6, '玩家B', '副标签', GREY, 'right'),
    (5.6, 8.8, '玩家C', '副标签', LBLUE, 'below'),
    (8.4, 2.4, '主角公司', '一句话定位', NAVY, 'above'),
]
HERO = (8.4, 2.4)          # 主角坐标（金环+引线）
HERO_NOTE = ('双创新叠加：一句话结论', 6.6, 1.0)  # (结论文字, 引线起点x, 引线起点y)

XLABEL = '维度X（定性）→'
YLABEL = '维度Y（定性）→'
DISCLAIMER = '点位为定性排序、非精确测量；…（数据时点与口径）'
LEGEND = [('Acelon/主角', NAVY, 'square'), ('分组1', LBLUE, 'dot'), ('分组2', GREY, 'dot')]
OUTPUT = 'output/positioning_scatter.png'

# ---------- 绘制 ----------
fig = plt.figure(figsize=(10, 7), dpi=200)
ax = fig.add_axes([0.085, 0.16, 0.905, 0.80])
ax.set_xlim(0, 10); ax.set_ylim(0, 10)

for x0, y0, w, h, fc in QUADRANTS:
    ax.add_patch(plt.Rectangle((x0, y0), w, h, fc=fc, ec='none', alpha=0.55, zorder=0))
for x in range(0, 11, 1):
    ax.axvline(x, color=GRID, lw=0.6, zorder=1)
for y in range(0, 11, 1):
    ax.axhline(y, color=GRID, lw=0.6, zorder=1)
for x, y, t, c in QUAD_TEXTS:
    ax.text(x, y, t, fontsize=11, color=c, zorder=2)

ax.set_xlabel(XLABEL, fontsize=12, color=TXT, labelpad=8)
ax.set_ylabel(YLABEL, fontsize=12, color=TXT, labelpad=8)
ax.set_xticks([]); ax.set_yticks([])
for s in ax.spines.values():
    s.set_color(SPINE)

for x, y, label, sub, color, pos in POINTS:
    if (x, y) == HERO:
        ax.scatter([x], [y], s=340, color=color, zorder=5, edgecolors='white', linewidths=2)
        ax.scatter([x], [y], s=340, color='none', edgecolors=GOLD, linewidths=2.2, zorder=6)
    else:
        ax.scatter([x], [y], s=200, color=color, zorder=5, edgecolors='white', linewidths=1.5)
    if pos == 'above':
        ax.text(x, y + 0.30, label, fontsize=12, fontweight='bold', color=color,
                ha='center', va='bottom', zorder=6)
        ax.text(x, y + 0.70, sub, fontsize=9, color=SUB, ha='center', va='bottom', zorder=6)
    elif pos == 'below':
        ax.text(x, y - 0.30, label, fontsize=11.5, fontweight='bold', color=color,
                ha='center', va='top', zorder=6)
        ax.text(x, y - 0.68, sub, fontsize=9, color=SUB, ha='center', va='top', zorder=6)
    else:  # right
        ax.text(x + 0.30, y + 0.10, label, fontsize=11.5, fontweight='bold', color=color,
                ha='left', va='bottom', zorder=6)
        ax.text(x + 0.30, y - 0.28, sub, fontsize=9, color=SUB, ha='left', va='top', zorder=6)

note, nx, ny = HERO_NOTE
ax.annotate('', xy=HERO, xytext=(nx, ny),
            arrowprops=dict(arrowstyle='->', color=GOLD, lw=1.6), zorder=4)
ax.text(nx - 0.05, ny - 0.08, note, fontsize=11, color=GOLD,
        fontweight='bold', ha='right', va='top', zorder=6)

# 图例（fig.text 手排，不占数据区）+ 免责行
leg_y = -0.135
cx = 0.085
for name, color, shape in LEGEND:
    mark = '■' if shape == 'square' else '●'
    fig.text(cx, leg_y + 0.012, mark, fontsize=13, color=color)
    fig.text(cx + 0.03, leg_y + 0.012, name, fontsize=10.5, color=TXT)
    cx += 0.03 + 0.028 * len(name) + 0.06
fig.text(0.085, leg_y - 0.022, DISCLAIMER, fontsize=9, color=SUB)

import os
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
plt.savefig(OUTPUT, dpi=200, facecolor='white')
print('saved', OUTPUT)