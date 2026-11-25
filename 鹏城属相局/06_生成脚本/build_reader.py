# -*- coding: utf-8 -*-
"""生成《鹏城属相局》阅读页。

版式骨架内置于仓库：`06_生成脚本/版式骨架/阅读页骨架.html`（含 head/CSS/nav/panel/
toast/GROUPS/阅读脚本，正文位置留 `<!--SECTIONS-->` 占位）。本脚本只做三件事：
1) 扫描 `08_正文/第一卷_清零者归来/第NNN章_*.md`（自动排序）；
2) 按固定模板生成 10/100/1000 章通用的 <section> 段；
3) 注入骨架占位符，并同步 <title> 与十卷 GROUPS。

可选参数：源目录 输出页 标题；不传时使用默认路径，行为不变。
改版式请直接改骨架文件，不要在脚本里拼 HTML；改完跑一次本脚本即可回归。
"""
import os
import re
import html
import glob
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]                 # 鹏城属相局/
SRC = ROOT / '06_生成脚本' / '版式骨架' / '阅读页骨架.html'   # 版式骨架（随仓库入库）
OUT = ROOT / '08_正文' / '鹏城属相局_阅读页.html'
CHDIR = ROOT / '08_正文' / '第一卷_清零者归来'
TITLE = '《鹏城属相局》'
MARKER = '<!--SECTIONS-->'

# 可选：命令行指定源目录 / 输出页 / 标题，默认行为不变
if len(sys.argv) > 1: CHDIR = Path(sys.argv[1]).resolve()
if len(sys.argv) > 2: OUT = Path(sys.argv[2]).resolve()
if len(sys.argv) > 3: TITLE = sys.argv[3]
if not SRC.exists():
    raise SystemExit(f'缺版式骨架：{SRC}（应随仓库入库，见 06_生成脚本/README.md）')

CN = ['零', '一', '二', '三', '四', '五', '六', '七', '八', '九']


def cn_num(n):
    if n < 10: return CN[n]
    if n < 20: return '十' + (CN[n % 10] if n % 10 else '')
    if n < 100: return CN[n // 10] + '十' + (CN[n % 10] if n % 10 else '')
    return str(n)


def cn_title(n):
    return '第' + cn_num(n) + '章'


# ---- 扫描章节文件 ----
files = sorted(glob.glob(os.path.join(CHDIR, '第*章_*.md')))
chapters = []
for fp in files:
    bn = os.path.basename(fp)
    m = re.match(r'第(\d+)章_(.+)\.md$', bn)
    if not m:
        continue
    n = int(m.group(1)); name = m.group(2)
    raw = open(fp, encoding='utf-8').read()
    raw = raw.split('> **本章埋线说明')[0]
    body_lines = '\n'.join(raw.split('\n')[1:])
    paras = []
    for ln in body_lines.split('\n'):
        s = ln.strip()
        if not s: continue
        if s == '---':
            paras.append('<p class="sep">· · ·</p>'); continue
        if re.match(r'^（第\s*\d+\s*章.*完）', s):
            paras.append('<p class="sep">· · ·</p>'); continue
        paras.append('<p>' + html.escape(s, quote=False) + '</p>')
    while len(paras) >= 2 and paras[-1] == '<p class="sep">· · ·</p>' and paras[-2] == '<p class="sep">· · ·</p>':
        paras.pop()
    txt = re.sub(r'<[^>]+>', '', ''.join(paras)).replace('·', '')
    w = len(re.sub(r'\s', '', txt))
    chapters.append(dict(n=n, name=name, paras=paras, w=w))
chapters.sort(key=lambda x: x['n'])
if not chapters:
    raise SystemExit('未找到章节文件')

# ---- 生成 section ----
secs = []
for i, c in enumerate(chapters):
    n = c['n']
    nav = []
    if i > 0: nav.append(f'<a onclick="goTo({chapters[i-1]["n"]})">&larr; 上一章</a>')
    if i < len(chapters) - 1: nav.append(f'<a onclick="goTo({chapters[i+1]["n"]})">下一章 &rarr;</a>')
    nav.append('<span class="sp"></span>')
    nav.append(f'<a onclick="copyRange(1,{chapters[-1]["n"]})">复制本组（1-{chapters[-1]["n"]}）</a>')
    nav.append('<a href="#top">回到顶部</a>')
    secs.append(
        f'<section class="chapter" id="chapter-{n}">\n'
        f'  <div class="ch-head"><span class="head-left"></span>'
        f'<h2 data-cn="{cn_num(n)}" data-t="{html.escape(c["name"], quote=True)}">'
        f'{cn_title(n)} · {html.escape(c["name"])}</h2>'
        f'<span class="head-side"><span class="ch-meta">约 {c["w"]} 字</span>'
        f'<button class="bm-btn" data-n="{n}" onclick="toggleBm({n})" title="加入书签">☆</button>'
        f'<button class="copy-btn" onclick="copyChapter({n})">复制本章</button></span></div>\n'
        f'  <div class="ch-body" id="body-{n}">' + ''.join(c['paras']) + '</div>\n'
        f'  <div class="ch-foot">' + ''.join(nav) + '</div>\n'
        f'</section>\n')

# ---- 读骨架：换 title、换 GROUPS、注入 section ----
skel = SRC.read_text(encoding='utf-8')
if MARKER not in skel:
    raise SystemExit(f'骨架缺少 {MARKER} 占位符：{SRC}')
if '<title>' not in skel:
    raise SystemExit(f'骨架缺少 <title>：{SRC}')

new_groups = ('var GROUPS=['
    '{"name": "第一卷·清零者归来", "lo": 1, "hi": 100},'
    '{"name": "第二卷·十二面具", "lo": 101, "hi": 200},'
    '{"name": "第三卷·人设反噬", "lo": 201, "hi": 300},'
    '{"name": "第四卷·纵横清辉", "lo": 301, "hi": 400},'
    '{"name": "第五卷·古尊棋局", "lo": 401, "hi": 500},'
    '{"name": "第六卷·清零档案", "lo": 501, "hi": 600},'
    '{"name": "第七卷·十二帝号", "lo": 601, "hi": 700},'
    '{"name": "第八卷·晋封之祸", "lo": 701, "hi": 800},'
    '{"name": "第九卷·属相末日", "lo": 801, "hi": 900},'
    '{"name": "第十卷·无相归真", "lo": 901, "hi": 1000}'
    '];var AUTO_COLLAPSE=200;')

final = re.sub(r'<title>.*?</title>', '<title>' + TITLE + '</title>', skel, count=1)
final = re.sub(r'var GROUPS=\[.*?\];var AUTO_COLLAPSE=\d+;', new_groups, final, count=1)
final = final.replace(MARKER, ''.join(secs), 1)

OUT.write_text(final, encoding='utf-8')
print('OUTPUT', OUT)
print('CHAPTERS', len(chapters), '|', ', '.join(f'{c["n"]}:{c["name"]}({c["w"]}字)' for c in chapters))
print('SIZE', len(final), 'chars')

# ima 上传提醒：每满 10 章
n = len(chapters)
if n > 0 and n % 10 == 0:
    print(f'[提醒] 已满 {n} 章：若尚未上传，请执行 ima 上传（目标库：AI 小说）；若已上传则忽略，下次为第 {n + 10} 章。详见 10_发布与同步/ima上传规则.md')
else:
    print(f'[ima] 当前 {n} 章，距下次上传（每10章）还差 {10 - n % 10} 章')
