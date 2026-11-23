# -*- coding: utf-8 -*-
"""去除6张道具/场景源图右下角水印，输出干净源图。"""
import cv2, numpy as np, os
G = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/04_原始素材/道具场景'
V = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/05_去水印素材/道具场景'
os.makedirs(os.path.join(V,'道具'), exist_ok=True)
os.makedirs(os.path.join(V,'场景'), exist_ok=True)

items = [
 ('道具','Product_design_reference_sheet_2026-11-21T06-26-30.png','PR-PROP-001_断裂牛形玉牌_源图.png'),  # 玉牌用重做版
 ('道具','Product_design_reference_sheet_2026-11-21T06-24-04.png','PR-PROP-002_旧录音笔_源图.png'),
 ('道具','Product_design_reference_sheet_2026-11-21T06-24-26.png','PR-PROP-003_半指黑手套_源图.png'),
 ('场景','Architectural_interior_concept_2026-11-21T06-24-48.png','SC-SCENE-001_深夜便利店_源图.png'),
 ('场景','Architectural_concept_referenc_2026-11-21T06-25-09.png','SC-SCENE-002_清辉大厦_源图.png'),
 ('场景','Architectural_interior_concept_2026-11-21T06-25-28.png','SC-SCENE-003_清零档案库_源图.png'),
]
for sub, src, dst in items:
    sp = os.path.join(G, sub, src)
    dp = os.path.join(V, sub, dst)
    if not os.path.exists(sp):
        print('MISS', src); continue
    img = cv2.imdecode(np.fromfile(sp, np.uint8), cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    mask = np.zeros((h, w), np.uint8)
    cv2.rectangle(mask, (int(w*0.88), int(h*0.90)), (w-1, h-1), 255, -1)
    out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
    cv2.imencode('.png', out)[1].tofile(dp)
    print('CLEANED', dst, (w,h))
