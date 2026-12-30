# -*- coding: utf-8 -*-
"""贝塞尔桑基流图模板（chart-craft §14）——利润表逐级拆解 / 资金流向。

用法：改 NODES / FLOWS / OUTPUT，运行即可。
数据形状：
  NODES = [(名称, 副说明, 层级)]   层级 0=源 1=中间 2=拆解 3=结果
  FLOWS = [(源名, 目标名, 数值, 是否焦点)]

为什么自己画而不用 plotly sankey：
- plotly 的 sankey 走交互 HTML 路线，样式由 theme.py 的多色分类板控制，
  与编辑式视觉契约（全页唯一深蓝焦点色 + 灰阶弱化）冲突；
- 本模板输出静态 PNG 直接嵌入 PPT，且流带宽度严格等于金额比例。

纵向排布算法（不用手填 y 坐标）：
- 节点高度 = 该节点进出流带总量 × 单位高度
- 节点纵向位置由「层内按流量排序 + 层内居中对齐」自动计算，
  手排 y 会导致标签互压、连到错误的节点（实战踩坑）。
- 每一层的节点整体在绘图区垂直居中，层与层之间留固定间距。

视觉契约（编辑式）：
- 纯白纸面，无网格，无图例
- 只有焦点流带用深蓝，其余流带统一浅灰
- 节点旁直标金额与占收入百分比
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import matplotlib.pyplot as plt
from matplotlib.path import Path as MplPath
from matplotlib.patches import PathPatch

from _editorial_theme import (
    FOCUS, FS_LABEL, FS_TICK, FS_VALUE, INK, INK_SOFT, MUTED,
    clean_axes, footer, new_figure, save, title_block,
)

# ---------- 数据 ----------
NODES = [
    ('分部收入', '合计 115.8B', 0),
    ('AI 及云业务', '47.1B · 48%', 0),
    ('边缘计算', '8.2B · 7%', 0),
    ('授权计算', '60.5B · 52%', 0),
    ('总营收', '115.8B', 1),
    ('毛利', '77.5B · 66.9%', 2),
    ('营业成本', '29.2B · 25.2%', 2),
    ('研发及管理费用', '11.7B · 10.1%', 2),
    ('营业费用等', '1.7B · 1.5%', 2),
    ('净利润', '65.3B', 2),
]

# (源名, 目标名, 数值, 焦点?)
FLOWS = [
    ('分部收入', '总营收', 60.5, False),
    ('AI 及云业务', '总营收', 47.1, True),
    ('边缘计算', '总营收', 8.2, False),
    ('总营收', '毛利', 77.5, False),
    ('总营收', '营业成本', 29.2, False),
    ('总营收', '研发及管理费用', 11.7, False),
    ('总营收', '营业费用等', 1.7, False),
    ('毛利', '净利润', 65.3, True),
]

OUTPUT = 'output/sankey_flow.png'
FIGSIZE = (12.0, 5.6)

# ---------- 布局参数 ----------
T, B = 0.84, 0.15
NODE_W = 0.007
UNIT_H = 0.0040       # 每 1B 金额对应的节点高度
LAYER_GAP = 0.06      # 层与层之间留白（纵向）
LABEL_PAD = 0.008     # 标签与节点条的间距

fig = new_figure(FIGSIZE, dpi=200)
# 左侧留出固定标签列的宽度（层 0 标签锚到 x=0 左侧）
ax = fig.add_axes([0.115, B, 0.875, T - B])
clean_axes(ax)
ax.set_xlim(0, 1)
ax.set_ylim(0, 1)

node_lv = {n[0]: n[2] for n in NODES}
node_sub = {n[0]: n[1] for n in NODES}

# ---------- 1. 节点高度 = 进出流量 ----------
out_sum, in_sum = {}, {}
for s, t, v, foc in FLOWS:
    out_sum[s] = out_sum.get(s, 0) + v
    in_sum[t] = in_sum.get(t, 0) + v

node_h = {}
for name in node_lv:
    total = max(out_sum.get(name, 0), in_sum.get(name, 0))
    node_h[name] = total * UNIT_H

# ---------- 2. 分层，层内按流量降序 ----------
layers = {}
for name, lv in node_lv.items():
    layers.setdefault(lv, []).append(name)
for lv in layers:
    layers[lv].sort(key=lambda n: -node_h[n])

# 每层总高：取「条高之和」与「标签行高之和」的较大者，二者都要装下
INTRA_GAP = 0.035
LABEL_ROW = 0.088
# 层 2 的节点数最多（4 个），标签行需要更大空间：按层设置行高
LABEL_ROW_BY_LV = {0: LABEL_ROW, 1: LABEL_ROW, 2: LABEL_ROW * 1.42}
layer_h = {lv: max(sum(node_h[n] for n in ns) + INTRA_GAP * (len(ns) - 1),
                   LABEL_ROW_BY_LV.get(lv, LABEL_ROW) * len(ns))
           for lv, ns in layers.items()}
# 层间距按总层数摊
n_layers = len(layers)
avail = 1 - LAYER_GAP * (n_layers - 1)
scale = min(1.0, avail / sum(layer_h.values()))

# 3. 各层垂直居中，自上而下排
cur_top = 1.0
layer_top = {}
for lv in sorted(layers, reverse=True):
    h = layer_h[lv] * scale
    layer_top[lv] = cur_top
    cur_top -= h + LAYER_GAP * scale

# 4. 层内节点纵向位置（从上往下堆）
# 关键：标签跟随条中心，但条可能很薄（1.7B 的营业费用等），
# 条中心间距不足时标签必然互压。故标签锚点按「最小标签高度」排布，
# 条只负责承载流带，标签位置单独算。
LABEL_ROW = 0.088        # 单个标签（名称+副说明）所需纵向高度
node_y = {}
label_y = {}
label_y = {}
for lv, ns in layers.items():
    y = layer_top[lv]
    for n in ns:
        h = node_h[n] * scale
        node_y[n] = y - h
        y -= h + INTRA_GAP * scale
    # 标签按同样顺序排，但用固定行高，条与标签解耦
    ly = layer_top[lv]
    row = LABEL_ROW_BY_LV.get(lv, LABEL_ROW)
    for n in ns:
        label_y[n] = ly - row / 2
        ly -= row

# 5. 横向位置：每层一列
lv_x = {lv: 0.02 + i * 0.235 for i, lv in enumerate(sorted(layers))}

# ---------- 6. 分配每个节点内流带的纵向槽位 ----------
out_slot, in_slot = {}, {}
for name in node_lv:
    out_slot[name] = node_y[name] + node_h[name] * scale
    in_slot[name] = node_y[name] + node_h[name] * scale

flow_geom = []
for s, t, v, foc in FLOWS:
    h = v * UNIT_H * scale
    y0 = out_slot[s] - h
    out_slot[s] = y0
    y1 = in_slot[t] - h
    in_slot[t] = y1
    flow_geom.append((s, t, v, foc, y0, h, y1))

# ---------- 7. 画流带 ----------
for s, t, v, foc, y0, h, y1 in flow_geom:
    x0 = lv_x[node_lv[s]] + NODE_W
    x1 = lv_x[node_lv[t]]
    mid = (x0 + x1) / 2
    color = FOCUS if foc else '#DCDCDC'
    verts = [
        (x0, y0), (mid, y0), (mid, y1), (x1, y1),
        (x1, y1 + h), (mid, y1 + h), (mid, y0 + h), (x0, y0 + h),
        (x0, y0),
    ]
    codes = [MplPath.MOVETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
             MplPath.LINETO, MplPath.CURVE4, MplPath.CURVE4, MplPath.CURVE4,
             MplPath.CLOSEPOLY]
    ax.add_patch(PathPatch(MplPath(verts, codes), facecolor=color,
                           edgecolor='none', alpha=0.9 if foc else 0.95, zorder=2))

# ---------- 8. 画节点条 ----------
for name, lv in node_lv.items():
    x = lv_x[lv]
    y = node_y[name]
    h = node_h[name] * scale
    ax.add_patch(plt.Rectangle((x, y), NODE_W, h, facecolor=FOCUS,
                               edgecolor='none', zorder=4))

# ---------- 9. 标签 + 引线 ----------
# 层 0 放最左固定列，层 1 放条左侧，层 2 放条右侧。
# 标签纵坐标用 label_y（按行高排），与条的中心用细引线连起来。
LEFT_COL_X = -0.008
for name, lv in node_lv.items():
    x = lv_x[lv]
    y = node_y[name]
    h = node_h[name] * scale
    cy = y + h / 2
    ly = label_y[name]
    if lv == 0:
        ax.text(LEFT_COL_X, ly + 0.021, name, ha='right', va='center',
                fontsize=FS_LABEL, fontweight='bold', color=INK)
        ax.text(LEFT_COL_X, ly - 0.023, node_sub[name], ha='right', va='center',
                fontsize=FS_TICK, color=MUTED)
        # 引线：从标签右缘到节点条左缘，折向条中心
        ax.plot([LEFT_COL_X + 0.004, x - 0.004, x], [ly, ly, cy],
                color='#E0E0E0', lw=0.8, zorder=1)
    elif lv == 1:
        ax.text(x - LABEL_PAD, ly + 0.021, name, ha='right', va='center',
                fontsize=FS_LABEL, fontweight='bold', color=INK)
        ax.text(x - LABEL_PAD, ly - 0.023, node_sub[name], ha='right', va='center',
                fontsize=FS_TICK, color=MUTED)
        ax.plot([x - LABEL_PAD + 0.004, x], [ly, cy],
                color='#E0E0E0', lw=0.8, zorder=1)
    else:
        ax.text(x + LABEL_PAD, ly + 0.021, name, ha='left', va='center',
                fontsize=FS_LABEL, fontweight='bold', color=INK)
        ax.text(x + LABEL_PAD, ly - 0.023, node_sub[name], ha='left', va='center',
                fontsize=FS_TICK, color=MUTED)
        ax.plot([x + NODE_W, x + LABEL_PAD - 0.004, x + NODE_W],
                [cy, ly, ly], color='#E0E0E0', lw=0.8, zorder=1)

title_block(fig, '英伟达每 100 美元收入留下 56 美元净利润：成本仅吃掉 25%，费用不足 8%',
            '单位：十亿美元 · GAAP 口径')
footer(fig, '数据来源：英伟达 FY2027 第三季度（截至 2026-10-25）财报及 CFO 评论')

save(fig, OUTPUT)
