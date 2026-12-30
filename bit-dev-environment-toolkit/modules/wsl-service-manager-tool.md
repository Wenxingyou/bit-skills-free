
# WSL2 服务网页管理工具

## 适用场景
给 WSL2 里跑的本地服务（SGLang/vLLM/llama.cpp 等推理引擎）做一个图形化管理工具：启动、停止、重启、状态、日志、测试。用户要求"不闪退、可靠、有界面"。

## 核心架构（最可靠，实测）
```
SGLangManager.bat  →  启动 Python 后端 + 打开浏览器
sglang_manager_server.py  →  http.server HTTP 后端 (端口 8765)
浏览器 HTML 页面   →  6个按钮调 /api/<action>
```

## 关键技术点（按可靠性排序）

### 1. 启动 WSL 服务 —— 用 Popen 保持会话（✅✅ 最可靠）
```python
_sglang_proc = None  # 全局持有引用

def start_service():
    global _sglang_proc
    if _sglang_proc and _sglang_proc.poll() is None:
        _sglang_proc.kill()
    run_wsl("pkill -f 'sglang.launch_server' 2>/dev/null; sleep 1")
    devnull = open(os.devnull, "w")
    _sglang_proc = subprocess.Popen(
        ["wsl", "-d", "Ubuntu", "--", "bash", START_SCRIPT],
        stdout=devnull, stderr=subprocess.STDOUT,
        start_new_session=True,  # 独立进程组
    )
```
**原理**：Python 后端进程持有 `_sglang_proc` 引用（不 close、不 terminate），wsl 会话就一直活跃，服务持续运行。后端退出则服务停止——这正是"管理工具"希望的行为。

### 2. 三种启动方式可靠性对比（实测）
| 方式 | 可靠性 | 说明 |
|------|--------|------|
| `setsid bash script &`（从 wsl 触发）| ❌ | wsl 命令退出后子进程被清理 |
| Bash 工具 `run_in_background=true` | ✅ | 本地管理器保持 wsl 进程 |
| **Python Popen + start_new_session** | ✅✅ | 后端自身持会话，天然持久 |

### 3. 统一 WSL 命令封装
```python
def run_wsl(cmd, timeout=30):
    r = subprocess.run(["wsl","-d","Ubuntu","--","bash","-c",cmd],
                       capture_output=True, text=True, timeout=timeout)
    return r.stdout or r.stderr or "(no output)"
```

### 4. 状态接口设计
```python
def status():
    proc = run_wsl("ps aux | grep -c '[s]glang.launch'")
    api = "ONLINE" if "qwen" in curl(models_url) else "no-response"
    log = run_wsl("grep -E 'Prefill|Decode|captur' ~/服务器日志 | tail -8")
    info = run_wsl("grep 'max_total_num_tokens' 日志 | tail -1")
    return {"proc": proc, "api": api, "log": log, "info": info}
```
前端每 10s 自动 `call('status')` 刷新。

## 流式日志 (SSE) —— 消除轮询闪烁

**问题**：旧版前端每 10s `out.innerHTML = ...` 整体重绘，日志面板每次闪烁。用户反馈"隔几秒刷新的样式闪烁不好看"。

**方案**：SSE（Server-Sent Events）流式增量推送。社区共识：日志是单向(服务器→客户端)，用 SSE 而非 WebSocket——原生 EventSource、自动重连、协议简单。

### 后端：后台 tail -F 线程 + 广播队列
```python
# 每个 SSE 连接一个有界队列, 后台线程逐行广播
_log_clients = []  # list[Queue];  _log_client_lock 保护
def _tail_worker():
    while True:
        # tail -F 处理日志文件被重建/轮转; --lines=0 只读新增行不重放历史
        p = subprocess.Popen(WSL + ["bash","-c","tail -F --lines=0 ~/sglang_server.log"],
                             stdout=subprocess.PIPE, text=True, bufsize=1)
        for raw in p.stdout:          # 逐行增量
            _broadcast({"type":"log","line":raw.rstrip()})
```
- **`tail -F`（大写）**：日志被 `tee` 重建(重启 SGLang)后自动跟随新文件，不会断
- **`--lines=0`**：只读新增行，不重放历史 → 前端从空开始增量堆积
- **有界队列 `Queue(maxsize=500)`**：客户端消费太慢时丢增量，防内存膨胀
- 后端要 `ThreadingHTTPServer`（每连接一线程）才能 hold SSE 长连接

### SSE 端点 (BaseHTTPRequestHandler)
```python
def _sse_endpoint(self):
    self.send_response(200)
    self.send_header("Content-Type","text/event-stream; charset=utf-8")
    self.send_header("Cache-Control","no-cache")
    self.send_header("Connection","keep-alive")
    self.send_header("X-Accel-Buffering","no")   # 禁用 nginx/proxy 缓冲
    self.end_headers()
    self.wfile.write("data: {\"type\":\"start\"}\n\n".encode()); self.wfile.flush()
    while True:
        try:
            m = q.get(timeout=1.0)              # 非阻塞取队列
            self.wfile.write(f"data: {json.dumps(m,ensure_ascii=False)}\n\n".encode())
            self.wfile.flush()
        except queue.Empty: pass
        # 心跳: 防代理/浏览器空闲断开, 注释帧 `: keepalive\n\n`
```
- **帧格式**：`data: <json>\n\n`（空行结束一个事件）。EventSource 自动解析
- **`X-Accel-Buffering: no`**：最容易被忽略，nginx/代理会在缓冲填满前不推送导致"卡住"，本机直连无碍但有备无患
- **心跳注释帧 `: keepalive\n\n`**：20s 发一次防空闲断开，同时让 queue.get(timeout=1) 轮询有退出点

### 前端：EventSource 增量 DOM + 高亮 + 行数上限
```javascript
const es = new EventSource('/api/stream');   // 自动重连, 无需手动逻辑
es.onmessage = (e) => {
  const m = JSON.parse(e.data);
  if (m.type === 'log') {
    const p = document.createElement('span');  // 增量 addChild, 不重绘容器
    p.className = 'line ' + classify(m.line);  // 日志级别高亮
    p.textContent = m.line;                    // textContent 防 XSS/日志污染
    out.appendChild(p);
    while (out.children.length > 2000) out.removeChild(out.firstChild); // 行数上限
  }
};
```
- **增量 `appendChild` 而非 `innerHTML =`**：核心消除闪烁手段
- **`textContent` 而非 innerHTML**：日志不可信，防 XSS
- **级别高亮**：INFO/DEBUG/WARN/ERROR/CRITICAL 分类，prefill/decode 进度类额外高亮
- **`classify()` 正则匹配**：`/ERROR|Traceback|Exception/`→红，`/WARN/i`→黄，`/Prefill|Decode|tokens/`→青(进度)
- **行数上限 2000**：防 RAM 爆炸（社区共识）
- **自动跟随开关**：`autofollow` checkbox + scroll 监听（贴底 = 跟随，上翻 = 暂停跟随）
- **连接指示器**：`dot.on/off` + 呼吸动画 (`@keyframes pulse`)，onopen→绿、onerror→灰

### 验证
```bash
curl -s -N --max-time 6 http://localhost:8765/api/stream
# 应看到: retry:3000 → data:{"type":"start"} → data:{"type":"log","line":"[...]"}
```
- SGLang 在跑时能抓到实时 Decode 日志行
- 空闲时心跳帧维持连接；SGLang 重启后 tail -F 自动跟上新日志文件
- Git Bash 里 `timeout 5 curl` 会被 Windows 的 timeoutexec 劫持 → 用 `curl --max-time` 限时

## 服务详情指标面板 —— 从日志挖运行指标

日志除了流式展示，还能低开销解析成可视化指标卡（用户关注"真实场景性能"而非裸 tok/s）。

### 该关注的指标（SGLang 日志字段）
- **Decode 生成速度**：`gen throughput (token/s)` —— 逐 token 生成的实时吞吐
- **Prefill 输入速度**：`input throughput (token/s)` —— 决定首 token 延迟，**长文档输入时最关键**
- **KV Cache 余量**：`max_total_num_tokens=<池总量>` + `full token usage:<0~1>` → `remain = total × (1-usage)`
- **推测接受率 / 接受长度**：`accept rate` + `accept len` —— 判断推测解码(DFlash/MTP)是否正收益（见下）
- **并发/排队**：`#running-req`、`#queue-req` —— 有排队即过载

### 后端解析
```python
def parse_log_metrics(logtext):
    dec = [l for l in logtext.splitlines() if " Decode batch" in l]
    pre = [l for l in logtext.splitlines() if " Prefill batch" in l]
    def field(line, name):
        # 坑: 字段名与冒号间可能夹 "(token/s)" 等后缀
        mm = re.search(re.escape(name) + r"[^0-9]*:\s*([0-9.]+)", line)
        return float(mm.group(1)) if mm else None
    m["throughput_tok_s"] = field(dec[-1], "gen throughput") if dec else None
    m["accept_rate"] = field(dec[-1], "accept rate") if dec else None
    m["prefill_tok_s"] = field(pre[-1], "input throughput") if pre else None
    # kv_usage 取最新一行(Decode 或 Prefill 都打 full token usage)
```
- **正则坑**：`gen throughput (token/s): 25.05` 字段名和冒号间有 ` (token/s)`。`name + r":\s*"` 会解析成 None，必须 `name + r"[^0-9]*:\s*"` 跳过中间后缀
- `tail -3000 日志` 拉窗口解析即可，无需 SSE（指标低频轮询 3s，不像日志要逐行流）

### 前端指标卡（低频轮询，勿用 SSE）
```javascript
setInterval(loadMetrics, 3000);   // 指标不用逐行流式
<div class="metrics"> 5 张 .mcard </div>  // grid auto-fit minmax(150px,1fr)
```
- **KV 用 gauge 进度条**：`width = usage*100%`, 色彩阈值 usage≥85% 红/≥70% 橙/其余绿；`transition:width .6s ease` 平滑变化
- **数值色彩语义**（给用户直觉）：decode>25 绿/10-25 黄/<10 红；有 queue_req 标黄
- `mlv-green/amber/red` 三档 class；数值用 `font-family:monospace`

## 关键认知：DFlash 该不该开？（纠正"接受率低=白算"误区）

**⚠️ 不要单看 accept_rate 判断 DFlash 是否该关。** 低接受率 ≠ 白算，真正该看 `accept len`（每轮被接受的平均草稿长度）：

| 判断项 | 含义 | 阈值 |
|--------|------|------|
| `accept len` | 每轮推测平均多吃进几个 token | **≥3 = 正收益**（即便 rate 只有 15%）|
| `accept rate` | 接受比例，受长上下文压制 | 长上下文 15-30% 是**正常的**，不代表该关 |

**判断 DFlash 开/关的决策表：**
| 场景 | 该开吗 | 理由 |
|------|--------|------|
| 单请求长文生成 | ✅ 开 | 哪怕 rate 低，accept len 3-6 是净赚 |
| 高并发/短请求/延迟敏感 | ⚠️ 慎 | 长上下文 accept len 可能<2，草稿成本倒挂 |
| batch 离线跑（吞吐优先） | ✅ 开 | 延迟无所谓，吞吐为王 |
| **长上下文且 accept len 持续<1.5** | ❌ 关 | 草稿成本 > 收益，倒挂 |

**实证**：13.7万 token 长任务，accept rate 仅 15-30%，但 accept len 3-6，decode 15-51 tok/s → **DFlash 仍是正收益，关了只会更慢**。瓶颈是上下文太长（decode 特性衰减），不是 DFlash。

## 避坑指南

### 避免 PowerShell WinForms GUI（会闪退）
- 坑：执行策略限制、Add-Type 加载慢/失败、含中文须 UTF-8 BOM、curl JSON 中文单引号嵌套
- **替代**：Python http.server + 浏览器 HTML（无第三方依赖，浏览器永不闪退）

### WSL 路径坑
- `nvidia-smi` 在 `/usr/lib/wsl/lib/nvidia-smi`（不在默认 PATH）→ 启动脚本里要 `export PATH=/usr/lib/wsl/lib:$PATH` 或直接全路径
- torchcodec 库加载失败（libnppicc.so.13 缺失）是**无害警告**，SGLang 会继续
- `nvidia-smi not found` 警告无害，torch 仍能看到 GPU

### WSL 后台进程持久化
- **关键认知**：`wsl -- bash -c "cmd &"` 会在 wsl 外层命令返回后清理后台子进程
- 解决：让某个常驻进程（Python 后端）持有 wsl Popen 引用

## 交付物参考
- 后端：`sglang_manager_server.py`（纯 http.server + json，约 200 行）
- 启动器：`SGLangManager.bat`（start python + start browser）
- 命令行版：`sglang.bat`（start/stop/restart/status/log/test 六合一）

## 验证清单
- [ ] Python `import http.server, json, subprocess, os` 全部可用（标准库）
- [ ] 后端 `curl /api/status` 返回 JSON
- [ ] start 后 90s 用 status 确认 proc=1, api=ONLINE（持久运行）
- [ ] stop 后 proc=0
- [ ] HTML 页面 `/` 正常渲染
