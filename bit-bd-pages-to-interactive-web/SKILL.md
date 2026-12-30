---
slug: bit-bd-pages-to-interactive-web
version: 1.0.0
displayName: BIT · 文档转互动网页
summary: 把 PDF/文档/图片转成可互动的单页网页，支持点击展开与图表缩放。
license: MIT
description: "把 PDF/文档/图片转成可互动的单页网页，支持点击展开与图表缩放。"
name: bit-bd-pages-to-interactive-web
author: BIT Skills
---
# BD Pages → 交互式学习网页



## 快速开始（拿到就能生成网页）

**前置**：Python 3。把内容整理成 `pages_data.json`（结构见下文"数据结构"一节）。按本文"生成器结构"写 `gen.py`，然后：

```bash
python gen.py            # 读 pages_data.json → 输出单文件 index.html
```

**典型场景**：一份 BD/培训/汇报材料要做成可双击打开、带翻页导航的单文件网页 → 本技能；要离线发给别人看 → 单文件 HTML 双击即开。

**懒人路径**：只改 `pages_data.json` 里的文字（每页 label/action_title/so_what/body），生成器的样式和交互部分不用动。

```yaml
agent_created: true
examples_zh:
- "把这份 41 页 PPT 的要点转成一个可以翻页学习的交互式网页"
- "帮我做一个带自测题和闪卡复习的学习网页，数据用这份大纲"
- "把这份培训材料做成单文件 HTML，支持书签和进度追踪"
examples_en:
- "Turn these slides into an interactive learning web page with quizzes and flashcards"
- "Make a single-file HTML study guide with bookmarks and progress tracking from this outline"
author: "Cozycreator"
examples_zh:
- "把这 41 页 PPT 的要点转成一个可以翻页学习的交互式网页"
- "帮我做一个带自测题和闪卡复习的学习网页，数据用这份大纲"
- "把这份培训材料做成单文件 HTML，支持书签和进度追踪"
examples_en:
- "Turn these slides into an interactive learning web page with quizzes and flashcards"
- "Make a single-file HTML study guide with bookmarks and progress tracking from this outline"
author: "Cozycreator"
version: 1.1.1
language: zh-CN / en
```

## 触发场景

当用户已经把一份 BD / 培训 / 汇报材料整理成 `pages_data.json`（每页含 `label`、`action_title`、`so_what`、`body` 等字段，且 `body` 是标准 HTML 片段），并希望把它变成一个**单文件、可双击打开**的交互式学习网页时，使用本 Skill。

典型入口：
- "做成一个可以互动的学习用的网页"
- "把这 41 页 PPT 转成在线学习材料"
- "我想复习这些要点，能加自测题和闪卡吗？"

## 输出目标

生成一个独立的 HTML 文件：

- **无需服务器**，双击即用（数据内联，无 CORS）。
- **麦肯锡咨询风**：深蓝主色 `#003A70`、金色点缀 `#C9A227`、SO WHAT 深蓝底条。
- **学习功能**：侧边目录分组、翻页（键盘/按钮）、进度追踪、书签、每页笔记、全文搜索、闪卡复习、知识自测。
- **URL 深链**：`#p5` 直接跳到第 5 页，`#flash` 进入闪卡，`#quiz` 进入自测。

## 验证清单

- [ ] 生成器运行成功，输出 HTML 字节数正常。
- [ ] `node --check` 对提取的 `<script>` 内容 PASS。
- [ ] 目录映射无越界，30 个 toc 项均指向有效页。
- [ ] Edge / Chrome headless 截图：cover、表格页、metric/bar 页、four-col 页、flash、quiz 均正常。
- [ ] 键盘 `← →` 翻页可用。
- [ ] 书签/笔记刷新后仍能恢复。
- [ ] `#p5` / `#flash` / `#quiz` 深链生效。

## 常见问题

**Q：body 里有未闭合的 `</div>` 或残缺标签，会不会破坏渲染？**  
A：浏览器容错渲染时会忽略孤立标签；直接把 `body` 作为 `innerHTML` 放入容器即可。若希望更干净，可用 `DOMParser` 包一层后取 innerHTML。

**Q：目录页被当作闪卡第一张怎么办？**  
A：闪卡列表用 `DATA.slice(1).map((d,i)=>i+2)`，即从 `DATA[1]`（学习网页页 2）开始。

**Q：想在封面之后直接进入正文而非目录？**  
A：学习网页页 1 是 `DATA[0]` 目录，页 2 起是正文。保持原结构即可；目录本身也可作为一页浏览。

## 可扩展方向

- 接入后端统计学习时长、正确率。
- 用 IndexedDB 存储大量多媒体。
- 增加语音朗读 / TTS。
- 导出 PDF / PPT（可结合 `pptx-generator` skill）。

> **免费版说明**：本包含基础能力。PRO 版另解锁 5 个专属章节（服务端交付）。免费版：`bit-bd-pages-to-interactive-web`。
