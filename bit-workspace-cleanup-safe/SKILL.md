---
slug: bit-workspace-cleanup-safe
version: 1.0.0
displayName: BIT · 工作区安全清理
summary: 工作区安全清理：适用场景与执行流程，先盘点再处理。
license: MIT
description: "工作区安全清理：适用场景与执行流程，先盘点再处理。"
name: bit-workspace-cleanup-safe
author: BIT Skills
---
# 工作空间安全清理



## 快速开始（拿到就能清理）

**前置**：Python 3，无第三方依赖。

```bash
python scripts/cleanup_workspace.py --workspace "/path/to/your/project"          # 只报告不删
python scripts/cleanup_workspace.py --workspace "/path/to/your/project" --force  # 确认后执行
```

**典型场景**：项目里堆了几百 MB 浏览器 profile 残留、渲染临时图、调试日志 → 先试运行看清单，再 `--force`；只清超过 7 天的旧产物 → 加 `--days 7`。铁律：可删的只有 profile 残留和超期渲染输出；调试脚本、调试日志只归档不删除；用户产出物一律保留；试运行模式永远不删。

**懒人路径**：直接跑试运行，脚本会列出"会删什么/占多少空间"，确认无误再加 `--force`。

## 适用场景

做 PPT / 报告 / 尽调材料的项目工作空间，长期积累后会出现：

- **根目录文件数爆炸**（几百个平铺）。每次会话列举目录、搜索文件都要扫过大量垃圾，直接拖慢响应。
- **浏览器 profile 残留堆积**。用 Playwright / slidep / Edge 渲染幻灯片时，**每次渲染都会新建一个约 11 MB 的 profile 目录**（含 `Default`、`Local State`、`Crashpad` 结构）。命名形如 `_sp1_0`、`_sp2_0`…、`_ep`、`_prof_<timestamp>`、`_epfix_p13`。一个做了两个月的 deck 项目能积累 2 GB 以上。
- **中间产物混杂**：调试脚本（`_fix_p6v3.py`）、slidep 快照（`_S_before_*.json`）、日志（`_gaps_log2.txt`）、渲染截图（`_p13_check_*.png`）。
- **历史备份占用巨大**。125 MB 的 deck 存 18 个版本就是 2.2 GB。

## 做成定期任务

清理适合做成自动任务（如每周一早上）。**任务提示词必须包含**：

- 完整脚本路径与 Python 解释器绝对路径
- **先试运行、再 `--force`** 的两步指令
- 脚本已内置的安全边界说明
- 汇报要求（不超过 5 行，含跳过告警项）
- 报错时不要自行修复，直接报告

示例调度：`FREQ=WEEKLY;BYDAY=MO;BYHOUR=9;BYMINUTE=30`（周一 9:30，开盘前不影响盘中操作）

> **免费版说明**：本包含基础能力。PRO 版另解锁 5 个专属章节（服务端交付）。免费版：`bit-workspace-cleanup-safe`。
