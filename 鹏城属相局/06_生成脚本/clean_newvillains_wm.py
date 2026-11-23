# -*- coding: utf-8 -*-
"""批量去除8位新反派24张素材水印。"""
import cv2, numpy as np, os
G = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/04_原始素材/新反派8位'
V = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/05_去水印素材/新反派8位'
os.makedirs(V, exist_ok=True)
files = sorted(os.listdir(G))
# 按时间戳前缀识别三批：源图 Modern_, 三视图 Character_model_, 九宫格 Concept_
ratio = {'Modern':(0.88,0.955),'Character':(0.915,0.935),'Concept':(0.875,0.930)}
# 人物顺序映射（按生成时间）
names=['baiyu','guling','hechi','geheng','pangyan','yexian','tujiu','yinsu']
# 每类8张，按文件名排序即按时间顺序
groups={k:sorted([f for f in files if f.startswith(k)]) for k in ratio}
n=0
for kind,flist in groups.items():
    fx,fy=ratio[kind]
    for i,f in enumerate(flist):
        img=cv2.imdecode(np.fromfile(os.path.join(G,f),np.uint8),cv2.IMREAD_COLOR)
        h,w=img.shape[:2]
        x1,y1=int(w*fx),int(h*fy)
        mask=np.zeros((h,w),np.uint8)
        cv2.rectangle(mask,(x1,y1),(w-1,h-1),255,-1)
        out=cv2.inpaint(img,mask,7,cv2.INPAINT_TELEA)
        suffix={'Modern':'src','Character':'multi','Concept':'det'}[kind]
        dst=f'{names[i]}_{suffix}_clean.png'
        cv2.imencode('.png',out)[1].tofile(os.path.join(V,dst))
        n+=1
print('CLEANED',n)
