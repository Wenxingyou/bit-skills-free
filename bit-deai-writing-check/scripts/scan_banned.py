#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""去 AI 味词表扫描。

用法:
    python scan_banned.py <文件路径> [<文件路径> ...] [--extra 词表.txt] [--json] [--no-stale-check]

说明:
    只覆盖词表，外加第 0 条里可机械识别的短语（执行流水、元评论、
    营销腔、全称断言、空洞过渡）、L 大声密谋层的内部工序词、
    以及 M 压缩层（名词化空动词、空转句、冗余修饰、介词串），
    外加 STE 式结构检查三条：单句 >50 字、一句 >5 个动作动词、
    同一动作同义词轮换（借 ASD-STE100 的机械化验收思路，2026-10-03），
    以及第 0.5 条「可回译标准英语」的军事化与咨询比喻警报词（2026-12-30）。
    句式层 / 结构层 / 语气层 / L 层的语义判断扫不出来，
    需读文本人工判断，见 ../references/checklist.md。
    词表快照 2026-09-15，抄自 ~/.workbuddy/MEMORY.md 措辞偏好节。
"""

import argparse
import json
import os
import re
import sys
from datetime import datetime

if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8")

SNAPSHOT_DATE = "2026-12-30"
AUTHORITY_FILE = os.environ.get("WRITING_AUTHORITY_FILE") or os.path.expanduser("~/.workbuddy/memory/on-demand/writing.md")

# 类别 -> 词表。子串匹配，命中后输出该行上下文供人工判断。
WORD_BANKS = {
    "第0条-执行流水": [
        "先查", "先确认", "再确认", "再看一下", "让我看看", "我查一下",
        "查一下", "搜一下", "关键约束找到了", "找到了", "先搜索",
        "两个关键点", "接下来我", "我先来",
    ],
    "第0条-元评论": [
        "真正的差异", "这才是关键", "这才是", "容易被忽略", "容易忽略",
        "很多人不知道", "你未必", "未必注意到", "值得注意的是",
        # 第三种形态：替读者标记重点（2026-09-01 游博指出「最值得记的地方」）
        "最值得记", "最值得注意", "最值得关注", "重点在于", "关键点在于",
        "只需要记住", "值得记住", "记住一点", "划重点",
    ],
    "第0条-姿态性声明": [
        "从没被隐藏", "从没有被隐藏", "从来没有隐藏", "从未隐瞒",
        "我从来没说过", "必须澄清", "需要澄清的是", "这一点要说清楚",
    ],
    "第0条-强调词叠加": [
        "唯一真正", "真正的核心", "本质上", "从根本上", "确切地说",
        "严格意义上", "真正意义上的", "最核心的是",
    ],
    "第0条-戏剧化搭配": [
        "拖进", "卷入", "推到风口", "陷入被动", "蒙上阴影", "被裹挟",
        "推上", "拉入", "拽进",
    ],
    "第0条-营销腔": [
        "一次买断", "闭眼入", "入手不亏", "早买早享受", "真香", "封神",
        "天花板",
    ],
    "第0条-全称断言": [
        "没短板", "无短板", "没有短板", "最容易", "唯一的", "唯一做到",
        "绝对没有", "完全没有",
    ],
    "第0条-空洞过渡": [
        "很全了", "信息量不小", "可见一斑", "可想而知", "说到这里",
    ],
    "L大声密谋-内部工序词": [
        "口径必须", "口径提示", "口径边界", "口径问题", "三层口径",
        "尽调关键项", "A级尽调", "A 级尽调", "尽调瑕疵", "尽调待核实",
        "公司自述", "BP 自述", "企业自述", "自述材料",
        "底稿", "内部参考", "IC 参考", "内部讨论", "内部口径",
        "埋伏", "预埋", "埋线", "伏笔", "锚点", "升主线", "断点",
    ],
    "L大声密谋-指令读者": [
        "必须跟踪", "请注意", "请留意", "重点关注", "需要重点",
        "需要持续跟踪", "值得注意的一点", "尤其注意",
    ],
    "L大声密谋-内部索引自指": [
        "在第 E", "在第 D", "在第 C", "在第 F", "页会展开", "页会说明",
        "详见第", "见 P", "另见第", "前文已述", "后文会", "下一节会",
        "本报告", "本文", "我们将", "我们需要",
    ],
    "L大声密谋-内部评估口吻": [
        "需要外部验证", "需要诚实", "需如实说明", "如实说明",
        "保守处理", "保守估计", "暂不展开", "不展开讨论", "存疑",
        "待补充", "待验证项", "待核实事项",
    ],
    # M 压缩层（2026-09-15 新增）：字数膨胀主因是把动词变成名词。
    # 这一层处理"能不能更短"，不造新词。判定：删掉这句，读者少知道什么？
    "M压缩-名词化空动词": [
        "进行了", "进行分析", "进行对比", "进行评估", "进行讨论", "进行研究",
        "做出判断", "做出决定", "做出选择", "做出结论",
        "实现了", "实现提升", "实现增长", "实现优化",
        "呈现出", "呈现增长", "呈现下降", "呈现出一种",
        "起到了", "起到作用", "起到的作用", "具有一定的",
        "对于……而言", "在……方面", "在……层面", "关于……的……",
        "进行优化", "进行完善", "进行梳理", "进行总结", "进行阐述",
        "作出回应", "给予支持", "加以考虑", "予以确认",
    ],
    "M压缩-空转句": [
        "值得注意的是", "需要指出的是", "需要说明的是", "应该说",
        "事实上", "总的来说", "总体来说", "总而言之", "概括而言",
        "就目前而言", "从某种意义上", "在一定程度上",
        "我在此希望说明的是", "下面我从", "下面将从", "接下来将从",
        "正如我们所见", "可见", "由此可见",
    ],
    "M压缩-冗余修饰对": [
        "基本的底层", "重要的关键", "主要的核心", "关键的要素",
        "最终的结论", "最后的结局", "提前预判", "预先预测",
        "互相合作", "共同协作", "目前的现状", "过去的经历",
        "大幅度地", "非常快地", "极其重要地", "充分地考虑",
    ],
    "M压缩-介词串提示": [
        "的……的……的", "的销售的", "的情况的", "的问题的",
        "方面的情况", "层面的问题", "角度的分析",
    ],
    "铁律单字": [
        "抓手", "总盘", "正面打", "不押单边", "认账", "认成",
        "最硬的", "不硬折", "硬连接", "硬伤",
    ],
    "A玄乎抽象": [
        "赋能", "颗粒度", "底层逻辑", "顶层设计", "闭环", "拉通", "对齐",
        "沉淀", "洞察", "洞见", "破局", "范式", "撬动", "发力点", "突破口",
        "乘法效应", "飞轮", "护城河", "弯道超车", "组合拳", "一盘棋",
        "定盘星", "压舱石", "施工图",
    ],
    "B浮夸断言": [
        "毫无疑问", "显而易见", "毋庸置疑", "至关重要", "匪夷所思",
        "令人惊艳", "颠覆性", "革命性", "划时代", "史无前例", "有目共睹",
        "众所周知", "值得深思", "发人深省", "引人深思",
    ],
    "C起头腔": [
        "值得注意的是", "值得关注的是", "值得一提的是", "不难发现",
        "可以看到", "正如我们所见", "进一步而言", "it's worth noting",
        "It's worth noting",
    ],
    "D散文腔": ["此外", "再者", "与此同时", "综上", "然而"],
    "E堆砌褒义": [
        "完美契合", "高度吻合", "无缝对接", "卓越", "优异", "亮眼",
    ],
    "F结构套话": [
        "接下来让我们", "下面我们将", "综上所述，我们认为",
        "三个维度展开",
    ],
    "G英文高发": [
        "delve", "tapestry", "leverage", "robust", "seamless",
        "comprehensive", "utilize", "facilitate", "foster", "harness",
        "navigate", "underscore", "crucial", "pivotal", "intricate",
        "multifaceted", "paradigm", "landscape", "realm", "moreover",
        "furthermore", "game-changer", "cutting-edge", "groundbreaking",
        "In today's fast-paced world", "It's important to note that",
        "In conclusion", "dive into", "At the forefront of",
        "Feel free to reach out",
    ],
    "大厂黑话": [
        "对焦", "透传", "打透", "咬合", "心智占领", "倒逼", "引爆点",
        "点线面", "串联", "价值转化", "第二曲线", "资源倾斜", "复用打法",
        "中台", "漏斗", "壁垒", "打法", "追热点", "公域", "私域",
        "遥遥领先",
    ],
    "负面转正造词": [
        "人员优化", "结构调整", "组织升级", "弹性奋斗制", "薪酬包重构",
    ],
    "禁用收尾": [
        "细想便知", "无需多言", "一目了然", "不必赘述", "懂的都懂",
        "说来话长", "值得玩味", "此处不展开", "原因前面讲过", "点到为止",
    ],
    "缩略动词短语": [
        "上会", "过会", "入池", "走流程", "收口", "挂上去", "进规则",
    ],
    "命令式收尾": [
        "你定", "随你", "看你的", "你自己判断", "your call", "up to you",
    ],
    # 2026-12-24 补：11-30 已在 youbo-writing-style 明禁、但此前漏收进词表的词
    # （当时跑脚本 0 命中属「规则在、词表漏收」造成的假干净）。跑通/封顶在 SOFT_HITS 标 [?]。
    "规范词漏收补录": [
        "三件套", "一源两分支", "家底", "厚一层",
        "读得动", "读不动", "读得太狠",
        "跑通", "封顶",
    ],
    # 2026-12-24 TCR deck 行文实证（游博指令：「不认，改成不识别」「改成结合」
    # 「买替代投也是一个常见口语误用」「这页和其它页中相似情况都做修改」）
    "口语误用-买替代投": [
        "买平台", "买管线", "买能力", "买发现端", "买资产",
    ],
    "口语误用-比喻动词": [
        "肽躺", "躺在两螺旋", "躺不进", "扫描头", "展示牌", "油门端", "车里",
        "现抓", "给不了药", "杀得动", "杀不动", "杀得全", "打不动",
        "靠得上", "抓得牢", "笔小轮密", "人还在", "补人", "没用",
    ],
    "口语误用-商业与比喻词": [
        "卖点", "软肋", "想象空间", "故事已经不好融",
        "锁死", "痛点", "赌注",
    ],
    "成品残留工序自证": [
        "不在本页重复", "格内页码已按", "逐格核对", "逐项核对",
        "已落实的正文修订", "本轮回源", "本轮修订",
    ],
    # 2026-12-30 第 0.5 条「可回译标准英语」（庞震博士意见，游博转述确立）：
    # 军事化与咨询比喻 + 本次安赛隆 BP 实证的口语化商业叙述。
    # 判据：回译后需向英文读者解释隐喻的，一律退回重写；见 SKILL.md 第 0.5 条。
    "可回译-军事与咨询比喻": [
        "这场仗", "这一仗", "打的是", "医生心智", "用户心智",
        "消费者心智", "客户心智", "抢占心智", "心智战",
        "抓手", "打通", "赋能", "闭环",
        "销售底子", "现有底子", "往前推", "不打折",
        "两头不落", "硬换疗效", "守住安全窗",
    ],
}

# 命中词出现在这些技术搭配里时标 [?]，提示人工确认而非直接判违规
TECH_CONTEXT = [
    "序列对齐", "结构对齐", "内存对齐", "对齐方式", "对齐误差",
    "字节对齐", "对齐到", "数据对齐",
    "漏斗图", "转化漏斗", "销售漏斗",
    "拆机", "拆卸", "拆封", "拆借", "拆股", "拆弹",
    "唯一索引", "唯一约束", "唯一标识", "唯一解", "唯一ID", "唯一id",
    "硬件", "硬盘", "硬编码", "硬化", "硬性", "硬度", "硬拷贝",
]

# 强调用法与违规用法都常见的词，命中时标 [?] 提示人工确认，不直接判违规
SOFT_HITS = {
    "唯一的", "完全没有", "绝对没有", "找到了", "我先来",
    "查一下", "搜一下", "再看一下",
    "真正", "本质上", "说到底", "从来不", "覆盖范围",
    "范围内", "框架下", "的层面上", "维度上", "范畴",
    # 2026-12-24：跨语境词标 [?] 人工按场景判，不硬判违规
    "跑通", "封顶",
    "买平台", "买管线", "买能力", "买发现端", "买资产",  # 投资改「投」，商业 BD 改「引进/获取」
    "人还在", "补人", "没用",  # 指 T 细胞误写成「人」→补具体名词；「没使用」误写成「没用」→改「未使用」
    "锁死", "痛点", "赌注", "想象空间", "逐项核对",
    "读不出", "读得出", "读得到", "读不到",  # 仪器读不出信号等少数语境可保留，须人工判
}

# 需正则的条目：单字或易误伤。pattern -> 类别
REGEX_RULES = [
    (r"拆(解|分|开)?", "铁律单字"),
    # 「硬」是万能程度副词，穷举搭配挡不住新造的（硬凑/硬省/硬判），按单字扫，
    # 技术固定词（硬件/硬盘/硬编码…）走 TECH_CONTEXT 标 [?]
    (r"硬(?![件盘化性度拷])", "铁律单字-硬"),
    (r"不\s*是.{1,30}?，?\s*而\s*是", "对称否定"),
    (r"随着.{2,12}的(发展|不断|快速).{0,6}，", "开头模板句"),
    (r"在当今.{2,12}背景", "开头模板句"),
    (r"while some .{0,40}others ", "假平衡"),
    # 模糊指代：往前推两层还定位不到就换成实指名词（2026-09-01 游博指出「那个判断」）
    (r"[那这](个)?(判断|结论|观点|说法|问题|逻辑|框架|范围)", "模糊指代"),
    (r"上述(判断|结论|观点|说法|问题)", "模糊指代"),
    (r"该(判断|结论|观点|说法)", "模糊指代"),
    # 抽象容器隐喻：把动作塞进一个假想空间，读起来绕，实则空。
    # 只抓带抽象领属的固定搭配，不抓 '在平均水平范围内' 这类量化比较——
    # 后者是正常表述，宽正则会误伤。
    (r"覆盖的范围", "抽象容器"),
    (r"的范畴内?", "抽象容器"),
    (r"的层面上", "抽象容器"),
    (r"的维度上", "抽象容器"),
    (r"的框架下", "抽象容器"),
    (r"的话语体系", "抽象容器"),
    # 2026-12-24 口语单字「认」：只抓表示识别/结合的「认」，避开 不认可/不认识/不认账/确认/公认/自认/指认/认识
    (r"不认(?!可|识|账|错)", "口语误用-认"),
    (r"(?<![确承公指自])认(?=(?:\s*(?:自身|HLA|MHC|pHLA|pMHC|TAA|CD3|肽|抗原|肿瘤|突变|序列|等位|亚型)))", "口语误用-认"),
    (r"认(?:得|不)(?:出|到)", "口语误用-认"),
    # 2026-12-24 「读」识别拟人变体（避开 读数/读出/估读/判读/精读/阅读）
    (r"识别区读不出|识别区读得出|识别区读(?:的|这一)|读(?:得准|疗效|pHLA|pMHC|残基|序列)|(?:TCR|扫描头)\s*读(?!数|出)|识别区\s*读(?!数|出|不|得)", "识别拟人-读变体"),
    # 「双通/单通」裸缩略（排除「双通路/单通路」）
    (r"双通(?!路)|单通(?!路)", "规范词漏收补录"),
    # 口语动词：HLA 举肽、拉/抓 T 细胞、未使用误写「没用 Mel」
    (r"举到(?:细胞)?表面|举起来才|举出的\s*(?:pHLA|肽)", "口语误用-比喻动词"),
    (r"把\s*T\s*细胞拉到|拉\s*T\s*细胞|拉\s*CD3|抓\s*T\s*细胞|抓\s*CD3", "口语误用-比喻动词"),
    (r"没用\s*(?:Mel|[A-Z]{2,}\d+)", "口语误用-比喻动词"),
    # 第 0.5 条可回译标准英语：覆盖词表抓不到的可变搭配
    (r"打的是.{0,12}(?:心智|认知|注意力)|(?:占领|抢占|争夺).{0,4}心智", "可回译-军事与咨询比喻"),
]


# --- STE 式结构检查（2026-10-03 新增，借 ASD-STE100 的机械化验收思路）---
# 只查"数得出来"的三类结构：单句超长 / 一句多动作 / 同义轮换。
# 端水、信息零增量等语义层仍以第 0 条人工判断为准，脚本不碰。
SENT_CAP = 50                # 单句字数上限（去空白计数）
ACTION_VERB_CAP = 5          # 一句内动作动词数上限
SENT_SPLIT = re.compile(r"[。！？；!?;…]")
CODE_FENCE = re.compile(r"^\s*(```|~~~)")
LIST_MARKER = re.compile(r"^\s*(?:[-*+]|\d+[.)、])\s*")
TABLE_ROW = re.compile(r"^\s*\|")

# 一句多动作的动词探测表（计数用，命中即计 1，跨句累加）
ACTION_VERBS = re.compile(
    r"分析|评估|判断|确认|检查|核查|复核|对比|梳理|总结|归纳|验证|"
    r"测算|推演|追踪|监控|披露|引用|筛选|识别|定位|匹配|"
    r"提升|降低|增加|减少|采用|适用|覆盖"
)

# 同一动作全文只用一个词（STE 一词一义的中文移植）。
# 组内先出现者为基准，后出现者报 [?]：机械分不出"显示A/说明B"是真轮换
# 还是不同对象的正常分工，须人工确认。
SYNONYM_GROUPS_ZH = [
    ("检查", "核查", "复核", "复查"),
    ("确认", "核实", "验证", "证实"),
    ("使用", "利用", "运用", "采用"),
    ("显示", "表明", "说明", "揭示"),
    ("提升", "提高", "增强"),
    ("降低", "减少"),
    ("分析", "剖析", "解读"),
    ("梳理", "整理", "汇总"),
]


def structure_checks(lines):
    """STE 式机械检查：单句超长 / 一句多动作 / 同义轮换。"""
    hits = []
    seen = {}                      # (组号, 词) -> (行号, 列, 该行原文)
    in_fence = False
    for lineno, raw in enumerate(lines, 1):
        if CODE_FENCE.match(raw):
            in_fence = not in_fence
            continue
        if in_fence or TABLE_ROW.match(raw):
            continue
        line = LIST_MARKER.sub("", raw).rstrip("\n")
        for sent in SENT_SPLIT.split(line):
            sent = sent.strip()
            if not sent:
                continue
            length = len(re.sub(r"\s", "", sent))
            if length > SENT_CAP:
                hits.append({
                    "line": lineno, "category": "STE-单句超长",
                    "word": "句长%d字" % length, "suspect": False,
                    "context": sent[:120],
                })
            verbs = ACTION_VERBS.findall(sent)
            if len(verbs) > ACTION_VERB_CAP:
                hits.append({
                    "line": lineno, "category": "STE-一句多动作",
                    "word": "%d个动作动词" % len(verbs), "suspect": True,
                    "context": sent[:120],
                })
        for gi, group in enumerate(SYNONYM_GROUPS_ZH):
            for word in group:
                if (gi, word) in seen:
                    continue
                pos = line.find(word)
                if pos != -1:
                    seen[(gi, word)] = (lineno, pos, raw.rstrip("\n"))
    for gi, group in enumerate(SYNONYM_GROUPS_ZH):
        present = sorted(
            (seen[(gi, w)] + (w,)) for w in group if (gi, w) in seen
        )
        for lineno, _pos, context, word in present[1:]:
            hits.append({
                "line": lineno, "category": "STE-同义轮换",
                "word": word, "suspect": True, "context": context[:120],
            })
    return hits


# N 语法完整层（2026-11-30 新增）：只给疑似缺主谓宾的提示，不判定。
# 中文主谓宾无法机械判定，提示项须人工逐句确认。
GRAMMAR_VERB_HINT = re.compile(r"[\u4e00-\u9fa5]")
GRAMMAR_STRUCTURE = re.compile(
    r"是|有|在|把|让|能|会|可|要|无|未|讲|指|说|做|用|走|杀|读|测|改|拿|靠|选|换|定|建|配|支|造|"
    r"跑通|完成|进行|使用|覆盖|识别|决定|成为|达到|包括|分析|产生|实现|采用|封闭|开放|清楚|明确|"
    r"集中|分散|成立|分布|结合|激活|抑制|存在|属于|来自|基于|根据|通过|导致|引起|"
    r"给药|上市|获批|进入|退出|提升|降低|增加|减少|提供|支持|证明|显示|表明|报告|发现"
)
GRAMMAR_NUM_NOMINAL = re.compile(
    r"[\u4e00-\u9fa5]{2,10}\s*\d+(?:\.\d+)?\s*(?:个|条|家|例|项|款|种|位)(?=[\s，,。；;、])"
)


def grammar_checks(lines):
    """三类高置信缺成分句式，全部按 [?] 输出：编号句缺谓语 / 数字句缺谓语 / 短句缺谓语。"""
    hits = []
    in_fence = False
    for lineno, raw in enumerate(lines, 1):
        if CODE_FENCE.match(raw):
            in_fence = not in_fence
            continue
        if in_fence or TABLE_ROW.match(raw):
            continue
        line = LIST_MARKER.sub("", raw).rstrip("\n")

        # 规则一：编号句（一，…。）后面跟名词短语而无动词
        for m in re.finditer(r"[一二三四五]，([^。；！？\n]{2,45})(?=[。；])", line):
            seg = m.group(1)
            if not GRAMMAR_STRUCTURE.search(seg[:18]):
                hits.append({
                    "line": lineno, "category": "N-编号句缺谓语",
                    "word": seg[:24], "suspect": True,
                    "context": line[:120],
                })

        # 规则二：名词紧跟数字量词，全句无"有/达/为"等结构词
        for m in GRAMMAR_NUM_NOMINAL.finditer(line):
            head = line[max(0, m.start() - 14):m.start()]
            if re.search(r"有|达|为|约|共|是|占|截至|在|到|从|自|截至", head):
                continue
            if re.search(r"有|达|为|约|共|是|占|超", line):
                continue
            hits.append({
                "line": lineno, "category": "N-数字句缺谓语",
                "word": m.group(0).strip(), "suspect": True,
                "context": line[:120],
            })

        # 规则三：极短纯名词短语以句号/分号收尾，句内无谓词、无标点
        for m in re.finditer(
            r"(?:^|[。；])([\u4e00-\u9fa5][^。；！？\n，,、：:]{1,11})[。；]", line
        ):
            body = m.group(1).strip()
            if len(body) < 2 or not GRAMMAR_VERB_HINT.match(body):
                continue
            if not GRAMMAR_STRUCTURE.search(body):
                hits.append({
                    "line": lineno, "category": "N-短句缺谓语",
                    "word": body, "suspect": True,
                    "context": line[:120],
                })
    return hits


def load_extra(path):
    """额外词表：一行一词，可写 '词,类别'。"""
    out = {}
    with open(path, "r", encoding="utf-8", errors="ignore") as fh:
        for line in fh:
            line = line.strip()
            if not line or line.startswith("#"):
                continue
            if "," in line:
                word, cat = line.split(",", 1)
            else:
                word, cat = line, "自定义"
            out.setdefault(cat.strip(), []).append(word.strip())
    return out


def is_tech_context(word, line, pos=None):
    """命中词落在某个技术搭配的字符区间内才算疑似误报。

    两个坑，都踩过：
    1. 按整行判断会把同行其他命中一起标 [?]，必须按词判断。
    2. 按子串判断（word in tech）兜不住前缀型误伤——命中词「唯一的」
       并不是「唯一索引」的子串，但位置上被它覆盖。所以按字符区间判重叠。
    """
    if pos is None:
        return any(word in tech and tech in line for tech in TECH_CONTEXT)
    for tech in TECH_CONTEXT:
        start = line.find(tech)
        while start != -1:
            if pos < start + len(tech) and start < pos + len(word):
                return True
            start = line.find(tech, start + 1)
    return False


def scan_file(path, banks, grammar=False):
    hits = []
    try:
        with open(path, "r", encoding="utf-8", errors="ignore") as fh:
            lines = fh.readlines()
    except OSError as exc:
        return [{"error": str(exc)}]

    for lineno, line in enumerate(lines, 1):
        for cat, words in banks.items():
            for word in words:
                if not word:
                    continue
                for m in re.finditer(re.escape(word), line):
                    hits.append({
                        "line": lineno,
                        "category": cat,
                        "word": word,
                        "suspect": (
                            is_tech_context(word, line, m.start())
                            or word in SOFT_HITS
                        ),
                        "context": line.rstrip("\n")[:120],
                    })
        for pattern, cat in REGEX_RULES:
            for match in re.finditer(pattern, line, flags=re.IGNORECASE):
                suspect = (
                    is_tech_context(match.group(0), line, match.start())
                    or match.group(0) in SOFT_HITS
                )
                hits.append({
                    "line": lineno,
                    "category": cat,
                    "word": match.group(0),
                    "suspect": suspect,
                    "context": line.rstrip("\n")[:120],
                })
    hits.extend(structure_checks(lines))
    if grammar:
        hits.extend(grammar_checks(lines))
    return dedupe(hits)


def dedupe(hits):
    """同类别、同一行内被更长命中词包含的短词去掉，例：'综上' 与 '综上所述' 只留后者。

    必须限定同类别：'那个判断'[模糊指代] 是 '在那个判断覆盖的范围内'[抽象容器]
    的子串，跨类别去重会把前者吞掉，而两者是不同病灶，都要报。
    """
    kept = []
    for hit in hits:
        redundant = any(
            other is not hit
            and other["line"] == hit["line"]
            and other["category"] == hit["category"]
            and hit["word"] in other["word"]
            and hit["word"] != other["word"]
            for other in hits
        )
        if not redundant:
            kept.append(hit)
    return kept


def check_stale():
    """权威源更新过就提示核对词表。"""
    try:
        mtime = datetime.fromtimestamp(os.path.getmtime(AUTHORITY_FILE)).date()
    except OSError:
        return None
    snapshot = datetime.strptime(SNAPSHOT_DATE, "%Y-%m-%d").date()
    if mtime > snapshot:
        return (
            "MEMORY.md 已于 %s 更新，晚于本词表快照 %s，请核对词表是否需要同步"
            % (mtime.strftime("%Y-%m-%d"), SNAPSHOT_DATE)
        )
    return None


def main():
    parser = argparse.ArgumentParser(
        description="扫文本里的 AI 味 / 大厂黑话禁用词"
    )
    parser.add_argument("files", nargs="+", help="待检查的文件路径")
    parser.add_argument("--extra", help="额外词表文件，一行一词或 '词,类别'")
    parser.add_argument("--json", action="store_true", help="输出 JSON")
    parser.add_argument(
        "--grammar", action="store_true",
        help="附加 N 语法完整层提示（疑似缺主谓宾，全部按疑似输出）",
    )
    parser.add_argument(
        "--no-stale-check", action="store_true", help="跳过权威源时效检查"
    )
    args = parser.parse_args()

    banks = {cat: list(words) for cat, words in WORD_BANKS.items()}
    if args.extra:
        for cat, words in load_extra(args.extra).items():
            banks.setdefault(cat, []).extend(words)

    result = {"files": [], "total": 0}
    for path in args.files:
        hits = scan_file(path, banks, grammar=args.grammar)
        result["files"].append({"path": path, "hits": hits})
        result["total"] += len([h for h in hits if "error" not in h])

    stale_msg = None if args.no_stale_check else check_stale()

    if args.json:
        payload = dict(result)
        if stale_msg:
            payload["staleWarning"] = stale_msg
        print(json.dumps(payload, ensure_ascii=False, indent=2))
        return

    if stale_msg:
        print("[提示] %s\n" % stale_msg)

    for entry in result["files"]:
        print("=== %s ===" % entry["path"])
        if not entry["hits"]:
            print("  未命中\n")
            continue
        for hit in entry["hits"]:
            if "error" in hit:
                print("  读取失败: %s\n" % hit["error"])
                continue
            flag = "[?]" if hit.get("suspect") else "   "
            print(
                "  L%-5d %s[%s] %s\n            %s"
                % (
                    hit["line"], flag, hit["category"],
                    hit["word"], hit["context"],
                )
            )
        print("")
    print("共 %d 处命中（含误报，需结合上下文判断）" % result["total"])


if __name__ == "__main__":
    main()
