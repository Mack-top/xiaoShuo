# -*- coding: utf-8 -*-
"""豆包生视频提示词 · 完整版：秒数+景别+运镜+台词+情绪+细节。
基于分镜表原始字段，并对模板化运镜做专业化重配。"""
import openpyxl, re, os

D = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/14_短剧制作'
wb = openpyxl.load_workbook(os.path.join(D, '分镜表.xlsx'))
ws = wb['分镜总表']
rows = list(ws.iter_rows(values_only=True)); hdr = rows[0]
shots = [dict(zip(hdr, r)) for r in rows[1:]]

# 关键镜选取：首镜 + 关键词镜 + 末镜（与前版一致）
KEY_KW = ['无相','体面值','篡改','归零','玉牌','冻结','观相','被养','父亲','监控','坐标','删你','做局','面具','看穿']
by_ep = {}
for d in shots: by_ep.setdefault(d['集'], []).append(d)

def pick(ep_shots):
    p = [ep_shots[0]]
    for d in ep_shots:
        txt = str(d.get('画面内容') or '') + str(d.get('台词') or '')
        if any(k in txt for k in KEY_KW) and d not in p: p.append(d)
        if len(p) >= 5: break
    if ep_shots[-1] not in p: p.append(ep_shots[-1])
    return p

key = []
for ep, ss in by_ep.items(): key += pick(ss)

# 运镜重配：打破脚本359个"固定"的模板化，按镜头内容配真实短剧运镜
def cinematography(d):
    """返回 (景别中文, 运镜中文描述, 运镜理由)"""
    shot = str(d.get('画面内容') or '')
    line = str(d.get('台词') or '')
    emo = str(d.get('情绪') or '')
    orig_cam = str(d.get('摄法') or '固定')
    orig_size = str(d.get('景别') or '近景')
    idx = str(d.get('镜号') or '')
    # 首镜：建立镜头用缓推
    if idx.endswith('-1') and orig_size in ('全景','中景','近景'):
        return orig_size, '镜头缓慢向前推进', '开场建立镜头'
    # 特写/情绪强烈：微推
    if orig_size == '特写' or any(k in emo for k in ['怔','痛','抖','笑','盯','沉默','咬']):
        return orig_size, '镜头微推聚焦面部', '情绪强化'
    # 悬念/钩子（末镜、无相、坐标、玉牌）：缓推后定格
    if any(k in shot for k in ['无相','浮出','坐标','玉牌','冻结','看穿','真相']):
        return orig_size, '镜头缓慢推进后定格', '悬念钩子'
    # 动作镜（扯、转身、走、指、敲、拿）：跟镜或横移
    if any(k in shot for k in ['扯出','转身','走出','跑','追','指','敲','拿','推门','抬手','伸手']):
        return orig_size, '镜头跟随人物动作平稳移动', '动作跟随'
    # 对话镜：按台词长度与情绪配正反打/过肩/缓移
    if line and line != 'None':
        if len(line) > 25:
            return orig_size, '镜头缓慢推进，强调台词张力', '长台词强调'
        if any(k in emo for k in ['抬头','回头','看','抬眼']):
            return orig_size, '镜头轻微上摇跟随视线', '视线引导'
        return orig_size, '镜头保持稳定，正反打节奏', '对话节奏'
    # 原脚本有运镜的保留
    CAM = {'缓移':'镜头缓慢横移','缓推':'镜头缓慢推进','微推':'镜头微推','跟镜':'镜头跟随人物移动','移镜':'镜头平稳横移'}
    return orig_size, CAM.get(orig_cam, '镜头保持稳定'), '保留原摄法'

# 外观提取（从首帧提示词，去掉角色括号与动作）
APPEAR = {
 '陆则':'21岁男性，身高182，偶像剧男主级明星脸，剑眉入鬓，浅蓝灰清亮眼眸，鼻梁高挺，冷白无瑕，左眉尾一道极淡旧疤，黑色碎发微长向后拢，深灰风衣配黑衬衫，手持半块断裂玉牌',
 '苏禾':'20岁女性，身高168，明艳五官，眉形利落微挑，大眼清亮，冷白肌肤，黑发低马尾，几乎不化妆，米白衬衫配简单银饰，随身旧录音笔，右腕内侧一道极淡旧痕',
 '罗喜':'29岁女性，圆脸利落短发，干净围裙，眼角细纹眼神明亮，深夜便利店老板娘',
 '夏梨':'二十出头女性，精致明艳网红脸，眼下发青粉底难掩，常戴口罩鸭舌帽，狼狈真实',
 '陆父':'五十多岁男性，面容朴实沧桑，旧式衣着，声音老派固执而温软',
 '闻渺':'24岁男性，清瘦苍白，连帽衫裹到下颌，半指黑手套从不摘，指节细长有键盘茧，眼神游离',
 '周瑾':'五十岁上下男性，灰西装不打领带，头发一丝不苟，眼角两道深纹，脸上没什么表情，气场沉稳压迫',
 '厉焚':'30岁男性，高大挺拔，西装不系顶扣，眼底灼亮，左手虎形玉戒，张扬急躁',
 '屠九':'24岁男性，瘦削精悍，鼻梁高挺，旧夹克，随身黑色扫描器，不修边幅',
 '温故':'不到30岁男性，清秀文气，金属框眼镜，白大褂扣到最上面一颗，像实验室技术员',
 '程司晨':'25岁男性，中等身材，熨烫笔挺的浅灰制服，细框眼镜，眼下有熬夜青影，腕表不离手',
}

def role_of(d):
    """从台词/人物/首帧判断主角色"""
    f = str(d.get('首帧提示词') or '')
    for name in APPEAR:
        if name in f or f'（{name}）' in f: return name
    line = str(d.get('台词') or '')
    if '罗喜' in str(d.get('画面内容') or '') and '陆则' not in str(d.get('画面内容') or ''): return '罗喜'
    return None

def time_band(d):
    """2秒一档：0-2 / 2-4 / 4-6 / 6-8"""
    sec = d.get('时长s')
    v = float(sec) if sec else 4.0
    lo = 0 if v <= 2 else (2 if v <= 4 else (4 if v <= 6 else 6))
    return f'{lo}-{lo+2}秒档'

def build(d):
    size, cam, why = cinematography(d)
    sec = time_band(d)
    line = str(d.get('台词') or '').strip()
    line = '' if line in ('None','nan','') else line
    emo = str(d.get('情绪') or '').strip()
    emo = '' if emo in ('None','nan','') else emo
    scene = re.sub(r'^\d+\s*', '', str(d.get('场景') or ''))  # 去场景编号前缀
    shot = str(d.get('画面内容') or '').strip()
    shot = re.sub(r'^[^，。]{1,4}说台词$', '', shot)  # 去"罗喜说台词"占位
    shot = shot.strip('，。 ')
    role = role_of(d)
    # 组装叙事提示词
    p = [f'{sec}短视频镜头，{size}，{cam}。']
    p.append(f'画面设置在{scene}。')
    if role and role in APPEAR:
        p.append(f'画面主体是{APPEAR[role]}。')
    if shot:
        p.append(shot + '。')
    if emo:
        p.append(f'人物情绪与动作：{emo}。')
    if line:
        p.append(f'人物开口说："{line}"。')
    p.append('竖屏9:16真人短剧风格，光线贴合场景氛围，电影质感，画面清晰稳定，人物动作连贯自然。')
    txt = ''.join(p)
    txt = re.sub(r'([，。])\1+', r'\1', txt).replace('。。','。').replace('，。','。')
    return txt, why

out = ['# 《鹏城属相局》豆包生视频提示词 · 完整版（54镜）', '',
       '> 每条含：时长档位（0-2/2-4/4-6/6-8秒）+ 景别 + 运镜 + 场景 + 角色外观 + 动作 + 情绪 + 台词 + 画质。',
       '> 运镜说明：原分镜表412镜中359镜为"固定"（脚本模板化），本版按短剧规律重配——首镜缓推建立、情绪镜微推、悬念镜推进定格、动作镜跟移、对话镜正反打/缓推。',
       '> 用法：整段复制到豆包「AI生视频」提示词框，画幅选9:16。', '']

for d in key:
    txt, why = build(d)
    out += [f'## {d["集"]}　镜{d["镜号"]}（{d["景别"]}·{time_band(d)}）', '', '```', txt, '```', '', f'> 运镜依据：{why}', '']

p = os.path.join(D, '豆包生视频提示词_完整版.md')
open(p, 'w', encoding='utf-8').write('\n'.join(out))
print('写入', p, '共', len(key), '镜')

# 前3镜速测
with open(os.path.join(D, '豆包生视频提示词_前3镜_完整版.txt'), 'w', encoding='utf-8') as f:
    for d in key[:3]:
        txt, _ = build(d)
        f.write(f'【{d["集"]} 镜{d["镜号"]}】\n{txt}\n\n')
print('前3镜速测已写入')
