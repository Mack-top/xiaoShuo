# -*- coding: utf-8 -*-
"""批量去除剩余9位角色27张素材图水印，输出右下角放大验证图。"""
import cv2, numpy as np, os

G = r'D:\Work\xiaoshuo\shenMiFuSu\鹏城属相局\05_去水印素材\九配角'
V = r'C:\Users\Administrator\AppData\Local\Temp\rest_verify'
os.makedirs(V, exist_ok=True)

# 角色缩写 -> (源图时间戳, 三视图时间戳, 九宫格时间戳)
people = {
 'wenmiao':   ('23-37-29','23-40-44','23-44-44'),
 'jiangxiaoshan':('23-37-48','23-41-07','23-45-06'),
 'chengsichen':('23-38-04','23-41-42','23-45-29'),
 'lifen':     ('23-38-23','23-42-06','23-45-50'),
 'longming':  ('23-38-43','23-42-28','23-46-11'),
 'zhulan':    ('23-39-01','23-42-50','23-46-33'),
 'wengu':     ('23-39-18','23-43-14','23-46-57'),
 'luoxi':     ('23-39-48','23-43-44','23-47-20'),
 'zhangyan':  ('23-40-09','23-44-20','23-47-44'),
}

jobs = []
for key,(s,m,d) in people.items():
    jobs.append((f'Modern_urban_realistic_charact_2026-11-20T{s}.png', f'{key}_src_clean.png', (0.88,0.955)))
    jobs.append((f'Character_model_sheet_layout_o_2026-11-20T{m}.png', f'{key}_multi_clean.png', (0.915,0.935)))
    jobs.append((f'Concept_art_detail_sheet_on_a__2026-11-20T{d}.png', f'{key}_det_clean.png', (0.875,0.930)))

for src,dst,(fx,fy) in jobs:
    p=os.path.join(G,src)
    img=cv2.imdecode(np.fromfile(p,np.uint8),cv2.IMREAD_COLOR)
    h,w=img.shape[:2]
    x1,y1=int(w*fx),int(h*fy)
    mask=np.zeros((h,w),np.uint8)
    cv2.rectangle(mask,(x1,y1),(w-1,h-1),255,-1)
    out=cv2.inpaint(img,mask,7,cv2.INPAINT_TELEA)
    cv2.imencode('.png',out)[1].tofile(os.path.join(G,dst))
    crop=out[max(0,y1-60):h,max(0,x1-160):w]
    crop=cv2.resize(crop,None,fx=3,fy=3,interpolation=cv2.INTER_LANCZOS4)
    cv2.imencode('.png',crop)[1].tofile(os.path.join(V,dst.replace('.png','_v.png')))
    print('CLEAN',dst)
print('DONE',len(jobs))
