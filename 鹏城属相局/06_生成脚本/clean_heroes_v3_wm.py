# -*- coding: utf-8 -*-
"""批量去除男女主 v3（明星版）六张素材水印，输出验证图。"""
import cv2, numpy as np, os
G = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/04_原始素材/男女主v3明星版'
V = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/05_去水印素材/男女主v3'
os.makedirs(V, exist_ok=True)
jobs = [
 ('Young_handsome_East_Asian_male_2026-11-21T01-54-17.png','luze_v3_src_clean.png',(0.88,0.955)),
 ('Young_beautiful_East_Asian_fem_2026-11-21T01-54-36.png','suhe_v3_src_clean.png',(0.88,0.955)),
 ('Character_model_sheet_layout_o_2026-11-21T01-55-15.png','luze_v3_multi_clean.png',(0.915,0.935)),
 ('Character_model_sheet_layout_o_2026-11-21T01-55-41.png','suhe_v3_multi_clean.png',(0.915,0.935)),
 ('Concept_art_detail_sheet_on_a__2026-11-21T01-56-06.png','luze_v3_det_clean.png',(0.875,0.930)),
 ('Concept_art_detail_sheet_on_a__2026-11-21T01-56-32.png','suhe_v3_det_clean.png',(0.875,0.930)),
]
for src,dst,(fx,fy) in jobs:
    img=cv2.imdecode(np.fromfile(os.path.join(G,src),np.uint8),cv2.IMREAD_COLOR)
    h,w=img.shape[:2]
    x1,y1=int(w*fx),int(h*fy)
    mask=np.zeros((h,w),np.uint8)
    cv2.rectangle(mask,(x1,y1),(w-1,h-1),255,-1)
    out=cv2.inpaint(img,mask,7,cv2.INPAINT_TELEA)
    cv2.imencode('.png',out)[1].tofile(os.path.join(V,dst))
    crop=out[max(0,y1-60):h,max(0,x1-160):w]
    crop=cv2.resize(crop,None,fx=3,fy=3,interpolation=cv2.INTER_LANCZOS4)
    cv2.imencode('.png',crop)[1].tofile(os.path.join(V,dst.replace('.png','_v.png')))
    print('CLEAN',dst)
print('DONE')
