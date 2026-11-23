# -*- coding: utf-8 -*-
"""ima归档准备：1) PUT 已创建的 3 个核心文档；2) 按主题合并其余md为归档合集。

预签名 URL 不写入代码：从环境变量 IMA_CREATED_URLS 读取 JSON
（键为项目内相对路径，值为 create_media 返回的预签名 URL）。
未配置 URL 时跳过 PUT，只生成本地合集。
"""
import json, os, urllib.request
from pathlib import Path

B = Path(os.environ.get('SHENMIFUSU_ROOT', Path(__file__).resolve().parents[1]))
OUT = B / '10_发布与同步' / '归档包'
OUT.mkdir(parents=True, exist_ok=True)
URLS = json.loads(os.environ.get('IMA_CREATED_URLS', '{}'))

created = [
    '01_设定文档/设定总纲.md',
    '01_设定文档/大纲_1000章.md',
    '01_设定文档/大纲.md',
]
for rel in created:
    url = URLS.get(rel, '')
    if not url:
        print('SKIP 未配置 IMA_CREATED_URLS:', rel)
        continue
    p = B / rel
    data = p.read_bytes()
    req = urllib.request.Request(url, data=data, method='PUT')
    req.add_header('Content-Length', str(len(data)))
    req.add_header('Content-Type', 'text/markdown')
    req.add_header('x-cos-acl', 'private')
    try:
        r = urllib.request.urlopen(req, timeout=60)
        print('PUT OK', r.status, len(data), rel)
    except Exception as e:
        print('PUT FAIL', rel, repr(e))

# ---------- 2. 按主题合并其余 md ----------
single = {  # 已独立上传的，合集里仍保留（内容完整），但标注
 '01_设定文档/设定总纲.md', '01_设定文档/大纲_1000章.md', '01_设定文档/大纲.md'
}
themes = {
 '设定文档合集（设定体系·角色·规则）': [
   '01_设定文档/五套生肖设定方案.md','01_设定文档/反派扩充设定.md',
   '01_设定文档/属相进阶机制.md','01_设定文档/提示词.md',
   '01_设定文档/新男主设定_v2.md','01_设定文档/新女主设定_v2.md',
   '01_设定文档/角色设定_补全.md','01_设定文档/设定优化补丁_v1.md',
   '01_设定文档/设定全面审校与优化清单.md','01_设定文档/神话物品与事件设定.md',
   '01_设定文档/神话科学诠释设定集.md','01_设定文档/长寿角色设定需求.md',
   '01_设定文档/道具设定.md','01_设定文档/场景设定.md',
   '01_设定文档/势力架构.md','01_设定文档/事件时间线.md',
   '01_设定文档/角色羁绊.md',
 ],
 '记忆库与校验报告合集': [
   '02_记忆库/CHARACTERS.md','02_记忆库/ERRORS.md','02_记忆库/LOCATIONS.md',
   '02_记忆库/LONGEVITY.md','02_记忆库/PLOT_POINTS.md','02_记忆库/PROPS.md',
   '02_记忆库/STORY_BIBLE.md','03_成品视觉/反派/三帝长寿设定补充.md',
   '12_校验报告/前10章规则校验报告.md','12_校验报告/角色图更新范围与依据.md',
 ],
 '规则库合集': [
   '11_规则总库/规则总索引.md',
   '11_规则总库/写作规则/去AI味/说明.md',
   '11_规则总库/写作规则/小说拆解模板/豆包小说拆解模板-合集.md',
   '11_规则总库/生图规则/视觉资产规范/VB-BEAST-001_玄金焰莲牛_资产规范.md',
   '11_规则总库/生图规则/视觉资产规范/VB-BEAST-002_云纹碧瞳灵狼_资产规范.md',
   '11_规则总库/生图规则/视觉资产规范/VB-BEAST-003_霜白灵豹_资产规范.md',
   '11_规则总库/生图规则/视觉资产规范/十二生肖系列_总览.md',
   '11_规则总库/生图规则/视觉资产规范/视觉资产库索引与规范.md',
   '11_规则总库/生图规则/设定表与分镜规范/10_锚点出图规范.md',
   '11_规则总库/生图规则/设定表与分镜规范/11_运镜与分镜书写规范.md',
 ],
 '正文与运营合集': [
   '10_发布与同步/ima上传规则.md',
   '13_平台运营/番茄小说_简介与笔名.md',
   'README.md',
 ] + ['08_正文/第一卷_清零者归来/第%03d章_%s.md' % (i,n) for i,n in [
   (1,'删帖人'),(2,'头顶的数字'),(3,'精致独居的谎言'),(4,'父亲电话'),(5,'裂坤尊'),
   (6,'第一张面具'),(7,'战将来袭'),(8,'八点整'),(9,'猎犬'),(10,'清零档案')]],
}

for title, files in themes.items():
    parts = ['# 《鹏城属相局》归档合集：%s' % title, '',
             '> 归档日期：2026-11-21',
             '> 本合集按主题合并原文，每份文档保留来源标注，内容未删改。', '']
    cnt = 0
    for rel in files:
        p = os.path.join(B, rel)
        if not os.path.exists(p):
            print('MISS', rel); continue
        txt = open(p, encoding='utf-8').read()
        parts += ['='*60, '', '## 来源：%s' % rel, '']
        # 去掉原文的一级标题，避免层级冲突
        lines = txt.split('\n')
        if lines and lines[0].startswith('# '):
            lines = lines[1:]
        parts += lines; parts += ['']
        cnt += 1
    outp = os.path.join(OUT, title + '.md')
    open(outp, 'w', encoding='utf-8').write('\n'.join(parts))
    print('合集完成', title, cnt, '份', os.path.getsize(outp), '字节')
