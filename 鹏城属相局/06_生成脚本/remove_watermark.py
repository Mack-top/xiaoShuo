# -*- coding: utf-8 -*-
"""去除生成器在右下角打上的 AI生成/WORKBUDDY 半透明水印。
背景为浅灰雾气渐变，采用 OpenCV inpaint（Telea）局部修补。
"""
import sys, os, cv2, numpy as np

# 水印大概区域：右下角。按比例定位，兼容不同尺寸。
def inpaint_file(src, dst, debug=None):
    img = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    # 水印区域（基于 1024x1536 经验值，按比例缩放）
    x1 = int(w * 0.875); x2 = w
    y1 = int(h * 0.948); y2 = h
    mask = np.zeros((h, w), np.uint8)
    cv2.rectangle(mask, (x1, y1), (x2 - 1, y2 - 1), 255, -1)
    # 轻微向外扩张，覆盖半透明边缘
    out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
    cv2.imencode('.png', out)[1].tofile(dst)
    if debug:
        crop = out[y1-40:h, x1-120:w]
        crop = cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
        cv2.imencode('.png', crop)[1].tofile(debug)
    return dst

if __name__ == '__main__':
    src = sys.argv[1]; dst = sys.argv[2]
    dbg = sys.argv[3] if len(sys.argv) > 3 else None
    inpaint_file(src, dst, dbg)
    print('OK', dst)
