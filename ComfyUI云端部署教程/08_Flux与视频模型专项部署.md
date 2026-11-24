# 第 8 章 专项部署：Flux 与 AI 视频模型（云端配置差异）

> 第 3 章跑通了基础文生图。本章解决「上强度」的问题：**Flux 大模型、Wan / Hunyuan / LTX 视频模型**——它们体积更大、显存更高、要放的目录更多，配置上有哪些不一样。
> 价格照旧为 2026-11-24 参考价，以下单页面为准。

---

## 8.1 先选卡：目标 → 显存 → 价格

| 你打算跑什么 | 代表模型 | 模型体积（约） | 最低显存 | 推荐卡 | 参考时租 |
|---|---|---|---|---|---|
| 快速尝鲜文生图 | Flux schnell | 单文件 10~24G | 12 GB | 3060 12G 起步 | ¥0.6~2.5 |
| 高质量文生图 | Flux dev（fp8/gguf） | 6~12G（量化后） | 12~16 GB | **4090 24G** | ¥1.6~2.5 |
| 轻量视频 | LTX-Video（约 2B） | 3~10G | 8~12 GB | 3060 12G | ¥0.6~1.2 |
| 中档视频 | CogVideoX-5B、Wan 1.3B | 10~20G | 12~16 GB | 4090 24G | ¥1.6~2.5 |
| 主流视频 | **Wan2.1/2.2 14B（fp8）** | 14G+ 编码器约 20G | 16~24 GB | **4090 24G** | ¥1.6~2.5 |
| 顶配视频 | HunyuanVideo 13B | 20G+ | 24 GB+（量化+卸载） | 4090 24G 勉强；从容上 A100 | ¥1.6~6 |

**大白话**：

- 图：**4090 一张卡通吃**，别纠结；
- 视频：**14B 级别模型 24G 是舒适线**；16G 卡能跑但要开省显存模式、速度打折；12G 只建议玩 LTX / Wan 小模型；
- A100 80G（¥5.6~6/时）只有 Hunyuan 高分辨率长视频才值得考虑。

---

## 8.2 Flux 云端部署要点

### 8.2.1 模型文件全家福（目录对照，最容易放错）

Flux 不是一个文件，是**一盒零件**：

| 零件 | 常见文件名 | 放到 |
|---|---|---|
| 主模型（二选一） | `flux1-dev.safetensors` / `flux1-schnell.safetensors`（fp16，24G） | `models/diffusion_models/`（`unet/` 也兼容） |
| 主模型·量化版 | fp8 版（约 12G）或 gguf 版（Q8≈12G、Q4≈7G） | 同上 |
| 文本编码器 T5 | `t5xxl_fp8_e4m3fn.safetensors`（约 5G）或 fp16（约 10G） | `models/text_encoders/`（旧路径 `clip/` 也兼容） |
| 文本编码器 CLIP | `clip_l.safetensors`（约 250M） | 同上 |
| VAE | `ae.safetensors`（约 335M） | `models/vae/` |

**完整前缀**（照旧在数据盘）：`/root/autodl-tmp/ComfyUI/models/...`

### 8.2.2 下载命令（国内照抄）

```bash
cd /root/autodl-tmp/ComfyUI
export HF_ENDPOINT=https://hf-mirror.com

# 1) 文本编码器全家（官方仓库，一次搞定 T5 + CLIP）
huggingface-cli download comfyanonymous/flux_text_encoders \
  --local-dir models/text_encoders

# 2) 主模型·量化版（二选一）
# 方式 A：gguf 量化（16G 卡推荐，体积可控）
huggingface-cli download city96/FLUX.1-dev-gguf \
  flux1-dev-Q8_0.gguf --local-dir models/diffusion_models

# 方式 B：fp8 单文件（社区打包版很多，仓库名以模型页面为准）
huggingface-cli download <某个 flux fp8 仓库> \
  --local-dir models/diffusion_models

# 3) VAE（随主模型仓库或独立 VAE 仓库，文件名 ae.safetensors）
huggingface-cli download <含 ae.safetensors 的仓库> \
  ae.safetensors --local-dir models/vae
```

> **dev vs schnell 怎么选**：schnell 步数少（4 步）、免授权、出图快、适合试构图；dev 质量高，但 HuggingFace 上需要登录授权（要 `--token hf_xxx`）。新手建议 **schnell 先跑通，再换 dev fp8/gguf**。

### 8.2.3 Flux 配置抄作业卡

| 配置项 | 16G 显存卡（如 4060Ti/4080 笔记本） | 24G 显存卡（4090/3090） |
|---|---|---|
| 主模型 | gguf **Q6/Q4** 或 fp8 | fp8 或 Q8 都行 |
| T5 | **fp8**（必须，fp16 会爆） | fp8（省得下 10G） |
| 启动参数 | 默认即可；爆了加 `--lowvram` | `python main.py --listen 0.0.0.0 --port 6006` |
| 分辨率 | 1024×1024 起步 | 1024~1440 都可 |
| 数据盘 | 50 GB 够（图） | 50 GB 够 |

---

## 8.3 AI 视频模型云端部署要点

### 8.3.1 主流模型一张表

| 模型 | 特点 | 模型体积（约） | 显存需求 | 4090 体感 |
|---|---|---|---|---|
| **LTX-Video** | 最轻最快，入门视频首选 | 3~10G | 8~12G | 秒级出短片 |
| CogVideoX-5B | 中规中矩，质量均衡 | 10~20G | 12~16G | 分钟级 |
| **Wan2.1/2.2 1.3B** | 小钢炮，中文提示词友好 | 5~10G | 6~8G | 很快 |
| **Wan2.1/2.2 14B** | 当前主流，质量/成本平衡 | fp8 约 14G + 编码器 | 16~24G | 数分钟一条 |
| HunyuanVideo | 质量顶但最重 | 20G+ | 24G+（量化+卸载） | 十几分钟一条 |

### 8.3.2 和第 3 章比，只改这 4 处

部署流程**完全一样**（租卡 → 镜像 → Jupyter → 启动 → 自定义服务），差异只有：

1. **镜像**：照旧 PyTorch 2.x / CUDA 12.x / Python 3.10；视频模型依赖多，优先用搜「ComfyUI」的社区镜像；
2. **数据盘**：**100 GB 起步**（Wan 14B + T5 + 若干 LoRA 很快吃掉 40G+）；
3. **模型与目录**：主模型放 `models/diffusion_models/`，T5 类编码器放 `models/text_encoders/`，视频 VAE 放 `models/vae/`（见 8.2.1 对照表，视频模型同理）；
4. **显存策略**：14B 级别建议 fp8/gguf 量化版 + 爆显存时加 `--lowvram`；分辨率和时长是显存杀手——**先 480p/5 秒试跑，再往上加**。

### 8.3.3 视频模型下载示例（Wan 14B）

```bash
export HF_ENDPOINT=https://hf-mirror.com

# 主模型（官方仓库，fp16 很大；优先找 fp8/量化打包版，仓库名以页面为准）
huggingface-cli download <Wan2.1-14B fp8 仓库> \
  --local-dir models/diffusion_models

# 文本编码器（Wan 用 umT5）
huggingface-cli download <umT5 编码器仓库> \
  --local-dir models/text_encoders

# 视频 VAE
huggingface-cli download <Wan VAE 仓库> \
  --local-dir models/vae
```

> 国内更省事的方式：**ModelScope（魔搭）** 搜「Wan2.1」「HunyuanVideo」，官方中文站、直链下载，命令同为 `modelscope download --model <仓库> --local-dir <目录>`。

### 8.3.4 视频要花多少钱？（4090 ≈ ¥1.9/时 估算）

| 场景 | 耗时（约） | 单条成本（约） |
|---|---|---|
| LTX 5 秒短片 | 1~3 分钟 | ¥0.03~0.1 |
| Wan 1.3B 5 秒 | 2~5 分钟 | ¥0.06~0.16 |
| Wan 14B fp8 · 480p 5 秒 | 5~15 分钟 | ¥0.16~0.5 |
| Wan 14B fp8 · 720p 5 秒 | 15~40 分钟 | ¥0.5~1.3 |
| HunyuanVideo 5 秒 | 15~60 分钟 | ¥0.5~2 |

**结论**：视频比图贵一个量级，但按小时租依然便宜——**贵的是忘记关机**，不是模型本身。视频任务跑得久，开机先设「定时关机」比什么都重要。

---

## 8.4 专项常见坑

| 坑 | 现象 | 解法 |
|---|---|---|
| T5/CLIP 没放或放错 | 工作流红字 `text encoder` 报错、节点下拉为空 | 对照 8.2.1 放 `text_encoders/` |
| 主模型放错目录 | Load Diffusion Model 找不到文件 | 放 `diffusion_models/`（`unet/` 兼容） |
| 一加载就 OOM | 还没点生成就爆显存 | 换 fp8/gguf 量化 → 加 `--lowvram` → 降分辨率/时长 |
| 数据盘满 | 下载中断、报 `No space left` | 控制台扩容数据盘，或删旧模型（约 0.1 元/GB/月） |
| 视频越跑越慢/越爆 | 分辨率、帧数拉满 | 先 480p×5 秒验证流程，再逐项加码 |
| 长任务忘关机 | 一觉醒来几十块没了 | 开机就设**定时关机**，或跑长任务用 `nohup` + 手动提醒 |

---

## 8.5 省时替代方案

- **社区镜像**：AutoDL 镜像市场搜「Wan」「Flux」「ComfyUI」，不少作者把模型+工作流都打包好了（类似「云端秋叶包」思路），注意看清数据盘占用说明；
- **现成工作流**：B站/作者分享的 `.json` 直接拖进界面，模型没对会明确报错告诉你缺什么——按报错补文件即可；
- **模型不重复下**：数据盘/网盘复用，换实例前把 `models/` 打包传网盘。

---

回到目录：[`README.md`](README.md) ｜ 基础部署：[`03_AutoDL部署步骤详解.md`](03_AutoDL部署步骤详解.md)
