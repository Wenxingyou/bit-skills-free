
# WSL2 localhostForwarding=false 下的端口转发修复

## 何时触发
- Windows 浏览器/curl 访问 `http://localhost:<port>` 报 **HTTP 000 / connection refused**，但：
  - WSL 内服务正常（systemd active、`ss -tln` 有监听、进程在）
  - **直连 WSL IP**（`http://<wsl_ip>:<port>`）→ HTTP 200 正常
- 同机已有其他端口（如 8002/8003/8012）能从 Windows 访问，唯独新端口不行
- 这种"服务没死、就是 Windows 连不进"的组合 → **不是服务问题，是转发问题**

## 根因
用户的 `C:\Users\<你>\.wslconfig` 里常见：
```
[wsl2]
localhostForwarding=false
# 或
networkingMode=mirrored  # mirrored 模式 localhost 语义也不同
```
- `localhostForwarding=false`：Windows **不再自动**把 `localhost:<port>` 转发进 WSL2 的 NAT。每个服务端口必须**手动 netsh portproxy**，否则 Windows 端毫无监听、`localhost` 连不上。
- WSL IP 直连仍通（`hostname -I`），只影响 `localhost`。

## 修复命令（PowerShell 管理员）
**关键坑：listenaddress 必须 `0.0.0.0`，不是 `127.0.0.1`。** 用 127.0.0.1 作 listenaddress 不产生监听、无效（8002 能通就是因为它是 0.0.0.0）。

```powershell
# 1. 取 WSL IP
$wslip = (wsl.exe -e bash -lc 'hostname -I' | ForEach-Object { ($_ -split ' ')[0] })
# 2. 删旧（若曾用 127.0.0.1 加过）
netsh interface portproxy delete v4tov4 listenaddress=127.0.0.1 listenport=3080 2>$null
# 3. 加 0.0.0.0 转发（listenaddress 一定要 0.0.0.0）
netsh interface portproxy add v4tov4 listenaddress=0.0.0.0 listenport=3080 connectaddress=$wslip connectport=3080
# 4. 重启 IP Helper 使规则真正绑定（关键，不加不生效）
Restart-Service iphlpsvc -Force
```
验证：`curl http://localhost:<port>` 应 HTTP 200。（netstat 可能不显示该端口，portproxy 归属特殊，以 curl 为准。）

## 排查路径（快速判断是不是这个）
1. Windows: `curl -s -o /dev/null -w "%{http_code}" http://localhost:<port>/` → 000
2. Windows: `curl http://<wsl_ip>:<port>/` → 200 ⇒ 服务活着，纯转发问题
3. 看 `C:\Users\<你>\.wslconfig` 是否有 `localhostForwarding=false` / `networkingMode=mirrored`
4. `netsh interface portproxy show all` — 看目标端口是不是没加规则（对比已有能通的端口）

## ⚠️ 关键分叉：不是只有 netsh，也可能是 wsl_relay.py 纯 TCP 中继
**遇到 "localhost 连不上/502 但直连 WSL IP 通"，先分清转发用的是哪种**，别一上来就配 portproxy（可能根本不归 netsh 管）：

**判断归属**：`netstat -ano | grep :<port>` 看监听进程。
- 若是 **svchost（iphlpsvc）** → netsh portproxy 管
- 若是 **python.exe** → 是这个项目自写的 `wsl_relay.py`（免管理员 TCP 中继，纯标准库，每 60s 动态取 WSL IP），**不属于 netsh**，改它的代码才有用

### wsl_relay.py 的大 body 转发 bug（2026-09-05 实测血泪）
**症状**：命令行 curl 发小请求（几百 B ~ 几十 KB）全通 HTTP 200，但真实客户端（WorkBuddy/长上下文/带 body 请求）**偶发或必现 502 "socket hang up"**。服务端日志只看到探活 GET /v1/models、**完全无真实 chat POST**（请求死在到达后端之前）。直连 WSL IP 同请求秒回。

**根因**：旧 relay `pump()` 用 `recv(65536)` 单次收 64KB。HTTP 请求/响应体一次跨多个 recv，relay 纯字节流转发时在 ~90KB+ body 处断连（实测断流阈值：24KB 通 / 90KB FAIL）→ 客户端读 socket hang up。

**诊断铁律：用与客户端同量级的 body 测，别只发 ping 级短请求。** curl 小请求通过 ≠ 真实大请求能通过。分层切分是定位透传类中继问题的金标准（①Windows→relay ②Windows→直连WSL IP ③WSL 内 127.0.0.1，逐层对比同一请求）。

**修复方向**（2026-09-05 落地）：recv 缓冲 65536→1 MiB、sendall 带 EAGAIN 重试、上游 connect timeout 5→10s、pump 空闲 settimeout 300s（HTTP keep-alive 不误判 EOF）、双向 pump 各持 Event 独立标记 + 双线程 join 收尾。改后 43/86/**170KB** body 全通。

**⚠️ 中继层 bug 会让"curl 通、真实客户端挂"**——凡是 Windows 侧经 python relay 转发的服务新报 502/断连，第一个查 relay 的大 body 处理，别错怪后端模型或上下文太长。

## sglang 部署：context-length 与 max_total_tokens 关系
上下文窗口由 `--context-length` 决定（如 262144=256K），但 **KV Cache 池是按 `--max-total-tokens` 分配的**，必须 `max-total-tokens ≥ context-length`（如用 270000 撑 262144，留输出余量）。记忆要点：
- 权重 config `max_position_embeddings` 是硬上限，upgrade 前先读 config.json 确认权重原生支持到哪
- KV 显存账：fp8 ep4m3 KV 约每 token K+V 大小（4×5060Ti TP4 下 ~262144 tok ≈ 每卡 K/V 各 0.32GB），256K 相对 200K 每卡只多占 ~0.1GB，余量够就可行；改前先看 `available_gpu_mem`（日志启动行）算账
- 单并发 `--max-running-requests 1`：长请求会阻塞排队的后续请求直到完成（实测 16 并发混合，4 长请求一占坑后到的短请求全被堵十几秒）

## 备注
- **每新增一个 WSL 服务**（DSH/本地模型/SGLang 等），`localhostForwarding=false` 下都要手动 portproxy 一次，否则 Windows 访问不了（或改用本项目 wsl_relay.py，但记住它有上述大 body 坑和通吃修法）。
- 也可在某服务历史 .wslconfig 注释里记录哪些端口已配转发，避免遗漏/冲突。
- 若不想手动逐端口配，可删掉 `localhostForwarding=false`（恢复自动转发），但可能影响单一端口独占（当初是为修复某端口远程问题才关的，需权衡）。
- **WSL2 后台启动长驻服务不能用 nohup**（点火 shell 退出即 SIGHUP 杀子进程），要用 run_in_background 前台持有 wsl.exe 直到服务 exec 起来。
