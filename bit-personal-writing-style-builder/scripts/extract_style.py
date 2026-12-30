#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""从写作范本中提取风格统计信号，输出 JSON 供人工判断。

用法：
    python extract_style.py <样本目录> [--out profile.json]
    python extract_style.py a.md b.md --out profile.json

输出的是统计信号，不是规则。规则要由 AI 读范本后人工判断填写。
纯标准库，无第三方依赖。
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

# 常见 AI 腔词表（禁用词候选，命中后供人工确认，不是直接禁用）
AI_TELLS = [
    "值得注意的是", "综上所述", "总而言之", "首先", "其次", "最后",
    "赋能", "抓手", "颗粒度", "闭环", "破局", "范式", "深度融合",
    "毫无疑问", "颠覆性", "令人惊艳", "进一步地", "从某种意义上",
    "不难看出", "众所周知", "需要指出的是", "显而易见",
    "进行了", "做出了", "实现了", "呈现出", "起到了", "起到了……的作用",
    "一方面", "另一方面", "综合考虑", "需要权衡", "视情况而定",
]

# 中文标点统计
PUNCS = {"逗号": "，", "句号": "。", "分号": "；", "破折号": "——", "问号": "？", "叹号": "！", "冒号": "："}

# 常见主语候选（代词与指称）
SUBJECT_HINTS = ["我们", "我", "本文", "该", "这", "其", "作者", "团队", "本研究", "本研究认为"]


def split_sentences(text):
    """按中文句末标点切句。"""
    parts = re.split(r"[。！？\n]+", text)
    return [p.strip() for p in parts if len(p.strip()) >= 2]


def load_samples(paths):
    """paths: 目录或文件列表，返回 [(名称, 文本)]。"""
    out = []
    for p in paths:
        p = Path(p)
        if p.is_dir():
            for f in sorted(p.rglob("*")):
                if f.suffix.lower() in (".md", ".txt", ".htm", ".html"):
                    try:
                        out.append((f.name, f.read_text(encoding="utf-8", errors="replace")))
                    except OSError:
                        pass
        elif p.is_file():
            out.append((p.name, p.read_text(encoding="utf-8", errors="replace")))
    return out


def analyze(samples):
    all_text = "\n".join(t for _, t in samples)
    sentences = split_sentences(all_text)

    # 句长（按字符，中文按字计）
    lens = [len(s) for s in sentences]
    avg_len = round(sum(lens) / len(lens), 1) if lens else 0
    lens_sorted = sorted(lens)
    p50 = lens_sorted[len(lens_sorted) // 2] if lens_sorted else 0
    p90 = lens_sorted[int(len(lens_sorted) * 0.9)] if lens_sorted else 0

    # 标点频率（每千字）
    total_chars = max(len(all_text), 1)
    punc_freq = {}
    for name, ch in PUNCS.items():
        punc_freq[name] = round(all_text.count(ch) / total_chars * 1000, 2)

    # 词频：中文 2-4 字词 + 英文词
    words = re.findall(r"[\u4e00-\u9fff]{2,4}|[A-Za-z][A-Za-z0-9_-]{1,}", all_text)
    stop = set("一个 一种 没有 可以 就是 但是 因为 所以 这个 那个 我们 他们 自己 已经 还是 这样 那样".split())
    word_freq = Counter(w for w in words if w not in stop).most_common(40)

    # 主语提示词频
    subj_freq = {w: all_text.count(w) for w in SUBJECT_HINTS if all_text.count(w) > 0}

    # 句首词（前 2 字）频次
    starters = Counter(s[:2] for s in sentences if len(s) >= 2).most_common(20)

    # AI 腔命中
    ai_hits = {w: all_text.count(w) for w in AI_TELLS if all_text.count(w) > 0}

    # 列举方式信号
    enum_patterns = {
        "一是二是": len(re.findall(r"一是.{0,60}二是", all_text)),
        "第一第二": len(re.findall(r"第一.{0,60}第二", all_text)),
        "首先其次": len(re.findall(r"首先.{0,60}其次", all_text)),
        "数字编号": len(re.findall(r"(?:^|\n)\s*\d+[.、]", all_text)),
    }

    return {
        "样本数": len(samples),
        "样本名": [n for n, _ in samples],
        "总字数": total_chars,
        "句子数": len(sentences),
        "句长": {"平均": avg_len, "中位": p50, "P90": p90, "最短": min(lens) if lens else 0, "最长": max(lens) if lens else 0},
        "标点每千字": punc_freq,
        "高频词": word_freq,
        "主语提示词": subj_freq,
        "句首词": starters,
        "AI腔命中": ai_hits,
        "列举方式": enum_patterns,
    }


def main():
    ap = argparse.ArgumentParser(description="从写作范本提取风格统计信号")
    ap.add_argument("paths", nargs="+", help="样本目录或文件列表")
    ap.add_argument("--out", default="style_profile.json", help="输出 JSON 路径")
    args = ap.parse_args()

    samples = load_samples(args.paths)
    if not samples:
        print("错误：未找到样本文件（支持 .md/.txt/.htm/.html）", file=sys.stderr)
        sys.exit(1)
    if len(samples) < 3:
        print(f"警告：只有 {len(samples)} 份样本，建议至少 3 份同一作者同一文体的范本。", file=sys.stderr)

    profile = analyze(samples)
    Path(args.out).write_text(json.dumps(profile, ensure_ascii=False, indent=2), encoding="utf-8")

    print(f"已分析 {profile['样本数']} 份样本，{profile['总字数']} 字，{profile['句子数']} 句")
    print(f"句长：平均 {profile['句长']['平均']} 字，中位 {profile['句长']['中位']}，P90 {profile['句长']['P90']}")
    print(f"标点每千字：{profile['标点每千字']}")
    print(f"主语提示：{profile['主语提示词']}")
    print(f"AI 腔命中：{profile['AI腔命中'] or '无'}")
    print(f"列举方式：{profile['列举方式']}")
    print(f"完整结果：{args.out}")


if __name__ == "__main__":
    main()
