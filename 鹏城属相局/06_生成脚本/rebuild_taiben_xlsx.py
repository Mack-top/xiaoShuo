# -*- coding: utf-8 -*-
"""从 14_短剧制作/配音台本/台词文本/*.txt 重建配音台本.xlsx（三表；行数以当前台词为准）。

说明：原始生成器未入库，此脚本按“一集一角一文件、逐行台词”的现有产物反推；
sheet 结构为 台词总表 / 角色汇总 / 分集汇总，不冒充原始三表版式。
"""
import re
from collections import Counter, defaultdict
from pathlib import Path
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / '14_短剧制作' / '配音台本' / '台词文本'
OUT = ROOT / '14_短剧制作' / '配音台本' / '配音台本.xlsx'

rows = []
for fp in sorted(SRC.glob('*.txt')):
    m = re.match(r'第(\d+)集_(.+)\.txt$', fp.name)
    if not m:
        continue
    ep, role = int(m.group(1)), m.group(2)
    for i, line in enumerate(fp.read_text(encoding='utf-8').splitlines(), 1):
        text = line.strip()
        if text:
            rows.append([ep, role, i, text, len(re.sub(r'\s', '', text))])

wb = Workbook()
wb.remove(wb.active)
head_fill = PatternFill('solid', fgColor='1F4E79')
head_font = Font(bold=True, color='FFFFFF')
wrap = Alignment(wrap_text=True, vertical='top')

def add_sheet(name, headers, data, widths):
    ws = wb.create_sheet(name)
    ws.append(headers)
    for c in ws[1]:
        c.fill, c.font = head_fill, head_font
    for r in data:
        ws.append(r)
    for j, w in enumerate(widths, 1):
        ws.column_dimensions[chr(64 + j)].width = w
    for row in ws.iter_rows(min_row=2):
        for c in row:
            c.alignment = wrap
    ws.freeze_panes = 'A2'

add_sheet('台词总表', ['序号', '集数', '角色', '行号', '台词', '字数'],
          [[i] + r for i, r in enumerate(rows, 1)], [7, 7, 10, 7, 80, 7])

by_role = defaultdict(lambda: [0, 0])
by_ep = defaultdict(lambda: [0, 0])
for ep, role, _, text, n in rows:
    by_role[role][0] += 1
    by_role[role][1] += n
    by_ep[ep][0] += 1
    by_ep[ep][1] += n
total_chars = sum(n for *_, n in rows)
add_sheet('角色汇总', ['角色', '条数', '字数', '字数占比'],
          [[r, v[0], v[1], f'{v[1]/total_chars:.1%}'] for r, v in sorted(by_role.items(), key=lambda x: -x[1][1])],
          [12, 8, 10, 10])
add_sheet('分集汇总', ['集数', '条数', '字数'],
          [[ep, v[0], v[1]] for ep, v in sorted(by_ep.items())], [8, 8, 10])

wb.save(OUT)
print('OUTPUT', OUT)
print('ROWS', len(rows), 'CHARS', total_chars, 'SHEETS', wb.sheetnames)
