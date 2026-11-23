# -*- coding: utf-8 -*-
"""批量 PUT 4 个归档合集到 COS。预签名 URL 从环境变量读取，不落盘。"""
import json, os, urllib.request
from pathlib import Path

B = Path(os.environ.get('SHENMIFUSU_ROOT', Path(__file__).resolve().parents[1]))
OUT = B / '10_发布与同步' / '归档包'
URLS = json.loads(os.environ.get('IMA_COLLECTION_URLS', '{}'))
items = [
    '设定文档合集（设定体系·角色·规则）.md',
    '记忆库与校验报告合集.md',
    '规则库合集.md',
    '正文与运营合集.md',
]
for fn in items:
    url = URLS.get(fn, '')
    if not url:
        print('SKIP 未配置 IMA_COLLECTION_URLS:', fn)
        continue
    data = (OUT / fn).read_bytes()
    req = urllib.request.Request(url, data=data, method='PUT')
    req.add_header('Content-Length', str(len(data)))
    req.add_header('Content-Type', 'text/markdown')
    req.add_header('x-cos-acl', 'private')
    try:
        r = urllib.request.urlopen(req, timeout=90)
        print('PUT OK', r.status, len(data), fn)
    except Exception as e:
        print('PUT FAIL', fn, repr(e))
