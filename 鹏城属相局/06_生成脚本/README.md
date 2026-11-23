# 06_生成脚本 目录说明

> 核对：2026-11-23｜共 38 个 py｜本目录只放脚本，不存放图片成品。

## 一、可复现性三条规则

1. 新脚本一律用 `ROOT = Path(__file__).resolve().parents[1]` 定位项目根，禁止 `D:\Work\...`。
2. 输入/输出路径写成 `ROOT / "目录" / "文件"`，字体用候选列表 + 降级。
3. 依赖项目外 `.workbuddy` 或 `04/05` 素材目录的脚本，运行前先看下表“路径”列；缺输入时应报明确错误，不要静默跳过。

## 二、脚本清单

| 脚本 | 含盘符绝对路径 | 用途（docstring 首行） |
|---|---|---|
| `batch_remove_wm.py` | 是 | 【非本项目 · 勿运行】瑞兽项目套二/套三 24 张图去水印。 |
| `build_reader.py` | 否 | 复用《异常序列》阅读页格式骨架，清空旧章节，填入《鹏城属相局》全部正文；可选参数：源目录 输出页 标题（默认行为不变，可生成优化版阅读页）。 |
| `check_ep1_video_prompts.py` | 否 | 校验 第一集_视频提示词_分时段运镜版.md 的结构完整性。 |
| `clean_elders_wm.py` | 是 | 去除2位年长角色6张源图水印。水印在右下角。 |
| `clean_heroes_v2_wm.py` | 是 | 批量去除男女主 v2 六张素材水印，输出验证图。 |
| `clean_heroes_v3_wm.py` | 是 | 批量去除男女主 v3（明星版）六张素材水印，输出验证图。 |
| `clean_lufu_det_v2.py` | 是 | 陆父重做的det源图去水印。 |
| `clean_newvillains_wm.py` | 是 | 批量去除8位新反派24张素材水印。 |
| `clean_props_scenes_wm.py` | 是 | 去除6张道具/场景源图右下角水印，输出干净源图。 |
| `clean_rest_wm.py` | 是 | 批量去除剩余9位角色27张素材图水印，输出右下角放大验证图。 |
| `clean_villains_wm.py` | 是 | 批量去除三位反派 9 张素材图水印，并输出右下角放大验证图。 |
| `ima_archive_prepare.py` | 否 | ima归档准备：1) PUT 已创建的 3 个核心文档；2) 按主题合并其余md为归档合集。 |
| `ima_put_collections.py` | 否 | 批量 PUT 4 个归档合集到 COS。预签名 URL 从环境变量读取，不落盘。 |
| `make_author_avatars.py` | 是 | 处理3张作者头像：无水印的直接复制，有水印的去水印后输出。 |
| `make_doubao_full.py` | 是 | 豆包生视频提示词 · 完整版：秒数+景别+运镜+台词+情绪+细节。 |
| `make_doubao_prompts.py` | 是 | 把可灵风格标签提示词转成豆包/即梦生视频叙事式提示词（自然语句版）。 |
| `make_elders_sheets.py` | 是 | 2位年长角色：周瑾(AT-18) + 陆父(AL-04)。设定表+锚点卡，复用 make_villain_sheets  |
| `make_ep1_frame_gaps.py` | 否 | 生成第 1 集《删帖人》79 镜首/尾帧缺口清单（md + csv）。 |
| `make_ep1_prompts_flat.py` | 否 | 把 第一集_视频提示词_分时段运镜版.md 拼成「一镜一段、可直接复制」的纯文本提示词文档。 |
| `make_ep1_prompts_v2.py` | 否 | 第一集《删帖人》生视频提示词 v2 生成器（79 镜） |
| `make_ep1_video_opsheet.py` | 否 | 生成 第一集_视频生成指令单.md：把 79 镜提示词 + 生成参数 + 裁剪/命名规则 拼成可执行指令单。 |
| `make_ep1_video_prompts.py` | 否 | 生成第 1 集《删帖人》79 镜「分时段运镜」视频提示词（md）。 |
| `make_heroes_v2_sheets.py` | 是 | Generate two format sheets x two protagonists (v2). |
| `make_heroes_v3_sheets.py` | 是 | 男女主 v3 明星形象版：设定表 + 锚点卡。版式复用 make_villain_sheets.py。 |
| `make_key_shots_prompts.py` | 是 | 从分镜表提取关键镜，清理提示词噪音，输出可粘贴清单。 |
| `make_luze_sheets.py` | 是 | Generate Lu Ze's two format sheets. |
| `rebuild_taiben_xlsx.py` | 否 | 从 14 配音台本 TTS txt 重建 338 行三表 xlsx。 |
| `make_manhua_prompts.py` | 否 | 把真人版豆包生视频提示词（完整版 54 镜）转译为漫剧半写实 CG 提示词。 |
| `make_manhua_props.py` | 是 | 漫剧版道具定妆：设定表 + 锚点卡（复用 make_props_scenes_sheets 版式）。 |
| `make_manhua_scenes.py` | 是 | 漫剧场景氛围定妆卡：设定表 + 锚点卡（复用 make_props_scenes_sheets 版式函数）。 |
| `make_manhua_sheets.py` | 是 | 漫剧版（国漫3D）设定表 + 锚点卡。 |
| `make_newvillains_sheets.py` | 是 | 8位新反派：设定表 + 锚点卡。版式复用 make_villain_sheets.py。 |
| `make_novel_cover.py` | 是 | 番茄小说封面：去水印 + 叠加书名/笔名（中文用系统字体，清晰可读）。 |
| `make_props_scenes_sheets.py` | 是 | 道具3件+场景3处：设定表(严格复用角色图图1版式坐标) + 锚点卡。 |
| `make_rest_sheets.py` | 是 | Generate two format sheets x nine remaining characters. |
| `make_villain_sheets.py` | 是 | Generate two format sheets x three villains. |
| `remove_watermark.py` | 否 | 去除生成器在右下角打上的 AI生成/WORKBUDDY 半透明水印。 |
| `remove_wm_auto.py` | 否 | 自动检测并去除右下角 AI生成/WORKBUDDY 半透明白色水印。 |

## 三、已修复 / 已知不可复现

- 已改相对路径并实跑：`build_reader.py`、`make_ep1_prompts_v2.py`、`make_manhua_prompts.py`、`ima_archive_prepare.py`、`ima_put_collections.py`、`rebuild_taiben_xlsx.py`。
- `ima_archive_prepare.py` / `ima_put_collections.py` 不再含预签名 URL，改从环境变量 `IMA_CREATED_URLS` / `IMA_COLLECTION_URLS` 读取；未配置时只生成/跳过上传。
- `make_heroes_v2_sheets.py`、`make_rest_sheets.py` 仍 `sys.path` 到项目外 `.workbuddy`，不保证可复现。
- `build_reader.py` 的版式骨架取仓库根 `阅读页/《异常序列》第1-105章.html`（已在仓库内）；换仓库时需一并保留该文件。
- `batch_remove_wm.py` 实为瑞兽项目脚本（`0视觉资产库/十二生肖`），不属于本书；保留仅为追溯，**不要运行**。
- 其余含盘符路径的脚本大多读写 `04_原始素材/`、`05_去水印素材/`、`03_成品视觉/`，这些目录未随 Git 入库；换机运行时需先补素材并逐脚本改根路径。

## 四、运行示例

```bash
cd 鹏城属相局
python3 06_生成脚本/build_reader.py
python3 06_生成脚本/make_manhua_prompts.py
python3 06_生成脚本/make_ep1_prompts_v2.py
```
