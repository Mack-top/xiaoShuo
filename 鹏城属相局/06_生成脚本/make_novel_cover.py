# -*- coding: utf-8 -*-
"""番茄小说封面：去水印 + 叠加书名/笔名（中文用系统字体，清晰可读）。
底图 AI 生成，文字由脚本合成，避免 AI 中文乱码。
"""
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
import os

BASE = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局'
SRC = os.path.join(BASE, '04_原始素材', '封面', 'Vertical_book_cover_background_2026-11-21T05-06-04.png')
TMP = os.path.join(BASE, '04_原始素材', '封面', 'cover_clean.png')
OUT = os.path.join(BASE, '13_平台运营', '鹏城属相局_封面_清零客.png')

# ---------- 1. 去水印（右下角 AI生成）----------
img = cv2.imdecode(np.fromfile(SRC, np.uint8), cv2.IMREAD_COLOR)
h, w = img.shape[:2]
mask = np.zeros((h, w), np.uint8)
cv2.rectangle(mask, (int(w*0.84), int(h*0.93)), (w-1, h-1), 255, -1)
out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
cv2.imencode('.png', out)[1].tofile(TMP)
print('去水印完成', TMP, (w, h))

# ---------- 2. 叠加中文 ----------
cover = Image.open(TMP).convert('RGB')
d = ImageDraw.Draw(cover)
W, H = cover.size

F_KAI = r'C:\Windows\Fonts\simkai.ttf'
F_HEI = r'C:\Windows\Fonts\simhei.ttf'
F_YA  = r'C:\Windows\Fonts\msyh.ttc'
f_title = ImageFont.truetype(F_KAI, int(W*0.115))    # 书名
f_sub = ImageFont.truetype(F_YA, int(W*0.032))       # 副标题
f_author = ImageFont.truetype(F_YA, int(W*0.036))    # 笔名
f_tag = ImageFont.truetype(F_YA, int(W*0.026))       # 副标语

GOLD = (222, 190, 120)
WHITE = (238, 240, 244)
SUB = (170, 182, 198)

def center_text(text, y, font, fill, stroke=0):
    box = d.textbbox((0, 0), text, font=font)
    tw = box[2] - box[0]
    x = (W - tw) // 2
    if stroke:
        d.text((x, y), text, font=font, fill=fill, stroke_width=stroke, stroke_fill=(8, 12, 20))
    else:
        d.text((x, y), text, font=font, fill=fill)
    return y + (box[3]-box[0])

# 顶部渐变暗化，保证书名可读
overlay = Image.new('RGBA', (W, H), (0, 0, 0, 0))
od = ImageDraw.Draw(overlay)
for i in range(int(H*0.42)):
    alpha = int(150 * (1 - i/(H*0.42)))
    od.line((0, i, W, i), fill=(5, 8, 14, alpha))
cover = Image.alpha_composite(cover.convert('RGBA'), overlay).convert('RGB')
d = ImageDraw.Draw(cover)

# 书名（居中偏上）
y = int(H*0.075)
y = center_text('鹏城属相局', y, f_title, GOLD, stroke=2) + int(H*0.010)

# 副标题（钩子，番茄搜索词+爽点）
y = center_text('被清零后，我能看见所有人的体面值', y, f_sub, (205, 214, 228), stroke=1) + int(H*0.008)

# 笔名
y = center_text('清零客  著', y, f_author, WHITE, stroke=1)

# 底部副标语（点题）
slogan = '他们说我是无相，那我就把他们的体面，一个个清零'
d.text((int(W*0.08), int(H*0.90)), slogan, font=f_tag, fill=SUB, stroke_width=1, stroke_fill=(6,9,15))

cover.save(OUT, quality=95)
print('封面完成', OUT, cover.size)
