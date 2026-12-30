---
slug: bit-deck-narration-pipeline
version: 1.0.0
displayName: BIT · PPT逐页口播稿
summary: 为 PPT 逐页写可直接照念的口播稿，含生成流程与交付前检查。
license: MIT
description: "为 PPT 逐页写可直接照念的口播稿，含生成流程与交付前检查。"
name: bit-deck-narration-pipeline
author: BIT Skills
---
# 逐页讲稿管道



## 快速开始（拿到就能做逐页讲稿）

**前置**：Python 3 + python-pptx。

```bash
python scripts/init_pipeline.py --deck 你的deck.pptx    # 初始化管道
# 按生成的模板逐页写讲稿 → 同步到 PPT 演讲者备注 → 核对逐字一致
```

**典型场景**：PPT 做完后要写逐页讲稿/解说词，或改了页面要同步备注、核对"备注与 HTML 逐字一致"。成规模（≥5 页）用本管道，两三页手工补即可。

## 何时用

- 改讲稿文字，需要同步到 PPT 备注与解说词 HTML
- 删页、加页、调页序后，讲稿条数要与页数重新对齐
- 核对「PPT 备注」与「解说词 HTML」是否逐字一致
- 在既有 deck 上新建一页表格，需要量文字宽度、验证不溢出

**不适用**：新建整份 deck（走 `ppt-toolkit`）；只改页面正文不动讲稿（直接改 pptx 即可）。

## 一、新项目第一次：一条命令铺开

```bash
python scripts/init_pipeline.py \
  --pptx <deck 绝对路径> [--dir <工作目录>]
```

会在工作目录（默认与 pptx 同目录）生成五个文件，页数自动对齐，`_narr_data.py` 用 PPT 现有备注预填：

| 文件 | 作用 | 改动频率 |
|---|---|---|
| `_narr_data.py` | 讲稿数据源。`NARR = [{'n': 页号, 't': 标题, 's': 正文}, ...]`，一页一条 | 最高 |
| `_build_notes.py` | 给人名首次出现处补身份，写入 PPT 演讲者备注；附 `self_check` 比对 | 稳定 |
| `_gen_narration_html.py` | 生成单文件离线 HTML | 稳定 |
| `_verify_narration_html.py` | 校验逐字一致、页码连续、无外链 | 稳定 |
| `_people_brief.py` | 人名身份短语表，`BRIEF = {姓名: 一句身份}` | 加人名时改 |

已存在同名文件默认跳过，`--force` 才覆盖。**实测**：在一个 160 页的 deck 上零配置跑通，写备注、生成、校验全过。

## 二、日常改动：四步，顺序不能反

```bash
cd <工作目录>

# 1) 改 _narr_data.py 的 s 字段
# 2) 写备注（含自检）
python _build_notes.py write <deck.pptx>
# 3) 生成 HTML
python _gen_narration_html.py
# 4) 校验
python _verify_narration_html.py
```

`_build_notes.py write` 内置两步：写备注 + 比对 `NARR` 与备注，输出「讲稿与备注不一致页: 无」才算过。

**为什么顺序不能反**：`_gen_narration_html.py` 的正文**取自 PPT 备注**（`NOTES = [s.notes_slide.notes_text_frame.text ...]`），不取自 `NARR`。跳过第 2 步直接生成，HTML 里是上一版内容；而校验比对的是「备注 vs HTML」，两边都是旧的，照样报 PASS。

## 八、交付前检查

- [ ] `python -c "import _narr_data; print(len(_narr_data.NARR))"` 条数等于页数
- [ ] `python _build_notes.py check <pptx>` 输出「无」
- [ ] `python _verify_narration_html.py` 逐字 PASS、无外链
- [ ] PDF 页数等于 PPT 页数
- [ ] 删页后正文与讲稿的页码引用逐条核过（内外部已分流）
- [ ] 重开文件读回，改动仍在
- [ ] 备份文件已生成，后缀写明这次改什么

> **免费版说明**：本包含基础能力。PRO 版另解锁 6 个专属章节（服务端交付）。免费版：`bit-deck-narration-pipeline`。
