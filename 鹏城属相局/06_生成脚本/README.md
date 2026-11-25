# 06_生成脚本 目录说明

> 核对：2026-11-23（复审后二次校准）｜共 44 个 py + 1 个版式骨架 html｜本目录只放脚本与骨架，不存放图片成品。

## 一、可复现性三条规则

1. 新脚本一律用 `ROOT = Path(__file__).resolve().parents[1]` 定位项目根，禁止 `D:\Work\...`。
2. 输入/输出路径写成 `ROOT / "目录" / "文件"`，字体用候选列表 + 降级。
3. 依赖项目外 `.workbuddy` 或 `04/05` 素材目录的脚本，运行前先看下表“路径”列；缺输入时应报明确错误，不要静默跳过。
4. 改完正文/镜数/提示词后，先跑 `python3 06_生成脚本/check_project_consistency.py`，再改任何"手写数字"文档。
5. `03_成品视觉/ASSETS_MANIFEST.csv` 的「MD5 / 存放位置 / 备份位置」三列由 `assets_md5.py`、`upload_assets.py` 写入，**不要手填**；手填的哈希无法证明对应哪份文件。

## 二、脚本清单

| 脚本 | 含盘符绝对路径 | 用途（docstring 首行） |
|---|---|---|
| `assets_md5.py` | 否 | **资产 MD5 登记**：扫描本地素材逐件算 MD5 与尺寸，生成 `03_成品视觉/资产MD5明细_<日期>.csv`，并按组回填台账「MD5 / 存放位置」；缺省干跑，`--apply` 才写盘，`--require-full` 覆盖率不足则退出 1。 |
| `batch_remove_wm.py` | 是 | 【非本项目 · 勿运行】瑞兽项目套二/套三 24 张图去水印。 |
| `build_reader.py` | 否 | 用库内骨架 `版式骨架/阅读页骨架.html` + `08_正文/第一卷_清零者归来/` 生成阅读页；可选参数：源目录 输出页 标题。2026-11-23 复跑与现有 HTML 逐字节一致。 |
| `check_project_consistency.py` | 否 | **项目一致性体检**：现算章节字数并与 README/阅读页对账，校验脚本数、79 镜/266 秒、58 块/禁用词、412 镜、旧口径、死链、资产台账，设定层六项（索引覆盖/伏笔编号/总纲口径/大纲对齐/硬规则条数/骨架映射），文风四项（开头无时间路标/无中文引号/无 AI 连接词/跨章无重复桥段），写作流程三项（弧级开工卡/伏笔不超期/对话比区间），以及**章长基线**（2,200–4,800 字，基准 2,500）；失败返回 1，可接 CI。共 34 项（含阅读页正文逐章逐字对账）。 |
| `check_reader.py` | 否 | **阅读页自动校验**：临时重跑 `build_reader.py` 并与仓库页逐字节比对，校验章节文件与阅读页的连续编号、关键功能标记；有 node 时额外做内联 JS 语法检查。退出码 0/1，可接 CI。 |
| `check_cos_setup.py` | 否 | **COS 配置自检**：对照手册 §四–§五 核对桶地域/私有读/版本控制/生命周期四条/前缀内可写/删除权限收敛/预签名 URL，并扫仓库内密钥实值；`--offline` 只查本地项（零依赖）。FAIL 退 1，缺凭证/SDK 退 2。 |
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
| `normalize_assets.py` | 否 | 资产图归一化：缩放并优化 PNG。 |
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
| `upload_assets.py` | 否 | **素材上云 + 台账回填**：provider = `cos` / `r2` / `b2` / `oss` / `s3` / `local`（本地镜像，免账号自测）。带 Content-MD5、已存在则跳过（可续传）、`--verify` 只核对云端；凭证只从环境变量读，不落盘。 |

## 三、已修复 / 已知不可复现

- 已改相对路径并实跑：`build_reader.py`、`make_ep1_prompts_v2.py`、`make_manhua_prompts.py`、`ima_archive_prepare.py`、`ima_put_collections.py`、`rebuild_taiben_xlsx.py`。
- `ima_archive_prepare.py` / `ima_put_collections.py` 不再含预签名 URL，改从环境变量 `IMA_CREATED_URLS` / `IMA_COLLECTION_URLS` 读取；未配置时只生成/跳过上传。
- `make_heroes_v2_sheets.py`、`make_rest_sheets.py` 仍 `sys.path` 到项目外 `.workbuddy`，不保证可复现。
- `build_reader.py` 的版式骨架已内置为 `06_生成脚本/版式骨架/阅读页骨架.html`（含 head/CSS/nav/toast/GROUPS/阅读脚本，正文处留 `<!--SECTIONS-->` 占位），不再依赖仓库外文件；2026-11-23 复跑输出与 `08_正文/鹏城属相局_阅读页.html` **MD5 相同**。改版式请改骨架，不要在脚本里拼 HTML。
- `batch_remove_wm.py` 实为瑞兽项目脚本（`0视觉资产库/十二生肖`），不属于本书；保留仅为追溯，**不要运行**。
- `assets_md5.py` 与 `upload_assets.py` 的扫描/计划/台账回填部分**零依赖**；只有真正上云才需要 SDK（`cos-python-sdk-v5` 或 `boto3`）。两者 2026-11-23 已用 11 件假素材在 `provider=local` 下跑通：首传、二次运行按 MD5 跳过、`--verify` 能检出被篡改的副本。操作步骤见 `03_成品视觉/资产登记与上云操作手册.md`。
- 本目录另有 `版式骨架/阅读页骨架.html`（唯一非 py 文件）；它不是脚本，不要删除，否则 `build_reader.py` 会报"缺版式骨架"。
- 其余含盘符路径的脚本大多读写 `04_原始素材/`、`05_去水印素材/`、`03_成品视觉/`，这些目录未随 Git 入库；换机运行时需先补素材并逐脚本改根路径。

## 四、运行示例

```bash
cd 鹏城属相局
python3 06_生成脚本/build_reader.py
python3 06_生成脚本/make_manhua_prompts.py
python3 06_生成脚本/make_ep1_prompts_v2.py

# COS 配好之后先自检，再传
python3 06_生成脚本/check_cos_setup.py --env-file D:/keys/cos.env

# 资产登记（零依赖，先干跑）
python3 06_生成脚本/assets_md5.py --root D:/鹏城属相局
python3 06_生成脚本/upload_assets.py --root D:/鹏城属相局 --provider local --target D:/mirror
```
