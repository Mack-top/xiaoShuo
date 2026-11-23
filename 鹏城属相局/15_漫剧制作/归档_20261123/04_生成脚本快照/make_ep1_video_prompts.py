# -*- coding: utf-8 -*-
"""生成第 1 集《删帖人》79 镜「分时段运镜」视频提示词（md）。

用法：python make_ep1_video_prompts.py
输入：15_漫剧制作/第一集_分镜表_v2.md（镜号/场景/景别/画面/动作/运镜/时长/档位/声音）
      15_漫剧制作/第一集_提示词_v2.md（每条整段风格串）
      15_漫剧制作/首帧成品/第01集/（实际文件名，用于写参考图）
输出：15_漫剧制作/第一集_视频提示词_分时段运镜版.md

设计原则：
- 每条按自身时长切 2–3 段（正反打切 3 段含 A/B 面），每段写清「镜位 + 画面/动作 + 运镜动作 + 台词口型」；
- 运镜句式按 缓推/固定/微推/跟移/正反打/快速摇 分派，景别句式按 远景→大特写 分派，避免 79 条读起来一个腔；
- 首帧、尾帧文件名按实际目录解析，双帧镜直接给两张参考图；
- 全部竖屏 9:16（本项目为短剧竖屏，不随横版示例改画幅）。
"""
import os
import re
import json

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIR = os.path.join(BASE, "15_漫剧制作")
SHEET = os.path.join(DIR, "第一集_分镜表_v2.md")
PROMPT_MD = os.path.join(DIR, "第一集_提示词_v2.md")
FRAME_DIR = os.path.join(DIR, "首帧成品", "第01集")
OUT = os.path.join(DIR, "第一集_视频提示词_分时段运镜版.md")

SCENE_REF = {
    "便利店": "`场景氛围/SC-SCENE-001_深夜便利店_净版锚点_2K.png`",
    "街道": "`首帧成品/第01集/镜58_雨街全景_2K.png`（同一街区的街区/雨夜锚点）",
    "街边屋檐": "`首帧成品/第01集/镜58_雨街全景_2K.png`（同一街区的街区/雨夜锚点）",
    "玻璃门": "`首帧成品/第01集/镜71_玻璃门无相_2K.png`",
    "桌面": "`首帧成品/第01集/镜12_指尖离键_2K.png`（桌面与键盘锚点）",
}

LOCK_LU = ("陆则：21 岁、182cm，**虹膜浅蓝灰**（不得改深褐/琥珀/黑），仅左眉尾一道极淡旧疤（"
           "不得出现其他疤痕、划痕、十字纹），深灰呢料双排扣长风衣＋黑衬衫，玉牌除镜 59–62、70 外不外露")
LOCK_LUO = ("罗喜：四十多岁、九年店龄，圆脸利落短发、发根灰丝，眼角细纹与法令纹保留，"
            "浅色棉布围裙；**不得减龄、不得磨皮**")

SCENE_LOCK = {
    "store": "便利店：货架只放纯色块包装，无文字/价签/条码；玻璃门无贴纸无海报；冷白顶光",
    "street": "街区：雨夜、湿反光、霓虹只作色块与光斑，不出现可读招牌字",
    "desk": "桌面：旧笔记本、键盘磨白、单侧暖冷混合光，屏幕无可读界面",
}

NEG = ("无字幕、无字卡、无 UI、无数字光幕、无体面值数字、无相痕、无属相虚影、无水印；"
       "不换脸、不换装、不换发型、道具不变形、不多手指、不出现第二个人影或多余肢体；"
       "不做一招一停、不做静态摆拍、不做无动机瞬移")

# ---------- 解析分镜表 ----------
rows = []
with open(SHEET, encoding="utf-8") as f:
    text = f.read()

for line in text.splitlines():
    if not line.startswith("|"):
        continue
    cells = [c.strip() for c in line.strip().strip("|").split("|")]
    if len(cells) < 9:
        continue
    sid = cells[0]
    if not re.match(r"^\d+[AB]?$", sid):
        continue
    rows.append({
        "id": sid,
        "scene": cells[1],
        "shot": cells[2],
        "pic": cells[3],
        "act": cells[4],
        "move": cells[5],
        "dur": float(re.sub(r"[^\d.]", "", cells[6]) or 0),
        "gear": cells[7],
        "sound": cells[8],
        "note": cells[9] if len(cells) > 9 else "",
    })

# ---------- 解析提示词整段 ----------
chunks = re.split(r"(?m)^## 镜\s*", text_prompt := open(PROMPT_MD, encoding="utf-8").read())
prompts = {}
for c in chunks:
    m = re.match(r"^([0-9]+[AB]?)\s*｜", c)
    if not m:
        continue
    code = re.search(r"```\r?\n(.+?)\r?\n```", c, re.S)
    if code:
        prompts[m.group(1)] = code.group(1).strip()

# ---------- 实际文件名 ----------
frame_map, tail_map = {}, {}
for fn in os.listdir(FRAME_DIR):
    if not fn.lower().endswith(".png"):
        continue
    m = re.match(r"^镜([0-9]+[AB]?)_", fn)
    if m:
        key = m.group(1)
        if key.isdigit():
            key = str(int(key))
        frame_map[key] = fn
for fn in os.listdir(os.path.join(FRAME_DIR, "尾帧")):
    m = re.match(r"^镜([0-9]+[AB]?)_", fn)
    if m:
        key = m.group(1)
        if key.isdigit():
            key = str(int(key))
        tail_map[key] = fn

# ---------- 运镜句式 ----------
def move_phrases(move, d, seg):
    """返回 (起幅, 推进, 落幅) 三段的运镜描述。"""
    if "→" in move:
        a, b = move.split("→", 1)
        m1 = move_phrases(a.strip(), d, seg)
        m2 = move_phrases(b.strip(), d, seg)
        return (m1[0],
                "跟移到位后机位**锁死**、不再位移，让主体继续走远、把画面留出空处",
                "机位不动，主体走出画框后画面留空 0.2–0.3 秒再切")
    if move == "缓推":
        return ("从起幅机位开始**匀速前推**，前 0.3 秒速度还没起来，画面几乎看不出动",
                "**匀速前推**不停顿，推速约每秒 2–3% 画幅，主体始终保持同一画面位置",
                "推到预定机位后**减速停稳**，最后 0.3 秒完全静止，留给剪辑点")
    if move == "微推":
        return ("机位已就位，只有**极缓推近**，幅度控制在 3–5% 画幅，观众只觉得“越来越近”但说不出在推",
                "继续**极缓推近**，把注意力压到眼睛/手部/道具上，节奏跟着台词走",
                "推到最近点**停住**，不回收、不拉远，让情绪停在画面上")
    if move == "跟移":
        return ("机位先跟着主体**起步**，主体在画面同一位（下三分之一或右三分之一）开始移动",
                "**横向/纵向跟随**主体位移，机身与主体保持相对距离不变，背景连续滑动，不出现跳格",
                "主体到位后机位**缓停**，跟移余势留 0.2 秒自然收住")
    if move == "固定":
        return ("**机位锁死**在三脚架上，只留呼吸级微动（±2px），先给 0.3 秒让观众看清空间",
                "机位**不动**，变化全部交给光与细节：雨丝、蒸汽、灯管的轻微呼吸、布料的自然垂坠",
                "结尾**不动**，画面停在最后姿态上，不推不拉，方便硬切")
    if move.startswith("正反打"):
        return ("先给 **A 面**：说话人在画面一侧，视线朝预留的对话空间，机位与轴线成 30°",
                "在句读处**硬切到 B 面**：听者的反应，机位与 A 面成 30° 轴线关系，绝不越轴",
                "**切回收口**：留 0.2–0.3 秒静止反应，让上一句落地")
    if move == "快速摇":
        return ("**甩摇起幅**：镜头从一侧快速摇出，前 3 帧有轻微拖影，落点稳在主体上",
                "**摇到位即停**，不来回找构图；用摇的惯性带动视线，主体始终在画面内",
                "**落幅定住**，把观众视线交给主体接下来的动作")
    return ("机位稳定",
            "机位保持稳定，变化交给表演",
            "收势停稳")

def shot_phrase(shot, has_person=True, no_face=False):
    s = shot
    if no_face and "特写" in s:
        return "手部大特写：手或物件占满画幅 90%，不出现面部，景深极浅，背景化成色斑"
    if "空镜" in s:
        if has_person:
            return "空镜：以环境为主体，人物只以背影或局部出现在画内，不做正面表演"
        return "空镜：无人物，只留环境与“刚刚有人在这里”的痕迹"
    if not has_person:
        if "大特写" in s:
            return "大特写·空镜：局部细节占满画幅，无人物，只有道具与光"
        if "特写" in s:
            return "特写·空镜：物件占画幅 70%，无人物"
        if "全景" in s:
            return "全景·空镜：先把整块空间立起来，无人物，靠光与雨/灯建立时间感"
        if "远景" in s:
            return "远景·空镜：环境为主，主体只占画幅 1/4 以内，先立空间"
        return "空镜：无人物，只留环境与“刚刚有人在这里”的痕迹"
    if "大特写" in s:
        return "大特写：局部占满画幅 90%，景深极浅，背景化成色斑"
    if "特写" in s:
        return "特写：面部或道具占画幅 70% 以上，眼睛/手是唯一信息源"
    if "中近景" in s:
        return "中近景：胸线以上，肩线与表情为主，保留一点环境边缘"
    if "近景" in s:
        return "近景：肩线以上，眼神与口型是主要信息"
    if "中景" in s:
        return "中景：腰线以上（或双人关系构图），保留手部动作与台面/门框关系"
    if "全景" in s:
        return "全景：人物全身在画内，人与环境的关系一次交代清楚"
    if "远景" in s:
        return "远景：环境为主，主体只占画幅 1/4 以内，先立空间"
    return "中景：腰线以上，保留手部动作"

def scene_key(scene, pic):
    if "玻璃门" in scene or "玻璃门" in pic:
        return "glass"
    if "桌面" in scene or "笔记本屏幕" in scene:
        return "desk"
    if "街道" in scene:
        return "street"
    if "街边屋檐" in scene:
        return "street"
    if "店内" in scene or "柜台" in scene or "咖啡机" in scene or "货架" in scene or "角落座位" in scene or "门口" in scene:
        return "store"
    return "store"

def who(pic, act):
    t = pic + act
    return ("陆则" in t, "罗喜" in t)

def segments(dur, move):
    if move.startswith("正反打"):
        return [(0.0, round(dur * 0.42, 1), "A 面"),
                (round(dur * 0.42, 1), round(dur * 0.82, 1), "B 面"),
                (round(dur * 0.82, 1), dur, "收口")]
    if dur <= 2.0:
        return [(0.0, round(dur * 0.30, 1), "起幅"),
                (round(dur * 0.30, 1), round(dur * 0.80, 1), "主体"),
                (round(dur * 0.80, 1), dur, "落幅")]
    return [(0.0, round(dur * 0.25, 1), "起幅"),
            (round(dur * 0.25, 1), round(dur * 0.72, 1), "主体"),
            (round(dur * 0.72, 1), dur, "落幅")]

def fmt(t):
    return ("%.1f" % t)

def build(row):
    sid, dur, move = row["id"], row["dur"], row["move"]
    pic, act, sound = row["pic"], row["act"], row["sound"]
    lead = prompts.get(sid, "").replace("正反打，正反打剪辑", "正反打剪辑").replace("正反打，正反打", "正反打")
    t = pic + "｜" + act + "｜" + lead
    has_lu = "陆则" in t
    has_luo = "罗喜" in t
    # 明写“画面内无人物”的空镜；若同段提到背影/手，说明人仍局部在画内
    bare = ("画面内无人物" in t) or ("无人物" in t and "手" not in t and "背影" not in t)
    no_face = ("不出现面部" in t) or ("只出现陆则的手" in t)
    has_person = (has_lu or has_luo) and not bare

    # 参考素材
    refs = []
    if sid in frame_map:
        refs.append("首帧 `" + frame_map[sid] + "`")
    if sid in tail_map:
        refs.append("尾帧 `尾帧/" + tail_map[sid] + "`")
    sk = scene_key(row["scene"], pic)
    if sk == "glass":
        refs.append("门体参考 `镜71_玻璃门无相_2K.png`")
    elif sk == "desk":
        refs.append("桌面参考 `镜12_指尖离键_2K.png`")
    elif sk == "street":
        refs.append("街区参考 `镜58_雨街全景_2K.png`")
    else:
        refs.append("场景参考 `场景氛围/SC-SCENE-001_深夜便利店_净版锚点_2K.png`")
    # 同一文件不重复引用（例如镜 71 的首帧本身就是门体参考）
    seen, uniq = set(), []
    for r in refs:
        fn = re.search(r"`([^`]+)`", r)
        key = fn.group(1) if fn else r
        if key in seen:
            continue
        seen.add(key)
        uniq.append(r)
    refs = uniq

    locks = []
    if has_person and has_lu:
        locks.append(LOCK_LU)
    if has_person and has_luo:
        locks.append(LOCK_LUO)
    if not has_person:
        locks.append("本镜无人物，只锁场景与道具，不得凭空加人")
    locks.append(SCENE_LOCK.get(sk, SCENE_LOCK["store"]))

    moves = move_phrases(move, dur, None)
    sh = shot_phrase(row["shot"], has_person, no_face)
    segs = segments(dur, move)

    # 台词 / 口型
    if "内心" in act:
        line_note = "内心独白走画外（口型闭合，只做眼神与呼吸，不做说话动作）"
    elif "「" in act:
        line_note = "台词口型同步，句末即停，不留拖音"
    else:
        line_note = ""

    empty_like = "空镜" in row["shot"]

    # 起幅的环境描述：空镜用画面内容，人物镜用“人与位置”
    subjective = ("主观" in row["scene"]) or ("主观" in pic) or ("主观" in row["shot"])
    if empty_like:
        open_env = "先把空间的“空”与画内那道背影/残留物交代清楚"
    elif subjective:
        open_env = "主观视点：机位就是画内角色的眼睛高度，前景虚化，视线之外的画框边留一点遮挡"
    elif no_face:
        open_env = "先把手/物件的位置、光位与指腹细节交代清楚，画面不带脸"
    elif has_person:
        open_env = "先把人物的位置、朝向与画面留白交代清楚"
    else:
        open_env = pic

    lines = []
    # 落幅用的短动作：截掉台词、括号说明，只留可见的收势
    settle = re.split(r"「|（|／|；内心|\u3002内心", act)[0].strip("，。；：: ")
    if len(settle) < 2 or settle in ("无动作", "无人物动作", "无人物", "内心", "画外内心独白"):
        settle = "画面维持不动"
    for i, (t0, t1, name) in enumerate(segs):
        seg_move = moves[min(i, 2)]
        if not has_person:
            seg_move = seg_move.replace("、布料的自然垂坠", "")
        if i == 0:
            txt = "%s；%s；%s" % (sh, open_env, seg_move)
        elif i == len(segs) - 1:
            if subjective:
                txt = "落幅：视线保持不动，画内只剩对方细微的呼吸与手部停顿；%s" % seg_move
            elif move.startswith("正反打"):
                txt = "落幅：上一句的音落定，肩线/手部不再发力；%s" % seg_move
            elif settle == "画面维持不动":
                txt = "落幅：%s，不加新的动作与画外事件；%s" % (settle, seg_move)
            elif has_person:
                txt = "落幅：%s，收势停住、肩线/手部不再发力；%s" % (settle, seg_move)
            else:
                txt = "落幅：环境保持静止，不给新的画外事件；%s" % seg_move
        else:
            if empty_like:
                txt = "环境与光：%s；人物保持背影静立、不做正面表演；%s" % (pic, seg_move)
            elif has_person:
                txt = "动作与表演：%s；%s" % (act, seg_move)
                if "内心" in act:
                    txt += "；本段内心独白起口，口型闭合"
                elif "「" in act:
                    txt += "；本段台词走完，口型与语气对齐"
            else:
                txt = "环境与光：%s；%s" % (pic, seg_move)
        lines.append("%s–%ss：%s" % (fmt(t0), fmt(t1), txt))

    sound_line = sound if sound and sound != "—" else "环境声为主，不给音乐重音"
    return {
        "head": "## 镜 %s｜%s｜%s 档｜%ss｜%s" % (sid, row["shot"], row["gear"], ("%g" % dur), move),
        "refs": "**参考素材**：" + "｜".join(refs),
        "locks": "**锁定**：" + "；".join(locks),
        "lead": lead,
        "timeline": lines,
        "line": ("**口型**：" + line_note) if line_note else "",
        "sound": "**声音**：" + sound_line + "；同期声为主，不加旁白、不加字幕",
        "neg": "**负面**：" + NEG,
    }

out = []
out.append("# 第 01 集《删帖人》视频提示词 · 分时段运镜版（79 镜）")
out.append("")
out.append("> 生成脚本：`06_生成脚本/make_ep1_video_prompts.py`（可复现，勿手改本文件）｜依据：`第一集_分镜表_v2.md` + `第一集_提示词_v2.md`")
out.append("> **画幅说明**：本项目是短剧**竖屏 9:16**，全部 79 条按 9:16 出片。参考的横版 16:9 剑舞示例只借句式与分段写法，不借画幅；若要横版二创另出一版。")
out.append("> 用法：每镜整段复制进即梦/可灵的「AI 生视频」，**首帧用本镜已定稿的 2K 图当首帧与唯一参考**，时长按镜号给的值设，分段描述只作运镜与节奏指令，不要拆成多条生成。")
out.append("")
out.append("## 通用模板（每条都适用）")
out.append("")
out.append("```")
out.append("使用【本镜首帧图】作为视频首帧、唯一角色参考与场景参考，生成约 N 秒、竖屏 9:16 的半写实 CG 短剧镜头。")
out.append("严格保持同一张脸、同一发型、同一身材比例、同一套服装、同一件道具，全程不变脸、不换装、不换道具。")
out.append("场景的布光、材质、雨势、货架摆位保持稳定；人物带冷蓝边缘轮廓光。")
out.append("半写实 CG、PBR 写实材质、哑光加清漆、电影级空间光影；无对白字幕，只有同期声。")
out.append("禁止：一招一停、静态摆拍、连续面部特写、无动机瞬移、变脸、换装、武器/道具变形、多余肢体。")
out.append("```")
out.append("")
out.append("---")
out.append("")

for row in rows:
    b = build(row)
    out.append(b["head"])
    out.append("")
    out.append(b["refs"])
    out.append("")
    out.append(b["locks"])
    out.append("")
    if b["lead"]:
        out.append("**整段风格串（复制时接在分段描述之后）**：")
        out.append("")
        out.append(b["lead"])
        out.append("")
    out.append("**分时段运镜**：")
    out.append("")
    for ln in b["timeline"]:
        out.append("> " + ln)
    out.append("")
    if b["line"]:
        out.append(b["line"])
        out.append("")
    out.append(b["sound"])
    out.append("")
    out.append(b["neg"])
    out.append("")
    out.append("---")
    out.append("")

with open(OUT, "w", encoding="utf-8") as f:
    f.write("\n".join(out))

print("OK shots=%d out=%s chars=%d" % (len(rows), OUT, sum(len(x) for x in out)))
