#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""交付前预检（precheck）：句式 + 裸数字 + 单页字数 + 词表。

用法:
    python precheck.py <文件路径> [--json] [--max-chars 400] [--no-vocab]

检查项:
  1. 句式     「不是……而是……」；「不在 X 在 Y」三对称
  2. 裸数字   % 前 20 字符内无指标名（ORR / cORR / DCR / 携带率 …）
  3. 单页字数 按 Markdown 二级标题分节，论述字 > max-chars 报警
  4. 词表     调用 scan_banned.py --json（词表 / 第 0 条 / 第 0.5 条可回译标准英语 / 口语误用）

退出码: 0 = 0 命中，1 = 有命中（修改后重跑）。
"""
import argparse
import json
import os
import re
import subprocess
import sys

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.abspath(__file__))
SCAN = os.path.join(HERE, "scan_banned.py")

# 指标名（出现在 % 前 20 字符内即视为有主语，不报裸数字）
INDICATORS = [
    "ORR", "cORR", "DCR", "PFS", "OS", "DoR", "DOR", "CR", "PR", "AE", "SAE", "irAE",
    "HR", "RR", "MPR", "pCR", "RFS", "EFS", "rNPV", "NPV", "IRR", "WACC", "ROI",
    "占比", "比例", "份额", "携带率", "突变率", "阳性率", "表达率", "缓解率", "生存率",
    "有效率", "成功率", "渗透率", "覆盖率", "增长率", "增速", "毛利率", "净利率",
    "转化率", "发病率", "患病率", "死亡率", "利用率", "纯度", "回收率", "收率",
    "命中率", "可及", "降幅", "涨幅", "跌幅", "提升", "下降", "增长", "下滑",
    "上升", "高出", "低于", "高于", "超过", "不足", "少于", "仅", "达", "约",
]


def read_text(path):
    ext = os.path.splitext(path)[1].lower()
    raw = open(path, encoding="utf-8", errors="replace").read()
    if ext in (".html", ".htm"):
        raw = re.sub(r"<script[\s\S]*?</script>", "", raw, flags=re.I)
        raw = re.sub(r"<style[\s\S]*?</style>", "", raw, flags=re.I)
        raw = re.sub(r"<[^>]+>", "\n", raw)
    return raw


def check_patterns(lines):
    hits = []
    for i, line in enumerate(lines, 1):
        for m in re.finditer(r"不是[^。！？\n]{0,30}而是", line):
            hits.append({"kind": "句式", "line": i, "text": m.group(0)[:40],
                         "hint": "「不是……而是……」→ 直陈"})
        for m in re.finditer(r"不在[^。！？\n]{1,16}在", line):
            seg = m.group(0)
            if "现在" in seg or "存在" in seg:
                continue
            hits.append({"kind": "句式", "line": i, "text": seg[:40],
                         "hint": "三对称「不在 X 在 Y」→ 直陈"})
    return hits


def check_bare_numbers(lines):
    hits = []
    for i, line in enumerate(lines, 1):
        for m in re.finditer(r"(\d+(?:\.\d+)?)\s*%", line):
            pre = line[max(0, m.start() - 20):m.start()]
            if any(k in pre for k in INDICATORS):
                continue
            hits.append({"kind": "裸数字", "line": i, "text": m.group(0),
                         "hint": "补指标名（ORR / cORR / DCR / 携带率）与比较对象"})
    return hits


def check_section_len(text, max_chars):
    hits = []
    if max_chars <= 0:
        return hits
    parts = re.split(r"(?m)^## ", text)
    for idx, sec in enumerate(parts[1:], 1):
        title = sec.splitlines()[0].strip()[:30]
        body = "\n".join(sec.splitlines()[1:])
        body = re.sub(r"```[\s\S]*?```", "", body)
        body = "\n".join(l for l in body.splitlines() if not l.strip().startswith("|"))
        n = len(re.sub(r"\s+", "", body))
        if n > max_chars:
            hits.append({"kind": "字数", "line": 0, "text": f"§{title}",
                         "hint": f"{n} 字 > {max_chars}，拆页或删"})
    return hits


def run_vocab(path):
    if not os.path.exists(SCAN):
        return None
    try:
        p = subprocess.run([sys.executable, SCAN, path, "--json", "--no-stale-check"],
                           capture_output=True, text=True, encoding="utf-8", timeout=120)
        data = json.loads(p.stdout)
    except Exception as e:  # noqa: BLE001
        return {"total": 0, "hits": [], "error": str(e)}
    out = []
    for f in data.get("files", []):
        for h in f.get("hits", []):
            if "error" in h:
                continue
            out.append({"kind": "词表", "line": h.get("line", 0),
                        "text": f"[{h.get('category','')}] {h.get('word','')}",
                        "hint": (h.get("context") or "").strip()[:60]})
    return {"total": data.get("total", len(out)), "hits": out}


def main():
    ap = argparse.ArgumentParser(description="交付前预检：句式 / 裸数字 / 单页字数 / 词表")
    ap.add_argument("file")
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--max-chars", type=int, default=400)
    ap.add_argument("--no-vocab", action="store_true")
    args = ap.parse_args()

    text = read_text(args.file)
    lines = text.splitlines()
    hits = []
    hits += check_patterns(lines)
    hits += check_bare_numbers(lines)
    if args.file.lower().endswith((".md", ".markdown")):
        hits += check_section_len(text, args.max_chars)

    vocab = None
    if not args.no_vocab:
        vocab = run_vocab(args.file)
        if vocab:
            hits += vocab["hits"]

    if args.json:
        print(json.dumps({"file": args.file, "total": len(hits), "hits": hits},
                         ensure_ascii=False, indent=1))
    else:
        print(f"precheck  {args.file}")
        print("-" * 60)
        if not hits:
            print("0 命中")
        for h in hits:
            loc = f"L{h['line']}" if h["line"] else "  -  "
            print(f"  [{h['kind']}] {loc:6s} {h['text'][:34]:36s} {h['hint']}")
        print("-" * 60)
        print(f"命中 {len(hits)} 处" + ("（含误报，结合上下文判断）" if vocab and vocab["total"] else ""))
    sys.exit(1 if hits else 0)


if __name__ == "__main__":
    main()
