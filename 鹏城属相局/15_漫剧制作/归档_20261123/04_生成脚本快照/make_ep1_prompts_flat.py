# -*- coding: utf-8 -*-
"""把 第一集_视频提示词_分时段运镜版.md 拼成「一镜一段、可直接复制」的纯文本提示词文档。

输出：15_漫剧制作\第一集_全分镜提示词_可复制版.md
"""
import re, os

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "..", "15_漫剧制作", "第一集_视频提示词_分时段运镜版.md")
OUT = os.path.join(HERE, "..", "15_漫剧制作", "第一集_全分镜提示词_可复制版.md")

text = open(SRC, encoding="utf-8").read()
blocks = re.split(r"(?m)^## 镜 ", text)[1:]

def grab(block, label):
    m = re.search(r"(?m)^\*\*%s\*\*[：:]\s*(.*)$" % label, block)
    return m.group(1).strip() if m else ""

rows = []
for b in blocks:
    head = b.split("\n", 1)[0].strip()
    sid, shot, gear, dur, move = [x.strip() for x in head.split("｜")]
    refs = grab(b, "参考素材").replace("｜", "；").replace("`", "")
    locks = grab(b, "锁定").replace("`", "").replace("**", "")
    neg = grab(b, "负面").replace("**", "")
    line = grab(b, "口型")
    sound = grab(b, "声音")
    # 整段风格串：标题行之后的第一段正文
    body = b.split("**整段风格串（复制时接在分段描述之后）**：", 1)
    style = ""
    if len(body) == 2:
        style = body[1].strip().split("\n\n", 1)[0].strip()
    # 分时段运镜：引用块里的三行合并成一段
    segs = re.findall(r"(?m)^> (.+)$", b)
    seg_text = "\n".join(re.sub(r"\*\*", "", s).strip() for s in segs)

    lines = []
    lines.append("【镜 %s｜%s｜%s｜%s｜%s】" % (sid, shot, gear, dur, move))
    lines.append("参考素材：%s。" % refs)
    if "无人物" in locks:
        keep = "时长 %s，竖屏 9:16，半写实 CG 短剧镜头；本镜无人物，场景与道具保持不变。" % dur
    else:
        keep = "时长 %s，竖屏 9:16，半写实 CG 短剧镜头；首帧用本镜定稿 2K 图，全程保持不变脸、不换装、不换道具。" % dur
    lines.append(keep)
    lines.append("锁定：%s。" % locks)
    lines.append(style)
    lines.append("分时段运镜：" + seg_text)
    if line:
        lines.append("口型：" + line + "。")
    lines.append(sound + "。")
    lines.append("负面：" + neg + "。")
    rows.append("\n".join(lines))

head_text = """# 第 01 集《删帖人》全分镜提示词 · 可复制版

> 来源：`第一集_视频提示词_分时段运镜版.md`（由 `06_生成脚本/make_ep1_prompts_flat.py` 拼接，勿手改本文件）
> 规模：**79 镜 / 266 秒**，全部竖屏 **9:16**，2K 首帧 1440×2560。
> 用法：每个代码块就是一条完整提示词，一镜复制一次；首帧用该镜的 2K 定稿图，时长按标题里的值设，**整段一次生成**，不要按段落拆成多条。
> 结构：状态行 → 参考素材 → 锁定 → 整段风格串 → 分时段运镜 → 口型 → 声音 → 负面。

"""

out = [head_text]
for r in rows:
    out.append("```text\n" + r + "\n```\n")
open(OUT, "w", encoding="utf-8").write("\n".join(out))
print("OK shots=%d out=%s chars=%d" % (len(rows), OUT, len("\n".join(out))))
