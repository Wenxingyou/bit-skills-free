# -*- coding: utf-8 -*-
"""Mekko 图模板（chart-craft §16）——市场地图：列宽=细分规模，列高=份额构成。

用法：改 SEGMENTS / OUTPUT，运行即可。
数据形状：每行 = (细分名, 规模权重, [(公司, 份额%), ...])

为什么用它：
- 咨询市场页标志性图表，Excel 原生不支持。一块面积 = 规模×份额，
  一图回答"市场在哪、谁占了多大"。找大而份额低白空间。
- 列数超过 6-7 或小块<5% 要合并成"其他"，否则读不了。

视觉契约：编辑式色板；焦点公司用深蓝，其他用灰阶；列底标规模占比。"""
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
# (细分名, 规模权重, [(公司, 份额%), ...])  份额合计应为 100
SEGMENTS = [
    ('华东', 0.32, [(u'我方', 28), ('A', 34), ('B', 22), ('其他', 16)]),
    ('华南', 0.24, [(u'我方', 19), ('A', 41), ('B', 18), ('其他', 22)]),
    ('华北', 0.20, [(u'我方', 35), ('A', 25), ('B', 21), ('其他', 19)]),
    ('西部', 0.14, [(u'我方', 12), ('A', 38), ('B', 20), ('其他', 30)]),
    ('海外', 0.10, [(u'我方', 8),  ('A', 44), ('B', 17), ('其他', 31)]),
]
FOCUS_NAME = u'我方'
OUTPUT = 'output/mekko_market.png'
FIGSIZE = (11.6, 5.4)
PALETTE = [FOCUS, '#9FB4CC', '#6B7A8C', '#D8D8D8']

def main():
    fig = new_figure(FIGSIZE)
    ax = fig.add_subplot(111)
    x = 0.0
    for seg, weight, shares in SEGMENTS:
        total = sum(v for _, v in shares)
        bottom = 0.0
        for i, (comp, v) in enumerate(shares):
            frac = v / total
            color = FOCUS if comp == FOCUS_NAME else PALETTE[min(i, 3)]
            ax.bar(x, frac * 100, width=weight, bottom=bottom,
                   color=color, edgecolor='white', linewidth=0.8, zorder=3)
            if frac >= 0.13:
                ax.text(x + weight / 2, bottom + frac * 50, comp,
                        ha='center', va='center', fontsize=FS_TICK,
                        color='white' if comp == FOCUS_NAME or i < 2 else INK)
            bottom += frac * 100
        ax.text(x + weight / 2, -6, f'{seg}\n{weight*100:.0f}%',
                ha='center', va='top', fontsize=FS_TICK, color=INK_SOFT)
        x += weight
    ax.set_xlim(0, x); ax.set_ylim(0, 108)
    ax.set_yticks([]); ax.set_xticks([])
    clean_axes(ax, keep_bottom=False)
    title_block(fig, u'市场地图：我方在华北份额最高，华东华南是白空间',
                u'列宽=细分市场规模，列高=份额构成，每块面积与真实份额成正比')
    footer(fig, u'口径：份额按各细分独立归一 · 小于5%的小块已并入其他 · 规模权重为示意')
    save(fig, OUTPUT)

if __name__ == '__main__':
    main()
