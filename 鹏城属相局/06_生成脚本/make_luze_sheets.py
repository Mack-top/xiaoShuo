# -*- coding: utf-8 -*-
"""Generate Lu Ze's two format sheets.
Layout parameters are copied verbatim from make_unified_sheets.py (设定表_图1格式)
and make_anchor_cards.py (锚点卡); ONLY content fields are swapped for the character.
"""
from PIL import Image, ImageDraw, ImageFont
import os, re

ROOT = r"D:\Work\xiaoshuo\shenMiFuSu"
GEN = os.path.join(ROOT, "鹏城属相局", "05_去水印素材", "陆则")
OUT = os.path.join(ROOT, "鹏城属相局", "03_成品视觉", "主角")
os.makedirs(OUT, exist_ok=True)

SRC = os.path.join(GEN, "src_clean.png")
MULTI = os.path.join(GEN, "multi_clean.png")
DETAILS = os.path.join(GEN, "details_clean.png")

# ============ SHEET 1 : 设定表_图1格式 (parameters identical to template) ============
F_KAI = r"C:\Windows\Fonts\simkai.ttf"
F_HEI = r"C:\Windows\Fonts\simhei.ttf"
F_YA = r"C:\Windows\Fonts\msyh.ttc"
f_title = ImageFont.truetype(F_KAI, 46)
f_sec = ImageFont.truetype(F_HEI, 20)
f_lab = ImageFont.truetype(F_YA, 13)
f_small = ImageFont.truetype(F_YA, 11)
BG = (200, 200, 200)
INK = (20, 20, 20)
SUB = (70, 70, 70)


def fit(im, box, cover=True):
    im = im.convert("RGB")
    bw, bh = box[2] - box[0], box[3] - box[1]
    iw, ih = im.size
    if cover:
        scale = max(bw / iw, bh / ih)
    else:
        scale = min(bw / iw, bh / ih)
    nw, nh = int(iw * scale), int(ih * scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    if cover:
        left = (nw - bw) // 2
        top = (nh - bh) // 2
        return im.crop((left, top, left + bw, top + bh))
    canvas = Image.new("RGB", (bw, bh), BG)
    canvas.paste(im, ((bw - nw) // 2, (bh - nh) // 2))
    return canvas


def skeleton(d, box, color=(60, 60, 60)):
    x, y, w, h = box
    cx, cy = x + w / 2, y + h / 2
    s = min(w, h) / 100
    pts = [
        (cx - 34*s, cy - 24*s), (cx - 10*s, cy - 30*s), (cx + 18*s, cy - 26*s),
        (cx + 36*s, cy - 16*s), (cx + 28*s, cy + 6*s), (cx + 8*s, cy + 16*s),
        (cx - 18*s, cy + 14*s), (cx - 32*s, cy + 2*s),
    ]
    for i in range(len(pts)):
        d.line((pts[i], pts[(i+1) % len(pts)]), fill=color, width=2)
    for px, py in [pts[0], pts[2], pts[4], pts[6]]:
        d.ellipse((px-5*s, py-5*s, px+5*s, py+5*s), outline=color, width=2)
    for px, py in [(cx-24*s, cy-28*s), (cx+26*s, cy-20*s), (cx+20*s, cy+18*s), (cx-22*s, cy+16*s)]:
        d.line((px, py, px + (6*s if px < cx else -6*s), py + 28*s), fill=color, width=3)
    d.text((x+4, y+h-18), "骨骼 / 肌肉走向示意", font=f_small, fill=SUB)


def human_scale(d, box):
    """Same position/size as template's human_dog_scale; adapted to human only."""
    x, y, w, h = box
    d.line((x+10, y+h-18, x+w-10, y+h-18), fill=(80, 80, 80), width=2)
    hx = x + 90
    d.ellipse((hx-12, y+28, hx+12, y+58), outline=(60, 60, 60), width=2)
    d.line((hx, y+58, hx, y+128), fill=(60, 60, 60), width=3)
    d.line((hx, y+74, hx-24, y+98), fill=(60, 60, 60), width=2)
    d.line((hx, y+74, hx+24, y+98), fill=(60, 60, 60), width=2)
    d.line((hx, y+128, hx-16, y+180), fill=(60, 60, 60), width=2)
    d.line((hx, y+128, hx+16, y+180), fill=(60, 60, 60), width=2)
    d.line((hx, y+20, hx, y+8), fill=(90, 90, 90), width=1)
    d.line((hx-8, y+14, hx+8, y+14), fill=(90, 90, 90), width=1)
    d.text((hx-30, y+h-34), "人物 178cm", font=f_small, fill=SUB)
    d.text((x+8, y+40), "比例关系", font=f_small, fill=SUB)


def build_sheet(spec):
    W, H = 1600, 980
    img = Image.new("RGB", (W, H), BG)
    d = ImageDraw.Draw(img)

    d.text((40, 26), spec["name"], font=f_title, fill=INK)

    def wrapped_line(text, yy, font, fill, maxw=140, step=15):
        cur = ""
        for ch in text:
            t = cur + ch
            if d.textbbox((0, 0), t, font=font)[2] > maxw and cur:
                d.text((42, yy), cur, font=font, fill=fill)
                yy += step
                cur = ch
            else:
                cur = t
        if cur:
            d.text((42, yy), cur, font=font, fill=fill)
        return yy + step

    yy = wrapped_line("名称 / " + spec["name"], 88, f_lab, INK)
    yy = wrapped_line("英文 / " + spec["en"], yy + 2, f_small, INK)
    yy = wrapped_line("类别 / " + spec["cat"], yy + 2, f_lab, INK)
    yy = wrapped_line("身份 / " + spec["role"], yy + 2, f_lab, INK)
    y = yy + 8
    for line in spec["info"]:
        cur = ""
        for ch in line:
            t = cur + ch
            if d.textbbox((0, 0), t, font=f_small)[2] > 140 and cur:
                d.text((42, y), cur, font=f_small, fill=SUB)
                y += 14
                cur = ch
            else:
                cur = t
        if cur:
            d.text((42, y), cur, font=f_small, fill=SUB)
            y += 14
        y += 4

    portrait = fit(Image.open(SRC), (190, 88, 530, 600))
    img.paste(portrait, (190, 88))
    d.text((196, 606), "主视 / 头部与肩部特征", font=f_lab, fill=INK)

    multi = Image.open(MULTI).convert("RGB")
    mw, mh = multi.size
    labels = ["正视图", "侧视图", "背视图"]
    for i, src_idx in enumerate(spec["view_order"]):
        cell = multi.crop((src_idx * mw // 3, 0, (src_idx+1) * mw // 3, mh))
        box = (555 + i*195, 110, 555 + i*195 + 185, 520)
        img.paste(fit(cell, box), (box[0], box[1]))
        d.text((box[0] + 5, 86), labels[i], font=f_lab, fill=INK)
    d.line((545, 110, 545, 520), fill=(90, 90, 90), width=1)
    d.line((540, 110, 550, 110), fill=(90, 90, 90), width=1)
    d.line((540, 520, 550, 520), fill=(90, 90, 90), width=1)
    d.text((500, 300), "体高", font=f_small, fill=SUB)
    d.text((500, 420), "肩高", font=f_small, fill=SUB)

    d.text((1165, 66), "细节特写", font=f_sec, fill=INK)
    det = Image.open(DETAILS).convert("RGB")
    dw, dh = det.size
    for r in range(3):
        for c in range(3):
            cell = det.crop((c*dw//3, r*dh//3, (c+1)*dw//3, (r+1)*dh//3))
            bx, by = 1165 + c*132, 96 + r*160
            img.paste(fit(cell, (bx, by, bx+124, by+124)), (bx, by))
            d.text((bx, by+126), spec["detail_labels"][r*3+c], font=f_small, fill=INK)

    d.text((40, 640), "毛发与结构分层", font=f_sec, fill=INK)
    lay1 = fit(det.crop((0, 0, dw//3, dh//3)), (40, 672, 220, 900))
    lay2 = fit(det.crop((2*dw//3, 2*dh//3, dw, dh)), (232, 672, 412, 900))
    img.paste(lay1, (40, 672)); img.paste(lay2, (232, 672))
    d.text((40, 905), "风衣外套 / 内搭衬衫", font=f_small, fill=SUB)
    d.text((232, 905), "配饰与面料纹理", font=f_small, fill=SUB)

    d.text((440, 640), "骨骼结构", font=f_sec, fill=INK)
    d.rectangle((440, 672, 790, 916), outline=(150, 150, 150), width=1)
    skeleton(d, (450, 680, 330, 230))

    d.text((810, 640), "比例关系示意图", font=f_sec, fill=INK)
    d.rectangle((810, 672, 1120, 916), outline=(150, 150, 150), width=1)
    human_scale(d, (820, 680, 290, 230))

    d.text((1165, 640), "局部特写 / 毛色纹理", font=f_sec, fill=INK)
    ex1 = fit(det.crop((dw//3, 0, 2*dw//3, dh//3)), (1165, 672, 1350, 916))
    ex2 = fit(det.crop((dw//3, dh//3, 2*dw//3, 2*dh//3)), (1362, 672, 1547, 916))
    img.paste(ex1, (1165, 672)); img.paste(ex2, (1362, 672))
    d.text((1165, 920), "局部结构 A", font=f_small, fill=SUB)
    d.text((1362, 920), "局部结构 B", font=f_small, fill=SUB)

    d.line((30, 628, W-30, 628), fill=(150, 150, 150), width=1)
    d.text((30, 950), "格式严格参照《大黑》设定图：标题 / 信息栏 / 主图 / 三视图 / 细节特写 / 分层 / 骨骼 / 比例 / 局部。", font=f_small, fill=SUB)

    out = os.path.join(OUT, spec["out"])
    img.save(out, quality=95)
    return out


sheet = {
    "name": "陆则", "en": "Lu Ze",
    "cat": "人物 / 都市主角", "role": "人设修复师 · 无相者",
    "info": [
        "主色：风衣灰 / 深邃黑 / 玉牌青",
        "识别：年轻锐眼 · 短发 · 断裂牛形玉牌",
        "固定：旧风衣 · 黑衬衫 · 冷静藏锋神情",
    ],
    "view_order": [0, 1, 2],
    "detail_labels": ["锐眼与面部", "利落短发", "侧脸轮廓", "风衣领口", "黑衬衫褶皱", "断裂玉牌", "纽扣与缝线", "肩部衣褶", "下摆与长裤"],
    "out": "CH-LUZE-001_陆则_设定表_图1格式_年轻版.png",
}

# ============ SHEET 2 : 锚点卡 (parameters identical to template) ============
FONT = r"C:\Windows\Fonts\msyh.ttc"
FONT_B = r"C:\Windows\Fonts\msyhbd.ttc"
fa_title = ImageFont.truetype(FONT_B, 44)
fa_h = ImageFont.truetype(FONT_B, 28)
fa_b = ImageFont.truetype(FONT, 23)
fa_s = ImageFont.truetype(FONT, 19)
fa_xs = ImageFont.truetype(FONT, 16)
BG_A = (15, 19, 28)
PANEL = (25, 31, 43)
LINE = (58, 68, 86)
TXT = (232, 236, 242)
SUB_A = (160, 172, 190)
ACC = (232, 178, 76)


def wrap(draw, text, font, max_w):
    tokens = re.findall(r"[A-Za-z0-9\-_./:#]+|\s+|.", text)
    lines, cur = [], ""
    for tok in tokens:
        if tok == "\n":
            lines.append(cur); cur = ""; continue
        t = cur + tok
        if draw.textbbox((0, 0), t, font=font)[2] > max_w and cur:
            lines.append(cur.rstrip())
            cur = tok.lstrip() if tok.strip() else ""
        else:
            cur = t
    if cur.strip():
        lines.append(cur.rstrip())
    return lines


def text(draw, xy, s, font=fa_b, fill=TXT, max_w=None, spacing=6):
    x, y = xy
    lines = wrap(draw, s, font, max_w) if max_w else [s]
    for ln in lines:
        draw.text((x, y), ln, font=font, fill=fill)
        y += draw.textbbox((0, 0), ln, font=font)[3] + spacing
    return y


def section(draw, x, y, w, title, items, palette=None):
    draw.rounded_rectangle((x, y, x + w, y + 44), radius=8, fill=PANEL)
    draw.text((x + 14, y + 8), title, font=fa_h, fill=ACC)
    y += 58
    for it in items:
        y = text(draw, (x + 6, y), "• " + it, font=fa_b, fill=TXT, max_w=w - 16, spacing=5) + 4
    if palette:
        sw = (w - 16) // len(palette)
        for i, (name, hexv) in enumerate(palette):
            bx = x + 6 + i * sw
            draw.rectangle((bx, y, bx + sw - 8, y + 44), fill=hexv, outline=LINE, width=1)
            draw.text((bx, y + 50), name, font=fa_xs, fill=SUB_A)
            draw.text((bx, y + 68), hexv, font=fa_xs, fill=TXT)
        y += 96
    return y + 12


def make_card(spec, src_path, out_name):
    W, H = 1600, 2100
    img = Image.new("RGB", (W, H), BG_A)
    d = ImageDraw.Draw(img)
    for gx in range(0, W, 80):
        d.line((gx, 0, gx, H), fill=(22, 27, 37), width=1)
    for gy in range(0, H, 80):
        d.line((0, gy, W, gy), fill=(22, 27, 37), width=1)
    d.rectangle((0, 0, W, 130), fill=(20, 25, 35))
    d.rectangle((0, 126, W, 130), fill=ACC)
    d.text((60, 22), spec["id"], font=fa_h, fill=ACC)
    d.text((60, 62), spec["name"], font=fa_title, fill=TXT)
    d.text((880, 30), spec["en"], font=fa_h, fill=SUB_A)
    d.text((880, 72), spec["cat"], font=fa_b, fill=SUB_A)

    src = Image.open(src_path).convert("RGB")
    target_h = 1420
    target_w = int(src.width * target_h / src.height)
    src = src.resize((target_w, target_h), Image.LANCZOS)
    d.rounded_rectangle((60 - 6, 170 - 6, 60 + target_w + 6, 170 + target_h + 6), radius=10, fill=PANEL)
    img.paste(src, (60, 170))
    d.rectangle((60, 170, 60 + target_w, 170 + target_h), outline=LINE, width=2)
    d.text((60, 170 + target_h + 16), "源图（一致性视觉锚点） / SOURCE ANCHOR", font=fa_s, fill=SUB_A)

    x, w, y = 960, 580, 170
    y = section(d, x, y, w, "① 身份锁定  IDENTITY LOCK", [
        "编号：" + spec["id"], "名称：" + spec["name"] + " / " + spec["en"],
        "类别：" + spec["cat"], "定位：" + spec["role"],
    ])
    y = section(d, x, y, w, "② 必须保留的锚点  MUST-PRESERVE", spec["anchors"])
    y = section(d, x, y, w, "③ 允许变化  VARIABLE", spec["variables"])
    y = section(d, x, y, w, "④ 色板  LOCKED PALETTE", [], spec["palette"])
    y = section(d, x, y, w, "⑤ 提示词锚点  PROMPT ANCHOR", [
        "中文：" + spec["prompt_cn"], "EN：" + spec["prompt_en"],
    ])
    y = section(d, x, y, w, "⑥ 排除项  NEGATIVE", [spec["negative"]])
    y = section(d, x, y, w, "⑦ 一致性检查  CHECKLIST", spec["checklist"])
    y = section(d, x, y, w, "⑧ 用途与关联  USAGE", spec["usage"])

    d.rectangle((0, H - 92, W, H), fill=(20, 25, 35))
    d.text((60, H - 70), "用法：生成时同时输入【源图】+【本锚点卡】+【提示词锚点】，并锁定 MUST-PRESERVE 条目。", font=fa_b, fill=TXT)
    d.text((60, H - 38), "文件：" + out_name + "    源图：CH-LUZE-001_陆则_源图_年轻版.png    v2.0", font=fa_s, fill=SUB_A)

    out_path = os.path.join(OUT, out_name)
    img.save(out_path, quality=94)
    return out_path


card = {
    "id": "CH-LUZE-001",
    "name": "陆则",
    "en": "Lu Ze",
    "cat": "人物 / 都市主角 · 无相者",
    "role": "前属相局首席人设架构师，被清零后成为底层「人设修复师」。",
    "anchors": [
        "27岁东亚男性，清瘦精悍，利落短发，面部干净",
        "年轻而锐利的双眼，冷静内敛、藏锋的神情（最强识别点）",
        "洗旧深灰风衣 + 黑色衬衫 + 深色长裤，无奢华配饰",
        "手持断裂的牛形玉牌（红绳），是身世与能力的关键物",
        "现代都市写实摄影质感，低饱和冷调，浅灰背景",
    ],
    "variables": [
        "神情强弱（冷静 / 锐利 / 一闪而过的锋芒）",
        "风衣新旧程度与褶皱（不可改为华丽服饰）",
        "视角：正面 / 侧面 / 半身（锐眼与断裂玉牌常驻）",
    ],
    "palette": [
        ("风衣灰", "#4A4843"), ("深邃黑", "#14161A"), ("玉牌青", "#A8C4AE"),
        ("冷光蓝", "#7E9AB0"), ("水泥灰", "#8C8C88"),
    ],
    "prompt_cn": "陆则，27岁都市男性，年轻锐利的双眼，利落短发，洗旧深灰风衣，黑色衬衫，手持断裂牛形玉牌，现代都市写实，低饱和冷调，冷静藏锋",
    "prompt_en": "Lu Ze, 27-year-old urban man, young sharp eyes, neat short hair, worn dark-gray trench coat, black shirt, holding a cracked jade ox pendant, modern urban realism, desaturated cool tone, restrained",
    "negative": "奇幻铠甲、神话兽形、银白云纹浮雕、碧绿发光眼、卡通、中年沧桑、奢侈品、其他人物、文字水印",
    "checklist": [
        "年轻锐利的眼神与干净面部是否保留？",
        "旧深灰风衣与黑衬衫是否一致？",
        "断裂牛形玉牌（红绳）是否可见？",
        "主色是否仍为风衣灰 + 深邃黑 + 玉牌青？",
    ],
    "usage": [
        "适用：都市日常、职场对峙、观相能力发动、雨夜追踪等镜头。",
        "关联：与苏禾（真相线）、周瑾（裂坤尊）构成核心三角；玉牌碎片呼应第22章拼合。",
    ],
}

print("SHEET:", build_sheet(sheet))
print("CARD :", make_card(card, SRC, "CH-LUZE-001_陆则_锚点卡_年轻版.png"))
