# BIT Skills · 免费技能合集

中文 | [English](README.en.md) | [English-only repo](https://github.com/bitbrostudio/bit-skills-en)

14 个可直接安装的 Agent 技能（[SKILL.md](https://www.workbuddy.cn/docs/workbuddy/Overview) 规范），MIT 许可。覆盖 PPT / 报告生产、写作、自绘图与本地环境工具等日常研究工作流。

> 四个核心技能另有英文版（`en/` 目录），见 [English](README.en.md)。
>
> 本仓库全部为免费版。各技能另有 **Pro 版**（独占章节与工具链：动态叙事九图、QA 工具链、五步提取流程、三档判定表等），购买渠道见 [专业版在哪买](#专业版pro在哪买)。

## 技能清单

| 目录 | 技能 | 说明 |
|---|---|---|
| `bit-html-presentation-deck` | 会动的PPT · 视频动效全能装 | 单文件 HTML 网页演示，直接嵌视频、动效、可互动图表 |
| `bit-ppt-storyline-draft` | PPT 叙事草稿 | 排版前先写叙事草稿：主张、论证块、逐页结论句 |
| `bit-ppt-single-page` | 单页PPT内容决策 | 单页内容取舍：数三个数、定论点句、选图型与压缩 |
| `bit-deck-narration-pipeline` | PPT逐页口播稿 | 为 PPT 逐页写可直接照念的口播稿 |
| `bit-chart-craft` | 跨媒介自绘图 | 手绘咨询级图型（足球场 / Mekko / 帕累托 / 桑基等）+ 预设色板 |
| `bit-bd-pages-to-interactive-web` | 文档转互动网页 | PDF / 文档 / 图片转可互动单页网页，点击展开、图表缩放 |
| `bit-long-write-segmented` | 长文分段写作 | 长报告分段写作：模式路由、双模式执行与写入拼接 |
| `bit-personal-writing-style-builder` | 个人行文风格 | 从范本提取个人行文风格，生成可复用技能包 |
| `bit-deai-writing-check` | BIT-滚蛋吧AI味 | 交付前去 AI 味自查：少就是多、回译标准英语、逐层检查 |
| `bit-skill-codify-workflow` | 技能固化工作流 | 把零散反馈固化成可复用的技能规则 |
| `bit-wechat-search-via-browser` | 公众号检索 | 用浏览器检索微信公众号文章 |
| `bit-asd-ste100` | ASD-STE100 合规 | 技术文档合规检测与改写：双模式、核心改写规则与扫描清单 |
| `bit-workspace-cleanup-safe` | 工作区安全清理 | 项目空间安全清理：先盘点再处理，宁可漏删不可误删 |
| `bit-dev-environment-toolkit` | 本地环境工具箱 | 本地推理环境部署与排障工具箱 |

## 安装

把技能目录拷贝到 Agent 的技能目录（如 `~/.workbuddy/skills/`），保持目录内 `SKILL.md` 在顶层即可。Agent 按 SKILL.md 的触发词自动调用。

## 专业版（Pro）在哪买

免费版练手够用；需要独占章节与工具链时，Pro 版在三个平台分发。同一技能在各平台名称一致，价格以平台标价为准。

### SkillHub 技能市场

- [会动的 PPT · Pro](https://skillhub.cn/skills/user_38e1164a/bit-html-presentation-deck-pro) —— 单次调用 0.50 元，在售

  安装提示词（整段复制给 AI）：

  ```text
  请根据 https://skillhub.cn/install/skillhub.md，安装 @user_38e1164a/bit-html-presentation-deck-pro。该技能为按次计费（0.50 元/次），使用时需要支付宝支付能力，请一并安装官方支付技能（npx -y @alipay/agent-payment@latest install）。
  ```

- [跨媒介自绘图 · Pro](https://skillhub.cn/skills/user_38e1164a/bit-chart-craft-pro) —— 单次调用 0.50 元，在售

  安装提示词（整段复制给 AI）：

  ```text
  请根据 https://skillhub.cn/install/skillhub.md，安装 @user_38e1164a/bit-chart-craft-pro。该技能为按次计费（0.50 元/次），使用时需要支付宝支付能力，请一并安装官方支付技能（npx -y @alipay/agent-payment@latest install）。
  ```

- [工作区安全清理 · Pro](https://skillhub.cn/skills/user_38e1164a/bit-workspace-cleanup-safe-pro) —— 单次调用 0.10 元，在售

  安装提示词（整段复制给 AI）：

  ```text
  请根据 https://skillhub.cn/install/skillhub.md，安装 @user_38e1164a/bit-workspace-cleanup-safe-pro。该技能为按次计费（0.10 元/次），使用时需要支付宝支付能力，请一并安装官方支付技能（npx -y @alipay/agent-payment@latest install）。
  ```

- [个人写作风格生成器 · Pro](https://skillhub.cn/skills/user_38e1164a/bit-personal-writing-style-builder-pro) —— 单次调用 0.10 元，在售

  安装提示词（整段复制给 AI）：

  ```text
  请根据 https://skillhub.cn/install/skillhub.md，安装 @user_38e1164a/bit-personal-writing-style-builder-pro。该技能为按次计费（0.10 元/次），使用时需要支付宝支付能力，请一并安装官方支付技能（npx -y @alipay/agent-payment@latest install）。
  ```

**四个一起装**（整段复制给 AI，一次安装全部）：

```text
请根据 https://skillhub.cn/install/skillhub.md，依次安装以下 4 个技能：
1. @user_38e1164a/bit-html-presentation-deck-pro（0.50 元/次）
2. @user_38e1164a/bit-chart-craft-pro（0.50 元/次）
3. @user_38e1164a/bit-workspace-cleanup-safe-pro（0.10 元/次）
4. @user_38e1164a/bit-personal-writing-style-builder-pro（0.10 元/次）
这些技能均为按次计费（2 个 0.50 元/次、2 个 0.10 元/次），使用时需要支付宝支付能力，请一并安装官方支付技能（npx -y @alipay/agent-payment@latest install）。
```

在 SkillHub 搜索「BIT ·」可找到同系列全部技能。

### 支付宝 SkillPay

支付宝扫页尾二维码直接购买，或访问 [SkillPay](https://skillpay.alipay.com/) 搜索商品名。买断制一次付费拿整包；**订阅制含持续更新**——图型库、QA 工具链、模板随版本迭代免费升级，新版本在订阅期内自动生效。也可以把商品「购买指令」复制给 Agent（WorkBuddy / 豆包 / 千问 / Codex / Cursor 等），对话内完成付款与安装。

### WorkBuddy 技能市场

WorkBuddy 客户端左侧「专家 · 技能 · 连接器 → 技能」搜索技能名安装，或用直达链接：

- [个人写作风格生成器 · Pro](https://www.workbuddy.cn/share/asset?shareCode=aoErSEBPvGOxjH0FBr1FMl&sig=-9_mDV267kkiPj06)
- [跨媒介自绘图 · Pro](https://www.workbuddy.cn/share/asset?shareCode=k3w1RKGvxYzMavJQcZaZ7w&sig=NsxhD8j3X3Wk0oMe)
- [会动的 PPT · Pro](https://www.workbuddy.cn/share/asset?shareCode=KwXzK333MIoXER3IePIxt9&sig=Ah0ot2S_REICGYy7)
- [工作区安全清理 · Pro](https://www.workbuddy.cn/share/asset?shareCode=N8nOYOuhOVrhe1jFQeSpmG&sig=RuIj315k3zgr_yYZ)

WorkBuddy 市场上的 Pro 技能同样**含持续更新**，与订阅版权益一致：新能力随版本迭代免费升级。

## 说明

- 所有示例数据均为演示用途，不含真实业务数据。
- License: MIT

---

## 用得顺手？试试完整的 Pro 版

免费版拿来用着顺手的话，可以去支付宝 SkillPay 配上完整的 Pro 版：动态叙事九图、QA 工具链、铁律判定表这些独占内容都解锁了。好用的话就付费喽。订阅版含持续更新，新能力随版本迭代免费升级。

<table>
<tr>
<td align="center" width="25%">
<b>个人写作风格生成器 Pro</b><br>
一次性买断 · ¥0.5<br>
<img src="media/skillpay/personal-writing-style-pro.png" width="170">
</td>
<td align="center" width="25%">
<b>跨媒介自绘图 Pro</b><br>
订阅制 · ¥2.99/月<br>
<img src="media/skillpay/chart-craft-pro.png" width="170">
</td>
<td align="center" width="25%">
<b>会动的 PPT Pro</b><br>
订阅制 · ¥10/月<br>
<img src="media/skillpay/presentation-deck-pro.png" width="170">
</td>
<td align="center" width="25%">
<b>工作区安全清理 Pro</b><br>
订阅制 · ¥2.99/月<br>
<img src="media/skillpay/workspace-cleanup-pro.png" width="170">
</td>
</tr>
</table>

### 效果对比

左边免费版的实际效果，右边 PRO 版的。免费版能干活，PRO 版东西更多。

**会动的 PPT**

<img src="media/pro-preview/compare/ppt-deck-对比.png" width="780">

PRO 版更多效果：

<img src="media/pro-preview/ppt-deck/01-封面-会动的PPT装得下视频与动效.png" width="230"> <img src="media/pro-preview/ppt-deck/03-动态图型集锦-赛跑与玫瑰.png" width="230"> <img src="media/pro-preview/ppt-deck/04-三十种图型动态画廊.png" width="230">

**跨媒介自绘图**

<img src="media/pro-preview/compare/chart-craft-对比.png" width="780">

PRO 版更多效果：

<img src="media/pro-preview/chart-craft/02-箱线图-可比估值分布.png" width="230"> <img src="media/pro-preview/chart-craft/03-K线图-股价走势.png" width="230"> <img src="media/pro-preview/chart-craft/04-甘特图-项目排期.png" width="230">

**个人写作风格生成器**

<img src="media/pro-preview/compare/writing-style-对比.png" width="780">

PRO 版更多效果：

<img src="media/pro-preview/writing-style/02-五步提取流程.png" width="230"> <img src="media/pro-preview/writing-style/03-十维度风格框架.png" width="230"> <img src="media/pro-preview/writing-style/04-改写前后对比.png" width="230">

**工作区安全清理**

<img src="media/pro-preview/compare/workspace-cleanup-对比.png" width="780">

PRO 版更多效果：

<img src="media/pro-preview/workspace-cleanup/02-试运行报告-清单先行.png" width="230"> <img src="media/pro-preview/workspace-cleanup/03-三档判定表.png" width="230"> <img src="media/pro-preview/workspace-cleanup/04-误删防线.png" width="230">

不想扫码的，也可以在 WorkBuddy 技能市场搜同名技能，或用直达链接一键安装——同样含持续更新，新版本免费升级：

- [个人写作风格生成器 · Pro](https://www.workbuddy.cn/share/asset?shareCode=aoErSEBPvGOxjH0FBr1FMl&sig=-9_mDV267kkiPj06)
- [跨媒介自绘图 · Pro](https://www.workbuddy.cn/share/asset?shareCode=k3w1RKGvxYzMavJQcZaZ7w&sig=NsxhD8j3X3Wk0oMe)
- [会动的 PPT · Pro](https://www.workbuddy.cn/share/asset?shareCode=KwXzK333MIoXER3IePIxt9&sig=Ah0ot2S_REICGYy7)
- [工作区安全清理 · Pro](https://www.workbuddy.cn/share/asset?shareCode=N8nOYOuhOVrhe1jFQeSpmG&sig=RuIj315k3zgr_yYZ)
