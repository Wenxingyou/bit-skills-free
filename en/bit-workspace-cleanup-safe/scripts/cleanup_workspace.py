# -*- coding: utf-8 -*-
r"""
工作空间清理工具（常驻脚本，供自动任务调用）

用法：
    python cleanup_workspace.py --workspace "C:/path/to/ws"            # 试运行，只报告不删
    python cleanup_workspace.py --workspace "C:/path/to/ws" --force    # 实际执行
    python cleanup_workspace.py --workspace "C:/path/to/ws" --days 7   # 自定义超期阈值

处置分三档（与 SKILL.md 铁律一致，以本脚本实现为准）：
  [删除档]
    1. Edge 浏览器 profile 残留：_sp* / _ep* / _prof_* / _jsprof_* / _fresh_prof / _epfix*
       —— 每次浏览器渲染 deck 都会新建一个约 11 MB 的 profile（含 Default/Local State/Crashpad 结构）
    2. 超过 N 天未修改的渲染输出目录内容（_deck_render / _render_mnc / _shots / _tmp_render / _deck_preview）
  [归档档，只移动不删除]
    3. 根目录超过 N 天未修改的一次性脚本（形如 _fix_*.py / _pN_*.py 等） -> _archive/scripts/
    4. 超过 N 天的调试日志（_*_log.txt / _trace*.txt / _gaps_*.txt） -> _archive/logs/
    5. 记忆库超过 N 天的日志 -> _archive/memory/
  [永不触碰档]
    用户产出物、原始资料、手写业务笔记、文档（docs/）、备份、PROTECTED 目录、PROTECTED_FILE 文件。
    保护文件清单见 PROTECTED_FILE；命中者即使超期也永不移动、永不删除。

安全边界（硬约束）：
  - 只删「白名单模式」匹配到的目录/文件，不做任何通配泛删
  - 删除前用 is_edge_profile() 二次确认目录结构确实是 Edge profile
  - 遇到任何不含 Edge 特征的同名目录，跳过并告警
  - 主 deck、backup、docs/、review/、各资料目录永不触碰
"""
import os
import re
import sys
import shutil
import time
import argparse

DEFAULT_WS = ''  # 由 --workspace 指定（命令行必填）
PY_EXE = sys.executable  # 当前 Python 解释器

# Edge profile 的判定特征（一级条目）
EDGE_MARKERS = {'Default', 'Local State', 'Crashpad', 'Autofill',
                'CertificateRevocation', 'Edge Wallet', 'Edge Shopping'}

# 渲染输出目录（可在其中清理超期文件）
RENDER_DIRS = ['_deck_render', '_render_mnc', '_shots', '_tmp_render', '_deck_preview']

# 绝不触碰的目录名（白名单保护）
PROTECTED = {
    '.workbuddy', '.slidep', 'docs', 'outputs', 'review', 'report_assets',
    '重要文档', '客户资料', '项目笔记', '合同文件', '专利清单',
    '_company_patent', '_company_papers', '_pdf_assets', '_report_imgs',
    '02_赛道行研', 'company_work', 'unpacked', '_archive', '_keylon_5pages',
    '_ima_articles', '_industry_imgs', 'company_ppt', 'generated-images',
    '行业专题报告', '标志物数据库', '剂量研究笔记',
    '_bottom', '_bottom2', '_hub_render', '_csobmr_zhinan2017_p1',
    '_csobmr_指南2017第一期_图源', '_scripts_hub', '_scripts_hub2',
    '_parsed_bp_jul',
}

# 保护的文件名模式（永不删除）
PROTECTED_FILE = re.compile(
    r'(公司版报告\.pptx$'
    r'|_deck_full_text\.txt$'
    r'|空间目录树\.(md|html)$'
    r'|_pages_list\.md$'
    r'|_com_export_p110\.py$'
    r'|_?cleanup_workspace\.py$'
    r'|backup_before_)'
)


def dir_size(path):
    t = n = 0
    for r, _, fs in os.walk(path):
        for f in fs:
            try:
                t += os.path.getsize(os.path.join(r, f)); n += 1
            except Exception:
                pass
    return t, n


def is_edge_profile(path):
    """二次确认：目录一级条目是否包含 Edge profile 特征"""
    try:
        entries = set(os.listdir(path))
    except Exception:
        return False
    return len(entries & EDGE_MARKERS) >= 2


def name_looks_like_profile(name):
    return bool(re.match(r'^(_sp\d|_ep$|_ep_|_epfix|_prof_|_jsprof_|_fresh_prof|_diag_prof|_ep_probe)', name))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--workspace', required=True, help='要清理的工作空间目录')
    ap.add_argument('--force', action='store_true', help='实际执行删除（默认试运行）')
    ap.add_argument('--days', type=int, default=30, help='超期天数阈值（默认 30 天）')
    args = ap.parse_args()

    WS = args.workspace
    if not os.path.isdir(WS):
        print('[ERROR] 工作空间不存在:', WS)
        return 1

    cutoff = time.time() - args.days * 86400
    mode = '实际执行' if args.force else '试运行（不删除）'
    print('=' * 66)
    print('工作空间清理  |  %s' % mode)
    print('目标: %s' % WS)
    print('超期阈值: %d 天' % args.days)
    print('=' * 66)

    reclaimed = 0
    removed_n = 0
    skipped = []

    # ---------- 1. Edge profile 残留 ----------
    print('\n[1] Edge 浏览器 profile 残留')
    prof_found = 0
    for name in sorted(os.listdir(WS)):
        p = os.path.join(WS, name)
        if not os.path.isdir(p):
            continue
        if name in PROTECTED:
            continue
        if not name_looks_like_profile(name):
            continue
        # 二次确认目录结构
        if not is_edge_profile(p):
            skipped.append((name, '命名疑似 profile 但无 Edge 结构特征'))
            continue
        sz, n = dir_size(p)
        prof_found += 1
        print('   %-24s %8.1f MB %6d 文件' % (name, sz / 1048576, n))
        if args.force:
            try:
                shutil.rmtree(p)
                reclaimed += sz; removed_n += n
            except Exception as e:
                print('      删除失败:', str(e)[:100])
    if prof_found == 0:
        print('   无')
    else:
        print('   合计 %d 个目录' % prof_found)

    # ---------- 2. 渲染目录超期文件 ----------
    print('\n[2] 渲染输出目录中超过 %d 天的文件' % args.days)
    render_found = 0
    for d in RENDER_DIRS:
        dp = os.path.join(WS, d)
        if not os.path.isdir(dp):
            continue
        old = []
        for r, _, fs in os.walk(dp):
            for f in fs:
                fp = os.path.join(r, f)
                try:
                    if os.path.getmtime(fp) < cutoff:
                        old.append((fp, os.path.getsize(fp)))
                except Exception:
                    pass
        if not old:
            continue
        sz = sum(s for _, s in old)
        print('   %-18s %4d 个文件 %8.1f MB' % (d, len(old), sz / 1048576))
        render_found += len(old)
        if args.force:
            for fp, s in old:
                try:
                    os.remove(fp); reclaimed += s; removed_n += 1
                except Exception:
                    pass
    if render_found == 0:
        print('   无')

    # ---------- 3. 根目录超期临时脚本 ----------
    print('\n[3] 根目录超过 %d 天的一次性脚本' % args.days)
    script_pat = re.compile(
        r'^(_fix_|_p\d+_|_add_|_apply_|_insert_|_scan_|_shot|_crop_|_diag_|'
        r'_verify|_check_|_probe|_gap|_audit_|_render_|_inspect_|_extract_)')
    old_scripts = []
    for f in os.listdir(WS):
        fp = os.path.join(WS, f)
        if not os.path.isfile(fp) or not f.endswith('.py'):
            continue
        if PROTECTED_FILE.search(f):
            continue
        if not script_pat.match(f):
            continue
        try:
            if os.path.getmtime(fp) < cutoff:
                old_scripts.append((f, os.path.getsize(fp)))
        except Exception:
            pass
    if old_scripts:
        for f, s in old_scripts:
            print('   %-40s %7.1f KB' % (f, s / 1024))
        dst = os.path.join(WS, '_archive', 'scripts')
        if args.force:
            os.makedirs(dst, exist_ok=True)
            for f, s in old_scripts:
                try:
                    shutil.move(os.path.join(WS, f), os.path.join(dst, f))
                    reclaimed += s; removed_n += 1
                except Exception:
                    pass
        print('   合计 %d 个 -> _archive/scripts/' % len(old_scripts))
    else:
        print('   无')

    # ---------- 4. 调试日志 ----------
    print('\n[4] 根目录超过 %d 天的调试日志' % args.days)
    log_pat = re.compile(r'^_(trace|gaps|chk|crop|probe|audit|verify|tmp|vl_|imglist|struct|shots?|review|reshot|bottom|deck\w*_text|p\d+_(dump|bars|diag))')
    old_logs = []
    for f in os.listdir(WS):
        fp = os.path.join(WS, f)
        if not os.path.isfile(fp):
            continue
        if not (f.endswith('.txt') or f.endswith('.log')):
            continue
        if PROTECTED_FILE.search(f):
            continue
        if not log_pat.match(f):
            continue
        try:
            if os.path.getmtime(fp) < cutoff:
                old_logs.append((f, os.path.getsize(fp)))
        except Exception:
            pass
    if old_logs:
        for f, s in old_logs:
            print('   %-44s %7.1f KB' % (f, s / 1024))
        dst = os.path.join(WS, '_archive', 'logs')
        if args.force:
            os.makedirs(dst, exist_ok=True)
            for f, s in old_logs:
                try:
                    shutil.move(os.path.join(WS, f), os.path.join(dst, f))
                    reclaimed += s; removed_n += 1
                except Exception:
                    pass
        print('   合计 %d 个 -> _archive/logs/' % len(old_logs))
    else:
        print('   无')

    # ---------- 5. 记忆库日志归档 ----------
    print('\n[5] 记忆库超过 %d 天的日志' % args.days)
    mem = os.path.join(WS, '.workbuddy', 'memory')
    old_mem = []
    if os.path.isdir(mem):
        for f in os.listdir(mem):
            if not (f.endswith('.md') and f[:2].isdigit()):
                continue
            fp = os.path.join(mem, f)
            try:
                t = time.mktime(time.strptime(f[:10], '%Y-%m-%d'))
            except Exception:
                continue
            if t < cutoff:
                old_mem.append((f, os.path.getsize(fp)))
    if old_mem:
        for f, s in old_mem:
            print('   %-20s %7.1f KB' % (f, s / 1024))
        dst = os.path.join(WS, '_archive', 'memory')
        if args.force:
            os.makedirs(dst, exist_ok=True)
            for f, s in old_mem:
                try:
                    shutil.move(os.path.join(mem, f), os.path.join(dst, f))
                    reclaimed += s; removed_n += 1
                except Exception:
                    pass
        print('   合计 %d 个 -> _archive/memory/' % len(old_mem))
    else:
        print('   无')

    # ---------- 汇总 ----------
    print('\n' + '=' * 66)
    if args.force:
        print('已回收 %.1f MB，处理 %d 个文件/目录' % (reclaimed / 1048576, removed_n))
    else:
        print('试运行结束 —— 以上为待处理项，未执行任何删除')
        print('如需实际执行，加 --force 参数')
    if skipped:
        print('\n[告警] 以下项目被跳过（需人工确认）:')
        for n, why in skipped:
            print('   %s — %s' % (n, why))
    print('=' * 66)

    # 统计当前规模
    t, n = dir_size(WS)
    print('工作空间当前规模: %.2f GB / %d 文件' % (t / 1073741824, n))
    root_files = [f for f in os.listdir(WS) if os.path.isfile(os.path.join(WS, f))]
    print('根目录文件数: %d' % len(root_files))
    return 0


if __name__ == '__main__':
    sys.exit(main())
