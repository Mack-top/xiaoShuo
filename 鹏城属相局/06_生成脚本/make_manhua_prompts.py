# -*- coding: utf-8 -*-
"""把真人版豆包生视频提示词（完整版 54 镜）转译为漫剧半写实 CG 提示词。

口径：`15_漫剧制作/漫剧风格规范_国漫3D.md` v1.3（2026-11-23）。
- 不再使用「三渲二 / 二次元五官 / 干净平滑皮肤 / 柔和次表面散射」；
- 改为半写实 CG：写实五官结构 + 风格化比例、哑光皮肤 + 极薄清漆层；
- 剧本、台词、镜号、景别、运镜、时长档位全部保留不变；
- 输出会保留旧文件里的「漫剧专属补镜」4 条，并同样转成新口径。

运行：python 06_生成脚本/make_manhua_prompts.py
输出：15_漫剧制作/漫剧提示词_完整版.md
"""
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / '14_短剧制作' / '豆包生视频提示词_完整版.md'
OUT = ROOT / '15_漫剧制作' / '漫剧提示词_完整版.md'

# 真人版结尾风格串（来源：make_doubao_full.py）
REAL_END = '竖屏9:16真人短剧风格，光线贴合场景氛围，电影质感，画面清晰稳定，人物动作连贯自然。'

# 旧漫剧结尾风格串（v1.2 及以前；用于把旧文件里的补镜也转过来）
OLD_STYLE = (
    '竖屏9:16国漫3D动画风格，三渲二质感，半写实二次元五官，干净平滑皮肤与柔和次表面散射，'
    '边缘光勾勒轮廓，电影级布光，8K精致建模，玄机若森式国产3D动画质感，非真人非照片非塑料玩偶感，'
    '画面稳定五官跨镜一致不崩脸，属相与数字特效为半透明全息光效不遮挡面部，动画流畅。'
)
# 补镜里的旧串没有“不崩脸”三字，用正则兜住两种写法
OLD_STYLE_RE = re.compile(r'竖屏9:16国漫3D动画风格，三渲二质感.*?动画流畅。')

# v1.3 半写实 CG 风格串
MANHUA_END = (
    '竖屏9:16，半写实CG渲染，PBR写实材质，五官结构写实、比例风格化，哑光皮肤叠加极薄清漆层，'
    '皮肤保留极细微纹理与少量瑕疵，次表面散射只用于耳廓、鼻翼、指缝等透光处；'
    '不做卡通大眼、不做磨皮塑料皮、不做真人毛孔级写实，主光加冷蓝边缘轮廓光，暗部留细节，'
    '电影级布光，8K精致建模，国产半写实CG动画质感，非卡通渲染、非赛璐璐、非塑料玩偶、非恐怖谷，'
    '画面稳定、五官跨镜一致不崩脸，色调冷蓝灰，颗粒细腻，动效克制。'
)

# 角色特征词 -> 半写实 CG 写法。长词在前，避免被短词二次替换。
FEATURE_MAP = [
    ('二次元偏写实的俊秀脸型', '五官结构写实的年轻男性脸'),
    ('二次元偏写实俊秀脸型', '五官结构写实的俊秀脸型'),
    ('二次元偏写实', '五官结构写实'),
    ('偶像剧男主级明星脸', '五官结构写实的年轻男性脸'),
    ('偶像剧女主级明星脸', '五官结构写实的年轻女性脸'),
    ('明艳清冷的二次元女主脸', '五官结构写实的年轻女性脸'),
    ('二次元女主脸', '五官结构写实的年轻女性脸'),
    ('冷白无瑕', '冷白清透、哑光皮肤'),
    ('冷白透亮', '冷白清透、哑光皮肤'),
    ('浅蓝灰清亮眼眸', '虹膜浅蓝灰、真实眼球比例与自然眼神光'),
    ('浅蓝灰大眼', '虹膜浅蓝灰、真实眼球比例'),
    ('明艳五官', '明艳但结构写实的五官'),
    ('大眼清亮坦荡', '眼型清亮坦荡、真实眼球比例'),
    ('明艳二次元五官', '明艳但结构写实的五官'),
    ('大眼带眼神光', '真实眼球比例与自然眼神光'),
    ('大眼', '眼型清晰、真实眼球比例'),
    ('二次元', '半写实CG'),
    ('头顶数字位是一片空白微光', '头顶数字位保持空白（无数字、无光斑）'),
    ('头顶那片空白光斑里', '头顶那片空白里'),
    ('空白光斑', '空白'),
]

# 触发特效补写：关键词 -> 追加句（每镜最多 2 条，避免堆砌）
FX_RULES = [
    (['体面值', '数字', '九千一', '三千八百四十七', '八千', '一万'],
     '头顶半透明全息数字光幕随台词微微浮动。'),
    (['相痕', '烫', '追踪', '定位', '信号', '红痕', '一跳一跳'],
     '指尖暗红相痕裂纹脉冲闪烁。'),
    (['无相', '浮出两个字'],
     '头顶数字位保持空白（无数字、无光斑）。'),
    # 清零碎裂只认“施动”词，不认“谈论清零”
    (['归零', '拽到零', '改到零', '拽下', '数字碎开', '碎成粒子', '数字往下拽'],
     '数字光幕碎裂成红色粒子飘散。'),
    (['周瑾', '裂坤尊'], '身后暗金牛形属相虚影低调浮现。'),
    (['闻渺', '逐影将'], '身后青灰鼠形属相虚影低调浮现。'),
    (['厉焚', '焚野尊'], '身后暗金虎形属相虚影隐现。'),
    (['屠九', '逐臭将'], '身后青灰犬形属相虚影低调浮现。'),
    (['夏梨', '星瞳鼠'], '身后淡蓝星瞳鼠属相虚影，头顶全息数字光幕。'),
    (['温故'], '身后淡蓝兔形属相虚影。'),
    (['程司晨', '司晨将'], '身后青灰鸡形属相虚影。'),
]

HEADER = f"""# 《鹏城属相局》漫剧生视频提示词 · 半写实CG完整版（54 镜 + 4 补镜）

> 生成脚本：`06_生成脚本/make_manhua_prompts.py`｜口径：`漫剧风格规范_国漫3D.md` v1.3（2026-11-23）
> 由真人版 `14_短剧制作/豆包生视频提示词_完整版.md` 转译；剧本/台词/镜号/景别/运镜/时长档位完全保留，仅替换视觉风格并补属相数字特效。
> 每条含：时长档位（0-2/2-4/4-6/6-8秒）+ 景别 + 运镜 + 场景 + 角色外观 + 动作 + 台词 + 画面风格 + 属相特效。
> 用法：整段复制到可灵/即梦「AI生视频」提示词框，画幅选 9:16；先定妆首帧锁定人物，后续镜以首帧为参考图保持不崩脸。
> **第 1 集已由 `第一集_提示词_v2.md`（79 镜）取代**；本文件第 1 集 4 条仅作历史参考，第 2–10 集与 4 条补镜为现行版本。
> **本集/本批硬约束**：属相虚影与数字光幕只在已揭示观相的集数启用；第 1 集零数字光幕、零属相虚影、零相痕。
> 风格规范见 `漫剧风格规范_国漫3D.md`；角色定妆见 `角色形象/漫剧角色形象设定.md`。

---

"""


def add_fx(body: str) -> str:
    fx_added = []
    for kws, fx in FX_RULES:
        if len(fx_added) >= 2:
            break
        if any(k in body for k in kws) and fx not in fx_added:
            fx_added.append(fx)
    return body + ''.join(fx_added)


def map_features(body: str) -> str:
    for a, b in FEATURE_MAP:
        body = body.replace(a, b)
    return body


def convert_source_line(line: str) -> str:
    """真人版 54 镜：替换真人结尾串，映射特征词，补特效，接新风格串。"""
    body = line.replace(REAL_END, '')
    body = map_features(body)
    return add_fx(body) + MANHUA_END


def convert_supplement_line(line: str) -> str:
    """旧补镜：替换旧漫剧结尾串，映射特征词，重复运行也不二次污染。"""
    has_tail = bool(OLD_STYLE_RE.search(line) or MANHUA_END in line)
    body = OLD_STYLE_RE.sub('', line).replace(MANHUA_END, '')
    body = map_features(body)
    return body + (MANHUA_END if has_tail else '')


def convert_block(text: str, converter, all_code_lines: bool = False) -> str:
    out, in_code = [], False
    for line in text.split('\n'):
        if line.strip() == '```':
            in_code = not in_code
            out.append(line)
            continue
        if in_code and (all_code_lines or REAL_END in line or OLD_STYLE_RE.search(line)):
            out.append(converter(line))
        else:
            out.append(line)
    return '\n'.join(out)


def main() -> None:
    source = SRC.read_text(encoding='utf-8')
    # 源文件正文从第一个 “## 第1集” 开始；文件头由 HEADER 统一重写
    start = source.index('## 第1集')
    body = convert_block(source[start:], convert_source_line)

    # 补镜段的母本优先取旧风格存档，保证重复运行不会二次转写
    legacy = ROOT / '07_历史存档' / '漫剧提示词_完整版_旧风格串_20261123.md'
    old = legacy.read_text(encoding='utf-8') if legacy.exists() else (OUT.read_text(encoding='utf-8') if OUT.exists() else '')
    marker = '## 漫剧专属补镜'
    supplement = ''
    if marker in old:
        supplement = old[old.index(marker):]
        supplement = convert_block(supplement, convert_supplement_line, all_code_lines=True)
        supplement = supplement.replace('国漫3D', '半写实CG')

    text = HEADER + body.rstrip()
    if supplement:
        text += '\n\n---\n\n' + supplement.strip() + '\n'
    else:
        text += '\n'

    banned = ['干净平滑皮肤', '柔和次表面散射', '三渲二', '二次元', '大眼带眼神光', '二次元偏写实']
    hits = {b: text.count(b) for b in banned if text.count(b)}
    if hits:
        raise SystemExit(f'旧口径残留，未写入：{hits}')

    OUT.write_text(text, encoding='utf-8')
    print('OUTPUT', OUT)
    print('SHOTS', len(re.findall(r'^## 第', text, re.M)))
    print('SUPPLEMENT', 'yes' if supplement else 'no')
    print('BANNED', hits or '0')
    print('SEMI_REAL', text.count('半写实CG'))
    print('CHARS', len(text))


if __name__ == '__main__':
    main()
