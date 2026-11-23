# -*- coding: utf-8 -*-
"""资产 MD5 登记（零依赖，不需要任何云账号）。

用途：把本地盘上的图片素材逐件算 MD5，回填 `03_成品视觉/ASSETS_MANIFEST.csv`，
让「图片到底有没有、在不在、是不是同一张」从口头承诺变成可核对的数据。

用法：
    # 1) 干跑：只扫描 + 打印覆盖情况，不写任何文件
    python3 06_生成脚本/assets_md5.py --root D:/鹏城属相局

    # 2) 真写：生成明细 CSV，并回填台账的「MD5 / 存放位置」两列
    python3 06_生成脚本/assets_md5.py --root D:/鹏城属相局 --apply

    # 3) 在仓库根目录直接跑（自动识别 鹏城属相局/ 前缀）
    python3 06_生成脚本/assets_md5.py --root . --apply

参数：
    --root DIR        素材根目录，需包含 03_成品视觉 / 04_原始素材 / 05_去水印素材 /
                      13_平台运营 / 15_漫剧制作 中的若干个子目录
    --manifest PATH   台账路径，默认 03_成品视觉/ASSETS_MANIFEST.csv
    --out-dir DIR     明细 CSV 输出目录，默认 03_成品视觉
    --date YYYYMMDD   文件名用日期，默认今天
    --label TEXT      「存放位置」里写的机器/盘符别名，默认取 root 的最后一段
    --apply           不加只干跑；加了才写盘
    --require-full    覆盖率不足时退出码 1（适合接 CI / 交付前检查）

退出码：0 = 正常；1 = --require-full 且未覆盖全；2 = 参数或路径错误。

归组规则写在 RULES 里，一行一个目录前缀，按顺序匹配，先匹配先生效。
新增资产目录时只需在 RULES 里加一行，脚本其余部分不用改。
"""
import argparse
import csv
import datetime
import hashlib
import os
import struct
import sys
from collections import OrderedDict, defaultdict
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = REPO / '03_成品视觉/ASSETS_MANIFEST.csv'
IMG_EXT = {'.png', '.jpg', '.jpeg', '.webp', '.tif', '.tiff'}

# (目录前缀, 判定, 组号)；判定为 None 表示该前缀下的文件都归此组
RULES = [
    ('03_成品视觉/角色', '设定表', 'A01'),
    ('03_成品视觉/角色', '锚点卡', 'A02'),
    ('03_成品视觉/反派', '设定表', 'A01'),
    ('03_成品视觉/反派', '锚点卡', 'A02'),
    ('03_成品视觉/配角', '设定表', 'A01'),
    ('03_成品视觉/配角', '锚点卡', 'A02'),
    ('03_成品视觉/道具', '设定表', 'A03'),
    ('03_成品视觉/道具', '锚点卡', 'A04'),
    ('03_成品视觉/场景', '设定表', 'A05'),
    ('03_成品视觉/场景', '锚点卡', 'A06'),
    ('04_原始素材', None, 'A07'),
    ('05_去水印素材', None, 'A08'),
    ('13_平台运营', '封面', 'A17'),
    ('13_平台运营', '头像', 'A18'),
    ('15_漫剧制作/角色形象/素材', None, 'A11'),
    ('15_漫剧制作/角色形象', '锚点卡', 'A09'),
    ('15_漫剧制作/角色形象', '设定表', 'A10'),
    ('15_漫剧制作/角色形象', None, 'A09'),          # 兜底：角色形象下未命名的图按锚点卡口径
    ('15_漫剧制作/首帧成品', '尾帧', 'A13'),
    ('15_漫剧制作/首帧成品', None, 'A12'),
    ('15_漫剧制作/道具特效', None, 'A14'),
    ('15_漫剧制作/场景氛围', None, 'A15'),
    ('15_漫剧制作/概念验证图', None, 'A16'),
    ('15_漫剧制作/归档_20261123/01_拼版与目检', None, 'A19'),
]


def norm(path):
    """把绝对/相对路径统一成以素材根为起点的 POSIX 相对路径。"""
    p = str(path).replace('\\', '/')
    while p.startswith('./'):
        p = p[2:]
    parts = [x for x in p.split('/') if x]
    if parts and parts[0] == '鹏城属相局':
        parts = parts[1:]
    return '/'.join(parts)


def classify(rel):
    for prefix, needle, gid in RULES:
        if not rel.startswith(prefix + '/'):
            continue
        if needle is None or needle in rel:
            return gid
    return ''


def md5_file(path, chunk=1 << 20):
    h = hashlib.md5()
    with open(path, 'rb') as f:
        for buf in iter(lambda: f.read(chunk), b''):
            h.update(buf)
    return h.hexdigest()


def sane(n):
    return 0 < n <= 60000        # 超过 6 万像素的边长基本是文件坏了，宁可不报


def image_size(path):
    """零依赖读 PNG / JPEG 宽高，读不出或不可信时返回空串。"""
    try:
        with open(path, 'rb') as f:
            head = f.read(32)
            if head[:8] == b'\x89PNG\r\n\x1a\n' and head[12:16] == b'IHDR':
                w, h = struct.unpack('>II', head[16:24])
                return f'{w}x{h}' if sane(w) and sane(h) else ''
            if head[:2] == b'\xff\xd8':
                f.seek(2)
                while True:
                    b = f.read(1)
                    if not b:
                        return ''
                    if b != b'\xff':
                        continue
                    marker = f.read(1)
                    while marker == b'\xff':
                        marker = f.read(1)
                    if marker in (b'\xd8', b'\xd9'):
                        continue
                    seg = f.read(2)
                    if len(seg) < 2:
                        return ''
                    ln = struct.unpack('>H', seg)[0]
                    if marker[0] in (0xC0, 0xC1, 0xC2, 0xC3, 0xC5, 0xC6, 0xC7,
                                     0xC9, 0xCA, 0xCB, 0xCD, 0xCE, 0xCF):
                        data = f.read(5)
                        h, w = struct.unpack('>HH', data[1:5])
                        return f'{w}x{h}' if sane(w) and sane(h) else ''
                    f.seek(ln - 2, 1)
    except (OSError, struct.error):
        return ''
    return ''


def scan(root):
    """遍历 root，返回 [{gid, rel, name, size, md5, dims}]，按 rel 排序。"""
    rows = []
    for dp, dns, fns in os.walk(root):
        dns[:] = sorted(d for d in dns if d not in ('.git', '__pycache__'))
        for fn in sorted(fns):
            if Path(fn).suffix.lower() not in IMG_EXT:
                continue
            fp = Path(dp) / fn
            rel = norm(Path(dp).relative_to(root).as_posix() + '/' + fn)
            rows.append({
                'gid': classify(rel),
                'rel': rel,
                'name': fn,
                'size': fp.stat().st_size,
                'md5': md5_file(fp),
                'dims': image_size(fp),
            })
    rows.sort(key=lambda r: r['rel'])
    return rows


def read_manifest(path):
    with open(path, encoding='utf-8-sig', newline='') as f:
        return list(csv.reader(f))


def write_manifest(path, rows):
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        csv.writer(f, lineterminator='\r\n').writerows(rows)


def write_detail(path, rows, groups):
    cols = ['组号', '资产组', '相对路径', '文件名', '字节数', 'MB', 'MD5', '尺寸', '备注']
    with open(path, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.writer(f, lineterminator='\r\n')
        w.writerow(cols)
        for r in rows:
            w.writerow([
                r['gid'] or '未归类', groups.get(r['gid'], ''),
                r['rel'], r['name'], r['size'], f"{r['size'] / 1048576:.2f}",
                r['md5'], r['dims'],
                '' if r['gid'] else '目录不在 RULES 里，请补一行规则',
            ])


def main():
    ap = argparse.ArgumentParser(description='扫描本地素材并回填 ASSETS_MANIFEST.csv 的 MD5')
    ap.add_argument('--root', required=True, help='素材根目录')
    ap.add_argument('--manifest', default=str(DEFAULT_MANIFEST))
    ap.add_argument('--out-dir', default=str(DEFAULT_MANIFEST.parent))
    ap.add_argument('--date', default=None)
    ap.add_argument('--label', default=None)
    ap.add_argument('--apply', action='store_true')
    ap.add_argument('--require-full', action='store_true')
    a = ap.parse_args()

    root = Path(a.root).expanduser()
    if not root.is_dir():
        print(f'✗ 素材根目录不存在：{root}', file=sys.stderr)
        return 2
    man = Path(a.manifest)
    if not man.is_file():
        print(f'✗ 台账不存在：{man}', file=sys.stderr)
        return 2

    date = a.date or datetime.date.today().strftime('%Y%m%d')
    label = a.label or root.resolve().name or '本地盘'
    out_dir = Path(a.out_dir)
    detail = out_dir / f'资产MD5明细_{date}.csv'

    mrows = read_manifest(man)
    head = mrows[0]
    idx = {name: i for i, name in enumerate(head)}
    for col in ('组号', '资产组', '数量', 'MD5', '存放位置'):
        if col not in idx:
            print(f'✗ 台账缺列：{col}（现有列：{", ".join(head)}）', file=sys.stderr)
            return 2
    groups = {r[idx['组号']]: r[idx['资产组']] for r in mrows[1:]}
    expect = {r[idx['组号']]: int(r[idx['数量']]) for r in mrows[1:] if r[idx['数量']].isdigit()}

    rows = scan(root)
    by_group = OrderedDict((g, []) for g in groups)
    for r in rows:
        by_group.setdefault(r['gid'], []).append(r)

    # ---- 报告 ----
    print(f'素材根目录：{root.resolve()}')
    print(f'扫描到图片：{len(rows)} 件\n')
    print(f'{"组":<5}{"资产组":<28}{"实测":>6}{"计划":>6}  状态')
    filled = 0
    for gid, items in by_group.items():
        if gid == '':
            continue
        n, exp = len(items), expect.get(gid, 0)
        filled += n
        mark = '齐' if n == exp else ('未找到' if n == 0 else f'缺 {exp - n}')
        print(f'{gid:<5}{groups.get(gid, ""):<28}{n:>6}{exp:>6}  {mark}')
    un = by_group.get('', [])
    if un:
        print(f'\n未归类 {len(un)} 件：')
        for r in un[:10]:
            print(f'  - {r["rel"]}')
        if len(un) > 10:
            print(f'  … 另有 {len(un) - 10} 件')

    total_plan = sum(expect.values())
    print(f'\n合计：{filled}/{total_plan} 件已登记'
          f'（{filled * 100.0 / total_plan:.1f}%，按台账 19 组计划数量计）')

    dup = defaultdict(list)
    for r in rows:
        dup[r['md5']].append(r['rel'])
    dups = {k: v for k, v in dup.items() if len(v) > 1}
    if dups:
        print(f'重复内容 {len(dups)} 组（同一 MD5 出现多次，注意是否误复制）：')
        for k, v in list(dups.items())[:5]:
            print(f'  {k[:8]}… → {len(v)} 个文件：{v[0]}' + (f' 等' if len(v) > 2 else f' / {v[1]}'))

    if not a.apply:
        print('\n（干跑，未写任何文件；加 --apply 生成明细并回填台账）')
        return 1 if (a.require_full and filled != total_plan) else 0

    # ---- 写明细 ----
    out_dir.mkdir(parents=True, exist_ok=True)
    write_detail(detail, rows, groups)
    print(f'\n✓ 明细：{detail}（{len(rows)} 行）')

    # ---- 回填台账 ----
    md5_col, loc_col = idx['MD5'], idx['存放位置']
    changed = 0
    for r in mrows[1:]:
        gid = r[idx['组号']]
        items = by_group.get(gid, [])
        if not items:
            continue
        n, exp = len(items), expect.get(gid, 0)
        tag = f'{n} 件' + ('' if n == exp else f'／计划 {exp} 件，缺 {exp - n}')
        new_md5 = f'见 {detail.name}（{tag}）'
        old = r[md5_col]
        if old.startswith('见 '):            # 原有指向（如静帧清单）保留，追加本次实测
            if detail.name not in old:
                new_md5 = f'{old}；实测 {tag} 见 {detail.name}'
            else:
                new_md5 = old
        new_loc = f'本地已核验（{label}，{tag}）'
        if r[md5_col] != new_md5 or r[loc_col] != new_loc:
            r[md5_col], r[loc_col] = new_md5, new_loc
            changed += 1
    write_manifest(man, mrows)
    print(f'✓ 台账：{man}（回填 {changed} 行）')
    print('  未回填的组保持「待登记」——找不到的素材不编造。')

    if a.require_full and filled != total_plan:
        print(f'\n✗ 覆盖率不足：{filled}/{total_plan}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
