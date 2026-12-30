# -*- coding: utf-8 -*-
"""量文字渲染宽度，判断会不会换行。用法：
  python measure_text.py "候选文案" --pt 17 --width 9.12
  python measure_text.py --file cands.txt --pt 17 --width 9.12
"""
import argparse
import sys
import unicodedata

FONT_CANDIDATES = [
    r'C:\Windows\Fonts\msyhbd.ttc',   # 微软雅黑 Bold
    r'C:\Windows\Fonts\msyh.ttc',     # 微软雅黑
    r'C:\Windows\Fonts\simhei.ttf',
]


def load_font(pt):
    try:
        from PIL import ImageFont
    except ImportError:
        sys.exit('需要 Pillow：pip install pillow')
    px = max(8, round(pt * 96 / 72))
    for path in FONT_CANDIDATES:
        try:
            return ImageFont.truetype(path, px), px
        except Exception:
            continue
    sys.exit(f'找不到可用中文字体，试过：{FONT_CANDIDATES}')


def width_in(text, font, px):
    b = font.getbbox(text)
    return (b[2] - b[0]) / 96.0


def cjk_count(text):
    return sum(1 for ch in text if unicodedata.east_asian_width(ch) in 'WF')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('text', nargs='?')
    ap.add_argument('--file', help='每行一条候选')
    ap.add_argument('--pt', type=float, default=17)
    ap.add_argument('--width', type=float, default=9.12, help='可用宽度（英寸）')
    ap.add_argument('--budget', type=float, default=0.0,
                    help='留白比例，如 0.05 表示按 95%% 宽度判')
    a = ap.parse_args()

    cands = []
    if a.file:
        cands = [l.rstrip('\n') for l in open(a.file, encoding='utf-8') if l.strip()]
    elif a.text:
        cands = [a.text]
    else:
        ap.error('给一条文案或 --file')

    font, px = load_font(a.pt)
    limit = a.width * (1 - a.budget)
    print(f'字号 {a.pt}pt / 可用 {a.width}in / 判定上限 {limit:.2f}in\n')
    worst = 0.0
    for t in cands:
        w = width_in(t, font, px)
        worst = max(worst, w)
        flag = 'OK ' if w <= limit else '换行'
        print(f'{w:6.2f}in  {flag}  {cjk_count(t):3d}字  {t}')
    print(f'\n最宽 {worst:.2f}in，余量 {limit - worst:+.2f}in')
    return 0 if worst <= limit else 1


if __name__ == '__main__':
    sys.exit(main())
