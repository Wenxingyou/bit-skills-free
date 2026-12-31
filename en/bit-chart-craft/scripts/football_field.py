# -*- coding: utf-8 -*-
"""足球场图模板（chart-craft §15）——估值总结页：多方法估值区间 + 当前价竖线。

用法：改 METHODS / CURRENT / OUTPUT，运行即可。
数据形状：每行 = (方法名, 下界, 上界, 口径说明)

为什么用它：
- 投研估值页刚性需求。单一数字给不出"合理区间"，足球场把多种方法
  的区间并排，重叠区就是合理价值区。
- 竖线（现价/报价）一眼看出市场价落在哪个区间、与哪种方法冲突。

视觉契约（编辑式）：白底无网格；每行一条区间条；现价竖线贯穿；
可比交易类用虚线边框标注"含控制权溢价"，不与少数股权口径混读。"""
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
# (方法名, 下界, 上界, 口径说明)
METHODS = [
    ('52周交易区间', 35, 52, '市场数据 · 标注日期'),
    ('可比公司 EV/EBITDA', 38, 56, '7.5–11.0x FY1E'),
    ('可比公司 P/E', 42, 55, '15–18x FY1E EPS'),
    ('先例交易', 45, 62, '含控制权溢价，少数股权不适用'),
    ('DCF', 43, 58, 'WACC 8.5–10% · g 2–3%'),
    ('LBO', 40, 50, '5年 IRR 目标 20%'),
]
CURRENT = 47                       # 当前价/报价
CURRENCY = '¥'                     # 单位
OUTPUT = 'output/football_field.png'
FIGSIZE = (11.6, 5.6)

def main():
    fig = new_figure(FIGSIZE)
    ax = fig.add_subplot(111)
    n = len(METHODS)
    ypos = list(range(n, 0, -1))
    for y, (name, lo, hi, basis) in zip(ypos, METHODS):
        is_precedent = '先例' in name
        color = OLD if is_precedent else FOCUS_SOFT
        edge = BEAR if is_precedent else FOCUS
        ax.barh(y, hi - lo, left=lo, height=0.42, color=color,
                edgecolor=edge, linewidth=1.2,
                linestyle='--' if is_precedent else '-', zorder=3)
        ax.text(lo - 0.8, y, f'{lo}', ha='right', va='center', fontsize=FS_TICK, color=INK_SOFT)
        ax.text(hi + 0.8, y, f'{hi}', ha='left', va='center', fontsize=FS_TICK, color=INK_SOFT)
        ax.text(lo - 3.2, y, name, ha='right', va='center', fontsize=FS_LABEL, color=INK)
    ax.axvline(CURRENT, color=INK, linewidth=1.6, zorder=4)
    ax.text(CURRENT, n + 0.45, f'现价 {CURRENCY}{CURRENT}', ha='center', va='bottom',
            fontsize=FS_VALUE, color=INK, fontweight='bold')
    ax.set_xlim(28, 68)
    ax.set_ylim(0.3, n + 0.9)
    ax.set_yticks([])
    clean_axes(ax, keep_bottom=True)
    ax.set_xlabel(f'隐含价值区间（{CURRENCY}）', fontsize=FS_TICK, color=MUTED)
    title_block(fig, f'多方法估值区间：现价 {CURRENCY}{CURRENT} 落在可比公司区间内',
                '注：口径统一为每股价值；先例交易含控制权溢价，不与少数股权口径混读')
    footer(fig, '口径：各方法假设见每行标注 · 价值是区间不是点 · 重叠区为合理价值参考')
    save(fig, OUTPUT)

if __name__ == '__main__':
    main()
