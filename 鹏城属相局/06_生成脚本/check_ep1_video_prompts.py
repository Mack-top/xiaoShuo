# -*- coding: utf-8 -*-
"""校验 第一集_视频提示词_分时段运镜版.md 的结构完整性。"""
import re, os, sys

MD = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "15_漫剧制作",
                  "第一集_视频提示词_分时段运镜版.md")

text = open(MD, encoding="utf-8").read()
blocks = re.split(r"(?m)^## 镜 ", text)[1:]

errs = []
total = 0.0
for b in blocks:
    head = b.split("\n", 1)[0]
    sid = head.split("｜")[0].strip()
    m = re.search(r"｜([\d.]+)s｜", head)
    dur = float(m.group(1)) if m else 0.0
    total += dur
    if "**参考素材**" not in b:
        errs.append("%s 缺参考素材" % sid)
    if "**锁定**" not in b:
        errs.append("%s 缺锁定" % sid)
    if "**声音**" not in b:
        errs.append("%s 缺声音" % sid)
    if "**负面**" not in b:
        errs.append("%s 缺负面" % sid)
    segs = re.findall(r"(?m)^> ([\d.]+)–([\d.]+)s：", b)
    if len(segs) < 2:
        errs.append("%s 只有 %d 段" % (sid, len(segs)))
    else:
        if abs(float(segs[0][0])) > 1e-6:
            errs.append("%s 首段不从 0.0 起" % sid)
        if abs(float(segs[-1][1]) - dur) > 1e-6:
            errs.append("%s 末段 %.1f != 时长 %s" % (sid, float(segs[-1][1]), dur))
        for i in range(1, len(segs)):
            if abs(float(segs[i][0]) - float(segs[i - 1][1])) > 1e-6:
                errs.append("%s 第 %d 段不接续" % (sid, i + 1))

print("镜数:", len(blocks))
print("总时长: %.1f s" % total)
print("问题数:", len(errs))
for e in errs:
    print(" -", e)
