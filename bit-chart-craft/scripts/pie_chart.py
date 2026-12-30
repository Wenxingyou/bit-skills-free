# -*- coding: utf-8 -*-
"""饼图模板（chart-craft §3）——PIL 2x 超采样 + 中文字体 + 右侧图例带绝对值。
用法：改 DATA / OUTPUT，运行即可。无标题无底注（由页面文字承担）。
泛化自某项目 P13 资金分配饼图（2026-12 实战）。
"""
import math
import os
from PIL import Image, ImageDraw, ImageFont

SS = 2  # supersample
W, H = 1000, 400

# ---------- (名称, 绝对值, RGB) 按占比从大到小，色深到浅 ----------
DATA = [
    ("类别A", 47.0, (0x1B, 0x2A, 0x45)),
    ("类别B", 12.6, (0x0B, 0x6E, 0x99)),
    ("类别C",  8.5, (0x5B, 0x9B, 0xD5)),
    ("类别D",  6.4, (0x9F, 0xB4, 0xCC)),
]
UNIT = "M"            # 绝对值单位（M=百万美元；改"万"/"亿"等）
DARK_FILLS = {(0x1B, 0x2A, 0x45), (0x0B, 0x6E, 0x99)}  # 深底扇区→白字
OUTPUT = "output/pie_chart.png"

total = sum(v for _, v, _ in DATA)

img = Image.new("RGB", (W * SS, H * SS), (255, 255, 255))
d = ImageDraw.Draw(img)

def font(sz, bold=True):
    path = "C:/Windows/Fonts/msyhbd.ttc" if bold else "C:/Windows/Fonts/msyh.ttc"
    return ImageFont.truetype(path, sz * SS)

f_pct = font(16, bold=True)
f_leg = font(15.5, bold=False)

# ---- 饼图 ----
cx, cy, R = 210 * SS, 200 * SS, 150 * SS
start = -90.0  # 12 点方向起
for name, val, color in DATA:
    sweep = val / total * 360.0
    d.pieslice([cx - R, cy - R, cx + R, cy + R], start, start + sweep, fill=color)
    mid = math.radians(start + sweep / 2.0)
    lr = R * 0.62
    lx = cx + lr * math.cos(mid)
    ly = cy + lr * math.sin(mid)
    pct = f"{val / total * 100:.0f}%"
    tw = d.textlength(pct, font=f_pct)
    fg = (255, 255, 255) if color in DARK_FILLS else (0x1B, 0x2A, 0x45)
    d.text((lx - tw / 2, ly - 11 * SS), pct, font=f_pct, fill=fg)
    start += sweep
# 扇区间白描边留缝
d.ellipse([cx - R, cy - R, cx + R, cy + R], outline=(255, 255, 255), width=3 * SS)

# ---- 图例（右侧，垂直居中）----
lx0 = 430 * SS
n = len(DATA)
row_h = 56 * SS
ly = (H * SS - n * row_h) // 2 + 12 * SS
for name, val, color in DATA:
    d.rectangle([lx0, ly - 13 * SS, lx0 + 20 * SS, ly + 7 * SS], fill=color)
    label = f"{name}  {val:.1f}{UNIT}（{val / total * 100:.0f}%）"
    d.text((lx0 + 30 * SS, ly - 12 * SS), label, font=f_leg, fill=(0x2B, 0x31, 0x38))
    ly += row_h

img = img.resize((W, H), Image.LANCZOS)
os.makedirs(os.path.dirname(OUTPUT), exist_ok=True)
img.save(OUTPUT)
print("saved", OUTPUT, img.size)