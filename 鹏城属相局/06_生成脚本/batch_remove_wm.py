# -*- coding: utf-8 -*-
"""【非本项目 · 勿运行】批量去除瑞兽项目套二/套三 24 张图水印：先去水印，再覆盖原文件。"""
import os, sys
sys.path.insert(0, r'D:\Work\xiaoshuo\shenMiFuSu\.workbuddy')
from remove_watermark import inpaint_file

base = r'D:\Work\xiaoshuo\shenMiFuSu\0视觉资产库\十二生肖'
for d in ['套二_洪荒古尊', '套三_九霄帝号']:
    folder = os.path.join(base, d)
    tmp = os.path.join(folder, '__wm_tmp.png')
    for f in sorted(os.listdir(folder)):
        if not f.endswith('.png') or f.startswith('__wm_tmp'):
            continue
        p = os.path.join(folder, f)
        inpaint_file(p, tmp)
        os.replace(tmp, p)
        print('CLEAN', d, f)
print('DONE')
