# -*- coding: utf-8 -*-
"""帕累托图模板（chart-craft §17）——找少数关键因素（80/20）。

用法：改 ITEMS / OUTPUT，运行即可。
数据形状：每行 = (因素名, 数值)，按数值降序排列。

为什么用它：
- 亏损来源、客户集中度、投诉类型——"哪几个因素占了大头"一图看清。
- 柱按降序 + 右侧累计百分比折线 + 80% 参考线。
- 与横条锚点图的区别：帕累托重"累计到 80% 需要几项"，锚点图重"事实 vs 预测"。

视觉契约：编辑式；柱深蓝，累计线炭黑，80% 参考线虚线。"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
from _editorial_theme import (
    FOCUS, FOCUS_SOFT, INK, INK_SOFT, MUTED, RULE, OLD, BEAR,
    FS_LABEL, FS_SUB, FS_TICK, FS_VALUE,
    clean_axes, footer, new_figure, save, title_block,
)
import matplotlib.pyplot as plt

# ---------- 数据 ----------
# (因素名, 数值)  按降序
ITEMS = [('因素A', 38), ('因素B', 27), ('因素C', 16), ('因素D', 9), ('因素E', 6), ('其他', 4)]
OUTPUT = 'output/pareto_chart.png'
FIGSIZE = (11.6, 5.0)

def main():
    fig = new_figure(FIGSIZE)
    ax = fig.add_subplot(111)
    names = [n for n, _ in ITEMS]; vals = [v for _, v in ITEMS]
    total = sum(vals)
    cum = []; s = 0
    for v in vals:
        s += v; cum.append(s / total * 100)
    bars = ax.bar(names, vals, color=FOCUS, width=0.62, zorder=3)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width()/2, v + total*0.012, f'{v}',
                ha='center', va='bottom', fontsize=FS_TICK, color=INK)
    ax2 = ax.twinx()
    ax2.plot(names, cum, color=INK, marker='o', markersize=5, linewidth=1.6, zorder=4)
    for i, c in enumerate(cum):
        ax2.annotate(f'{c:.0f}%', (i, c), textcoords='offset points',
                     xytext=(0, 8), ha='center', fontsize=FS_TICK, color=INK_SOFT)
    ax2.axhline(80, color=BEAR, linestyle='--', linewidth=1.1, zorder=2)
    ax2.text(len(names)-0.4, 81, '80%', color=BEAR, fontsize=FS_TICK, va='bottom')
    ax2.set_ylim(0, 105); ax2.set_yticks([])
    ax.set_ylim(0, max(vals)*1.2)
    clean_axes(ax, keep_bottom=True)
    ax.tick_params(axis='x', labelsize=FS_TICK, colors=INK_SOFT)
    ax.set_ylabel('数值', fontsize=FS_TICK, color=MUTED)
    title_block(fig, u'前两项因素已占 70%，接近 80% 阈值',
                u'柱=各因素量级（降序），折线=累计占比，虚线=80% 参考线')
    footer(fig, u'口径：数值为示意 · 累计占比基于合计 · 聚焦前 2-3 项即可')
    save(fig, OUTPUT)

if __name__ == '__main__':
    main()
