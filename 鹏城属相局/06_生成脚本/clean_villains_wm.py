# -*- coding: utf-8 -*-
"""批量去除三位反派 9 张素材图水印，并输出右下角放大验证图。
精确框按图尺寸比例给定（经验值），逐张 verify。
"""
import cv2, numpy as np, os

G = r'D:\Work\xiaoshuo\shenMiFuSu\鹏城属相局\05_去水印素材\三反派'
V = r'C:\Users\Administrator\AppData\Local\Temp\villain_verify'
os.makedirs(V, exist_ok=True)

# (原文件名, 输出名, 水印框比例 x1,y1 —— 框到图右下角)
jobs = [
    # 源图 竖版 1024x1536：水印压深色，x≈0.88 y≈0.958
    ('Modern_urban_realistic_charact_2026-11-20T17-48-48.png', 'aoxuan_src_clean.png',   (0.88, 0.955)),
    ('Modern_urban_realistic_charact_2026-11-20T17-49-06.png', 'qiyou_src_clean.png',    (0.88, 0.955)),
    ('Modern_urban_realistic_charact_2026-11-20T17-49-21.png', 'suwan_src_clean.png',    (0.88, 0.955)),
    # 三视图 横版 1536x1024：x≈0.92 y≈0.935
    ('Character_model_sheet_layout_o_2026-11-20T17-50-01.png', 'aoxuan_multi_clean.png', (0.915, 0.935)),
    ('Character_model_sheet_layout_o_2026-11-20T17-50-24.png', 'qiyou_multi_clean.png',  (0.915, 0.935)),
    ('Character_model_sheet_layout_o_2026-11-20T17-50-46.png', 'suwan_multi_clean.png',  (0.915, 0.935)),
    # 九宫格 方版 1024x1024：x≈0.875 y≈0.93
    ('Concept_art_detail_sheet_on_a__2026-11-20T17-51-10.png', 'aoxuan_det_clean.png',   (0.875, 0.930)),
    ('Concept_art_detail_sheet_on_a__2026-11-20T17-51-33.png', 'qiyou_det_clean.png',    (0.875, 0.930)),
    ('Concept_art_detail_sheet_on_a__2026-11-20T17-51-58.png', 'suwan_det_clean.png',    (0.875, 0.930)),
]

for src, dst, (fx, fy) in jobs:
    p = os.path.join(G, src)
    img = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    x1, y1 = int(w*fx), int(h*fy)
    mask = np.zeros((h, w), np.uint8)
    cv2.rectangle(mask, (x1, y1), (w-1, h-1), 255, -1)
    out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
    cv2.imencode('.png', out)[1].tofile(os.path.join(G, dst))
    crop = out[max(0,y1-60):h, max(0,x1-160):w]
    crop = cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
    cv2.imencode('.png', crop)[1].tofile(os.path.join(V, dst.replace('.png','_v.png')))
    print(f'{dst}: box=({x1},{y1})-({w},{h})')
print('DONE')
