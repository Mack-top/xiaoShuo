# 第 3 章 手把手部署：AutoDL 10 步跑通 ComfyUI（配置照抄）

> 本章是全教程的**核心**。每一步都写清三件事：**你看到什么 → 点哪里 → 配置怎么选（为什么）**。
> 预计耗时 15 分钟（不含下模型）。界面截图可能与新版略有差异，认按钮名字即可。

## 3.0 先抄这张配置卡

| 步骤 | 配置项 | 照抄 |
|---|---|---|
| 租实例 | 计费方式 | 按量计费 |
| 租实例 | GPU | RTX 4090 24G × 1（预算紧：3090 24G） |
| 租实例 | 数据盘 | 50 GB（玩视频 100 GB） |
| 选镜像 | 类型 | 社区镜像搜「ComfyUI」；或基础镜像 PyTorch 2.x + CUDA 12.x + Python 3.10 |
| 启动 | 命令 | `python main.py --listen 0.0.0.0 --port 6006` |
| 访问 | 方式 | 控制台 →「自定义服务」复制链接 |
| 收尾 | | 用完**关机** |

---

## 3.1 第 0 步：注册与充值

1. 打开 **autodl.com** → 注册登录（手机号即可）。
2. 右上角**控制台 → 费用** → 充值。新手充 **10~20 元**足够试跑几次。
   - 大白话：这就是「网吧充网费」，按实际消耗扣，不是一口价买断。

---

## 3.2 第 1 步：租一台实例（配置重点）

入口：**算力市场**（或控制台 →「租用新实例」）。

![AutoDL 算力市场选卡界面](images/autodl-market.png)

*↑ 选卡界面：上面选计费方式和地区，中间勾 GPU 型号，下面列表选具体主机（看价格、硬盘、是否支持网盘）。*

逐项配置：

| 配置项 | 怎么选 | 为什么 |
|---|---|---|
| 计费方式 | **按量计费** | 用几秒算几秒，关机停；新手别包月 |
| 选择地区 | 哪个有卡选哪个 | 价格略有差别，抢到卡优先 |
| GPU 型号 | 勾 **RTX 4090**（或 3090） | 24G 显存通吃；别选 V100 等老卡 |
| GPU 数量 | **1** | 画图一张卡足够 |
| 选主机 | 挑价格低、数据盘大的一行 | 同型号不同机器价格不同 |
| 数据盘 | 50 GB（可在创建后扩容） | 模型动辄 10+ GB |

> 图里这台 3090 ¥1.58/时就是典型「按量」价格。看到心仪配置 → 点右下角**立即创建**。

---

## 3.3 第 2 步：选镜像（整个部署最重要的配置）

**镜像 = 装机盘**，决定机器里预装了什么。二选一：

| 方案 | 怎么选 | 适合谁 | 优缺点 |
|---|---|---|---|
| **A. 社区 ComfyUI 镜像**（推荐新手） | 镜像页 → 社区镜像 → 搜「ComfyUI」→ 选活跃、说明完整的 | 想 10 分钟出图 | 开箱即用；但黑盒，出问题要自己查 |
| **B. 基础 PyTorch 镜像**（推荐想学的） | 官方镜像 → PyTorch → 选 **PyTorch 2.x + CUDA 12.x + Python 3.10/3.11** | 想搞懂每一步 | 干净可控；要自己装 ComfyUI（见 3.7） |

**版本怎么选（照抄）**：

| 配置项 | 推荐 | 避坑 |
|---|---|---|
| PyTorch | 2.1 ~ 2.4+ | 太老不支持新模型 |
| CUDA | 12.1 / 12.4 | 不用单独装，PyTorch 自带 |
| Python | **3.10 或 3.11** | ❌ 别选 3.12/3.13，依赖容易装不上 |

---

## 3.4 第 3 步：数据盘配置

- 新手：**50 GB**；
- 打算玩 AI 视频、下多个大模型：**100 GB**；
- 大白话：数据盘是你的「仓库」，模型文件全堆这里；**系统盘重装会清空，数据盘保留**。

---

## 3.5 第 4 步：创建、开机

1. 点**立即创建** → 状态变为「已关机」→ 点**开机**（开机才开始计 GPU 费）。
2. 状态变「运行中」后，点 **JupyterLab** 按钮，会新开一个浏览器标签页——那就是你的云电脑桌面。

![AutoDL 实例列表](images/autodl-instances.png)

*↑ 实例列表：左侧「租用新实例」开新机器；每台实例有 开机/关机/定时关机 操作。用完点关机！*
（截图来自旧版界面，新版菜单位置略有不同，按钮名字一样。）

💡 建议：点实例的「**设置定时关机**」，比如设 4 小时后自动关——防止通宵烧钱。

---

## 3.6 第 5 步：打开终端（JupyterLab）

在 JupyterLab 页面：**File → New → Terminal**（或首页 Launcher 里点 Terminal）。

![JupyterLab 终端](images/jupyterlab-terminal.png)

*↑ JupyterLab 里的 Terminal：左边是文件列表，右边黑色区域就是命令行。所有命令都在这里敲。*

顺手做两个检查：

```bash
nvidia-smi        # 能看到显卡型号和显存 = 驱动正常
python --version  # 建议 3.10.x / 3.11.x
```

---

## 3.7 第 6 步：安装 ComfyUI（镜像自带则跳过）

> 方案 A（社区镜像）一般已装好，直接跳到第 7 步。方案 B 照下面敲：

```bash
# 1) 把代码放到数据盘（持久化，重装系统不丢）
cd /root/autodl-tmp
git clone https://github.com/comfyanonymous/ComfyUI.git
cd ComfyUI

# 2) 装依赖（用清华镜像加速，国内必加）
pip install -r requirements.txt -i https://pypi.tuna.tsinghua.edu.cn/simple
```

> git clone 太慢/失败？多试几次，或在 URL 前加加速前缀（如 `https://ghproxy.net/https://github.com/...`，第三方服务，注意甄别）。

---

## 3.8 第 7 步：下载模型（配置重点：放哪、怎么下）

### 模型放哪（目录对照表）

| 模型类型 | 放到 |
|---|---|
| 大模型（checkpoint，.safetensors/.ckpt） | `ComfyUI/models/checkpoints/` |
| VAE | `ComfyUI/models/vae/` |
| LoRA | `ComfyUI/models/loras/` |
| ControlNet | `ComfyUI/models/controlnet/` |
| Flux 等 diffusion 模型 | `ComfyUI/models/diffusion_models/`（新版也认 `unet/`） |
| CLIP / 文本编码器 | `ComfyUI/models/text_encoders/` |
| 出的图 | `ComfyUI/output/` |

**完整路径**（数据盘）：`/root/autodl-tmp/ComfyUI/models/checkpoints/`

### 怎么下（国内必看）

HuggingFace 官方站国内直连很慢，**用镜像 hf-mirror.com**：

![hf-mirror 镜像站](images/hf-mirror.png)

*↑ hf-mirror.com：HuggingFace 的国内镜像，用法它首页就写着。*

```bash
cd /root/autodl-tmp/ComfyUI

# 1) 设置镜像地址（每次开新终端都要执行，或写进 ~/.bashrc）
export HF_ENDPOINT=https://hf-mirror.com

# 2) 安装下载工具（已装可跳过）
pip install -U huggingface_hub -i https://pypi.tuna.tsinghua.edu.cn/simple

# 3) 下载示例：SDXL 大模型（仓库名以模型页面为准）
huggingface-cli download stabilityai/stable-diffusion-xl-base-1.0 \
  sd_xl_base_1.0.safetensors \
  --local-dir models/checkpoints
```

其他常见选择：

- **SD1.5**（入门小模型，约 4 GB）：仓库 `stable-diffusion-v1-5/stable-diffusion-v1-5`；
- **Flux / 视频模型**：体积大（10~40 GB），下之前先确认数据盘装得下；
- **国内替代**：ModelScope（魔搭）`modelscope download --model <仓库> --local-dir <目录>`，全中文站。

---

## 3.9 第 8 步：启动 ComfyUI（启动参数是重点）

```bash
cd /root/autodl-tmp/ComfyUI
python main.py --listen 0.0.0.0 --port 6006
```

**这两个参数为什么必须加？**

| 参数 | 大白话解释 |
|---|---|
| `--listen 0.0.0.0` | 默认只允许「机器自己」访问（127.0.0.1），**不加这个你的浏览器根本打不开**；加上 = 对所有网卡开放 |
| `--port 6006` | AutoDL 给每台实例**只映射了 6006 和 6008 两个端口**到公网（[官方文档](https://www.autodl.com/docs/port/)确认）。ComfyUI 默认端口 8188 不在其中，**必须改成 6006 或 6008** |

看到类似输出就成功了：

```
Starting server
To see the GUI go to: http://0.0.0.0:6006
```

⚠️ 这个终端**不能关**，关了服务就停。想后台常驻可用：

```bash
nohup python main.py --listen 0.0.0.0 --port 6006 > comfy.log 2>&1 &
```

---

## 3.10 第 9 步：打开 ComfyUI 页面（两种方式）

### 方式一：自定义服务（最简单，推荐）

1. 回到 AutoDL **控制台 → 容器实例**；
2. 在实例的「快捷工具」里点 **自定义服务**；
3. 弹窗会给出 6006/6008 对应的公网地址（形如 `https://xxxx.seetacloud.com:6443`）；
4. **复制 → 浏览器打开 → 看到 ComfyUI 界面，完事。**

![自定义服务端口映射](images/autodl-custom-service.png)

*↑ 点「自定义服务」后弹出的说明：实例里监听 6006/6008 的服务会被映射成公网地址，复制「服务地址」即可访问。*

![自定义服务入口位置](images/autodl-instances2.png)

*↑ 入口位置：实例列表 → 快捷工具 → 自定义服务。*

> 注意：这个公网链接**谁拿到都能打开你的 ComfyUI**，别发到群里、别贴到公开帖子。

### 方式二：SSH 隧道（自定义服务抽风时用）

**Windows**：

1. 下载官方工具 [AutoDL-SSH-Tools](https://autodl-public.ks3-cn-beijing.ksyuncs.com/tool/AutoDL-SSH-Tools.zip)（免安装）；
2. 打开 exe → 填实例的 SSH 指令和密码（实例页可复制）→ 端口填 `6006` → 开始代理；
3. 浏览器打开 `http://127.0.0.1:6006`。

**Mac / Linux**（在**你自己电脑**的终端执行，不是云上终端）：

```bash
ssh -CNg -L 6006:127.0.0.1:6006 root@<你的SSH地址> -p <你的端口>
# 例：ssh -CNg -L 6006:127.0.0.1:6006 root@region-3.autodl.com -p 48332
# 密码在实例页复制；命令不输出任何内容是正常的，别关终端
```

然后浏览器打开 `http://127.0.0.1:6006`。

> 想深究看官方文档：[开放端口/自定义服务](https://www.autodl.com/docs/port/)、[SSH 隧道](https://www.autodl.com/docs/ssh_proxy/)。

---

## 3.11 第 10 步：用完关机（必做）

1. 控制台 → 实例 → **关机**（GPU 立刻停止计费）；
2. 数据盘保留（模型下次开机还在），存储少量计费；
3. 想彻底省钱：模型备份到网盘后**释放实例**（连续关机 15 天也会自动释放，以页面提示为准）。

---

## 3.12 全流程配置清单（贴墙版）

| # | 配置项 | 值 |
|---|---|---|
| 1 | 计费 | 按量计费 |
| 2 | GPU | RTX 4090 24G ×1 |
| 3 | 数据盘 | 50 GB |
| 4 | 镜像 | ComfyUI 社区镜像 或 PyTorch 2.x / CUDA 12.x / Python 3.10 |
| 5 | 代码位置 | `/root/autodl-tmp/ComfyUI` |
| 6 | pip 源 | `https://pypi.tuna.tsinghua.edu.cn/simple` |
| 7 | 模型下载 | `HF_ENDPOINT=https://hf-mirror.com` + `huggingface-cli download ... --local-dir models/checkpoints` |
| 8 | 启动命令 | `python main.py --listen 0.0.0.0 --port 6006` |
| 9 | 访问方式 | 自定义服务链接（备选 SSH 隧道） |
| 10 | 收尾 | 关机 / 定时关机 |

---

出问题看：[`06_常见问题与省钱指南.md`](06_常见问题与省钱指南.md)；想搞懂模型目录和参数：[`04_部署后的关键配置.md`](04_部署后的关键配置.md)
