# -*- coding: utf-8 -*-
"""去除2位年长角色6张源图水印。水印在右下角。"""
import cv2, numpy as np, os
G = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/04_原始素材/年长角色2位'
V = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/05_去水印素材/年长角色2位'
os.makedirs(V, exist_ok=True)

# 按时间顺序映射：周瑾在前，陆父在后
groups = {
 'Character_model_sheet_layout___': [('zhoug','src','2026-11-21T04-21-26'),('lufu','src','2026-11-21T04-22-39')],
 'Character_reference_sheet_with_': [('zhoug','multi','2026-11-21T04-21-49'),('lufu','multi','2026-11-21T04-22-57')],
 'Character_detail_sheet_with_3x_': [('zhoug','det','2026-11-21T04-22-15'),('lufu','det','2026-11-21T04-23-12')],
}
# 水印区域比例（右下角）：主图/三视图/九宫格略有差异
ratio = {'src':(0.855,0.925),'multi':(0.90,0.93),'det':(0.90,0.93)}

n = 0
for prefix, items in groups.items():
    for name, suffix, stamp in items:
        fn = prefix + stamp + '.png'
        p = os.path.join(G, fn)
        if not os.path.exists(p):
            print('MISS', fn); continue
        img = cv2.imdecode(np.fromfile(p, np.uint8), cv2.IMREAD_COLOR)
        h, w = img.shape[:2]
        fx, fy = ratio[suffix]
        x1, y1 = int(w*fx), int(h*fy)
        mask = np.zeros((h, w), np.uint8)
        cv2.rectangle(mask, (x1, y1), (w-1, h-1), 255, -1)
        out = cv2.inpaint(img, mask, 7, cv2.INPAINT_TELEA)
        dst = f'{name}_{suffix}_clean.png'
        cv2.imencode('.png', out)[1].tofile(os.path.join(V, dst))
        print('CLEANED', dst, img.shape)
        n += 1
print('TOTAL', n)
