# -*- coding: utf-8 -*-
"""瀑布图模板（chart-craft §8）——存量锚 → 增量拆解 → 峰值，含参考区间带。
用法：改 LABELS/VALS/TYPE 与 OUTPUT，运行即可。
泛化自某项目 P14 CD33 市场价值瀑布（2026-12 实战，含总柱越界修复教训）。

核心防坑（三条，都来自实战）：
1. 总柱 x 位置必须与增量柱同一坐标系推进，且 xlim 用同一 span 计算——
   否则总柱画到画布外，只剩数字没有柱体（本模板已内置正确写法）。
2. 图底层（fig.text）坐标映射必须与数据层共用同一个 span 除数，
   否则标签与柱子错位。
3. 数值标签放柱顶外侧；负增量用红色系、正增量用蓝色系、总量用主色。
"""
import os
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

# ---------- 数据 ----------
# 每项: (标签, 数值, 类型)。类型: 'anchor'存量锚 / 'up'正增量 / 'down'负增量 / 'total'总量
LABELS = ['存量锚', '增量1', '增量2', '增量3', '总量']
VALS = [0.85, 3.65, 5.50, 6.50, 16.5]
TYPE = ['anchor', 'up', 'up', 'up', 'total']
SUBS = ['现状', '驱动一', '驱动二', '驱动三', '峰值']   # 柱下副标题（可省）

# 参考区间（可选）：(下限, 上限, 标注文字)——如行业共识的 15–20 亿
BAND = (15.0, 20.0, '行业共识区间 15–20 亿')
REF_LINE = None   # 单条参考线数值，如 15.0；无则 None

OUTPUT = 'output/waterfall.png'
FIGSIZE = (11.6, 5.4)   # 全页图；半页改 (6.2, 4.8) 之类

# ---------- 布局常量 ----------
GAP = 0.30          # 柱间距
BAR_W = 0.62        # 柱宽
L, R = 0.06, 0.97   # axes 左右边（fig 分数）
B, T = 0.14, 0.90   # axes 下/上边

fig = plt.figure(figsize=FIGSIZE, dpi=100)
fig.patch.set_facecolor(BG)
ax = fig.add_axes([L, B, R - L, T - B])
ax.set_facecolor(BG)

# ---------- 坐标推进（总柱与增量柱同一坐标系，防越界） ----------
centers = []
x = 0.5
for _ in VALS:
    centers.append(x)
    x += 1 + GAP
xmax = x - GAP                      # 最后一个柱中心 + 半个柱宽
span = xmax + 0.5                   # fig 层映射共用除数
ax.set_xlim(0, span)

# 累计基线：每个柱的 bottom 与 height
cum = 0.0
bottoms, heights, colors = [], [], []
for v, t in zip(VALS, TYPE):
    if t in ('anchor',):
        bottoms.append(0); heights.append(v); colors.append(GRAY)
        cum = v
    elif t == 'up':
        bottoms.append(cum); heights.append(v); colors.append(SKY if cum < 10 else BLUE)
        cum += v
    elif t == 'down':
        cum -= v
        bottoms.append(cum); heights.append(v); colors.append(RED)
    elif t == 'total':
        bottoms.append(0); heights.append(v); colors.append(NAVY)

# ---------- 参考区间带 & 参考线（先画，zorder 低） ----------
if BAND:
    lo, hi, btxt = BAND
    ax.axhspan(lo, hi, color='#E8EDF4', alpha=0.7, zorder=0)
    # 区间标注放带内居中（不伸出画布右缘）
    ax.text(span / 2, (lo + hi) / 2, btxt, fontsize=9, color=MUTED,
            va='center', ha='center', zorder=1)
if REF_LINE:
    ax.axhline(REF_LINE, color=LGRAY, lw=1.0, ls='--', zorder=1)
    ax.text(centers[0], REF_LINE + max(heights) * 0.02, f'{REF_LINE:g}',
            fontsize=9, color=LGRAY, va='bottom', ha='center')

# ---------- 柱体 ----------
for cx, b0, h0, c in zip(centers, bottoms, heights, colors):
    ax.add_patch(plt.Rectangle((cx - BAR_W / 2, b0), BAR_W, h0,
                               facecolor=c, edgecolor='none', zorder=3))
    # 柱顶数值标签（外侧上方，不压柱）
    ax.text(cx, b0 + h0 + max(heights) * 0.02, f'{h0:g}',
            ha='center', va='bottom', fontsize=12, fontweight='bold',
            color=NAVY if c == NAVY else TXT, zorder=4)

# ---------- 连接虚线（增量→下一柱的累计水位） ----------
cum = VALS[0]
for i, (v, t) in enumerate(zip(VALS, TYPE)):
    if t == 'up':
        y0 = bottoms[i] + heights[i]
        ax.plot([centers[i] + BAR_W / 2, centers[i + 1] - BAR_W / 2], [y0, y0],
                color=LGRAY, lw=0.9, ls=':', zorder=2)
        cum += v
    elif t == 'down':
        y0 = bottoms[i]
        ax.plot([centers[i] + BAR_W / 2, centers[i + 1] - BAR_W / 2], [y0, y0],
                color=LGRAY, lw=0.9, ls=':', zorder=2)
        cum -= v

# ---------- 轴样式 ----------
ax.set_xticks([])
ax.set_yticks([])
for sp in ax.spines.values():
    sp.set_visible(False)
ax.grid(axis='y', color=GRID, lw=0.6, zorder=0)

# ---------- 柱下标签（fig 层手排，映射共用 span） ----------
for cx, lab, sub in zip(centers, LABELS, SUBS):
    fx = L + (cx + 0.30) / span * (R - L)
    fig.text(fx, B - 0.045, lab, ha='center', va='top',
             fontsize=10.5, fontweight='bold', color=TXT)
    if sub:
        fig.text(fx, B - 0.085, sub, ha='center', va='top',
                 fontsize=8.5, color=MUTED)

# ---------- 标题与免责（图内顶部，无框） ----------
fig.text(L, 0.965, '（页面标题由 DSL 承担，此处仅留小标题）',
         fontsize=9, color=MUTED, va='top')

os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
fig.savefig(OUTPUT, dpi=100, facecolor=BG)
print('saved', OUTPUT)