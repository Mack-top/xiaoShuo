# -*- coding: utf-8 -*-
"""批量去除男女主 v2 六张素材水印，输出验证图。"""
import cv2, numpy as np, os

G = r'D:\Work\xiaoshuo\shenMiFuSu\鹏城属相局\05_去水印素材\男女主v2'
V = r'C:\Users\Administrator\AppData\Local\Temp\heroes_v2_verify'
os.makedirs(V, exist_ok=True)

# (原文件, 输出名, 水印框比例)
jobs = [
 ('Modern_urban_realistic_charact_2026-11-21T00-10-05.png','suhe_src_clean.png',(0.88,0.955)),
 ('Modern_urban_realistic_charact_2026-11-21T00-10-27.png','luze_src_clean.png',(0.88,0.955)),
 ('Character_model_sheet_layout_o_2026-11-21T00-11-07.png','suhe_multi_clean.png',(0.915,0.935)),
 ('Character_model_sheet_layout_o_2026-11-21T00-11-33.png','luze_multi_clean.png',(0.915,0.935)),
 ('Concept_art_detail_sheet_on_a__2026-11-21T00-12-09.png','suhe_det_clean.png',(0.875,0.930)),
 ('Concept_art_detail_sheet_on_a__2026-11-21T00-12-39.png','luze_det_clean.png',(0.875,0.930)),
]
for src,dst,(fx,fy) in jobs:
    img=cv2.imdecode(np.fromfile(os.path.join(G,src),np.uint8),cv2.IMREAD_COLOR)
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
print('DONE')
