# -*- coding: utf-8 -*-
"""生成第 1 集《删帖人》79 镜首/尾帧缺口清单（md + csv）。

用法：python make_ep1_frame_gaps.py
输入：15_漫剧制作/第一集_分镜表_v2.md（79 镜单元）
输出：15_漫剧制作/首帧成品/第01集/首尾帧缺口清单.md / .csv

判定口径：
- 双帧：镜头内有明确的空间位移或姿态终点（起身、拎包、推门、走远、抬头、回头、
  转身、竖领、扯牌、搭抹布、指窗外、合本），单帧无法约束终点，必须给首帧 + 尾帧。
- 单帧：空镜、固定机位的对话近景/中景、表情或眼神微变、道具与屏幕特写、
  循环往复的微动作（摩挲、敲键、打字、擦机器），靠文字描述动作即可。
"""
import csv
import os
import re
import time

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))  # 项目根
SRC = os.path.join(BASE, "15_漫剧制作", "第一集_分镜表_v2.md")
OUT_DIR = os.path.join(BASE, "15_漫剧制作", "首帧成品", "第01集")
OUT_MD = os.path.join(OUT_DIR, "首尾帧缺口清单.md")
OUT_CSV = os.path.join(OUT_DIR, "首尾帧缺口清单.csv")

# 需要首帧 + 尾帧的镜号 -> 尾帧关键点
DUAL = {
    "11": "抹布已搭上右肩，手放下、身体站直，脸上是「啧」完的无奈",
    "14": "头已抬起，视线正对罗喜方向，下颌微抬，眼神对上",
    "18": "头已低回，视线落回屏幕，肩线放松下沉",
    "22": "身体已转向货架、背对镜头，双手把饭团摆进第二层，上身略前倾",
    "25": "笔记本已合上、屏幕全黑，上身略后靠；罗喜已回头看向他",
    "27A": "起身完成，包已夹在腋下，身体转向出口方向",
    "29A": "包已拎在右手，右肩抬起，重心前移准备走",
    "33": "已走到店门内侧，背影落在画面右侧，手搭在玻璃门边",
    "35": "已停步并转身，正面朝镜头，白光打在脸上",
    "41": "右臂抬起指向窗外，指尖朝街道方向（注意手部结构）",
    "45": "门已推开，身体半出画，雨已打湿肩头",
    "46": "人已走进雨里，背影退到中景深处，风衣下摆扬起",
    "50": "领子已竖起，下巴埋进领口，双手放下",
    "59": "玉牌已从领口扯出，垂在胸前，红绳绷直",
    "66": "头已抬起，视线扫向街道右侧，上身略前倾",
    "69B": "头已抬起，视线向上看雨，眼睛半闭",
    "70": "玉牌已塞回领口，身体转向街角，正走出画面边缘",
}

DONE_FALLBACK = {"3", "6", "10", "71"}  # 首帧兜底（目录扫描失败时用）


def norm_id(raw):
    m = re.match(r"^0*([0-9]+)([AB]?)$", raw.strip())
    return m.group(1) + m.group(2) if m else raw


def scan_done():
    """扫描成品目录，返回（已有首帧集合, 已有尾帧集合）。"""
    first, tail = set(), set()
    if not os.path.isdir(OUT_DIR):
        return set(DONE_FALLBACK), set()
    for name in os.listdir(OUT_DIR):
        m = re.match(r"^镜([0-9]+[AB]?)_.*_2K\.png$", name)
        if m and os.path.isfile(os.path.join(OUT_DIR, name)):
            first.add(norm_id(m.group(1)))
    tail_dir = os.path.join(OUT_DIR, "尾帧")
    if os.path.isdir(tail_dir):
        for name in os.listdir(tail_dir):
            m = re.match(r"^镜([0-9]+[AB]?)_尾帧_2K\.png$", name)
            if m:
                tail.add(norm_id(m.group(1)))
    return first, tail

# 优先级：P1 双帧人物动作 / P2 有台词人物镜 / P3 空镜·道具·屏幕
P3_PATTERN = re.compile(r"无人物|玉牌|手机屏幕|笔记本屏幕|桌面|货架|街道·陆则主观")


def parse_rows():
    with open(SRC, "r", encoding="utf-8") as f:
        lines = f.read().splitlines()
    start = None
    for idx, line in enumerate(lines):
        if line.startswith("| 镜号 |"):
            start = idx
            break
    rows = []
    for line in lines[start + 1:]:
        if not line.startswith("|"):
            break
        cells = [c.strip() for c in line.split("|")]
        if len(cells) < 11 or not re.match(r"^[0-9]+[AB]?$", cells[1]):
            continue
        rows.append({
            "id": cells[1],
            "scene": cells[2],
            "shot": cells[3],
            "move": cells[6],
            "dur": cells[7],
            "line": cells[5],
            "note": cells[10],
        })
    return rows


def build():
    rows = parse_rows()
    first_done, tail_done = scan_done()
    out = []
    for r in rows:
        need = 2 if r["id"] in DUAL else 1
        have_first = 1 if r["id"] in first_done else 0
        have_tail = 1 if r["id"] in tail_done else 0
        gap = need - have_first - have_tail
        if have_first and (need == 1 or have_tail):
            pri = "P0 已完成"
        elif r["id"] in DUAL:
            pri = "P1 双帧"
        elif P3_PATTERN.search(r["scene"]) or "空镜" in r["shot"] or r["line"].startswith("无"):
            pri = "P3 空镜/道具"
        else:
            pri = "P2 人物对话"
        out.append({
            "集": 1,
            "镜号": r["id"],
            "场景": r["scene"],
            "景别": r["shot"],
            "运镜": r["move"],
            "时长s": r["dur"],
            "需帧": need,
            "已有首帧": have_first,
            "已有尾帧": have_tail,
            "缺口": gap,
            "尾帧关键点": DUAL.get(r["id"], "—（单帧够用）"),
            "优先级": pri,
        })
    return out


def write_csv(items):
    with open(OUT_CSV, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(items[0].keys()))
        w.writeheader()
        w.writerows(items)


def write_md(items):
    total = len(items)
    need_all = sum(i["需帧"] for i in items)
    have_first = sum(i["已有首帧"] for i in items)
    have_tail = sum(i["已有尾帧"] for i in items)
    gap_all = sum(i["缺口"] for i in items)
    dual = [i for i in items if i["需帧"] == 2]
    gap_first = total - have_first
    gap_last = len(dual) - have_tail
    done_ids = "、".join(i["镜号"] for i in items if i["优先级"].startswith("P0"))
    tail_done_ids = "、".join(i["镜号"] for i in dual if i["已有尾帧"])

    lines = []
    lines.append("# 第 01 集《删帖人》首帧 / 尾帧缺口清单\n")
    lines.append("> 生成时间：" + time.strftime("%Y-%m-%d") + "（脚本自动扫描成品目录，重跑即刷新进度）　|　依据：`../../第一集_分镜表_v2.md`（79 镜单元）")
    lines.append("> 生成脚本：`../../../06_生成脚本/make_ep1_frame_gaps.py`（改口径请改脚本重跑，勿手改本文件）")
    lines.append("> 配套：`首帧清单.md`（首帧规格与出图链路）、`尾帧/`（已完成的尾帧 2K）\n")

    lines.append("## 一、总量\n")
    lines.append("| 项 | 数量 | 说明 |")
    lines.append("|---|---|---|")
    lines.append(f"| 镜头单元 | **{total}** | 72 个原镜号 + 7 组 A/B 拆分，总时长 266s |")
    lines.append(f"| 首帧需求 | {total} | 每镜至少一张 |")
    lines.append(f"| 尾帧需求 | {len(dual)} | 有位移或姿态终点的镜头 |")
    lines.append(f"| 合计需出图 | **{need_all}** | {total} 首 + {len(dual)} 尾 |")
    lines.append(f"| 已完成 | {have_first + have_tail} | 首帧 {have_first} 张（镜 {done_ids}）+ 尾帧 {have_tail} 张（镜 {tail_done_ids or '—'}） |")
    lines.append(f"| **缺口** | **{gap_all}** | 首帧缺 {gap_first} 张、尾帧缺 {gap_last} 张 |\n")

    lines.append("## 二、判定口径\n")
    lines.append("**必须双帧**：镜头内有明确空间位移或姿态终点——起身、拎包、推门、走远、抬头、回头、转身、竖领、扯牌、搭抹布、指窗外、合本。这些动作单靠首帧 + 文字描述，终点容易飘（手部崩、人走形、道具变形）。\n")
    lines.append("**单帧够用**：空镜与无人物镜、固定机位的对话近景/中景、表情或眼神微变、道具与屏幕特写、循环往复的微动作（敲键、打字、擦机器、摩挲断口）。这类镜头画面几乎不变，动态交给文字与运镜即可。\n")
    lines.append("**帧链省量**：同场景、同机位、同景别连续的两镜，上一镜尾帧可直接当下一镜首帧。本集只有镜 23（空镜·角落座位）→ 镜 24（同机位「好了。」）一处可用，其余连续镜都换了景别，省不出来。\n")

    lines.append("## 三、分批执行\n")
    lines.append("| 批次 | 范围 | 张数 | 目的 |")
    lines.append("|---|---|---|---|")
    p0 = sum(1 for i in items if i["优先级"].startswith("P0"))
    lines.append("| P0 | 已完成 | {n} | 首帧 + 尾帧已齐 |".format(n=p0))
    p1_first_gap = sum(1 for i in items if i["需帧"] == 2 and not i["已有首帧"])
    lines.append("| P1 | {n} 个双帧镜 | 首帧缺 {a} 张 / 尾帧缺 {b} 张 | 先把动作终点锁死，避免返工 |".format(n=len(dual), a=p1_first_gap, b=gap_last))
    p2 = sum(1 for i in items if i["优先级"].startswith("P2"))
    p3 = sum(1 for i in items if i["优先级"].startswith("P3"))
    lines.append("| P2 | 人物对话近景/中景（单帧） | {p2} | 出片主干 |".format(p2=p2))
    lines.append("| P3 | 空镜、道具、屏幕特写 | {p3} | 最后回填，容错最高 |\n".format(p3=p3))

    lines.append("## 四、逐镜清单\n")
    lines.append("| 镜号 | 场景 | 景别 | 运镜 | 时长 | 需帧 | 已有首 | 已有尾 | 缺口 | 尾帧关键点 | 优先级 |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|")
    for i in items:
        lines.append("| {镜号} | {场景} | {景别} | {运镜} | {时长s} | {需帧} | {已有首帧} | {已有尾帧} | {缺口} | {尾帧关键点} | {优先级} |".format(**i))
    lines.append("")

    lines.append("## 五、成本与时间\n")
    lines.append("- 单张成本：出图 1 次（人物镜平均需 1.5–2 次抽卡）+ 2K 放大 + 去水印，约 1–2 分钟")
    lines.append(f"- 缺口 {gap_all} 张，纯跑图约 **{max(1, round(gap_all / 30, 1))}–{max(1, round(gap_all / 20, 1))} 小时**（按 20–30 张/小时，不含人工筛选与返工）")
    lines.append("- 尾帧优先：动作端点定了，首帧才好对位，返工最少")

    with open(OUT_MD, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))


if __name__ == "__main__":
    items = build()
    write_csv(items)
    write_md(items)
    print(f"OK rows={len(items)} md={OUT_MD}")
