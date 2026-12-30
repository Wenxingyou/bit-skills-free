# -*- coding: utf-8 -*-
"""横条锚点图模板（chart-craft §4）——左"已发生事实"横条 + 右"预测空间"文字锚点。
用法：改 NAMES/VALS/RIGHT_* 与 OUTPUT，运行即可。figsize 11.6x2.0 适配 PPT 全宽。
泛化自某项目销售锚点图（2026-12 实战）。
"""
import os
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei']
plt.rcParams['axes.unicode_minus'] = False

NAVY = '#1B2A45'
BLUE = '#00A3E0'
GREY = '#6B7A8C'
TXT = '#2B3138'
SEP = '#DDE2E4'

# ---------- 左区：已发生事实（横条） ----------
LEFT_TITLE = '已获批 XX · 全球年销售额 · 2024（单位）'
NAMES = ['产品A', '产品B', '产品C']          # 自上而下
VALS = [37.54, 15.88, 13.15]
COLS = [NAVY, NAVY, BLUE]                    # 主色为主，至多 1 条强调色
XLIM = 48                                    # 留 ~25% 余量给端值

# ---------- 右区：预测空间（纯文字，必须带"非事实"字样） ----------
RIGHT_TITLE = '市场空间（分析师预测，非事实）'
RIGHT_NOW = '现状：2024 年 XX 亿美元'
RIGHT_BIG = '2035 年 425 亿美元'
RIGHT_CAGR = 'CAGR 35.4%'
RIGHT_FOOT = '尾注：峰值预期/来源'

OUTPUT = 'output/sales_anchor.png'

fig = plt.figure(figsize=(11.6, 2.0), dpi=200)
fig.patch.set_facecolor('white')

# 左 ax
ax = fig.add_axes([0.175, 0.06, 0.33, 0.78])
ys = list(range(len(NAMES)))[::-1]
ax.barh(ys, VALS, color=COLS, height=0.5)
for yy, v in zip(ys, VALS):
    ax.text(v + max(VALS) * 0.025, yy, f'{v:.2f}', va='center',
            fontsize=12, fontweight='bold', color=NAVY)
ax.set_yticks(ys)
ax.set_yticklabels(NAMES, fontsize=9.5)
ax.set_xlim(0, XLIM)
ax.set_xticks([])
for sp in ax.spines.values():
    sp.set_visible(False)
ax.tick_params(axis='y', length=0)
fig.text(0.02, 0.93, LEFT_TITLE, fontsize=11.5, fontweight='bold', color=NAVY, va='top')

# 分隔线
fig.add_artist(plt.Line2D([0.545, 0.545], [0.08, 0.92], color=SEP, lw=1))

# 右 ax（axis off，纯文字）
ax2 = fig.add_axes([0.575, 0.05, 0.41, 0.82])
ax2.axis('off')
ax2.text(0, 0.98, RIGHT_TITLE, fontsize=11.5, fontweight='bold', color=NAVY, va='top')
ax2.text(0, 0.66, RIGHT_NOW, fontsize=10, color=GREY, va='top')
ax2.text(0, 0.40, RIGHT_BIG, fontsize=16, fontweight='bold', color=BLUE, va='top')
ax2.text(0.62, 0.44, RIGHT_CAGR, fontsize=10.5, fontweight='bold', color=BLUE, va='top')
ax2.text(0, 0.08, RIGHT_FOOT, fontsize=10, color=TXT, va='top')

os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
fig.savefig(OUTPUT, dpi=200)
print('saved', OUTPUT)