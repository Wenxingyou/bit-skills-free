# -*- coding: utf-8 -*-
"""在新项目里铺开五个管道文件，页数与现有 PPT 对齐。

用法：
  python init_pipeline.py --pptx C:/path/to/deck.pptx
  python init_pipeline.py --pptx deck.pptx --dir C:/path/to/work --prefix tc

生成：
  _narr_data.py        讲稿数据源（自动从 PPT 备注预填，没有备注就留空串）
  _build_notes.py      写备注（含人名身份，未配置人名表时跳过补注）
  _gen_narration_html.py  生成 HTML
  _verify_narration_html.py 校验
  _people_brief.py     人名身份表（空表，按需填）

已存在同名文件时默认不覆盖，加 --force 才覆盖。
"""
import argparse
import os
import sys

NARR_DATA = '''# -*- coding: utf-8 -*-
"""讲稿数据源。一页一条，n 必须连续且等于页数。

从 PPT 备注预填了旧内容，直接改 s 字段即可。
"""
NARR = [
{rows}]
'''

BUILD_NOTES = '''# -*- coding: utf-8 -*-
"""给每页讲稿的人名首次出现处补身份，写入 PPT 演讲者备注。"""
import re
from _narr_data import NARR

try:
    from _people_brief import BRIEF, token_for
except ImportError:
    BRIEF, token_for = {}, (lambda x: x)


def annotate(text, names=()):
    """在 text 中每个人名首次出现处插入（身份）。长名优先。"""
    out = text
    for name in sorted(names, key=lambda x: -len(token_for(x))):
        b = BRIEF.get(name)
        if not b:
            continue
        tok = token_for(name)
        pos = out.find(tok)
        if pos < 0:
            continue
        out = out[:pos] + f"{tok}（{b}）" + out[pos + len(tok):]
    out = re.sub(r'（([^（）]*)）\\s+', r'（\\1）', out)
    return out


def build():
    return [(r['n'], r['t'], annotate(r['s'], r.get('p', []))) for r in NARR]


def write_notes(pptx_path):
    from pptx import Presentation
    p = Presentation(pptx_path)
    notes = build()
    assert len(p.slides) == len(notes), f'页数 {len(p.slides)} 与讲稿 {len(notes)} 不等'
    for (n, t, ns), slide in zip(notes, p.slides):
        slide.notes_slide.notes_text_frame.text = ns
    p.save(pptx_path)
    print('notes written:', len(notes))


def self_check(pptx_path):
    """比对 NARR 与备注，抓 write_notes 漏执行/回写覆盖。"""
    from pptx import Presentation
    import importlib
    import _narr_data
    importlib.reload(_narr_data)
    p = Presentation(pptx_path)
    bad = []
    for i, s in enumerate(p.slides, 1):
        got = s.notes_slide.notes_text_frame.text.strip()
        want = [y for y in _narr_data.NARR if y['n'] == i]
        if not want or got != want[0]['s'].strip():
            bad.append(i)
    print('讲稿与备注不一致页:', bad or '无')
    return bad


if __name__ == '__main__':
    import sys
    if len(sys.argv) > 2 and sys.argv[1] == 'write':
        write_notes(sys.argv[2])
        self_check(sys.argv[2])
    elif len(sys.argv) > 2 and sys.argv[1] == 'check':
        self_check(sys.argv[2])
    else:
        for n, t, ns in build():
            print(f'\\n=== P{n} {t}\\n{ns}')
'''

GEN_HTML = '''# -*- coding: utf-8 -*-
"""生成逐页解说词单文件离线 HTML。正文取自 PPT 备注，保证与备注逐字一致。"""
import html
import sys
from pptx import Presentation
from _narr_data import NARR

PPT = '__PPTX__'
OUT = '__OUT__'

_prs = Presentation(PPT)
NOTES = [s.notes_slide.notes_text_frame.text.strip() for s in _prs.slides]
assert len(NOTES) == len(NARR), f'备注 {len(NOTES)} 条 ≠ 讲稿 {len(NARR)} 条'
assert all(NOTES), '存在空备注页'


def esc(s):
    return html.escape(str(s), quote=False)


CSS = """
body{font-family:"Microsoft YaHei",sans-serif;background:#F7F8FA;color:#3C4653;
line-height:1.85;font-size:16px;margin:0;padding:40px 20px}
.wrap{max-width:960px;margin:0 auto}
h1{font-size:26px;color:#1F2D3D;margin:0 0 8px}
.meta{color:#6B7280;font-size:13px;margin-bottom:28px}
.page{background:#fff;border:1px solid #E3E6EB;border-radius:10px;
padding:20px 26px;margin-bottom:16px}
.pnum{display:flex;align-items:baseline;gap:10px;margin-bottom:6px}
.n{font-size:13px;color:#fff;background:#3260E1;border-radius:4px;padding:1px 8px}
.lbl{font-size:13px;color:#6B7280}
.ptitle{font-size:18px;color:#1F2D3D;font-weight:600;margin:0 0 10px}
.script{margin:0;line-height:1.95}
@media print{body{background:#fff}.page{break-inside:avoid}}
"""


def main():
    parts = ['<!DOCTYPE html><html lang="zh-CN"><head><meta charset="UTF-8">',
             '<meta name="viewport" content="width=device-width,initial-scale=1">',
             '<title>逐页解说词</title><style>', CSS, '</style></head><body><div class="wrap">',
             '<h1>逐页解说词</h1>',
             f'<p class="meta">共 {len(NARR)} 页 ｜ 正文与 PPT 演讲者备注逐字一致</p>']
    for x in NARR:
        n = x['n']
        parts.append(
            f'<div class="page" id="p{n}"><div class="pnum"><div class="n">{n}</div>'
            f'<div class="lbl">{esc(x["t"])}</div></div>'
            f'<div class="ptitle">P{n} · {esc(x["t"])}</div>'
            f'<p class="script">{esc(NOTES[n-1])}</p></div>'
        )
    parts.append('</div></body></html>')
    doc = '\\n'.join(parts)
    open(OUT, 'w', encoding='utf-8').write(doc)
    print('written', OUT)
    print('bytes', len(doc.encode('utf-8')), 'pages', len(NARR))


if __name__ == '__main__':
    main()
'''

VERIFY = '''# -*- coding: utf-8 -*-
"""校验解说词 HTML：与备注逐字一致、页码连续、无外链。"""
import html
import re
import sys
from pptx import Presentation

HP = '__OUT__'
PP = '__PPTX__'

doc = open(HP, encoding='utf-8').read()
prs = Presentation(PP)
notes = [s.notes_slide.notes_text_frame.text.strip() for s in prs.slides]
n = len(prs.slides)

pages = re.findall(r'<div class="page" id="p(\\d+)">', doc)
assert pages == [str(i) for i in range(1, n + 1)], f'页码异常：{len(pages)} 个，应为 {n}'

scripts = re.findall(r'<p class="script">(.*?)</p>', doc, re.S)
assert len(scripts) == n, f'script 数 {len(scripts)} ≠ 页数 {n}'

bad = [i for i, (raw, note) in enumerate(zip(scripts, notes), 1)
       if html.unescape(raw) != note]
print('逐字一致:', 'PASS' if not bad else f'FAIL {bad}')

ext = re.findall(r'<(?:script|link)[^>]+(?:src|href)="(https?://[^"]+)"', doc)
print('外部依赖:', ext or '无（单文件离线）')
print('字节:', len(doc.encode('utf-8')))
sys.exit(0 if not bad and not ext else 1)
'''

PEOPLE = '''# -*- coding: utf-8 -*-
"""人名身份短语表：姓名 → 一句身份（机构/学科/头衔），不含贡献。

BRIEF 里没有的人名不会补注，按需往里加。
"""

BRIEF = {
}


def token_for(name):
    """姓名的匹配串。中文名直接用；英文名可在此统一处理别名。"""
    return name
'''


def collect_rows(pptx_path):
    from pptx import Presentation
    prs = Presentation(pptx_path)
    rows = []
    for i, s in enumerate(prs.slides, 1):
        try:
            note = s.notes_slide.notes_text_frame.text.strip()
        except Exception:
            note = ''
        title = ''
        for sh in s.shapes:
            if (sh.has_text_frame and sh.top is not None
                    and sh.top / 914400 < 0.55 and sh.text_frame.text.strip()):
                title = sh.text_frame.text.strip().split('\n')[0]
                break
        rows.append((i, title, note))
    return rows


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--pptx', required=True)
    ap.add_argument('--dir', default=None, help='输出目录，默认与 pptx 同目录')
    ap.add_argument('--force', action='store_true')
    a = ap.parse_args()

    pptx = os.path.abspath(a.pptx)
    if not os.path.exists(pptx):
        sys.exit(f'找不到 {pptx}')
    out_dir = os.path.abspath(a.dir or os.path.dirname(pptx))
    os.makedirs(out_dir, exist_ok=True)

    rows = collect_rows(pptx)
    body = ''.join(
        "    {'n': %r, 't': %r, 's': %r},\n" % (n, t, s)
        for n, t, s in rows
    )

    files = {
        '_narr_data.py': NARR_DATA.format(rows=body),
        '_build_notes.py': BUILD_NOTES,
        '_gen_narration_html.py': GEN_HTML.replace(
            '__PPTX__', pptx.replace('\\', '/')).replace(
            '__OUT__', os.path.join(out_dir, '解说词.html').replace('\\', '/')),
        '_verify_narration_html.py': VERIFY.replace(
            '__PPTX__', pptx.replace('\\', '/')).replace(
            '__OUT__', os.path.join(out_dir, '解说词.html').replace('\\', '/')),
        '_people_brief.py': PEOPLE,
    }

    for name, content in files.items():
        path = os.path.join(out_dir, name)
        if os.path.exists(path) and not a.force:
            print(f'跳过（已存在）{name}')
            continue
        with open(path, 'w', encoding='utf-8') as f:
            f.write(content)
        print(f'写入 {name}')

    print(f'\n完成，{len(rows)} 页。下一步：')
    print(f'  cd {out_dir}')
    print('  python _build_notes.py write <pptx>')
    print('  python _gen_narration_html.py')
    print('  python _verify_narration_html.py')


if __name__ == '__main__':
    main()
