# -*- coding: utf-8 -*-
"""无框时间线/泳道进展图模板（chart-craft §9）——多路径事件时间线，文字零框不遮曲线。
用法：改 EVENTS 与 OUTPUT，运行即可。
泛化自某项目 P8 双路径进展图重绘（2026-12 实战）。

核心原则（用户明确要求，实战验证有效）：
1. 文字一律无框（无 Rectangle/FancyBboxPatch 底），直接浮在曲线上——
   任何白色底框都会遮住曲线，"框"是这类图的头号美观杀手。
2. 文字上移：事件标签尽量放在曲线上方或下方的空区，
   同一泳道相邻事件上下交替（up/down），避免互相压叠。
3. 曲线用合成热度曲线（高斯 bump 叠加）表达"探索热度"，
   fill_between 极低透明度（0.04–0.06）做底，不抢文字。
4. 泳道标签、时间刻度都无框；分隔用点线不用实线框。
"""
import os
import numpy as np
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

NAVY = '#1B2A45'
BLUE = '#0B6E99'
SKY = '#00A3E0'
RED = '#B8452F'
GRAY = '#5D6972'
LGRAY = '#8A97A8'
TXT = '#2B3138'
MUTED = '#6B7A8C'
GRID = '#E3E9F5'
BG = '#FBFCFE'

W, H = 1600, 660          # 输出像素（16:9 内嵌比例约 1.6:1，PPT 内 785×452 级）
DPI = 100
OUTPUT = 'output/timeline.png'

# ---------- 事件数据 ----------
# (x, lane, kind, title, sub, color)
# lane: 'a' 上泳道 / 'b' 下泳道；kind: 'dot' 普通 / 'peak' 高峰 / 'valley' 低谷 / 'win' 我方
EVENTS = [
    (1.6, 'a', 'dot',    '概念兴起', '双毒素设计思路提出', GRAY),
    (2.4, 'b', 'dot',    '首个交易', 'X 公司引入 Y 平台', BLUE),
    (4.2, 'a', 'dot',    '管线累积', '多家进入临床前', GRAY),
    (6.0, 'b', 'dot',    'BD 活跃', '新毒素资产授权', BLUE),
    (7.0, 'a', 'peak',   '资本高峰', 'MNC 大额交易', NAVY),
    (7.6, 'b', 'dot',    '多笔交易', 'MNC 集中入场', BLUE),
    (9.0, 'a', 'valley', '首份人体数据受挫', '关键试验未达预期', RED),
    (9.0, 'b', 'win',    '我方机制获双重验证', '与上述路径互补', NAVY),
]

LANE_A_Y = 0.68   # 上泳道基线（fig 分数）
LANE_B_Y = 0.30   # 下泳道基线

fig = plt.figure(figsize=(W / DPI, H / DPI), dpi=DPI)
fig.patch.set_facecolor(BG)
ax = fig.add_axes([0.0, 0.0, 1.0, 1.0])
ax.set_xlim(0, 10)
ax.set_ylim(0, 1)
ax.axis('off')
ax.set_facecolor(BG)

# ---------- 泳道热度曲线（合成，无框） ----------
def bump(x, cx, w, h):
    return h * np.exp(-((x - cx) ** 2) / (2 * w ** 2))

xs = np.linspace(0, 10, 400)
# 上泳道：先升后落（热度回落叙事）
ya = LANE_A_Y + 0.10 * bump(xs, 7.0, 1.6, 1.0) - 0.06 * bump(xs, 9.0, 0.9, 1.0)
# 下泳道：持续上升
yb = LANE_B_Y + 0.09 * bump(xs, 7.6, 2.2, 1.0) + 0.03 * bump(xs, 2.4, 1.2, 1.0)

for y, c in ((ya, BLUE), (yb, NAVY)):
    ax.fill_between(xs, 0.02, y, color=c, alpha=0.045, zorder=0)
    ax.plot(xs, y, color=c, lw=2.2, zorder=2)

# 泳道标签（无框，直接浮在泳道左端上方）
ax.text(0.15, LANE_A_Y + 0.16, '路径 A：双毒素', fontsize=12, fontweight='bold', color=BLUE, va='bottom')
ax.text(0.15, LANE_B_Y + 0.16, '路径 B：单个新毒素', fontsize=12, fontweight='bold', color=NAVY, va='bottom')

# 泳道分隔点线（无框）
ax.plot([0.03, 9.97], [0.49, 0.49], color=LGRAY, lw=0.8, ls=':', zorder=1)

# ---------- 事件点与无框标签（上下交替防重叠） ----------
for i, (x, lane, kind, title, sub, color) in enumerate(EVENTS):
    base_y = LANE_A_Y if lane == 'a' else LANE_B_Y
    # 点在曲线上的高度：用 bump 估算
    if lane == 'a':
        ey = base_y + 0.10 * bump(np.array([x]), 7.0, 1.6, 1.0)[0] - 0.06 * bump(np.array([x]), 9.0, 0.9, 1.0)[0]
    else:
        ey = base_y + 0.09 * bump(np.array([x]), 7.6, 2.2, 1.0)[0] + 0.03 * bump(np.array([x]), 2.4, 1.2, 1.0)[0]

    # 标记：普通圆点；高峰实心大点；低谷红叉；我方金环
    if kind == 'valley':
        ax.plot(x, ey, marker='x', ms=11, color=RED, mew=2.4, zorder=5)
    elif kind == 'win':
        ax.scatter(x, ey, s=170, color='none', edgecolors='#EC8C1C', linewidths=2.2, zorder=6)
        ax.scatter(x, ey, s=110, color=NAVY, edgecolors='white', linewidths=1.6, zorder=5)
    else:
        s = 150 if kind == 'peak' else 90
        ax.scatter(x, ey, s=s, color=color, edgecolors='white', linewidths=1.5, zorder=5)

    # 标签方位：同泳道相邻事件上下交替
    side = 'up' if i % 2 == 0 else 'down'
    if lane == 'b' and side == 'up':
        side = 'down'   # 下泳道默认向下展开，避免压上泳道
    if side == 'up':
        ty, va = ey + 0.045, 'bottom'
        sy = ey + 0.085
    else:
        ty, va = ey - 0.045, 'top'
        sy = ey - 0.085

    # 标题（无框、加粗）+ 副标题（无框、灰、小一号）
    ax.text(x, ty, title, fontsize=11, fontweight='bold', color=TXT,
            ha='center', va=va, zorder=6)
    if sub:
        ax.text(x, sy, sub, fontsize=8.5, color=MUTED,
                ha='center', va=va, zorder=6)

# ---------- 时间轴刻度（无框，底部一行） ----------
TICKS = [(1.6, '概念兴起'), (4.2, '管线累积'), (7.0, '交易高峰'), (9.0, '数据低谷')]
for tx, tl in TICKS:
    ax.text(tx, 0.045, tl, fontsize=9.5, color=MUTED, ha='center', va='bottom')
ax.plot([0.03, 9.97], [0.09, 0.09], color=GRID, lw=1.0, zorder=0)

os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
fig.savefig(OUTPUT, dpi=DPI, facecolor=BG)
print('saved', OUTPUT)