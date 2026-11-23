# -*- coding: utf-8 -*-
"""自动检测并去除右下角 AI生成/WORKBUDDY 半透明白色水印。
思路：水印是右下角的高亮度低饱和像素群。在右下角 25%x25% 区域内，
用亮度阈值 + 连通域找出最靠右下的亮斑群，取其包围盒做 inpaint。
对横图/竖图/方图均自适应。
"""
import cv2, numpy as np, os, sys


def clean(src, dst=None, verify=None):
    img = cv2.imdecode(np.fromfile(src, np.uint8), cv2.IMREAD_COLOR)
    h, w = img.shape[:2]
    # 搜索区域：右下角 30% w × 30% h
    rx1, ry1 = int(w * 0.70), int(h * 0.70)
    roi = img[ry1:h, rx1:w]
    gray = cv2.cvtColor(roi, cv2.COLOR_BGR2GRAY)
    # 水印为近白高亮：阈值 205；背景浅灰约 190-200，需结合饱和度
    hsv = cv2.cvtColor(roi, cv2.COLOR_BGR2HSV)
    bright = cv2.inRange(gray, 205, 255)
    low_sat = cv2.inRange(hsv[:, :, 1], 0, 60)
    mask_roi = cv2.bitwise_and(bright, low_sat)
    # 形态学闭运算连通文字笔画
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (9, 5))
    mask_roi = cv2.morphologyEx(mask_roi, cv2.MORPH_CLOSE, kernel)
    cnts, _ = cv2.findContours(mask_roi, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    boxes = [cv2.boundingRect(c) for c in cnts]
    # 过滤太小的噪点
    boxes = [b for b in boxes if b[2] > 12 and b[3] > 8]
    if not boxes:
        # 回退：固定比例矩形（覆盖右下角水印常见位置）
        x1, y1 = int(w * 0.90), int(h * 0.93)
        print(f"  [fallback] no bright blobs detected, use fixed box")
    else:
        bx = min(b[0] for b in boxes); by = min(b[1] for b in boxes)
        ex = max(b[0]+b[2] for b in boxes); ey = max(b[1]+b[3] for b in boxes)
        x1, y1 = rx1 + bx - 4, ry1 + by - 4
        ex, ey = rx1 + ex + 4, ry1 + ey + 4
        print(f"  detected watermark box: x{x1}-{ex} y{y1}-{ey}")
        ex = min(ex, w); ey = min(ey, h)
        mask_full = np.zeros((h, w), np.uint8)
        cv2.rectangle(mask_full, (x1, y1), (ex, ey), 255, -1)
        out = cv2.inpaint(img, mask_full, 7, cv2.INPAINT_TELEA)
        if dst:
            cv2.imencode('.png', out)[1].tofile(dst)
        if verify:
            crop = out[max(0,y1-40):h, max(0,x1-120):w]
            crop = cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
            cv2.imencode('.png', crop)[1].tofile(verify)
        return dst
    mask_full = np.zeros((h, w), np.uint8)
    cv2.rectangle(mask_full, (x1, y1), (w-1, h-1), 255, -1)
    out = cv2.inpaint(img, mask_full, 7, cv2.INPAINT_TELEA)
    if dst:
        cv2.imencode('.png', out)[1].tofile(dst)
    if verify:
        crop = out[max(0,y1-40):h, max(0,x1-120):w]
        crop = cv2.resize(crop, None, fx=3, fy=3, interpolation=cv2.INTER_LANCZOS4)
        cv2.imencode('.png', crop)[1].tofile(verify)
    return dst


if __name__ == '__main__':
    src, dst = sys.argv[1], sys.argv[2]
    verify = sys.argv[3] if len(sys.argv) > 3 else None
    clean(src, dst, verify)
    print('OK', dst)
