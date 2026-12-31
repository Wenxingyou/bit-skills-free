# -*- coding: utf-8 -*-
"""小倍数图模板（chart-craft §18）——多序列各自趋势，共享坐标。

用法：改 SERIES / OUTPUT，运行即可。
数据形状：每个元素 = (标题, [数值...])，所有序列等长、共享 y 轴。

为什么用它：
- 8 条线挤在一张图里是"意大利面"。小倍数把每个个体的趋势单独成格，
  共享坐标量程，既看各自走势又看相互差异。
- 也是"想加第二 Y 轴"时的正解——拆成两格，不要双轴。

视觉契约：编辑式；焦点序列深蓝，其余灰；每格只有一条线，无图例。"""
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
# (标题, [数值...])  等长、共享 y 轴
SERIES = [
    (u'产品A', [12, 15, 14, 19, 22, 25, 24]),
    (u'产品B', [8, 9, 13, 12, 11, 14, 16]),
    (u'产品C', [20, 18, 17, 15, 13, 12, 10]),
    (u'产品D', [5, 7, 8, 10, 14, 18, 21]),
    (u'产品E', [14, 13, 15, 16, 15, 17, 19]),
    (u'产品F', [9, 11, 10, 9, 8, 7, 6]),
]
FOCUS_TITLE = u'产品A'
PERIODS = ['Q1', 'Q2', 'Q3', 'Q4', 'Q1', 'Q2', 'Q3']
OUTPUT = 'output/small_multiples.png'

def main():
    n = len(SERIES)
    cols = 3
    rows = (n + cols - 1) // cols
    fig, axes = plt.subplots(rows, cols, figsize=(11.6, 2.4 * rows), sharey=True)
    axes = list(axes.flat) if hasattr(axes, 'flat') else [axes]
    ymax = max(max(v) for _, v in SERIES) * 1.1
    for ax, (title, vals) in zip(axes, SERIES):
        focus = title == FOCUS_TITLE
        ax.plot(PERIODS, vals, color=FOCUS if focus else '#B0B0B0',
                linewidth=2.0 if focus else 1.2, marker='o' if focus else None,
                markersize=4, zorder=3)
        ax.set_title(title, fontsize=FS_LABEL, color=INK if focus else INK_SOFT,
                     loc='left', fontweight='bold' if focus else 'normal')
        ax.set_ylim(0, ymax)
        ax.tick_params(axis='x', labelsize=8, colors=MUTED, rotation=45)
        ax.tick_params(axis='y', labelsize=8, colors=MUTED)
        clean_axes(ax, keep_bottom=True)
        for s in ax.spines.values():
            s.set_visible(False) if s in (ax.spines['top'], ax.spines['right']) else None
    for ax in axes[n:]:
        ax.set_visible(False)
    fig.text(0.01, 0.5, '数值（共享坐标）', va='center', rotation=90, fontsize=FS_TICK, color=MUTED)
    title_block(fig, u'产品D 增长最快，产品C 持续下滑',
                u'每格一条线，共享 y 轴量程；焦点序列用深蓝，其余灰')
    footer(fig, u'口径：各格共享坐标量程 · 季度为示意 · 避免用双 Y 轴表达不同量纲')
    save(fig, OUTPUT)

if __name__ == '__main__':
    main()
