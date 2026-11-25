# -*- coding: utf-8 -*-
"""项目一致性体检（零依赖，可直接在干净 clone 里跑）。

解决的问题：字数、脚本数、镜数这类"人肉抄进 README 的数字"最容易在改稿后过期。
本脚本把口径收敛到一处：所有数字现算，再与 README / 阅读页 / 交付清单对账。

用法：
    python3 06_生成脚本/check_project_consistency.py          # 全部检查
    python3 06_生成脚本/check_project_consistency.py --quiet  # 只打印失败项

退出码：0 = 全部通过；1 = 有失败项（适合接 CI / pre-commit）。
"""
import csv
import glob
import html
import os
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
QUIET = '--quiet' in sys.argv

# 历史快照/审计记录里允许保留旧数字，不算过期
ALLOW_OLD = (
    '07_历史存档', '10_发布与同步/归档包', '12_校验报告',
    '08_正文/修订记录', '15_漫剧制作/归档_20261123',
)

results = []   # (ok, label, detail)


def check(label, ok, detail=''):
    results.append((bool(ok), label, detail))


def read(p):
    return Path(p).read_text(encoding='utf-8')


# ---------- 1. 正文：逐章字数与正文 HTML（与 build_reader 同口径） ----------
def chapter_bodies():
    out = []
    for fp in sorted(glob.glob(str(ROOT / '08_正文/第一卷_清零者归来/第*章_*.md'))):
        raw = read(fp).split('> **本章埋线说明')[0]
        body = '\n'.join(raw.split('\n')[1:])
        paras = []
        for ln in body.split('\n'):
            s = ln.strip()
            if not s:
                continue
            if s == '---' or re.match(r'^（第\s*\d+\s*章.*完）', s):
                paras.append('<p class="sep">· · ·</p>')
                continue
            paras.append('<p>' + html.escape(s, quote=False) + '</p>')
        while len(paras) >= 2 and paras[-1] == '<p class="sep">· · ·</p>' and paras[-2] == '<p class="sep">· · ·</p>':
            paras.pop()
        out.append((int(re.search(r'第(\d+)章', os.path.basename(fp)).group(1)),
                    ''.join(paras)))
    return sorted(out)


def chapter_words():
    out = []
    for n, body in chapter_bodies():
        txt = re.sub(r'<[^>]+>', '', body).replace('·', '')
        out.append((n, len(re.sub(r'\s', '', txt))))
    return out


chs = chapter_words()
total = sum(w for _, w in chs)
nums_seq = [n for n, _ in chs]
check('正文章节连续', len(chs) >= 21 and nums_seq == list(range(1, len(chs) + 1)),
      f'{len(chs)} 章，编号连续（基线 21 章）')
check('正文字数', total > 0, f'{total} 字（逐章 {" / ".join(str(w) for _, w in chs)}）')

# ---------- 2. 阅读页：章数、字数、正文文本 ----------
page = ROOT / '08_正文/鹏城属相局_阅读页.html'
if page.exists():
    h = read(page)
    metas = [int(x) for x in re.findall(r'<span class="ch-meta">约 (\d+) 字</span>', h)]
    check('阅读页章数', len(metas) == len(chs), f'HTML {len(metas)} 章 / 正文 {len(chs)} 章')
    check('阅读页字数', metas == [w for _, w in chs],
          f'HTML 合计 {sum(metas)} / 正文合计 {total}')
    bodies = re.findall(r'<div class="ch-body" id="body-\d+">(.*?)</div>', h, re.S)
    expected = [body for _, body in chapter_bodies()]
    check('阅读页正文逐章逐字一致', bodies == expected,
          f'HTML {len(bodies)} 章 / md 生成 {len(expected)} 章，'
          f'首个差异章：{next((i + 1 for i, (a, b) in enumerate(zip(bodies, expected)) if a != b), "无")}')
else:
    check('阅读页存在', False, str(page))

# ---------- 3. README 的逐章与合计 ----------
rm = read(ROOT / 'README.md')
rm_pairs = re.findall(r'第 (\d+) 章《[^》]+》（([\d,]+) 字）', rm)
rm_nums = [int(w.replace(',', '')) for _, w in rm_pairs]
rm_idx = [int(n) for n, _ in rm_pairs]
check('README 逐章字数', rm_nums == [w for _, w in chs] and rm_idx == nums_seq,
      f'README {rm_nums} / 实际 {[w for _, w in chs]}')
check('README 合计字数', f'{total:,}' in rm, f'README 应出现 {total:,}')

# ---------- 4. 脚本数量 ----------
py = sorted((ROOT / '06_生成脚本').glob('*.py'))
m = re.search(r'共\s*(\d+)\s*个\s*py', read(ROOT / '06_生成脚本/README.md'))
check('06 脚本数', m and int(m.group(1)) == len(py), f'实际 {len(py)} 个 py，README 写 {m.group(1) if m else "?"}')
check('阅读页骨架存在', (ROOT / '06_生成脚本/版式骨架/阅读页骨架.html').exists())

# ---------- 5. 漫剧第 1 集：79 镜 / 266 秒 / 58 块 / 禁用词 0 ----------
sb = ROOT / '15_漫剧制作/第一集_分镜表_v2.md'
if sb.exists():
    sec = False
    rows = []
    for ln in read(sb).split('\n'):
        if ln.startswith('## 三、'):
            sec = True
            continue
        if sec and ln.startswith('## '):
            break
        if sec and ln.startswith('|'):
            c = [x.strip() for x in ln.strip().strip('|').split('|')]
            if re.fullmatch(r'\d+[A-Z]?', c[0]):
                rows.append(c)
    try:
        dur = sum(int(r[6]) for r in rows)
    except Exception:
        dur = -1
    check('第 1 集镜数', len(rows) == 79, f'{len(rows)} 镜')
    check('第 1 集时长', dur == 266, f'{dur} 秒')

prompt = ROOT / '15_漫剧制作/漫剧提示词_完整版.md'
if prompt.exists():
    blocks = read(prompt).count('```') // 2
    banned = len(re.findall(r'干净平滑皮肤|柔和次表面散射|三渲二|二次元', read(prompt)))
    check('漫剧提示词块数', blocks == 58, f'{blocks} 块（期望 58）')
    check('禁用风格串', banned == 0, f'{banned} 处命中')

# ---------- 6. 分镜表（xlsx）结构与时长 ----------
xlsx = ROOT / '14_短剧制作/分镜表.xlsx'
if xlsx.exists():
    try:
        import openpyxl
        wb = openpyxl.load_workbook(xlsx, read_only=True)
        ws = wb['分镜总表']
        data = [r for r in ws.iter_rows(min_row=2, values_only=True) if any(c not in (None, '') for c in r)]
        dur = sum(float(r[5]) for r in data if r[5] not in (None, ''))
        check('短剧镜头数', len(data) == 412, f'{len(data)} 镜')
        check('短剧总时长', abs(dur - 2142.8) < 0.05, f'{dur:.1f} 秒')
    except ImportError:
        check('短剧 xlsx 校验', True, '跳过：未安装 openpyxl')

# ---------- 7. 旧口径残留 ----------
old = []
for fp in glob.glob(str(ROOT / '**/*.md'), recursive=True):
    rel = os.path.relpath(fp, ROOT)
    if any(rel.startswith(a) for a in ALLOW_OLD):
        continue
    txt = read(fp)
    for pat in ('21,719', '2.16 万', '2.18 万'):
        if pat in txt:
            old.append(f'{rel}:{pat}')
    # 21,774 允许作为"原版"引用出现，但必须同句带"原版"
    for line in txt.split('\n'):
        if '21,774' in line and '原版' not in line:
            old.append(f'{rel}:21,774')
check('旧口径残留', not old, '; '.join(old[:5]))

# ---------- 8. 本地链接 ----------
missing = []
for fp in glob.glob(str(ROOT / '**/*.md'), recursive=True):
    base = os.path.dirname(fp)
    for tgt in re.findall(r'\]\(([^)\s]+)\)', read(fp)):
        if tgt.startswith(('http', '#', 'mailto')):
            continue
        p = tgt.split('#')[0]
        if not p:
            continue
        if not (os.path.exists(os.path.join(base, p)) or os.path.exists(os.path.join(str(ROOT), p))):
            if 'VB-BEAST' in p or '十二生肖/' in p:   # 外部瑞兽资产，仅归档合集引用
                continue
            missing.append(f'{os.path.relpath(fp, ROOT)} -> {p}')
check('本地链接', not missing, '; '.join(missing[:5]))

# ---------- 9. 资产台账 ----------
man = ROOT / '03_成品视觉/ASSETS_MANIFEST.csv'
if man.exists():
    rows = list(csv.reader(open(man, encoding='utf-8-sig')))
    img = sum(int(r[4]) for r in rows[1:] if r[4].isdigit())
    check('资产台账', len(rows) - 1 == 19 and img == 504, f'{len(rows)-1} 组 / {img} 件')
    # 脚本 assets_md5/upload_assets 会回填单元格，但不许增删行或列（否则人工维护的 19 组口径会被撑乱）
    bad_cols = [r[0] for r in rows[1:] if len(r) != len(rows[0])]
    check('资产台账列数', not bad_cols,
          '19 行均为 %d 列' % len(rows[0]) if not bad_cols else f'列数异常：{", ".join(bad_cols[:5])}')
else:
    check('资产台账存在', False)

# ---------- 10. 设定层：索引覆盖 / 伏笔编号 / 过期口径 / 大纲对齐 ----------
SET = ROOT / '01_设定文档'
set_readme = SET / 'README.md'
if set_readme.exists():
    idx = read(set_readme)
    missing_idx = [f.name for f in sorted(SET.glob('*.md')) if f.name != 'README.md' and f.name not in idx]
    check('设定索引覆盖', not missing_idx,
          f'{len(list(SET.glob("*.md"))) - 1} 份设定文档均已入索引' if not missing_idx
          else f'索引里没有：{", ".join(missing_idx[:5])}')
else:
    check('设定索引存在', False, '缺 01_设定文档/README.md')

pp = ROOT / '02_记忆库/PLOT_POINTS.md'
if pp.exists():
    nums = sorted({int(x) for x in re.findall(r'\|\s*F(\d{2})\s*\|', read(pp).replace('**', ''))})
    ok_seq = nums == list(range(1, len(nums) + 1))
    check('伏笔编号连续', ok_seq and len(nums) >= 18,
          f'F01–F{len(nums):02d} 连续' if ok_seq else f'断号/重号：{[n for i, n in enumerate(nums) if n != i + 1][:5]}')

master = read(ROOT / '01_设定文档/设定总纲.md')
# §1.5 变更登记表会引用旧口径（「旧 → 新」），检查时剔除这一段，只看正文条款
_m_head, _, _m_rest = master.partition('## 1.5 设定变更登记')
master = _m_head + ('# 第二部分' + _m_rest.split('# 第二部分', 1)[1] if '# 第二部分' in _m_rest else '')
stale = [t for t in ('陆父进入档案库最里层被冻结', '陆父入门被冻结', '一半带进门') if t in master]
check('总纲无过期口径', not stale and '几天前' in master,
      '时间线三处已按事件时间线改写' if not stale else f'仍含旧口径：{stale}')

outline = read(ROOT / '01_设定文档/大纲.md')
titles = re.findall(r'### 第 (\d+) 章[　 ]([^　\n]+)', outline)
out_titles = {int(n): t for n, t in titles}
ch_files = {}
for fp in glob.glob(str(ROOT / '08_正文/第一卷_清零者归来/第*章_*.md')):
    m = re.match(r'第(\d+)章_(.+)\.md$', os.path.basename(fp))
    if m:
        ch_files[int(m.group(1))] = m.group(2)
mismatch = [f'第{n}章 {ch_files[n]} ≠ 大纲 {out_titles.get(n, "缺")}'
            for n in sorted(ch_files) if out_titles.get(n) != ch_files[n]]
check('大纲与正文对齐', not mismatch and len(ch_files) >= 10,
      f'1–{len(ch_files)} 章标题与正文一致' if not mismatch else '; '.join(mismatch[:3]))

# ---------- 10.5 硬规则条数：STORY_BIBLE ↔ 总纲 §1.3 ----------
sb = read(ROOT / '02_记忆库/STORY_BIBLE.md')
sec4 = sb.split('## 四、世界观硬规则')[1].split('\n## ')[0]
n_sb = len([ln for ln in sec4.split('\n') if ln.startswith('- ')])
sec13 = master.split('## 1.3 世界观硬规则')[1].split('\n## ')[0]
n_zo = len(re.findall(r'^\| \d+ \|', sec13, re.M))
check('硬规则条数一致', n_sb == n_zo and n_sb >= 10, f'STORY_BIBLE {n_sb} 条 / 总纲 {n_zo} 条')

# ---------- 10.6 骨架映射完整：26 行、章号 1–26 各一次 ----------
mapf = ROOT / '01_设定文档/双坐标映射_骨架与千章.md'
if mapf.exists():
    rows = re.findall(r'^\| (\d+) \| [^|]+ \| 弧', read(mapf), re.M)
    seq = [int(x) for x in rows]
    check('骨架映射完整', seq == list(range(1, 27)), f'{len(seq)} 行 / 章号 1–26' )
else:
    check('骨架映射存在', False, '缺 01_设定文档/双坐标映射_骨架与千章.md')

# ---------- 10.7 写作规则（文风四查，来自 09/11 的写作规则） ----------
TIME_WORDS = re.compile(r'(凌晨|清晨|早上|上午|中午|下午|傍晚|晚上|夜里|当晚|次日|第二天|第三天|三天后|一周后|一个月后|几小时后|[一二三四五六七八九十\d]+点整?)')
first_paras = []
for fp in sorted(glob.glob(str(ROOT / '08_正文/第一卷_清零者归来/第*章_*.md'))):
    body = read(fp).split('> **本章埋线说明')[0].split('\n')
    paras = [x.strip() for x in body[1:] if x.strip() and x.strip() != '---']
    n = int(re.search(r'第(\d+)章', os.path.basename(fp)).group(1))
    if paras:
        first_paras.append((n, paras[0]))
bad_open = [f'第{n}章「{t[:18]}」' for n, t in first_paras if n != 1 and TIME_WORDS.search(t)]
check('开头无时间路标', not bad_open,
      f'{len(first_paras)} 章首句均无时间状语（第 1 章按规则豁免）' if not bad_open else '；'.join(bad_open[:3]))

body_all = ''.join(read(fp).split('> **本章埋线说明')[0] for fp in glob.glob(str(ROOT / '08_正文/第一卷_清零者归来/第*章_*.md')))
n_cn_quote = len(re.findall(r'[“”]', body_all))
check('正文无中文引号', n_cn_quote == 0, f'{n_cn_quote} 处（正文统一 ASCII 双引号）')

AI_WORDS = re.compile(r'(首先|其次|综上所述|就在这时|总而言之|值得注意的是|一言以蔽之)')
hits = AI_WORDS.findall(body_all)
check('正文无 AI 连接词', not hits, f'{len(hits)} 处' if hits else '0 处（去 AI 味第 2 条）')

def _grams(t, k=12):
    t = re.sub(r'[\s"”]', '', t)
    return {t[i:i + k] for i in range(len(t) - k)}
seen = {}
for fp in sorted(glob.glob(str(ROOT / '08_正文/第一卷_清零者归来/第*章_*.md'))):
    fn = os.path.basename(fp)
    for g in _grams(read(fp).split('> **本章埋线说明')[0]):
        seen.setdefault(g, set()).add(fn)
dups = [g for g, fs in seen.items() if len(fs) >= 3]
check('跨章无重复桥段', not dups, f'{len(dups)} 条 12 字片段出现在 3 章以上' if dups else '0 条')

# ---------- 10.8 写作流程：开工卡 / 伏笔超期 / 对话比 ----------
map_txt = read(ROOT / '01_设定文档/双坐标映射_骨架与千章.md')
pending = [ln for ln in map_txt.split('\n') if ln.startswith('|') and '⏳' in ln]
if pending:
    nxt = pending[0]
    m_arc = re.search(r'弧(\d+)', nxt)
    arc_no = int(m_arc.group(1)) if m_arc else 0
    cards = glob.glob(str(ROOT / f'01_设定文档/弧级开工/弧{arc_no}_*.md'))
    ok_card = bool(cards)
    detail = f'弧{arc_no:02d} 开工卡已就位' if ok_card else f'缺 01_设定文档/弧级开工/弧{arc_no}_*.md'
    if ok_card:
        c = read(cards[0])
        miss = [k for k in ('主案', '副线', '收', '埋') if f'**{k}' not in c and f'- {k}' not in c and f'{k}：' not in c]
        ok_card = not miss
        detail = f'弧{arc_no:02d} 四项齐全' if ok_card else f'弧{arc_no:02d} 开工卡缺：{miss}'
    check('弧级开工卡', ok_card, detail)
else:
    check('弧级开工卡', True, '全部骨架章已落地，无待写弧')

pp_txt = read(ROOT / '02_记忆库/PLOT_POINTS.md')
LONG = {'F01', 'F02', 'F03', 'F07'}          # 长线伏笔，按回声机制不算超期
STALE = 30                                     # 埋了 30 章还没回收 = 告警
late = []
scanned = 0
for ln in pp_txt.split('\n'):
    m_f = re.match(r'\|\s*\*{0,2}(F\d{2})\*{0,2}\s*\|', ln)
    if not m_f:
        continue
    cells = [x.strip() for x in ln.strip().strip('|').split('|')]
    if len(cells) < 6:
        continue
    fid, where, status = m_f.group(1), cells[2], cells[5]
    nums = re.findall(r'\d+', where)
    if not nums or fid in LONG:
        continue
    # 「已回收」但状态里带未指名/仍空 → 只算部分回收，仍受超期约束
    partly_open = ('仍空' in status) or ('未指名' in status)
    if '已回收' in status and not partly_open:
        continue
    scanned += 1
    if len(chs) - int(nums[0]) > STALE:
        late.append(f'{fid}（第{nums[0]}章埋，已{len(chs) - int(nums[0])}章未收）')
check('伏笔不超期', not late,
      f'扫描 {scanned} 条在途伏笔，无超期' if not late else '；'.join(late[:4]))

DIALOG = {2: '旁观式观相章，全章无对话是设计'}
bad_ratio = []
for fp in sorted(glob.glob(str(ROOT / '08_正文/第一卷_清零者归来/第*章_*.md'))):
    n = int(re.search(r'第(\d+)章', os.path.basename(fp)).group(1))
    body = read(fp).split('> **本章埋线说明')[0].split('\n')
    paras = [x.strip() for x in body[1:] if x.strip() and x.strip() != '---']
    if not paras:
        continue
    ratio = sum(1 for x in paras if x.startswith('"')) / len(paras)
    if n in DIALOG:
        continue
    if not (0.15 <= ratio <= 0.65):
        bad_ratio.append(f'第{n}章 {ratio:.0%}')
check('对话比在区间内', not bad_ratio, '各章 15%–65%' if not bad_ratio else '；'.join(bad_ratio))

# ---------- 10.8b 章长基线（2026-11-23 新增：基线 2,500，重点/高潮章可上浮） ----------
LO, HI = 2200, 4800
bad_len = [f'第{n}章 {w}' for n, w in chs if not (LO <= w <= HI)]
check('章长在基线区间', not bad_len,
      f'{len(chs)} 章 {LO:,}–{HI:,} 字（基准 2,500）' if not bad_len else '；'.join(bad_len))

# ---------- 11. 凭证忽略规则 ----------
gi = ROOT.parent / '.gitignore'
gi_txt = gi.read_text(encoding='utf-8') if gi.is_file() else ''
check('凭证忽略规则', '.env' in gi_txt,
      '仓库根 .gitignore 含 *.env' if '.env' in gi_txt else '仓库根 .gitignore 缺失或不含 .env（凭证文件有被误提交的风险）')

# ---------- 输出 ----------
fails = [r for r in results if not r[0]]
if not QUIET:
    for ok, label, detail in results:
        print(f'{"PASS" if ok else "FAIL"}  {label}' + (f'  —  {detail}' if detail else ''))
print(f'\n{len(results) - len(fails)}/{len(results)} 项通过'
      + (f'，{len(fails)} 项失败' if fails else '，全部通过 ✅'))
sys.exit(1 if fails else 0)
