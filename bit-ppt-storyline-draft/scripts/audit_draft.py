# -*- coding: utf-8 -*-
"""PPT 叙事草稿审计 —— 五道验收里能机械检查的部分。

用法：
    python audit_draft.py <draft.md> [--json out.json]

检查（对应 SKILL.md「五道验收」与 references/draft-template.md 字段硬约束）：
    A 结构完整性    YAML 头字段 / 模块 [进][出] / 每页 claim 三项 / 淘汰记录 / 缺口清单
    B 可反证        thesis 是否含"和/及/与"连接两个主张、是否含模糊词
    C 标题串联      只读 claim 能否得到完整论证（启发式：claim 数 ≥ 页数、无重复、无空泛词）
    D 断裂          相邻 claim 是否同义（字符相似度高 → 两页是同一件事）
    E 块序          模块 [出] 与下一块 [进] 是否指向同一命题（字符重合度）
    F 冗余          删除测试是否被执行并记录（三稿页数 < 二稿页数）

退出码：0 通过；1 有硬性问题；2 文件无法解析。
"""
import io, os, re, sys, json, argparse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')

VAGUE = ("视情况而定", "需要权衡", "综合考虑", "有待观察", "仍需验证", "可能", "也许", "大概")
CONF = ("已验证", "部分验证", "待验证", "假设")
MODES = ("A", "B", "C", "D")
FUNCS = ("论证", "相关性", "防御")
REQUIRED_HEAD = ("title", "thesis", "confidence", "audience", "pages", "source_cutoff")


def parse(text):
    d = {"head": {}, "modules": [], "slides": [], "checks": {}, "gaps": [],
         "killed": 0, "pages_2nd": None, "pages_3rd": None}
    m = re.search(r"^---\s*\n(.*?)\n---\s*$", text, re.S | re.M)
    if m:
        for line in m.group(1).splitlines():
            if ":" in line:
                k, v = line.split(":", 1)
                d["head"][k.strip()] = v.strip()

    # 模块
    for mm in re.finditer(r"^##\s*M(\d+)\s*[·:：]\s*(.+)$", text, re.M):
        d["modules"].append({"n": int(mm.group(1)), "name": mm.group(2).strip(),
                             "start": mm.start()})

    # 模块内的 [进] / [出]
    for i, mod in enumerate(d["modules"]):
        end = d["modules"][i + 1]["start"] if i + 1 < len(d["modules"]) else len(text)
        seg = text[mod["start"]:end]
        mi = re.search(r"\[进\]\s*(.+?)(?:\n|$)", seg)
        mo = re.search(r"\[出\]\s*(.+?)(?:\n|$)", seg)
        if mi and mo:
            # 去掉 [出] 前缀后切开
            io_ = mi.group(1)
            if "[出]" in io_:
                a, b = io_.split("[出]", 1)
                mod["in"], mod["out"] = a.strip(" →:："), b.strip()
            else:
                mod["in"], mod["out"] = io_.strip(), mo.group(1).strip()
        else:
            mod["in"] = mi.group(1).strip() if mi else None
            mod["out"] = mo.group(1).strip() if mo else None

    # 逐页 claim
    for sm in re.finditer(r"^###\s*S(\d+)\s*[·:：]\s*(.+)$", text, re.M):
        start = sm.start()
        nxt = re.search(r"^#{2,3}\s", text[sm.end():], re.M)
        end = sm.end() + nxt.start() if nxt else len(text)
        seg = text[start:end]
        fm = re.search(r"功能\**\s*[:：]\s*(\S+)", seg)
        d["slides"].append({
            "n": int(sm.group(1)),
            "claim": sm.group(2).strip(),
            "has_module": bool(re.search(r"所属\**\s*[:：]", seg)),
            "has_form": bool(re.search(r"主证据\**\s*[:：]", seg)),
            "has_link": bool(re.search(r"承接\**\s*[:：]", seg)),
            "func": fm.group(1).strip() if fm else None,
            "seg": seg,
        })

    # 淘汰记录：候选主张表里「淘汰」的出现次数
    d["killed"] = len(re.findall(r"\|\s*淘汰", text))

    # 页数变化
    pc = re.search(r"二稿页数[^\d]*(\d+)\s*→\s*(\d+)", text)
    if pc:
        d["pages_2nd"], d["pages_3rd"] = int(pc.group(1)), int(pc.group(2))

    # 缺口清单是否有内容（标题可能是「# 六、缺口清单」）
    gm = re.search(r"#+\s*[^\n]*缺口清单(.*?)(?=\n#\s|\n#\s*[一二三四五六七八九十]|\Z)", text, re.S)
    if gm:
        d["gaps"] = [l for l in gm.group(1).splitlines()
                     if l.strip().startswith("|") and "---" not in l and "缺口" not in l]

    # 验收表是否填了依据
    cm = re.search(r"验收(.*?)(?=\n#+\s*(缺口|修订)|\Z)", text, re.S)
    d["checks_raw"] = cm.group(1) if cm else ""
    return d


def sim(a, b):
    """粗糙字符集重合度，用于判定相邻 claim 是否同义"""
    sa, sb = set(a), set(b)
    if not sa or not sb:
        return 0.0
    return len(sa & sb) / len(sa | sb)


def audit(d):
    issues, warns = [], []
    h = d["head"]

    # A 结构完整性
    for k in REQUIRED_HEAD:
        if k not in h or not h[k]:
            issues.append(f"A 缺 YAML 字段：{k}")
    if h.get("confidence") and h["confidence"] not in CONF:
        issues.append(f"A confidence「{h['confidence']}」不在四定级内")
    if not d["modules"]:
        issues.append("A 无模块（## M<n> · 名称）")
    for mod in d["modules"]:
        if not mod.get("in") or not mod.get("out"):
            issues.append(f"A M{mod['n']}「{mod['name']}」缺 [进] 或 [出]")
    if len(d["modules"]) < 2:
        warns.append("A 模块数 <2，无法构成递进")
    if len(d["modules"]) > 6:
        warns.append(f"A 模块数 {len(d['modules'])} >6，考虑合并")
    for s in d["slides"]:
        miss = [k for k, v in (("所属", s["has_module"]), ("主证据", s["has_form"]),
                               ("承接", s["has_link"])) if not v]
        if miss:
            issues.append(f"A S{s['n']} 缺字段：{'/'.join(miss)}")
        if not s.get("func"):
            warns.append(f"A S{s['n']} 未标「功能」（论证/相关性/防御）——删除测试的适用范围不明")
        elif not any(f in s["func"] for f in FUNCS):
            warns.append(f"A S{s['n']} 功能「{s['func']}」不在三类内")
    if d["killed"] == 0:
        issues.append("A 无淘汰记录（至少 1 条被否的候选主张）")
    if not d["gaps"]:
        warns.append("A 缺口清单为空或未填（允许写「无」）")

    # B 可反证
    th = h.get("thesis", "")
    if th:
        if len(th) > 60:
            warns.append(f"B thesis {len(th)} 字，偏长（建议 ≤40）")
        for w in ("和", "及", "与"):
            if w in th:
                warns.append(f"B thesis 含「{w}」，检查是否连接两个主张")
                break
        for v in VAGUE:
            if v in th:
                issues.append(f"B thesis 含模糊词「{v}」——不可反证的表述")
        if not re.search(r"无法反证性|可反证性|反例", d["checks_raw"] + str(d)):
            warns.append("B 未写「反例」（什么情况下本主张不成立）")

    # C 标题串联
    if h.get("pages") and h["pages"].isdigit() and d["slides"]:
        if abs(int(h["pages"]) - len(d["slides"])) > 0:
            warns.append(f"C 头部 pages={h['pages']} 与实际 claim 数 {len(d['slides'])} 不一致")
    claims = [s["claim"] for s in d["slides"]]
    if len(claims) != len(set(claims)):
        issues.append("C 存在完全重复的 claim")
    for i, c in enumerate(claims):
        if len(c) < 6:
            issues.append(f"C S{d['slides'][i]['n']} claim 过短，可能不是判断句")

    # C2 标题量化（社区判据：跌 12% 强于明显下滑）
    if claims:
        no_num = [d["slides"][i]["n"] for i, c in enumerate(claims)
                  if not re.search(r"\d", c)]
        if len(no_num) == len(claims):
            warns.append(f"C2 全部 {len(claims)} 个标题不带数字 —— 标题里能否带一个可被质疑的数字？"
                         f"带不出说明这页没证据，只有态度")
        elif len(no_num) > len(claims) * 0.6:
            warns.append("C2 %d/%d 个标题不带数字，建议至少半数带量化"
                         % (len(no_num), len(claims)))

    # D 断裂：相邻 claim 高相似 → 同一件事
    for i in range(len(claims) - 1):
        s = sim(claims[i], claims[i + 1])
        if s > 0.55:
            issues.append(f"D S{d['slides'][i]['n']} 与 S{d['slides'][i+1]['n']} 相似度 {s:.2f}，"
                          f"疑似同一件事 → 合并")

    # E 块序：[出] 与下一 [进] 是否接得上
    #    若下一块 [进] 已显式写「承接 M<n>」，视为作者已声明承接，不再按字面重合报警
    for i in range(len(d["modules"]) - 1):
        out_i = d["modules"][i].get("out") or ""
        in_j = d["modules"][i + 1].get("in") or ""
        if re.search(r"承接\s*M\d+", in_j):
            continue
        if out_i and in_j and sim(out_i, in_j) < 0.12:
            warns.append(f"E M{d['modules'][i]['n']} 的[出] 与 M{d['modules'][i+1]['n']} 的[进] "
                         f"字面重合 {sim(out_i, in_j):.2f} 且未写「承接 Mn」 —— 确认是否跳步")

    # F 冗余（删除测试是否执行）
    if d["pages_2nd"] is None:
        warns.append("F 未记录「二稿页数 → 三稿页数」，删除测试可能未执行")
    elif d["pages_3rd"] is not None and d["pages_3rd"] > d["pages_2nd"]:
        issues.append("F 三稿页数多于二稿 —— 删除测试未生效")
    elif d["pages_3rd"] is not None and d["pages_2nd"] > 4 and d["pages_3rd"] == d["pages_2nd"]:
        warns.append("F 三稿与二稿页数相同 —— 三稿通常应少 20–30%，确认删减测试是否认真做")

    return issues, warns


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("draft")
    ap.add_argument("--json", default="")
    a = ap.parse_args()

    if not os.path.exists(a.draft):
        print("文件不存在：%s" % a.draft)
        sys.exit(2)
    text = open(a.draft, encoding="utf-8", errors="ignore").read()
    d = parse(text)
    if not d["modules"] and not d["slides"]:
        print("× 解析不到模块或页面。请对照 references/draft-template.md 的格式。")
        sys.exit(2)

    issues, warns = audit(d)

    print("=" * 84)
    print("叙事草稿审计  %s" % os.path.basename(a.draft))
    print("模块 %d ｜ 页面 claim %d ｜ 淘汰候选 %d ｜ 缺口 %d"
          % (len(d["modules"]), len(d["slides"]), d["killed"], len(d["gaps"])))
    print("=" * 84)

    print("\n模块递进链")
    for m in d["modules"]:
        print("  M%d %s" % (m["n"], m["name"]))
        print("     进：%s" % (m.get("in") or "(缺)"))
        print("     出：%s" % (m.get("out") or "(缺)"))

    if d["slides"]:
        print("\n标题串联（只读这些句子的论证）")
        for s in d["slides"]:
            print("  S%-2d %s" % (s["n"], s["claim"]))

    print("\n" + "-" * 84)
    if issues:
        print("硬性问题 %d 条" % len(issues))
        for i in issues:
            print("  ✗ " + i)
    else:
        print("硬性问题：0")

    if warns:
        print("\n需人工确认 %d 条" % len(warns))
        for w in warns:
            print("  ! " + w)

    if not issues:
        print("\n结论：结构达标，可进排版。五道验收中的删除/块序仍需人工确认。")
    else:
        print("\n结论：先修硬性问题，不要进排版。")

    if a.json:
        json.dump({"head": d["head"], "modules": d["modules"],
                   "slides": [{"n": s["n"], "claim": s["claim"]} for s in d["slides"]],
                   "issues": issues, "warns": warns},
                  open(a.json, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print("\nJSON → %s" % a.json)

    sys.exit(1 if issues else 0)


if __name__ == "__main__":
    main()
