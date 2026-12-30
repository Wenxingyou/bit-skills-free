# -*- coding: utf-8 -*-
"""用 PDF 文字块坐标验证版面：溢出、换行、重叠。视觉工具不可用时的替代方案。

用法：
  python probe_pdf_blocks.py deck.pdf 2
  python probe_pdf_blocks.py deck.pdf 2 --table 0.50,1.62,12.33,5.04 --cols 1.95,9.30,1.08 --rows 6
"""
import argparse
import sys


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pdf')
    ap.add_argument('page', type=int, help='页码，1-based')
    ap.add_argument('--table', help='表格 L,T,W,H（英寸），逗号分隔')
    ap.add_argument('--cols', help='列宽（英寸），逗号分隔')
    ap.add_argument('--rows', type=int, help='数据行数（不含表头）')
    ap.add_argument('--header', type=int, default=1,
                    help='表头行数：有表头填 1，无表头（纯数据表）填 0。默认 1')
    ap.add_argument('--single-line-pt', type=float, default=22.0,
                    help='单行块高的参考值，17pt 字约 22pt')
    a = ap.parse_args()

    try:
        import pymupdf
    except ImportError:
        sys.exit('需要 PyMuPDF：pip install pymupdf')

    doc = pymupdf.open(a.pdf)
    if not (1 <= a.page <= doc.page_count):
        sys.exit(f'页码越界，共 {doc.page_count} 页')
    page = doc[a.page - 1]
    W, H = page.rect.width, page.rect.height
    print(f'第 {a.page} 页  页面 {W:.0f}×{H:.0f}pt（{W/72:.2f}×{H/72:.2f}in）\n')

    blocks = []
    for b in page.get_text('blocks'):
        x0, y0, x1, y1, txt = b[0], b[1], b[2], b[3], b[4]
        if not txt.strip():
            continue
        blocks.append((y0, y1, x0, x1, txt.strip().replace('\n', ' / ')))
    blocks.sort()

    over_h = H + 0.5
    warn = []
    for y0, y1, x0, x1, txt in blocks:
        h = y1 - y0
        multiline = h > a.single_line_pt * 1.5
        flag = ''
        if y1 > over_h:
            flag = ' ←纵向越界'
            warn.append(f'越界：{txt[:40]}')
        if x1 > W - 2:
            flag += ' ←横向越界'
            warn.append(f'横向越界：{txt[:40]}')
        ml = ' [两行]' if multiline else ''
        print(f'y {y0:6.1f}-{y1:6.1f} h={h:5.1f}{ml}  x {x0:6.1f}-{x1:6.1f} | {txt[:72]}{flag}')

    # 表格几何
    if a.table:
        L, T, TW, TH = [float(v) for v in a.table.split(',')]
        L, T, TW, TH = L * 72, T * 72, TW * 72, TH * 72
        print(f'\n表格：x {L:.1f}-{L+TW:.1f}  y {T:.1f}-{T+TH:.1f}')
        if a.cols and a.rows:
            cw = [float(v) * 72 for v in a.cols.split(',')]
            xs = [L]
            for c in cw:
                xs.append(xs[-1] + c)
            total_rows = a.rows + a.header
            rh = TH / total_rows
            print(f'列边界 x：{[round(x,1) for x in xs]}')
            print(f'共 {total_rows} 行（表头 {a.header}）/ 行高 {rh:.1f}pt = {rh/72:.2f}in')
            # 用文字块中心点归行：y0 是文字顶，不是行顶，直接除会错位
            print('\n按格归位：')
            for y0, y1, x0, x1, txt in blocks:
                cy = (y0 + y1) / 2
                if not (T - 2 <= cy <= T + TH + 2):
                    continue
                col = None
                for i in range(len(xs) - 1):
                    if xs[i] - 2 <= x0 < xs[i + 1]:
                        col = i
                        break
                if col is None:
                    continue
                row = int((cy - T) // rh)
                cell_top = T + row * rh
                cell_bot = cell_top + rh
                top_gap = y0 - cell_top
                bot_gap = cell_bot - y1
                status = 'OK'
                if y1 > cell_bot + 1:
                    status = '溢出'
                    warn.append(f'r{row}c{col} 溢出 {-bot_gap:.1f}pt')
                elif bot_gap < 2 or top_gap < 2:
                    status = '紧凑'
                    warn.append(f'r{row}c{col} 余量不足')
                print(f'  r{row}c{col}  上余{top_gap:5.1f} 下余{bot_gap:5.1f}  {status}  {txt[:44]}')

    # 重叠判断：相邻块间隔
    print('\n相邻块间隔（<12pt 需看是否表格内）：')
    for i in range(len(blocks) - 1):
        gap = blocks[i + 1][0] - blocks[i][1]
        if -2 <= gap < 12:
            print(f'  {gap:6.1f}pt  「{blocks[i][4][:26]}」→「{blocks[i+1][4][:26]}」')

    print('\n结论：', '未发现越界' if not warn else f'{len(warn)} 处需看：')
    for w in warn:
        print('  -', w)
    return 0 if not warn else 1


if __name__ == '__main__':
    sys.exit(main())
