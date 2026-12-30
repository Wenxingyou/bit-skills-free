---
slug: bit-dev-environment-toolkit
version: 1.0.0
displayName: BIT · 本地环境工具箱
summary: 本地推理环境部署与排障工具箱，含模块索引与使用方式。
license: MIT
description: "本地推理环境部署与排障工具箱，含模块索引与使用方式。"
name: bit-dev-environment-toolkit
author: BIT Skills
---
# 开发环境工具箱（Dev Environment Toolkit）



## 快速开始

**这是问题处方集，不是装了就跑的工具**：遇到下面某个具体问题时，打开对应模块照着做。

| 你的症状 | 去看 |
|---|---|
| RTX 50 系编译 llama.cpp 后 CUDA kernel 崩溃 | 模块 A |
| GPU 云服务器部署 Qwen + 推测解码提速 | 模块 B |
| Windows 访问 WSL 服务报 HTTP 000，WSL 内却正常 | 模块 C |
| 给本地推理服务做网页控制台 | 模块 D |
| Windows 下 pnpm install 卡死/空壳目录 | 模块 E |
| 想知道客户端某个 UI 限制写在哪 | 模块 F |

每个模块自带完整命令，按需复制执行。

六个独立技术问题的解法合集。每个模块自包含，按需读对应章节，不必通读。

## 使用方式

每个 `modules/*.md` 是对应技能的完整正文（frontmatter 已去除），命令和代码都写在模块里，照着跑即可。这是问题处方集，不需要额外脚本文件。

> **免费版说明**：本包含基础能力。PRO 版另解锁 1 个专属章节（服务端交付）。免费版：`bit-dev-environment-toolkit`。
