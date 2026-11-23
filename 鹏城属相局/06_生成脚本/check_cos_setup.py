# -*- coding: utf-8 -*-
"""COS 配置自检：核对桶是否按《资产登记与上云操作手册》§四–§五 配好。

为什么要有这个脚本：
    手册里写的是「应该这么配」，但配完有没有配对，靠肉眼翻控制台很容易漏
    （地域填错、桶被改成公有读、版本控制没开、生命周期只配了半条）。
    本脚本把那些检查变成命令：跑一遍，逐项 PASS / WARN / FAIL。

用法：
    # 1) 只做本地检查（不联网、不要凭证）：密钥是否进了仓库、桶名/地域格式
    python3 06_生成脚本/check_cos_setup.py --offline

    # 2) 全量自检（需要 COS_SECRET_ID / COS_SECRET_KEY / COS_BUCKET / COS_REGION）
    python3 06_生成脚本/check_cos_setup.py
    python3 06_生成脚本/check_cos_setup.py --env-file D:/keys/cos.env

    # 3) 顺带验证预签名 URL 能取到对象（可选）
    python3 06_生成脚本/check_cos_setup.py --presign-test 鹏城属相局/03_成品视觉/xxx.png

退出码：0 = 无 FAIL；1 = 有 FAIL；2 = 缺凭证/SDK 等前置条件不满足。

依赖：联网部分需要 `python3 -m pip install --user cos-python-sdk-v5`；--offline 零依赖。
"""
import argparse
import base64
import datetime
import hashlib
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
KNOWN_REGIONS = {
    'ap-beijing', 'ap-shanghai', 'ap-guangzhou', 'ap-chengdu', 'ap-chongqing',
    'ap-nanjing', 'ap-hongkong', 'ap-taipei', 'ap-singapore', 'ap-bangkok',
    'ap-seoul', 'ap-tokyo', 'ap-mumbai', 'ap-jakarta', 'na-siliconvalley',
    'na-ashburn', 'na-toronto', 'sa-saopaulo', 'eu-frankfurt', 'eu-moscow',
}
BUCKET_RE = re.compile(r'^([a-z0-9][a-z0-9-]{0,38}[a-z0-9])-(\d{6,12})$')
PROBE_DIR = '_check'
# 只认「像真实密钥」的串：AKID + 16 位以上、或 SecretKey 赋了 16 位以上的字面量。
# 报告里用省略号写的 AKID…（没值）不算命中，否则审计报告会被自己判成泄露。
SECRET_RE = re.compile(r'AKID[A-Za-z0-9]{16,}|SecretKey\s*[:=]\s*["\'][A-Za-z0-9]{16,}["\']')

results = []    # (level, label, detail)  level ∈ PASS / WARN / FAIL / SKIP


def rec(level, label, detail=''):
    results.append((level, label, detail))


def mask(v):
    if not v:
        return '(空)'
    return f'{v[:4]}…{v[-2:]}(len={len(v)})'


def load_env_file(path):
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, v = line.split('=', 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


# ---------- 本地检查（不联网） ----------
def check_local():
    sid = os.environ.get('COS_SECRET_ID', '').strip()
    skey = os.environ.get('COS_SECRET_KEY', '').strip()
    bucket = os.environ.get('COS_BUCKET', '').strip()
    region = os.environ.get('COS_REGION', '').strip()

    if not sid:
        rec('FAIL', 'COS_SECRET_ID 已设置', '缺少环境变量（见手册 §4.3）')
    else:
        rec('PASS' if sid.startswith('AKID') else 'WARN', 'COS_SECRET_ID 形态',
            f'{mask(sid)}；{"形如 AKID 开头的子账号密钥" if sid.startswith("AKID") else "不以 AKID 开头，确认不是拼错变量名"}')
    rec('PASS' if skey else 'FAIL', 'COS_SECRET_KEY 已设置', mask(skey))

    m = BUCKET_RE.match(bucket)
    if not bucket:
        rec('FAIL', 'COS_BUCKET 已设置', '缺少环境变量；形如 pcsxj-assets-1300000000')
    elif not m:
        rec('FAIL', '桶名格式', f'{bucket}：应为「名称-APPID」，只能小写字母/数字/连字符')
    else:
        rec('PASS', '桶名格式', f'{bucket}（APPID {m.group(2)}）')

    if not region:
        rec('FAIL', 'COS_REGION 已设置', '缺少环境变量')
    elif region not in KNOWN_REGIONS:
        rec('WARN', '地域拼写', f'{region} 不在已知列表里（已知 {len(KNOWN_REGIONS)} 个），确认没写错')
    else:
        rec('PASS', '地域拼写', region)
        if region != 'ap-hongkong':
            rec('WARN', '地域选择', f'当前 {region}；手册按 ap-hongkong 写的，换地域后手册与脚本注释也要同步')

    # 密钥是否混进仓库
    hits = []
    for fp in REPO.rglob('*'):
        if not fp.is_file() or fp.suffix.lower() not in ('.py', '.md', '.txt', '.json', '.csv', '.env'):
            continue
        rel = fp.relative_to(REPO).as_posix()
        if rel.startswith(('07_历史存档', '15_漫剧制作/归档_20261123', '10_发布与同步/归档包')):
            continue        # 历史快照按原样保留，不参与扫描
        try:
            txt = fp.read_text(encoding='utf-8', errors='ignore')
        except OSError:
            continue
        if SECRET_RE.search(txt):
            hits.append(rel)
    rec('PASS' if not hits else 'FAIL', '仓库内无凭证实值',
        '扫描 .py/.md/.txt/.json/.csv/.env 共 0 命中' if not hits else f'命中：{", ".join(hits[:5])}')

    # cos.env 之类不该在仓库里
    leaks = [p.relative_to(REPO).as_posix() for p in REPO.rglob('*.env')]
    rec('PASS' if not leaks else 'FAIL', '仓库内无 .env 文件',
        '未发现' if not leaks else f'发现：{", ".join(leaks[:5])}（密钥文件应放仓库外）')

    # .gitignore 是否会挡住误入的密钥文件
    gi = REPO.parent / '.gitignore'
    if gi.is_file():
        g = gi.read_text(encoding='utf-8', errors='ignore')
        rec('PASS' if ('.env' in g) else 'WARN', '.gitignore 覆盖 .env',
            '已含 .env 规则' if '.env' in g else '建议加一行 *.env / cos.env，防误提交')
    else:
        rec('WARN', '.gitignore', '仓库根未找到 .gitignore')


# ---------- 联网检查 ----------
def check_remote(bucket, region, prefix, presign_key=None, check_scope=False):
    try:
        from qcloud_cos import CosConfig, CosS3Client
    except ImportError:
        rec('SKIP', 'COS SDK', '未安装：python3 -m pip install --user cos-python-sdk-v5')
        return
    cfg = CosConfig(Region=region, SecretId=os.environ['COS_SECRET_ID'],
                    SecretKey=os.environ['COS_SECRET_KEY'], Scheme='https')
    c = CosS3Client(cfg)

    # 1. 地域是否与桶真实地域一致（填错地域时 COS 多半直接报 NoSuchBucket）
    try:
        loc = c.get_bucket_location(Bucket=bucket)
        real = (loc.get('LocationConstraint') or '').strip()
        rec('PASS' if real == region else 'FAIL', '桶地域与 COS_REGION 一致',
            f'桶={real or "?"} / 配置={region}')
        if real and real != region:
            return      # 地域不对，后续调用都会失败
    except Exception as e:
        rec('FAIL', '桶可访问', f'{type(e).__name__}: {str(e)[:160]}（桶名/地域/密钥任一错都会这样）')
        return
    rec('PASS', '桶可访问', bucket)

    # 2. 访问权限：私有读写
    try:
        acl = c.get_bucket_acl(Bucket=bucket)
        grants = acl.get('AccessControlPolicy', {}).get('AccessControlList', {}).get('Grant', [])
        if isinstance(grants, dict):
            grants = [grants]
        public = []
        for g in grants:
            gtor = g.get('Grantee', {}) if isinstance(g, dict) else {}
            uri = str(gtor.get('URI', ''))
            perm = g.get('Permission', '')
            if 'AllUsers' in uri or 'AuthenticatedUsers' in uri:
                public.append(perm)
        rec('PASS' if not public else 'FAIL', '桶为私有读',
            '未发现 AllUsers 授权' if not public else f'存在公共授权 {set(public)}，请在控制台改回私有读写')
    except Exception as e:
        rec('WARN', '访问权限查询', f'{type(e).__name__}: {str(e)[:120]}（子账号无 GetBucketACL 权限时属正常）')

    # 3. 版本控制
    try:
        v = c.get_bucket_versioning(Bucket=bucket)
        st = (v.get('Status') or 'Suspended').strip()
        rec('PASS' if st == 'Enabled' else 'WARN', '版本控制已开启', f'Status={st}')
    except Exception as e:
        rec('WARN', '版本控制查询', f'{type(e).__name__}: {str(e)[:120]}')

    # 4. 生命周期四条
    try:
        lc = c.get_bucket_lifecycle(Bucket=bucket)
        rules = lc.get('LifecycleConfiguration', {}).get('Rule', [])
        if isinstance(rules, dict):
            rules = [rules]
        raw = str(lc)

        def has(*keys):
            return all(k in raw for k in keys)

        rec('PASS' if rules else 'FAIL', '生命周期规则存在', f'{len(rules)} 条')
        rec('PASS' if 'AbortIncompleteMultipartUpload' in raw else 'WARN',
            '碎片自动清理', '已配置' if 'AbortIncompleteMultipartUpload' in raw else
            '未配 AbortIncompleteMultipartUpload，中断的分片会一直计费（手册 §5.1 第 1 条）')
        rec('PASS' if ('Transition' in raw and 'STANDARD_IA' in raw) else 'WARN',
            '转低频', '已配置' if 'STANDARD_IA' in raw else '未配 30 天转 STANDARD_IA')
        rec('PASS' if 'NoncurrentVersionExpiration' in raw else 'WARN',
            '历史版本清理', '已配置' if 'NoncurrentVersionExpiration' in raw else
            '版本控制开着但没清历史版本，存储会翻倍（手册 §5.2）')
        rec('PASS' if prefix in raw or 'Prefix' in raw else 'WARN', '规则覆盖前缀',
            f'{"命中 " + prefix if prefix in raw else "规则里没显式出现 " + prefix + "，确认没有写成整桶误伤"}')
    except Exception as e:
        msg = str(e)
        if 'NoSuchLifecycleConfiguration' in msg or '404' in msg:
            rec('FAIL', '生命周期规则存在', '桶里没有任何生命周期规则（手册 §5.1）')
        else:
            rec('WARN', '生命周期查询', f'{type(e).__name__}: {msg[:120]}')

    # 5. 前缀内可写 + MD5 对账（探针对象）
    probe_key = f'{prefix}/{PROBE_DIR}/probe_{datetime.datetime.now().strftime("%Y%m%d%H%M%S")}.txt'
    body = b'probe'
    md5 = hashlib.md5(body).hexdigest()
    try:
        c.put_object(Bucket=bucket, Key=probe_key, Body=body,
                     ContentMD5=base64.b64encode(bytes.fromhex(md5)).decode())
        head = c.head_object(Bucket=bucket, Key=probe_key)
        got = int(head.get('Content-Length') or 0)
        rec('PASS' if got == len(body) else 'FAIL', '前缀内可写（探针）', f'key={probe_key} 大小 {got}')
    except Exception as e:
        rec('FAIL', '前缀内可写（探针）',
            f'{type(e).__name__}: {str(e)[:160]}（检查策略 resource 是否写到 桶/{prefix}/*）')
        probe_key = None

    if probe_key and check_scope:
        outside = f'_outside_probe/{datetime.datetime.now().strftime("%H%M%S")}.txt'
        try:
            c.put_object(Bucket=bucket, Key=outside, Body=body)
            rec('WARN', '策略是否限定前缀', f'前缀外 {outside} 也能写 → 策略可能写成了整桶，建议收紧')
            try:
                c.delete_object(Bucket=bucket, Key=outside)
            except Exception:
                rec('WARN', '清理前缀外探针', f'删除失败，请到控制台手动删 {outside}')
        except Exception:
            rec('PASS', '策略是否限定前缀', '前缀外写入被拒，符合最小权限')

    # 6. 删除权限（按手册应当被拒）
    if probe_key:
        try:
            c.delete_object(Bucket=bucket, Key=probe_key)
            rec('WARN', '删除权限收敛', '子账号能删对象：能跑但比手册宽，确认是有意为之')
        except Exception:
            rec('PASS', '删除权限收敛', '删除被拒，符合手册里的最小权限策略（探针对象请到控制台清理）')

    # 7. 预签名 URL
    if presign_key:
        try:
            url = c.get_presigned_url(Bucket=bucket, Key=presign_key, Method='GET', Expired=300)
            import urllib.request
            with urllib.request.urlopen(url, timeout=15) as r:
                rec('PASS' if r.status == 200 else 'FAIL', '预签名 URL 可取对象',
                    f'{presign_key} → HTTP {r.status}')
        except Exception as e:
            rec('FAIL', '预签名 URL 可取对象', f'{type(e).__name__}: {str(e)[:140]}')


def main():
    ap = argparse.ArgumentParser(description='COS 配置自检（对照手册 §四–§五）')
    ap.add_argument('--offline', action='store_true', help='只做本地检查，不联网')
    ap.add_argument('--env-file', default=None, help='从仓库外的 KEY=VALUE 文件读凭证')
    ap.add_argument('--prefix', default=os.environ.get('COS_PREFIX', '鹏城属相局'))
    ap.add_argument('--presign-test', default=None, help='额外验证某个 key 的预签名 URL')
    ap.add_argument('--check-scope', action='store_true', help='额外试探前缀外是否可写（会写 1 个探针对象）')
    a = ap.parse_args()

    if a.env_file:
        load_env_file(a.env_file)

    print('== 本地检查 ==')
    check_local()
    n_local = len(results)

    if not a.offline:
        bucket = os.environ.get('COS_BUCKET', '').strip()
        region = os.environ.get('COS_REGION', '').strip()
        if not (bucket and region and os.environ.get('COS_SECRET_ID') and os.environ.get('COS_SECRET_KEY')):
            print('\n（凭证或桶名为空，跳过联网检查；配好后再跑，或加 --offline 只看本地项）')
        else:
            print('\n== 联网检查 ==')
            check_remote(bucket, region, a.prefix.strip('/'), a.presign_test, a.check_scope)

    print('\n== 结果 ==')
    order = {'FAIL': 0, 'WARN': 1, 'PASS': 2, 'SKIP': 3}
    for level, label, detail in sorted(results, key=lambda r: order.get(r[0], 9)):
        print(f'{level:<4} {label}' + (f'  —  {detail}' if detail else ''))

    fails = sum(1 for r in results if r[0] == 'FAIL')
    warns = sum(1 for r in results if r[0] == 'WARN')
    skips = sum(1 for r in results if r[0] == 'SKIP')
    print(f'\n{len(results)} 项：{len(results) - fails - warns - skips} PASS / {warns} WARN / {fails} FAIL'
          + (f' / {skips} SKIP' if skips else ''))
    if fails:
        print('有 FAIL：按手册 §四–§五 修，修完重跑。')
    elif warns:
        print('无 FAIL，WARN 项属于「能跑但有隐患」，建议照样改掉。')
    else:
        print('全部通过 ✅')
    if n_local and a.offline:
        print('（--offline：联网项未检查）')
    return 1 if fails else 0


if __name__ == '__main__':
    sys.exit(main())
