# -*- coding: utf-8 -*-
"""复用《异常序列》阅读页格式骨架，清空旧章节，填入《鹏城属相局》全部正文。
骨架（head/CSS/nav/panel/脚本）完全保留；仅替换 title、GROUPS、章节 section。
自动扫描 08_正文/第一卷_清零者归来/第NNN章_*.md，按序生成章节。
可选参数：源目录 输出页 标题；不传时使用默认路径，行为不变。
"""
import os, re, html, glob, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]          # 鹏城属相局/
REPO = ROOT.parent                                  # 仓库根
SRC = REPO / '阅读页' / '《异常序列》第1-105章.html'  # 版式骨架（仓库内）
OUT = ROOT / '08_正文' / '鹏城属相局_阅读页.html'
CHDIR = ROOT / '08_正文' / '第一卷_清零者归来'
TITLE = '《鹏城属相局》'
# 可选：命令行指定源目录 / 输出页 / 标题，默认行为不变
if len(sys.argv) > 1: CHDIR = Path(sys.argv[1]).resolve()
if len(sys.argv) > 2: OUT = Path(sys.argv[2]).resolve()
if len(sys.argv) > 3: TITLE = sys.argv[3]
if not SRC.exists():
    raise SystemExit(f'缺版式骨架：{SRC}')

CN = ['零','一','二','三','四','五','六','七','八','九']
def cn_num(n):
    if n < 10: return CN[n]
    if n < 20: return '十' + (CN[n%10] if n%10 else '')
    if n < 100:
        return CN[n//10] + '十' + (CN[n%10] if n%10 else '')
    return str(n)

def cn_title(n):
    return '第' + cn_num(n) + '章'

lines = open(SRC, encoding='utf-8').read().split('\n')
head = '\n'.join(lines[0:113])   # head+CSS+nav+panel+<div class="wrap">
tail = '\n'.join(lines[639:])    # toast + GROUPS脚本 + 主脚本 + body/html

# ---- title ----
head = re.sub(r'<title>.*?</title>', '<title>' + TITLE + '</title>', head, count=1)

# ---- 注入 CSS ----
EXTRA_CSS = """
/* ---------- 数字显示与进度（优化） ---------- */
#progress{position:fixed;left:0;top:0;height:3px;width:0;z-index:30;
  background:var(--accent);transition:width .12s linear;}
.stat{display:none;font-size:12px;color:var(--mut);white-space:nowrap;
  font-variant-numeric:tabular-nums;letter-spacing:.02em;}
.stat b{color:var(--accent);font-weight:600;}
.ch-meta{font-size:12px;color:var(--mut);font-weight:400;margin-left:10px;
  font-variant-numeric:tabular-nums;letter-spacing:0;}
@media(min-width:720px){.stat{display:block;}}
@media(max-width:719px){.copy-all{display:none;}}
"""
head = head.replace('</style>', EXTRA_CSS + '</style>', 1)
head = head.replace('<span class="search-box">',
    '<span class="stat" id="statbar" title="全书字数 / 当前章 / 总章数">…</span><span class="search-box">', 1)
head = head.replace('<nav id="toc">', '<div id="progress"></div>\n<nav id="toc">', 1)

# ---- 扫描章节文件 ----
files = sorted(glob.glob(os.path.join(CHDIR, '第*章_*.md')))
chapters = []
for fp in files:
    bn = os.path.basename(fp)
    m = re.match(r'第(\d+)章_(.+)\.md$', bn)
    if not m: continue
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
    if i < len(chapters)-1: nav.append(f'<a onclick="goTo({chapters[i+1]["n"]})">下一章 &rarr;</a>')
    nav.append('<span class="sp"></span>')
    nav.append(f'<a onclick="copyRange(1,{chapters[-1]["n"]})">复制本组（1-{chapters[-1]["n"]}）</a>')
    nav.append('<a href="#top">回到顶部</a>')
    secs.append(
        f'<section class="chapter" id="chapter-{n}">\n'
        f'  <div class="ch-head"><h2 data-cn="{cn_num(n)}" data-t="{html.escape(c["name"],quote=True)}">'
        f'{cn_title(n)} · {html.escape(c["name"])}<span class="ch-meta">约 {c["w"]} 字</span></h2>'
        f'<button class="copy-btn" onclick="copyChapter({n})">复制本章</button></div>\n'
        f'  <div class="ch-body" id="body-{n}">' + ''.join(c['paras']) + '</div>\n'
        f'  <div class="ch-foot">' + ''.join(nav) + '</div>\n'
        f'</section>\n')

# ---- GROUPS（按千章大纲十卷）----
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
tail = re.sub(r'var GROUPS=\[.*?\];var AUTO_COLLAPSE=\d+;', new_groups, tail, count=1)

# ---- 追加统计/进度脚本 ----
EXTRA_JS = r"""
/* ---------- 数字显示与阅读进度（优化） ---------- */
function fmtNum(n){ return String(n).replace(/\B(?=(\d{3})+(?!\d))/g, ','); }
function updateStats(){
  if(!window.CH || !CH.length) return;
  var totalW=0, maxN=0;
  for(var i=0;i<CH.length;i++){ totalW+=CH[i].w; if(CH[i].n>maxN) maxN=CH[i].n; }
  var secs=document.querySelectorAll('.chapter'), cur=CH[0].n;
  for(var i=0;i<secs.length;i++){
    if(secs[i].getBoundingClientRect().top <= 160)
      cur=parseInt(secs[i].id.replace('chapter-',''),10);
  }
  var sb=document.getElementById('statbar');
  if(sb) sb.innerHTML='<b>'+fmtNum(totalW)+'</b> 字 · <b>'+cur+'</b>/<b>'+fmtNum(maxN)+'</b> 章';
}
function updateProgress(){
  var d=document.documentElement;
  var max=(d.scrollHeight-d.clientHeight);
  var pct=max>0 ? Math.min(100,Math.max(0,d.scrollTop/max*100)) : 100;
  var bar=document.getElementById('progress');
  if(bar) bar.style.width=pct+'%';
}
document.addEventListener('DOMContentLoaded',function(){
  var t=setInterval(function(){
    if(window.CH && CH.length){ clearInterval(t); updateStats(); updateProgress(); }
  },120);
  window.addEventListener('scroll',function(){updateProgress();updateStats();},{passive:true});
  window.addEventListener('resize',function(){updateProgress();updateStats();});
});
"""
pos = tail.rfind('</script>')
tail = tail[:pos] + EXTRA_JS + tail[pos:]

final = head + '\n' + ''.join(secs) + '</div>\n' + tail
open(OUT, 'w', encoding='utf-8').write(final)
print('OUTPUT', OUT)
print('CHAPTERS', len(chapters), '|', ', '.join(f'{c["n"]}:{c["name"]}({c["w"]}字)' for c in chapters))
print('SIZE', len(final), 'chars')
# ima 上传提醒：每满 10 章
n = len(chapters)
if n > 0 and n % 10 == 0:
    print(f'[提醒] 已满 {n} 章：若尚未上传，请执行 ima 上传（目标库：AI 小说）；若已上传则忽略，下次为第 {n + 10} 章。详见 10_发布与同步/ima上传规则.md')
else:
    print(f'[ima] 当前 {n} 章，距下次上传（每10章）还差 {10 - n % 10} 章')
