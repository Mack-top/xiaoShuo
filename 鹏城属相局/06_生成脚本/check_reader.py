# -*- coding: utf-8 -*-
"""阅读页自动校验（零依赖）。

做三件事：
1) 用 build_reader.py 在临时目录重新生成一份阅读页，与仓库里的页面逐字节比对；
2) 校验生成页里关键功能标记仍在（防止改骨架时误删）；
3) 若本机有 node，则对页面内联脚本做语法检查（没有则跳过，不算失败）。

用法：
    python3 06_生成脚本/check_reader.py
退出码：0 = 全部通过；1 = 有失败项（可直接接 CI / pre-commit）。
"""
import re
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BUILD = ROOT / '06_生成脚本' / 'build_reader.py'
PAGE = ROOT / '08_正文' / '鹏城属相局_阅读页.html'
SRC = ROOT / '08_正文' / '第一卷_清零者归来'
TITLE = '《鹏城属相局》'

results = []


def check(label, ok, detail=''):
    results.append((bool(ok), label, detail))


check('构建脚本与阅读页存在', BUILD.exists() and PAGE.exists())
if not (BUILD.exists() and PAGE.exists()):
    for ok, label, detail in results:
        print(('PASS ' if ok else 'FAIL ') + label + ('  — ' + detail if detail else ''))
    sys.exit(1)

with tempfile.TemporaryDirectory() as td:
    tmp = Path(td) / 'reader.html'
    p = subprocess.run([sys.executable, str(BUILD), str(SRC), str(tmp), TITLE],
                       capture_output=True, text=True)
    check('重新生成成功', p.returncode == 0, (p.stderr or p.stdout)[:200])
    if p.returncode == 0:
        a = PAGE.read_bytes()
        b = tmp.read_bytes()
        check('阅读页可由骨架逐字节复现', a == b,
              f'仓库 {len(a)} B / 重新生成 {len(b)} B')

        h = a.decode('utf-8')
        body_ids = [int(n) for n in re.findall(r'<div class="ch-body" id="body-(\d+)">', h)]
        source_ids = sorted(int(m.group(1)) for fp in SRC.glob('第*章_*.md')
                            if (m := re.match(r'第(\d+)章_', fp.name)))
        check('正文与章节文件齐全', bool(source_ids) and
              source_ids == list(range(1, len(source_ids) + 1)) and body_ids == source_ids,
              f'阅读页 {len(body_ids)} 章 / 正文 {len(source_ids)} 章')

        markers = {
            '底部导航': 'id="chapterNav"',
            '横滑工具条': 'id="tools"',
            '续读自动恢复': 'function autoResume()',
            '分帧搜索': 'function searchItems(',
            '设定速查': 'var GLOSS=[',
            '精确笔记': 'function wrapExact(',
            'ima 上传包': 'function imaPackage()',
            '数据导入导出': 'function importData(',
            '朗读': 'function toggleTTS()',
            '阅读统计': 'function tickStats()',
            '平台导出': 'function platformText(',
            '无障碍跳转': 'class="skip-link"',
        }
        for label, token in markers.items():
            check('功能标记 · ' + label, token in h)

        js = '\n'.join(re.findall(r'<script>(.*?)</script>', h, re.S))
        node = shutil.which('node')
        if node:
            jf = Path(td) / 'inline.js'
            jf.write_text(js, encoding='utf-8')
            p2 = subprocess.run([node, '--check', str(jf)], capture_output=True, text=True)
            check('内联脚本语法', p2.returncode == 0, p2.stderr[:200])
        else:
            print('SKIP 内联脚本语法  —  本机未找到 node')

for ok, label, detail in results:
    print(('PASS ' if ok else 'FAIL ') + label + ('  — ' + detail if detail else ''))
fails = sum(1 for ok, _, _ in results if not ok)
print(f'{len(results) - fails}/{len(results)} 项通过' + (' ✅' if not fails else ' ❌'))
sys.exit(1 if fails else 0)
