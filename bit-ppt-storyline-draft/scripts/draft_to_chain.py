# -*- coding: utf-8 -*-
"""从叙事草稿（draft.md）机械派生 deck 交接单（chain.json）。

用法：
  python draft_to_chain.py draft.md -o chain.json
  python draft_to_chain.py draft.md -o chain.json --lb M2
  python draft_to_chain.py draft.md --check        # 只报能填/填不出的字段

为什么要有这个脚本：
  chain.json 的 title / supports / sources / depends_on 全部已在草稿的逐页 claim 里，
  手抄一遍只是多一个错误来源。草稿是唯一权威源，交接单从它派生。

脚本能自动填的（机械字段）：
  title        ← S 的结论句
  supports     ← 核心数据按「；」拆，取前 3 条
  sources      ← 来源
  depends_on   ← 所属模块的 [进]
  question     ← 所属模块的 [出]
  adds         ← 承接字段里的"本页推进到…"
  step         ← 所属模块编号
  weight       ← 功能=相关性 → context；论证/防御 → support；--lb 指定的模块 → load-bearing
  function / evidence_form / caveat  ← 原样带上，供排版阶段用

脚本填不出、必须人工判的：
  load_bearing_step  承重关在哪个模块——这是整份 deck 唯一的判断，脚本不猜
"""
import argparse
import json
import os
import re
import sys

FIELD_RE = re.compile(r'^-\s*\*\*(.+?)\*\*[：:]\s*(.*)$')
HIGH_RE = re.compile(r'^###\s*S(\d+)\s*[·.]\s*(.+)$')
MOD_RE = re.compile(r'^##\s*M(\d+)\s*[·.]\s*(.+)$')
IO_RE = re.compile(r'\[进\]\s*(.+?)\s*→\s*\[出\]\s*(.+)$')

MAX_SUP = 3


def parse_yaml_head(lines):
    """只解析 draft 头部的 key: value，不引第三方 yaml。"""
    head = {}
    if not lines or lines[0].strip() != '---':
        return head, 0
    for i, ln in enumerate(lines[1:], 1):
        if ln.strip() == '---':
            return head, i + 1
        if ':' in ln:
            k, v = ln.split(':', 1)
            head[k.strip()] = v.strip()
    return head, 0


def parse_modules(lines):
    """模块：编号 → {name, enter, exit, pages}"""
    mods, cur = {}, None
    for ln in lines:
        m = MOD_RE.match(ln.strip())
        if m:
            cur = m.group(1)
            mods[cur] = {'no': cur, 'name': m.group(2).strip(),
                         'enter': '', 'exit': '', 'pages': ''}
            continue
        if cur:
            io = IO_RE.search(ln)
            if io and not mods[cur]['enter']:
                mods[cur]['enter'] = io.group(1).strip()
                mods[cur]['exit'] = io.group(2).strip()
                continue
            fm = re.match(r'^\*\*页\*\*[：:]\s*(.+)$', ln.strip())
            if fm:
                mods[cur]['pages'] = fm.group(1).strip()
    return mods


def parse_pages(lines):
    """逐页：序号 → {title, 字段字典}"""
    pages, cur = {}, None
    for ln in lines:
        m = HIGH_RE.match(ln.strip())
        if m:
            cur = int(m.group(1))
            pages[cur] = {'no': cur, 'title': m.group(2).strip(), 'fields': {}}
            continue
        if cur is not None:
            fm = FIELD_RE.match(ln.strip())
            if fm:
                pages[cur]['fields'][fm.group(1).strip()] = fm.group(2).strip()
    return pages


def split_supports(raw):
    """核心数据 → 支撑条目。按分号拆，附原始条数用于判是否超限。"""
    if not raw:
        return [], 0
    raw = raw.strip().rstrip('。')
    parts = [p.strip() for p in re.split(r'[；;]', raw) if p.strip()]
    out = []
    for p in parts[:MAX_SUP]:
        out.append(p if len(p) <= 60 else p[:58] + '…')
    return out, len(parts)


def pick_adds(carry):
    """承接字段常写成「上一页给全景，本页说明…」，取逗号后那半句作本页新增。"""
    if not carry:
        return ''
    for sep in ('，本页', ',本页', '；本页'):
        if sep in carry:
            return carry.split(sep, 1)[1].strip()
    return carry.strip()


def build(draft_path, lb=None):
    text = open(draft_path, encoding='utf-8').read()
    lines = text.splitlines()
    head, body_start = parse_yaml_head(lines)
    body = lines[body_start:]
    mods = parse_modules(body)
    pages = parse_pages(body)

    if not pages:
        sys.exit('草稿里没有 `### S<n> · 结论句`，无法派生。先按 draft-template.md 写逐页 claim。')

    # --lb 接受 M2（整块）或 S3（单页）。承重页全篇只能一页，给 M 且块内多页时要收紧。
    lb_mod = lb_page = ''
    if lb:
        v = lb.strip().upper()
        if v.startswith('S'):
            lb_page = int(v[1:])
            lb_mod = str(pages.get(lb_page, {}).get('fields', {}).get('所属', '')).lstrip('M')
        else:
            lb_mod = v.lstrip('M')

    out_pages, warns = [], []
    for no in sorted(pages):
        p = pages[no]
        f = p['fields']
        mod = f.get('所属', '').lstrip('M')
        m = mods.get(mod, {})
        sup, n_sup = split_supports(f.get('核心数据', ''))
        if n_sup > MAX_SUP:
            warns.append(f'S{no} 核心数据有 {n_sup} 条，交接单只取前 {MAX_SUP} 条：'
                         f'拆页或多出的移讲稿')
        elif n_sup == 1 and sup and len(sup[0]) > 30:
            warns.append(
                f'S{no} 核心数据只有 1 条且较长：可能两个数用逗号连写在一起了。'
                f'改成分号分开，或确认这页确实只有一个数支撑标题')

        func = f.get('功能', '')
        if (lb_page and no == lb_page) or (lb_mod and not lb_page and mod == lb_mod):
            weight = 'load-bearing'
        elif '相关性' in func:
            weight = 'context'
        elif func:
            weight = 'support'
        else:
            weight = ''
            warns.append(f'S{no} 缺「功能」字段：判不出论证/相关性/防御，weight 只能留空')

        src = f.get('来源', '')
        if not src:
            warns.append(f'S{no} 缺「来源」：来源行缺 = 不可追溯')

        out_pages.append({
            'no': no,
            'step': mod,
            'question': m.get('exit', ''),
            'title': p['title'],
            'supports': sup,
            'adds': pick_adds(f.get('承接', '')),
            'depends_on': m.get('enter', ''),
            'sources': [src] if src else [],
            'weight': weight,
            'function': func,
            'evidence_form': f.get('主证据', ''),
            'caveat': f.get('口径注释', ''),
        })

    # 承重页只能一页：给 M 而块内多页时，all 标 load-bearing 等于没标
    lb_pages = [x['no'] for x in out_pages if x['weight'] == 'load-bearing']
    if len(lb_pages) > 1:
        warns.append(
            f'承重页有 {len(lb_pages)} 页（S{", S".join(str(n) for n in lb_pages)}）：'
            f'全篇只允许一页承重。用 --lb S{lb_pages[0]} 指定其中一页，'
            f'其余页说明它是论据支撑承重页的哪一面')

    # 模块与页的对应关系是否自洽
    for no, m in sorted(mods.items()):
        n = sum(1 for x in out_pages if x['step'] == no)
        if n == 0:
            warns.append(f'M{no}「{m["name"]}」名下没有页：模块清了但页没归位')

    thesis = head.get('thesis', '')
    if not thesis:
        warns.append('缺 thesis：整份 deck 没有主论点，承重关无从谈起')

    chain = {
        'thesis': thesis,
        'mode': head.get('mode', ''),
        'confidence': head.get('confidence', ''),
        'source_cutoff': head.get('source_cutoff', ''),
        'load_bearing_step': lb_mod,
        'load_bearing_page': lb_page or '',
        'modules': [mods[k] for k in sorted(mods)],
        'pages': out_pages,
        '_derived_from': os.path.basename(draft_path),
    }
    return chain, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('draft')
    ap.add_argument('-o', '--out')
    ap.add_argument('--lb', help='承重页：M2（整块，块内须只有一页）或 S3（单页，推荐）')
    ap.add_argument('--check', action='store_true', help='只体检不写文件')
    a = ap.parse_args()

    chain, warns = build(a.draft, a.lb)

    print(f'草稿：{a.draft}')
    print(f'主论点：{chain["thesis"] or "（未填）"}')
    print(f'模块 {len(chain["modules"])} 个 ｜ 页 {len(chain["pages"])} 张')
    print(f'{"页":>4}  {"所属":>4}  {"权重":<13} 标题')
    for p in chain['pages']:
        print(f'{p["no"]:>4}  {p["step"] or "-":>4}  {p["weight"] or "-":<13} {p["title"][:44]}')

    if warns:
        print(f'\n提示（{len(warns)}）：')
        for w in warns:
            print(f'  ! {w}')

    if not chain['load_bearing_step']:
        print('\n⚠ 未指定承重关模块：交接单里 weight 全是 support/context，'
              'G0 判不出哪一页是承重页。定好后加 --lb M2 重跑。')

    if a.check:
        return
    out = a.out or os.path.splitext(a.draft)[0] + '_chain.json'
    json.dump(chain, open(out, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    print(f'\n已写出 {out}')
    nxt = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(
        os.path.abspath(__file__)))), 'thesis-to-slide', 'scripts', 'chain_to_brief.py')
    print(f'下一步："{sys.executable}" "{nxt}" "{out}" --list')


if __name__ == '__main__':
    main()
