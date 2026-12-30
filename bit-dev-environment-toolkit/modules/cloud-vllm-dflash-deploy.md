
# 云端 vLLM + DFlash 部署（Qwen3.6-27B）

## 适用场景
在云 GPU 服务器（AutoDL RTX 6000D 85GB 等）上部署带 DFlash 推测解码的模型，特别是多模态 Qwen3.6-27B。遇到 flashinfer sampling JIT 编译失败时用 cccl patch 解决。

## 核心成果（实测）
短上下文 decode **36 → 127.7 tok/s（+253%）**，超过本地 4×5060Ti TP4 的 73.1 tok/s。

## 标准命令
```bash
# vLLM + DFlash 启动（云端，CUDA 13.3 nvcc 配置）
vllm serve /path/QWEN36TEXT \
  --trust-remote-code --tensor-parallel-size 1 \
  --max-model-len 262144 --gpu-memory-utilization 0.90 \
  --attention-backend TRITON_ATTN --max-num-seqs 8 \
  --spec-method dflash --spec-model /root/QWEN27B-DFLASH --spec-tokens 16 \
  --served-model-name qwen3.6-27b-vl
```

## 关键：cccl patch（flashinfer JIT 编译失败修复）
### 症状
`#error "CUDA compiler and CUDA toolkit headers are incompatible"` during flashinfer sampling JIT compile (via ninja)。
根因：nvcc 13.3 + cu13/include 头文件(13.0) 版本错配，`cuda_toolkit.h` 的 `_CCCL_CUDACC_EQUAL` 检测失败。

### 修复
改 `/root/miniconda3/lib/.../flashinfer/data/cccl/libcudacxx/include/cuda/std/__cccl/cuda_toolkit.h`，把版本检测 if 改 0：
```python
# 用脚本精确改（注意缩进是 "    if"）
lines[i] = line.replace("#    if", "#    if 0  // disabled", 1)
```

## 环境准备（AutoDL 特有）
1. python 不在 PATH → 用 `/root/miniconda3/bin/python`
2. CUDA 版本错配：系统 nvcc 12.8 不支持 sm_120f，要用 `nvidia/cu13/bin/nvcc`（CUDA 13.3）
   - `export PATH=/root/miniconda3/.../nvidia/cu13/bin:$PATH`
   - `export CUDA_HOME=/root/miniconda3/.../nvidia/cu13`
3. libcudart 链接缺失：`ln -s libcudart.so.13 libcudart.so`
4. flashinfer-cubin 版本不匹配：`export FLASHINFER_DISABLE_VERSION_CHECK=1`

## DFlash draft 获取
- 云端直接下载（比上传快 4 倍，走 modelscope 6.5MB/s vs 上传 1.6MB/s）
- `from modelscope import snapshot_download; snapshot_download("z-lab/Qwen3.6-27B-DFlash", local_dir="/root/QWEN27B-DFLASH")`

## 进程管理坑
- vLLM EngineCore 进程名特殊（`VLLM::EngineCore`），`pkill -f vllm` 匹配不到！
- 必须按 PID 杀：`nvidia-smi --query-compute-apps=pid --format=csv,noheader` → `kill -9 $pid`

## 压测结论
- 短上下文 decode 127.7 tok/s（DFlash 生效，高于本地）
- 130K+ decode 仍 2.6 tok/s（显存带宽物理瓶颈，与引擎无关）
- prefill 短 241，18K 2195，55K 2193

## 验证清单
- [ ] cccl patch 生效（vLLM 启动日志无 ninja build failed）
- [ ] `Resolved architecture: DFlashDraftModel`（draft 加载成功）
- [ ] `Resolved architecture: Qwen3_5ForConditionalGeneration`（目标加载成功）
- [ ] `/v1/models` 返回 200
- [ ] 短上下文 decode > 100 tok/s
