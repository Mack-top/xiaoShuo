# -*- coding: utf-8 -*-
"""处理3张作者头像：无水印的直接复制，有水印的去水印后输出。"""
import cv2, numpy as np, shutil, os
G = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/04_原始素材/作者头像'
O = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/13_平台运营'
os.makedirs(O, exist_ok=True)

items = [
 ('Square_author_avatar_icon__1_1_2026-11-21T05-39-22.png', '清零客_头像1_无相.png', False),
 ('Square_author_avatar_icon__1_1_2026-11-21T05-39-45.png', '清零客_头像2_归零.png', True),
 ('Square_author_avatar_icon__1_1_2026-11-21T05-40-07.png', '清零客_头像3_独行.png', True),
]
for src, dst, has_wm in items:
    sp = os.path.join(G, src); dp = os.path.join(O, dst)
    if not has_wm:
        shutil.copy(sp, dp)
        print('COPIED', dst)
        continue
    img = cv2.imdecode(np.fromfile(sp, np.uint8), cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    # 水印在右下角
    cv2.rectangle(mask, (int(w*0.84), int(h*0.90)), (w-1, h-1), 255, -1)
    out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
    cv2.imencode('.png', out)[1].tofile(dp)
    print('CLEANED', dst, (w, h))
