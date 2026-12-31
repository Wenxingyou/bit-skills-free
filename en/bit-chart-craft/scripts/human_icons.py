# -*- coding: utf-8 -*-
"""人形图标模板（chart-craft §6）——PIL 4x 超采样，头 ellipse + 身 rounded_rectangle，不画手。
用法：改 TOTAL_HIGHLIGHT / TOTAL_ALL / UNIT / OUTPUT，运行即可。
一个"人"= UNIT 换算（图例必须写明，否则面积编码被误读）。
"""
import os
from PIL import Image, ImageDraw, ImageFont

SS = 4  # supersample（小图形边缘要求高）

# ---------- 配置 ----------
UNIT = 1_000_000          # 1 人 = 100 万（换算写进图例）
TOTAL_ALL = 200           # 总人数（=人形总数）
TOTAL_HIGHLIGHT = 60      # 目标组人数（强调色）
GRID_COLS = 20            # 每行人数
CELL_W, CELL_H = 40, 56   # 单元尺寸（逻辑像素）
MAIN = (0x1B, 0x2A, 0x45)     # 目标组强调色
MUTED = (0xE3, 0xE6, 0xE6)    # 对照组浅灰（不做红绿对比）
TXT = (0x2B, 0x31, 0x38)
OUTPUT = 'output/human_icons.png'

PAD_TOP, PAD_LEFT = 70, 30   # 顶部留给标题行

W = PAD_LEFT * 2 + GRID_COLS * CELL_W
H = PAD_TOP + ((TOTAL_ALL + GRID_COLS - 1) // GRID_COLS) * CELL_H + 40

img = Image.new('RGB', (W * SS, H * SS), (255, 255, 255))
d = ImageDraw.Draw(img)

def font(sz, bold=True):
    path = 'C:/Windows/Fonts/msyhbd.ttc' if bold else 'C:/Windows/Fonts/msyh.ttc'
    return ImageFont.truetype(path, sz * SS)

# 标题行：换算说明 + 图例
f = font(15)
d.text((PAD_LEFT * SS, 20 * SS),
       f'1 人 = {UNIT//10000} 万人　',
       font=f, fill=TXT)
lx = PAD_LEFT + len(f'1 人 = {UNIT//10000} 万人　') * 15
d.rectangle([lx * SS, 24 * SS, (lx + 14) * SS, 38 * SS], fill=MAIN)
d.text(((lx + 18) * SS, 20 * SS), f'目标组 {TOTAL_HIGHLIGHT}', font=f, fill=TXT)
lx2 = lx + 18 + len(f'目标组 {TOTAL_HIGHLIGHT}') * 15 + 16
d.rectangle([lx2 * SS, 24 * SS, (lx2 + 14) * SS, 38 * SS], fill=MUTED)
d.text(((lx2 + 18) * SS, 20 * SS), f'其余 {TOTAL_ALL - TOTAL_HIGHLIGHT}', font=f, fill=TXT)

def draw_person(cx, cy, color):
    """单人形：头 ellipse + 身 rounded_rectangle，不画手。单元高 CELL_H。"""
    head_r = CELL_H * 0.15
    d.ellipse([(cx - head_r) * SS, (cy - CELL_H * 0.46 - head_r) * SS,
               (cx + head_r) * SS, (cy - CELL_H * 0.46 + head_r) * SS], fill=color)
    bw, bh = CELL_H * 0.26, CELL_H * 0.42   # 半身宽/高
    top = cy - CELL_H * 0.22
    d.rounded_rectangle([(cx - bw) * SS, top * SS, (cx + bw) * SS, (top + bh) * SS],
                        radius=CELL_H * 0.09 * SS, fill=color)

for i in range(TOTAL_ALL):
    row, col = divmod(i, GRID_COLS)
    cx = PAD_LEFT + col * CELL_W + CELL_W / 2
    cy = PAD_TOP + row * CELL_H + CELL_H / 2
    color = MAIN if i < TOTAL_HIGHLIGHT else MUTED
    draw_person(cx, cy, color)

img = img.resize((W, H), Image.LANCZOS)
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
img.save(OUTPUT)
print('saved', OUTPUT, img.size)