
# llama.cpp Blackwell (sm_120) 编译指南

## 问题背景

RTX 5070 Ti 及以上 Blackwell GPU (compute capability 12.0) 需要 CUDA_ARCHS 包含 `120`。预编译 llama.cpp 最高只到 sm_890，CUDA kernel 会崩溃。

## 前置条件

| 组件 | 版本 | 安装方式 |
|------|------|---------|
| **CUDA Toolkit** | 12.6+ (推荐 12.8) | `winget` 或 NVIDIA 官网下载 |
| **CMake** | 3.24+ | `winget install Kitware.CMake` |
| **VS Build Tools 2022** | VCTools workload | 见下方说明 |
| **Python** | 任意 | `pip install ninja` （Ninja 生成器） |
| **Git** | 任意 | |

### VS Build Tools 安装

```cmd
:: 先安装壳
winget install Microsoft.VisualStudio.2022.BuildTools

:: 再安装 C++ 桌面开发 workload（约 10 分钟）
vs_buildtools.exe --quiet --wait --add Microsoft.VisualStudio.Workload.VCTools --includeRecommended
```

### CUDA 12.8 安装注意事项

- 如果 C 盘空间不足，安装路径改为 D 盘（如 `D:\CUDA`）
- 自定义安装时**取消勾选 Driver components**（保留已有驱动）
- 安装后需设置环境变量：
```cmd
set CUDA_PATH=D:\CUDA
set CudaToolkitDir=D:\CUDA
```

## 编译步骤

### 1. 克隆源码

```cmd
git clone --depth 1 https://github.com/ggml-org/llama.cpp.git
cd llama.cpp
mkdir build && cd build
```

### 2. 选择生成器

**推荐使用 Ninja**（VS 生成器在复杂环境下可能因 PATH 过长报 MSB4175）：

```cmd
:: 安装 Ninja
pip install ninja

:: CMake 配置（Ninja）
cmake .. -G Ninja -DCMAKE_BUILD_TYPE=Release ^
  -DGGML_CUDA=ON ^
  -DCMAKE_CUDA_COMPILER=D:/CUDA/bin/nvcc.exe ^
  -DCUDA_ARCHS="120"

:: 编译
ninja -j %NUMBER_OF_PROCESSORS%
```

**如果必须用 VS 生成器：**

```cmd
cmake .. -G "Visual Studio 17 2022" -A x64 ^
  -DGGML_CUDA=ON ^
  -DCUDA_ARCHS="120"
cmake --build . --config Release -j %NUMBER_OF_PROCESSORS%
```

### 3. 关键 CMake 参数说明

| 参数 | 说明 |
|------|------|
| `-DCUDA_ARCHS="120"` | 只为 Blackwell 生成 CUDA 代码（编译更快）|
| 或用 `"all"` | 生成所有架构（文件更大，兼容性更好）|
| `-DCMAKE_CUDA_COMPILER=` | 指定 nvcc 路径（非默认安装时必需）|
| `-DCUDA_TOOLKIT_ROOT_DIR=` | 指定 CUDA Toolkit 路径 |

## 验证

```cmd
llama-server.exe -m model.gguf -ngl 1 -c 2048
```

日志应显示：
```
CUDA0   : NVIDIA GeForce RTX 5070 Ti (16302 MiB)
ARCHS = 1200
BLACKWELL_NATIVE_FP4 = 1
```

## 启动脚本

```cmd
set PATH=D:\CUDA\bin;%PATH%
cd /d D:\path\to\build\bin
llama-server.exe -m model.gguf -ngl 99 -c 32768 -fa on -ctk q4_0 -ctv q4_0 -t 8 --host 127.0.0.1 --port 8080
```

> 注意：新版 llama.cpp 的 flash-attn 参数为 `-fa on` 而非 `--flash-attn`

## 常见问题

| 问题 | 原因 | 解决 |
|------|------|------|
| `nvcc` not found | CUDA 未加入 PATH | `set CUDA_PATH=D:\CUDA` |
| CMake 找不到 CUDA | CUDA < 12.6 | 升级到 12.8 |
| `CUDA_ARCHS` 不识别 120 | CUDA < 12.6 | 升级到 12.8 |
| MSB4175 环境块太长 | PATH/LIB/INCLUDE 过长 | 改用 Ninja 生成器 |
| nvidia-smi 报 NVML 错误 | eGPU 热插拔 | 重启后连接，不影响 CUDA runtime |
| 服务闪退 | 端口被占用 | `taskkill /F /im llama-server.exe` |
| CUDA kernel 执行崩溃 | 预编译版不含 sm_120 | 按本指南从源码编译 |

---

## 报告代理（Report Proxy）调试

### 架构

```
WorkBuddy → 8081 (report_proxy.py) → 8080 (llama-server)
                ↓
         检测报告关键词 → 拦截并迭代生成
         普通对话 → 透传
```

### 常见问题

| 问题 | 根因 | 修复 |
|------|------|------|
| 代理返回空响应 | 沙箱阻止写 `__pycache__` | `python -B report_proxy.py` |
| JSON解码错误 | Windows GBK编码 | `safe_json_loads()` 自动回退GBK→UTF-8 |
| 报告检测不触发 | 关键词缺失/编码问题 | 添加独立关键词；用 `curl -d @file` 传参 |
| 大纲JSON解析失败 | 模型输出非标准字段 | `parse_outline()` 自动映射+修复 |
| 流式返回格式错误 | stream=true但返回普通JSON | `_handle_report_stream()` 推送SSE chunk |

### 运维

| 项目 | 值 |
|:--|:--|
| 后端健康检查 | `curl http://127.0.0.1:8080/health` |
| 代理端口 | 8081 |
| 启动命令 | `python -B D:\llama.cpp\proxy\report_proxy.py` |
| 环境变量 | `PYTHONUTF8=1` |
| 启动顺序 | 先启 llama-server (8080)，再启代理 (8081) |