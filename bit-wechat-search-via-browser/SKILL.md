---
slug: bit-wechat-search-via-browser
version: 1.0.0
displayName: BIT · 公众号检索
summary: 用浏览器检索微信公众号文章，含安装、用法与查询构造。
license: MIT
description: "用浏览器检索微信公众号文章，含安装、用法与查询构造。"
name: bit-wechat-search-via-browser
author: BIT Skills
---
# 微信公众号检索（浏览器路径，绕过限流）



## Quick Start（拿到就能检索）

**前置**：Node.js + puppeteer-core + 一个 Chrome/Edge。

```bash
npm install puppeteer-core
export CHROME_PATH="/path/to/chrome"     # Windows 示例: "C:/Program Files/Google/Chrome/Application/chrome.exe"
node scripts/wxsearch.js "关键词1" "关键词2"
```

脚本从 `CHROME_PATH` 或 `WECHAT_CHROME` 环境变量读浏览器路径；不设会报 `Chrome path not set`。

**典型场景**：Sogou 微信搜索被限流（`wechat-article-search` 返回 `total:0`）时改用本技能，真实浏览器不受同一 IP 配额限制。先跑一个热门词（如"早餐"）做对照，确认是否真被限流。

Sogou's WeChat search endpoint (`weixin.sogou.com`) rate-limits by IP. When it does, requests return **`"total": 0` silently** — no error, no HTTP failure. This is indistinguishable from "the topic has no coverage" unless you check.

**Always run a control query first.** Search something known-popular (e.g. `早餐`). If the control also returns 0, the endpoint is rate-limited — switch to this browser path rather than concluding the topic is empty.

---

## When to use this instead of `wechat-article-search`

| Symptom | Action |
|---|---|
| `search_wechat.js` returns `"total": 0` for every query | Use this skill |
| A control query (e.g. `早餐`) also returns 0 | Confirmed rate-limited — use this skill |
| Standard queries return results normally | Use `wechat-article-search` (faster) |
| You need article full text | Either path gives Sogou redirect links — fetch those with `WebFetch` |

A real browser gets its own request profile and is not throttled by the same budget.

---

## Setup (one-time)

```bash
npm install puppeteer-core
export CHROME_PATH="/path/to/chrome"
```

If Chrome is missing, install it via the `agent-browser` skill, or point `CHROME` in the script at any installed Chrome/Edge binary.

---

## Usage

```bash
export PATH="/usr/bin:/bin:/c/Windows/System32:$PATH"
N=$NODE
SK=<SKILL_DIR>

NODE_PATH="<NODE_MODULES>" \
  "$N" "$SK/scripts/wxsearch.js" "查询词1" "查询词2" "查询词3"
```

- Accepts **multiple queries** in one invocation (reuses the browser, ~2.5 s between queries).
- Writes `wx_<query>.json` per query into the current directory.
- Prints title / source / date / summary / Sogou URL for the top 12 hits.

**NODE_PATH must be a Windows-style path** (`C:\Users\...`) even under Git Bash — a POSIX path will not resolve and you will get `Cannot find module 'puppeteer-core'`.

---

## 与 `congress-embargo-break` 的关系

That skill's Phase 2 searches WeChat for embargoed conference abstracts. If it hits the silent `total: 0` rate limit, it should fall back to this skill rather than abandoning the WeChat channel. Both skills were built from the same WCLC 2026 session; the rate limit was discovered there after roughly 20 queries in one session.

> **免费版说明**：本包含基础能力。PRO 版另解锁 3 个专属章节（服务端交付）。免费版：`bit-wechat-search-via-browser`。
