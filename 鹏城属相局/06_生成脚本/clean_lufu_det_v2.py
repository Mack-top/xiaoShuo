# -*- coding: utf-8 -*-
"""陆父重做的det源图去水印。"""
import cv2, numpy as np, os
G = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/04_原始素材/年长角色2位'
V = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/05_去水印素材/年长角色2位'
src = os.path.join(G, 'A_precise_3_by_3_grid_of_nine__2026-11-21T04-33-41.png')
img = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR)
h, w = img.shape[:2]
# 水印右下角
mask = np.zeros((h, w), np.uint8)
cv2.rectangle(mask, (int(w*0.90), int(h*0.93)), (w-1, h-1), 255, -1)
out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
dst = os.path.join(V, 'lufu_det_clean.png')
cv2.imencode('.png', out)[1].tofile(dst)
print('CLEANED', dst, img.shape)
