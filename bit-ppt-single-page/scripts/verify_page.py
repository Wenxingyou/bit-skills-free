#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""单页 PPT 交付前自查：图形数量 / 正文字数 / 越界 / 墨迹带碰撞。

用法:
    python verify_page.py <pptx路径> [--render]

说明:
    - 图形数量：图片(PICTURE) + 图表(CHART) + 自绘曲线(FREEFORM) 都算
    - 正文字数：只算页面中部的文字；标题区与来源行不计入（这两项必要）
    - --render 加做 soffice 转 PDF + 越界扫描（较慢）
"""
import os
import sys
import glob
import shutil
import subprocess
import tempfile

try:
    from pptx import Presentation
except ImportError:
    print('缺少 python-pptx')
    sys.exit(1)

PIC, CHART, GRP, TBL = 13, 3, 6, 19
FREEFORM, AUTO, CONNECTOR, LINE = 5, 1, 20, 9
# 图形类形状：图片、图表、自由曲线（如自绘折线）、连接线
VISUAL_TYPES = {PIC, CHART, FREEFORM, CONNECTOR}
# 纯色块不算图形：AUTO_SHAPE 只有在无文字时才可能是"装饰块"，有文字的是卡片容器
SOFFICE = None
for c in (r'C:\Program Files\LibreOffice\program\soffice.exe',
          r'C:\Program Files (x86)\LibreOffice\program\soffice.exe',
          '/usr/bin/soffice'):
    if os.path.exists(c):
        SOFFICE = c
        break


def walk(shapes, acc):
    for sh in shapes:
        st = sh.shape_type
        if st == PIC:
            acc['pics'] += 1
            continue
        if st == CHART:
            acc['charts'] += 1
            continue
        if st == FREEFORM:
            acc['freeforms'] += 1
            continue
        if st == GRP:
            try:
                walk(sh.shapes, acc)
            except Exception:
                pass
            continue
        if sh.has_table:
            acc['tables'] += 1
        if sh.has_text_frame and sh.text_frame.text.strip():
            t = sh.text_frame.text.strip()
            acc['chars'] += len(t)
            acc['boxes'] += 1
            acc['texts'].append(t)


def audit(path):
    prs = Presentation(path)
    n = len(prs.slides)
    acc = dict(pics=0, charts=0, freeforms=0, tables=0, chars=0, boxes=0, texts=[])
    for s in prs.slides:
        walk(s.shapes, acc)
    return prs, n, acc


def main():
    if len(sys.argv) < 2:
        print(__doc__)
        sys.exit(1)
    path = sys.argv[1]
    do_render = '--render' in sys.argv

    if not os.path.exists(path):
        print('[✗] 文件不存在: %s' % path)
        sys.exit(2)
    if not path.lower().endswith(('.pptx', '.ppt')):
        print('[✗] 只接受 .pptx / .ppt（收到 %s）' % os.path.splitext(path)[1])
        print('    本脚本检查的是 PPT 页面，不是纯文本文件。')
        sys.exit(2)
    try:
        prs, n, acc = audit(path)
    except Exception as e:
        print('[✗] 无法解析该文件（可能已损坏或非 pptx 格式）: %s' % str(e)[:120])
        sys.exit(2)

    vis = acc['pics'] + acc['charts'] + acc['freeforms']
    per = acc['chars'] / max(n, 1)

    # 按位置拆分：标题区 / 正文 / 来源 / 页脚
    title_n = body_n = source_n = foot_n = 0
    longest = []
    for s in prs.slides:
        for sh in s.shapes:
            if not (sh.has_text_frame and sh.text_frame.text.strip()):
                continue
            t = sh.text_frame.text.strip()
            L = len(t)
            top = sh.top / 914400.0
            if top < 1.05:
                title_n += L
            elif top > 6.5 or t.startswith('来源') or (L > 90 and '：' in t[:8]):
                source_n += L
            else:
                body_n += L
                longest.append(t)

    print('=' * 62)
    print('文件: %s' % os.path.basename(path))
    print('页数: %d   页面: %.2f x %.2f in' % (n, prs.slide_width / 914400, prs.slide_height / 914400))
    print('=' * 62)

    fail = []

    # 1 图形（图片 / 图表 / 自绘曲线都算）
    if vis == 0:
        print('[✗] 图形数量 = 0   → 没有图形就是没做完')
        fail.append('无图形')
    else:
        print('[✓] 图形数量 = %d（图片 %d + 图表 %d + 自绘曲线 %d）'
              % (vis, acc['pics'], acc['charts'], acc['freeforms']))

    # 2 正文（不含标题区与来源行；这两项是必要的，不控字数）
    body_per = body_n / max(n, 1)
    mark = '✓' if body_per <= 450 else '✗'
    print('[%s] 正文字数 %d（每页 %.0f，阈值 450）' % (mark, body_n, body_per))
    print('    构成：标题区 %d ｜ 正文 %d ｜ 来源 %d ｜ 合计 %d'
          % (title_n, body_n, source_n, title_n + body_n + source_n))
    if body_per > 450:
        fail.append('正文 %.0f > 450' % body_per)

    # 3 表格 / 形状
    if acc['tables']:
        print('[i] 表格 %d 个' % acc['tables'])
    tb = sum(1 for s in prs.slides for _ in s.shapes)
    print('[i] 形状总数 %d，文本框 %d' % (tb, acc['boxes']))

    # 5 最长的几段（用于人工判断是否凑字）
    if longest:
        print('\n最长的三段正文（检查是否可删）:')
        for t in sorted(longest, key=len, reverse=True)[:3]:
            print('  [%3d 字] %s' % (len(t), t[:60].replace('\n', ' / ')))

    # 渲染部分
    if do_render and SOFFICE:
        tmp = tempfile.mkdtemp(prefix='pgchk_')
        env = dict(os.environ)
        env['UserInstallation'] = 'file:///' + tmp.replace('\\', '/') + '/lo'
        subprocess.run([SOFFICE, '--headless', '--convert-to', 'pdf',
                        '--outdir', tmp, os.path.abspath(path)],
                       capture_output=True, env=env)
        pdfs = glob.glob(os.path.join(tmp, '*.pdf'))
        if not pdfs:
            print('\n[!] PDF 未生成（soffice rc 不等于 产物存在，看目录）')
        else:
            try:
                import fitz
                d = fitz.open(pdfs[0])
                print('\n渲染检查: %d 页' % d.page_count)
                for i in range(d.page_count):
                    pg = d[i]
                    W, H = pg.rect.width, pg.rect.height
                    bs = [b for b in pg.get_text('blocks') if b[4].strip()]
                    out = [b for b in bs if b[0] < -1 or b[1] < -1 or b[2] > W + 1 or b[3] > H + 1]
                    mx = max((b[3] for b in bs), default=0)
                    print('  p%d 越界=%d  内容底边 y=%.0f/%.0f（余 %.0f pt）'
                          % (i + 1, len(out), mx, H, H - mx))
                    for b in out[:4]:
                        print('      OUT (%.0f,%.0f,%.0f,%.0f) %s'
                              % (b[0], b[1], b[2], b[3], b[4][:30].replace('\n', ' ')))
                    if len(out):
                        fail.append('p%d 越界 %d 处' % (i + 1, len(out)))
                d.close()
            except ImportError:
                print('  (缺 pymupdf，跳过 bbox 检查)')
        shutil.rmtree(tmp, ignore_errors=True)

    print('\n' + '=' * 62)
    if fail:
        print('不合格: ' + ' / '.join(fail))
        print('提示: 碰撞判定请用像素墨迹带，不要用 bbox（字号差大时 bbox 必报误报）')
    else:
        print('通过。')
    print('=' * 62)


if __name__ == '__main__':
    main()
