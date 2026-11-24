# -*- coding: utf-8 -*-
"""把本地图片素材上传到对象存储，并按上传结果回填 ASSETS_MANIFEST.csv。

设计前提：
  * 凭证只从环境变量（或 --env-file）读，永不写进仓库、永不打印。
  * 先干跑再真传：不加 --apply 只打印计划（多少件、多少 MB、传到哪）。
  * 上传带 Content-MD5，与本地 MD5 对账；已存在且大小/MD5 一致的跳过，可中断续传。
  * provider=local 不需要任何云账号，先在本机镜像跑一遍全流程，确认无误再打云。

用法：
    # 0) 本机镜像自测（推荐先跑这个）
    python3 06_生成脚本/upload_assets.py --root D:/鹏城属相局 \
        --provider local --target D:/mirror --apply

    # 1) 腾讯云 COS（项目已在用，推荐首选）
    export COS_SECRET_ID=... COS_SECRET_KEY=... COS_BUCKET=pcsxj-1300000000 COS_REGION=ap-hongkong
    python3 06_生成脚本/upload_assets.py --root D:/鹏城属相局 --provider cos --apply

    # 2) Cloudflare R2（免费 10 GB，无出口流量费）
    export R2_ACCOUNT_ID=... R2_ACCESS_KEY_ID=... R2_SECRET_ACCESS_KEY=... R2_BUCKET=pcsxj
    python3 06_生成脚本/upload_assets.py --root D:/鹏城属相局 --provider r2 --apply

    # 3) 只核对云端已有对象，不传
    python3 06_生成脚本/upload_assets.py --root D:/鹏城属相局 --provider cos --verify

依赖：
    零依赖部分（扫描 / 计划 / 台账回填 / provider=local）直接可用。
    上云需要对应 SDK：
        python3 -m pip install --user cos-python-sdk-v5     # provider=cos
        python3 -m pip install --user boto3                 # provider=r2|s3|b2|oss

退出码：0 = 全部成功；1 = 有失败项；2 = 参数/凭证/依赖错误。
"""
import argparse
import base64
import csv
import datetime
import hashlib
import os
import shutil
import sys
import time
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import assets_md5  # noqa: E402  复用扫描/归组/台账读写

REPO = Path(__file__).resolve().parents[1]
DEFAULT_MANIFEST = REPO / '03_成品视觉/ASSETS_MANIFEST.csv'

# provider -> 需要的环境变量（按顺序解释）
PRESETS = {
    'cos': ['COS_SECRET_ID', 'COS_SECRET_KEY', 'COS_BUCKET', 'COS_REGION'],
    'r2': ['R2_ACCOUNT_ID', 'R2_ACCESS_KEY_ID', 'R2_SECRET_ACCESS_KEY', 'R2_BUCKET'],
    'b2': ['B2_ENDPOINT', 'B2_KEY_ID', 'B2_APP_KEY', 'B2_BUCKET'],
    'oss': ['OSS_ENDPOINT', 'OSS_ACCESS_KEY_ID', 'OSS_ACCESS_KEY_SECRET', 'OSS_BUCKET'],
    's3': ['S3_ENDPOINT_URL', 'S3_ACCESS_KEY_ID', 'S3_SECRET_ACCESS_KEY', 'S3_BUCKET'],
}


def die(msg):
    print(msg, file=sys.stderr)
    raise SystemExit(2)


def load_env_file(path):
    for line in Path(path).read_text(encoding='utf-8').splitlines():
        line = line.strip()
        if not line or line.startswith('#') or '=' not in line:
            continue
        k, v = line.split('=', 1)
        os.environ.setdefault(k.strip(), v.strip().strip('"').strip("'"))


def env(name, required=True, default=''):
    v = os.environ.get(name, default).strip()
    if required and not v:
        die(f'✗ 缺少环境变量 {name}（凭证只从环境读取，不写入仓库）')
    return v


class LocalStore:
    """本机目录镜像，用来自测整条链路。"""
    scheme = 'file'

    def __init__(self, target, prefix=''):
        self.target = Path(target)
        self.prefix = prefix.strip('/')
        self.bucket = str(self.target.resolve())

    def base(self):
        return f'file://{self.bucket}/{self.prefix}'.rstrip('/')

    def key2path(self, key):
        return self.target / key

    def head(self, key):
        p = self.key2path(key)
        if not p.is_file():
            return None
        return p.stat().st_size, assets_md5.md5_file(p)

    def put(self, src, key, md5hex):
        dst = self.key2path(key)
        dst.parent.mkdir(parents=True, exist_ok=True)
        tmp = dst.with_suffix(dst.suffix + '.part')
        shutil.copyfile(src, tmp)
        got = assets_md5.md5_file(tmp)
        if got != md5hex:
            tmp.unlink(missing_ok=True)
            raise RuntimeError(f'镜像校验失败：本地 {md5hex} ≠ 副本 {got}')
        tmp.replace(dst)
        return md5hex


class CosStore:
    scheme = 'cos'

    def __init__(self, prefix=''):
        try:
            from qcloud_cos import CosConfig, CosS3Client
        except ImportError:
            die('✗ 未安装 COS SDK：python3 -m pip install --user cos-python-sdk-v5')
        self.bucket = env('COS_BUCKET')
        region = env('COS_REGION')
        self.prefix = prefix.strip('/')
        cfg = CosConfig(Region=region, SecretId=env('COS_SECRET_ID'),
                        SecretKey=env('COS_SECRET_KEY'), Scheme='https')
        self.client = CosS3Client(cfg)

    def base(self):
        return f'cos://{self.bucket}/{self.prefix}'.rstrip('/')

    def head(self, key):
        try:
            r = self.client.head_object(Bucket=self.bucket, Key=key)
        except Exception:                      # 404 也是异常，统一当作“不存在”
            return None
        etag = (r.get('ETag') or '').strip('"').lower()
        return int(r.get('Content-Length') or 0), (etag if len(etag) == 32 else None)

    def put(self, src, key, md5hex):
        with open(src, 'rb') as f:
            r = self.client.put_object(Bucket=self.bucket, Key=key, Body=f,
                                       ContentMD5=base64.b64encode(bytes.fromhex(md5hex)).decode(),
                                       ContentType='image/png' if src.suffix.lower() == '.png' else 'image/jpeg')
        return (r.get('ETag') or '').strip('"').lower() or None


class S3Store:
    """R2 / B2 / 阿里云 OSS(S3 兼容) / 任意 S3 端点。"""
    def __init__(self, provider, prefix=''):
        try:
            import boto3
            from botocore.config import Config
        except ImportError:
            die('✗ 未安装 boto3：python3 -m pip install --user boto3')
        self.scheme = 's3'
        self.prefix = prefix.strip('/')
        if provider == 'r2':
            acct = env('R2_ACCOUNT_ID')
            endpoint, self.bucket = f'https://{acct}.r2.cloudflarestorage.com', env('R2_BUCKET')
            ak, sk, region, self.scheme = env('R2_ACCESS_KEY_ID'), env('R2_SECRET_ACCESS_KEY'), 'auto', 'r2'
        elif provider == 'b2':
            endpoint, self.bucket = env('B2_ENDPOINT'), env('B2_BUCKET')
            ak, sk, region, self.scheme = env('B2_KEY_ID'), env('B2_APP_KEY'), env('B2_REGION', False, 'us-west-004'), 'b2'
        elif provider == 'oss':
            endpoint, self.bucket = env('OSS_ENDPOINT'), env('OSS_BUCKET')
            ak, sk, region, self.scheme = env('OSS_ACCESS_KEY_ID'), env('OSS_ACCESS_KEY_SECRET'), env('OSS_REGION', False, ''), 'oss'
        else:
            endpoint, self.bucket = env('S3_ENDPOINT_URL'), env('S3_BUCKET')
            ak, sk, region = env('S3_ACCESS_KEY_ID'), env('S3_SECRET_ACCESS_KEY'), env('S3_REGION', False, 'auto')
        self.client = boto3.client('s3', endpoint_url=endpoint, aws_access_key_id=ak,
                                   aws_secret_access_key=sk, region_name=region or None,
                                   config=Config(signature_version='s3v4', retries={'max_attempts': 3}))

    def base(self):
        return f'{self.scheme}://{self.bucket}/{self.prefix}'.rstrip('/')

    def head(self, key):
        try:
            r = self.client.head_object(Bucket=self.bucket, Key=key)
        except Exception:
            return None
        etag = r.get('ETag', '').strip('"').lower()
        return int(r.get('ContentLength') or 0), (etag if len(etag) == 32 else None)

    def put(self, src, key, md5hex):
        with open(src, 'rb') as f:
            r = self.client.put_object(Bucket=self.bucket, Key=key, Body=f,
                                       ContentMD5=base64.b64encode(bytes.fromhex(md5hex)).decode(),
                                       Metadata={'md5': md5hex})
        return r.get('ETag', '').strip('"').lower() or None


class PlanOnly:
    """干跑占位：不需要任何凭证/SDK，只用来拼目标 URI。"""
    def __init__(self, provider, prefix):
        self.provider = provider
        self.prefix = prefix.strip('/')

    def base(self):
        return f'{self.provider}://<bucket>/{self.prefix}'.rstrip('/')


def make_store(provider, prefix, target):
    if provider == 'local':
        if not target:
            die('✗ provider=local 需要 --target 指定镜像目录')
        return LocalStore(target, prefix)
    if provider == 'cos':
        return CosStore(prefix)
    return S3Store(provider, prefix)


def main():
    ap = argparse.ArgumentParser(description='上传素材到对象存储并回填台账')
    ap.add_argument('--root', required=True)
    ap.add_argument('--provider', required=True, choices=['local', 'cos', 'r2', 'b2', 'oss', 's3'])
    ap.add_argument('--target', default=None, help='provider=local 时的镜像目录')
    ap.add_argument('--prefix', default='鹏城属相局', help='对象 key 前缀，默认 鹏城属相局')
    ap.add_argument('--manifest', default=str(DEFAULT_MANIFEST))
    ap.add_argument('--log-dir', default=None)
    ap.add_argument('--date', default=None)
    ap.add_argument('--only', default=None, help='只处理指定组号，逗号分隔，如 A12,A13')
    ap.add_argument('--limit', type=int, default=0, help='最多处理 N 件（试跑用）')
    ap.add_argument('--concurrency', type=int, default=4)
    ap.add_argument('--apply', action='store_true', help='不加只干跑')
    ap.add_argument('--verify', action='store_true', help='只核对云端，不上传')
    ap.add_argument('--env-file', default=None)
    a = ap.parse_args()

    if a.env_file:
        load_env_file(a.env_file)

    root = Path(a.root).expanduser()
    if not root.is_dir():
        die(f'✗ 素材根目录不存在：{root}')
    man = Path(a.manifest)
    if not man.is_file():
        die(f'✗ 台账不存在：{man}')

    date = a.date or datetime.date.today().strftime('%Y%m%d')
    log_dir = Path(a.log_dir) if a.log_dir else man.parent
    only = {x.strip() for x in a.only.split(',')} if a.only else None

    rows = assets_md5.scan(root)
    if only:
        rows = [r for r in rows if r['gid'] in only]
    if a.limit:
        rows = rows[:a.limit]
    if not rows:
        die('✗ 没有匹配到任何图片，检查 --root / --only')

    dry = not (a.apply or a.verify)
    store = PlanOnly(a.provider, a.prefix) if dry else make_store(a.provider, a.prefix, a.target)
    plan = []
    for r in rows:
        key = (store.prefix + '/' if store.prefix else '') + r['rel']
        plan.append((r, key))

    total = sum(r['size'] for r, _ in plan)
    print(f'provider：{a.provider}    目标：{store.base()}')
    print(f'待处理：{len(plan)} 件 / {total / 1048576:.1f} MB'
          f'（涉及组：{", ".join(sorted({r["gid"] for r, _ in plan if r["gid"]})) or "无"}）')
    if dry:
        print('（干跑，未上传任何文件；凭证与 SDK 在 --apply / --verify 时才校验）')
        for r, key in plan[:5]:
            print(f'  {key}  {r["size"] / 1048576:.1f} MB  md5={r["md5"][:8]}…')
        if len(plan) > 5:
            print(f'  … 另有 {len(plan) - 5} 件')
        return 0

    def work(item):
        r, key = item
        t0 = time.time()
        rec = {'组号': r['gid'] or '未归类', '相对路径': r['rel'], '云端key': key,
               '状态': '', '字节数': r['size'], 'MD5': r['md5'], 'ETag': '', '耗时ms': 0, '错误': ''}
        try:
            head = store.head(key)
            if a.verify:
                if head is None:
                    rec['状态'] = '缺失'
                elif head[1] and head[1] != r['md5']:
                    rec['状态'] = 'MD5不符'
                    rec['ETag'] = head[1]
                elif head[0] != r['size']:
                    rec['状态'] = '大小不符'
                else:
                    rec['状态'] = '一致'
                    rec['ETag'] = head[1] or ''
                return rec, head is not None and rec['状态'] == '一致'
            if head and head[0] == r['size'] and (head[1] is None or head[1] == r['md5']):
                rec['状态'] = '跳过（已存在）'
                rec['ETag'] = head[1] or ''
                return rec, True
            etag = store.put(Path(root) / r['rel'], key, r['md5'])
            rec['状态'] = '已上传'
            rec['ETag'] = etag or ''
            return rec, True
        except Exception as e:                  # 单个失败不中断整批
            rec['状态'] = '失败'
            rec['错误'] = f'{type(e).__name__}: {e}'[:300]
            return rec, False
        finally:
            rec['耗时ms'] = int((time.time() - t0) * 1000)

    done, ok = [], 0
    with ThreadPoolExecutor(max_workers=max(1, a.concurrency)) as pool:
        for i, (rec, good) in enumerate(pool.map(work, plan), 1):
            done.append(rec)
            ok += bool(good)
            if i % 10 == 0 or i == len(plan):
                print(f'  进度 {i}/{len(plan)}  成功 {ok}')

    log = log_dir / (f'资产上传日志_{date}.csv' if not a.verify else f'资产核对日志_{date}.csv')
    log_dir.mkdir(parents=True, exist_ok=True)
    with open(log, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(done[0].keys()), lineterminator='\r\n')
        w.writeheader()
        w.writerows(done)
    print(f'✓ 日志：{log}')

    if a.verify:
        bad = [d for d in done if d['状态'] != '一致']
        print(f'核对结果：{len(done) - len(bad)}/{len(done)} 一致' + (f'，{len(bad)} 项异常' if bad else ''))
        return 1 if bad else 0

    # ---- 回填台账：整组都成功的组才写 ----
    good_by_group = {}
    for d in done:
        good_by_group.setdefault(d['组号'], []).append(d)
    mrows = assets_md5.read_manifest(man)
    head0 = mrows[0]
    idx = {n: i for i, n in enumerate(head0)}
    changed = 0
    for r in mrows[1:]:
        gid = r[idx['组号']]
        items = good_by_group.get(gid)
        if not items or any(d['状态'] == '失败' for d in items):
            continue
        n = len(items)
        r[idx['存放位置']] = f'{store.base()}（{n} 件已上传，MD5 已对账）'
        if '备份位置' in idx:
            r[idx['备份位置']] = f'见 {log.name}'
        changed += 1
    assets_md5.write_manifest(man, mrows)
    print(f'✓ 台账回填：{changed} 行（只写整组成功的组）')
    print(f'成功 {ok}/{len(done)}' + ('' if ok == len(done) else '，失败明细见日志「错误」列'))
    return 0 if ok == len(done) else 1


if __name__ == '__main__':
    sys.exit(main())
