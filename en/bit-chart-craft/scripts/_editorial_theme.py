# -*- coding: utf-8 -*-
"""编辑式视觉契约主题层（chart-craft §10 起各高阶图型共用）。

这套契约来自 2026-12-19 外部提供的 5 张咨询级图型截图（PaWork AI PPT 实测图集），
与 plotly-chart-builder 的 theme.py 刻意区分：

| 维度        | plotly-chart-builder      | 本模块（编辑式）              |
|-------------|---------------------------|------------------------------|
| 用途        | 交互式 HTML / 数据看板     | PPT 静态出图                  |
| 底色        | 白底 + 网格                | 纯白纸面，无网格              |
| 配色        | 8 色分类板 + 图例          | 全页唯一深蓝焦点色 + 炭黑墨字  |
| 图例        | 有独立图例                  | 去掉，数值/名称直接标在图形旁  |
| 装饰        | —                          | 禁彩色圆角卡片、渐变阴影、装饰图标 |

五个图型（子弹图 / 哑铃差距图 / 斜率变化图 / 龙卷风敏感性图 / 桑基流图）共用本模块，
避免每个脚本各写一份色值。
"""
import os

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager

# ---------------------------------------------------------------- 字体

plt.rcParams['font.sans-serif'] = ['Microsoft YaHei', 'SimHei', 'Arial Unicode MS']
plt.rcParams['font.family'] = 'sans-serif'
plt.rcParams['axes.unicode_minus'] = False
# 关键：文本里的 $ 会触发 mathtext，把中文当数学符号渲染成豆腐块。
# 金融图必然出现 $ 金额，故全局关闭数学解析。
plt.rcParams['text.parse_math'] = False


def pick_cjk_font() -> str:
    """探测系统里真实存在的中文字体名，返回给 matplotlib 用。

    截图里所有中文标签都要求可读，字体缺失会让整张图变豆腐块。
    """
    available = {f.name for f in font_manager.fontManager.ttflist}
    for cand in ('Microsoft YaHei', '微软雅黑', 'SimHei', 'Noto Sans CJK SC',
                 'Source Han Sans SC', 'DengXian', 'SimSun'):
        if cand in available:
            return cand
    return 'sans-serif'


CJK = pick_cjk_font()
plt.rcParams['font.sans-serif'] = [CJK, 'Microsoft YaHei', 'SimHei', 'DejaVu Sans']

# ---------------------------------------------------------------- 色板
# 全页唯一焦点色：深蓝。其余全部走灰阶（截图的统一做法）。
FOCUS = '#1F3A93'      # 深蓝 · 唯一焦点色（实际值、主角线、重点节点）
FOCUS_SOFT = '#4A63C8'  # 深蓝浅调（次级重点，避免同页出现第二个"焦点"感）
INK = '#1A1A1A'        # 炭黑墨字 · 标题与正文
INK_SOFT = '#4A4A4A'    # 次级墨字
MUTED = '#8A8A8A'      # 注脚灰
RULE = '#D8D8D8'       # 分隔线 / 网格线
PAPER = '#FFFFFF'      # 纯白纸面

# 三段浅灰分区（子弹图用：预警 / 达标 / 优秀）——灰阶递进，读作"越往右越好"
ZONE_1 = '#F2F2F2'     # 预警区（最浅）
ZONE_2 = '#E4E4E4'     # 达标区
ZONE_3 = '#D6D6D6'     # 优秀区（最深）

# 语义色：仅用于方向相反的两侧，且只用暗红与深蓝，不引入绿
BEAR = '#8C2F26'       # 暗红 · 悲观侧 / 下行
BULL = FOCUS          # 乐观侧 / 上行

# 旧期点（哑铃/桑基）
OLD = '#BFBFBF'        # 旧期浅灰点
OLD_LINE = '#D2D2D2'  # 非重点连线浅灰

# ---------------------------------------------------------------- 字号层级
FS_TITLE = 15         # 图内标题（页面标题通常由 DSL 承担）
FS_SUB = 11           # 副标题
FS_LABEL = 12         # 图形标签（≥12pt 是通用铁律）
FS_VALUE = 13         # 数值
FS_TICK = 9.5         # 刻度
FS_FOOT = 9           # 页脚口径行

# ---------------------------------------------------------------- 通用工具


def new_figure(figsize, dpi=200):
    """纯白纸面画布。禁止网格背景、禁止渐变。"""
    fig = plt.figure(figsize=figsize, dpi=dpi)
    fig.patch.set_facecolor(PAPER)
    return fig


def clean_axes(ax, keep_bottom=False):
    """去掉刻度与边框。图内所有装饰都要手工画，不靠 matplotlib 默认样式。"""
    ax.set_xticks([])
    ax.set_yticks([])
    for sp in ax.spines.values():
        sp.set_visible(False)
    ax.tick_params(axis='both', length=0)
    ax.set_facecolor(PAPER)
    return ax


def title_block(fig, title, subtitle=None, x=0.012, y=0.975):
    """左对齐标题块。标题写成结论句（带数字），不写图型名。"""
    fig.text(x, y, title, ha='left', va='top', fontsize=FS_TITLE,
             fontweight='bold', color=INK)
    if subtitle:
        fig.text(x, y - 0.062, subtitle, ha='left', va='top',
                 fontsize=FS_SUB, color=INK_SOFT)
    return fig


def footer(fig, text, x=0.012, y=0.018, size=FS_FOOT):
    """底部口径行：数据来源 + 统计口径。必写，不可省。

    size 可调——多行脚注时需要缩字号，否则右端溢出画布。
    """
    fig.text(x, y, text, ha='left', va='bottom', fontsize=size, color=MUTED)


def no_legend(ax):
    """去掉独立图例——名称与数值直接标在图形旁。"""
    if ax.get_legend() is not None:
        ax.get_legend().remove()


def save(fig, output):
    out = os.path.abspath(output)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    fig.savefig(out, dpi=fig.dpi, facecolor=PAPER)
    plt.close(fig)
    print('saved', out)
    return out


def pct(v, decimals=0):
    return f'{v:.{decimals}f}%'


def measure_text_width(fig, text, fontsize, bold=False):
    """实测一段文本在 fig 分数下的渲染宽度（估算字符宽法会因中英混排而算错）。

    金融图里 "$117B（现金、短期投资）" 这类中英混排串，用"字符数 × 系数"估宽
    会明显偏小，导致左侧标签被画布裁掉。直接用 renderer 量像素最准。
    """
    t = fig.text(0, 0, text, fontsize=fontsize, fontweight='bold' if bold else 'normal')
    fig.canvas.draw()
    renderer = fig.canvas.get_renderer()
    bbox = t.get_window_extent(renderer=renderer)
    t.remove()
    return bbox.width / fig.bbox.width


def label_column_width(fig, rows, name_idx=0, sub_idx=1, fontsize_name=None,
                       fontsize_sub=None):
    """算出左侧标签区需要的 fig 分数宽度（名称与副说明取较宽者）。

    名称是 bold，宽度略大于常规字体，故名称按 bold 实测。
    """
    fs_name = fontsize_name or FS_LABEL
    fs_sub = fontsize_sub or FS_TICK
    w = 0.0
    for r in rows:
        w = max(w, measure_text_width(fig, str(r[name_idx]), fs_name, bold=True))
        w = max(w, measure_text_width(fig, str(r[sub_idx]), fs_sub))
    return w + 0.022
