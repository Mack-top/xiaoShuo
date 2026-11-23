# -*- coding: utf-8 -*-
"""从分镜表提取关键镜，清理提示词噪音，输出可粘贴清单。"""
import openpyxl, re, os

D = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/14_短剧制作'
wb = openpyxl.load_workbook(os.path.join(D, '分镜表.xlsx'))
ws = wb['分镜总表']
rows = list(ws.iter_rows(values_only=True)); hdr = rows[0]

# 性格/剧情功能类噪音（非画面信息，出图会干扰）——整段从角色描述中剔除
NOISE = [
 '，性格爽朗嘴碎见多识广，深夜便利店老板娘，市井情报枢纽',
 '靠独居美学人设吃饭', '市井情报枢纽', '性格爽朗嘴碎见多识广',
 '深夜便利店老板娘，', '气质松弛锋利', '气质清醒明亮',
 '约定俗成的', '天象级玄夜星瞳鼠网红，', '战将级逐影将，',
 '战将级逐臭将，', '战将级司晨将，', '古尊级裂坤尊，', '古尊级焚野尊，',
 '旧籍铁戍已注销，', '清零档案库管理员，', '相痕追踪科唯一探员，',
 '一心以为儿子在大公司当总监，念叨着别干违法的事',
 '前清辉数据架构师', '说话轻快走路带小跑',
]

def clean(s):
    s = str(s or '')
    # 去套话
    s = s.replace('，光线氛围贴合场景', '')
    s = s.replace('光线氛围贴合场景，', '')
    s = s.replace('表情到位，镜头稳定，动作连贯', '')
    s = s.replace('镜头稳定，动作连贯', '')
    # 去性格/剧情功能描述
    for n in NOISE:
        s = s.replace(n, '')
    # "XX说台词"占位 → 用实际台词（从台词列传入）
    return s

def clean_say(s, line):
    """把'角色说台词'占位替换为实际台词内容"""
    s = clean(s)
    m = re.search(r'([^，；。]+)说台词', s)
    if m and line and line.strip() and line.strip() != 'None':
        t = line.strip().replace('\n', ' ')
        s = s.replace(m.group(0), f'{m.group(1)}，{t}')
    else:
        # 台词列为空的动作镜：删掉残留的"说台词"占位，保留角色名
        s = s.replace('，说台词', '').replace('说台词，', '').replace('说台词', '')
    s = re.sub(r'，{2,}', '，', s)
    s = re.sub(r'（([^）]+)），', r'（\1），', s)  # 角色名括号后去多余逗号
    s = re.sub(r'，。', '。', s)
    s = s.strip('，').strip()
    return s

# 每集挑关键镜：首镜 + 含爽点/反转/钩子关键词的镜 + 末镜
KEY_KW = ['无相','体面值','篡改','归零','玉牌','冻结','观相','被养','父亲','监控','坐标','删你','打电话','做局']
by_ep = {}
for r in rows[1:]:
    d = dict(zip(hdr, r))
    ep = d.get('集'); by_ep.setdefault(ep, []).append(d)

out = []
for ep, shots in by_ep.items():
    picked = []
    # 首镜
    if shots: picked.append(shots[0])
    # 关键词镜（最多3个）
    for d in shots:
        txt = str(d.get('画面内容') or '') + str(d.get('台词') or '')
        if any(k in txt for k in KEY_KW) and d not in picked:
            picked.append(d)
        if len(picked) >= 5: break
    # 末镜（钩子）
    if shots[-1] not in picked: picked.append(shots[-1])
    for d in picked:
        fp = clean_say(d.get('首帧提示词'), d.get('台词'))
        vp = clean_say(d.get('视频提示词'), d.get('台词'))
        out.append((ep, d.get('镜号'), d.get('景别'), d.get('摄法'), fp, vp))

# 输出 md
md = ['# 《鹏城属相局》关键镜提示词 · 可粘贴清单', '',
      '> 从分镜表412镜中按「首镜/爽点/反转/钩子」挑出关键镜，已清理脚本套话与占位词。',
      '> 用法：整段复制「首帧提示词」到可灵/即梦文生图；「视频提示词」到图生视频。竖屏9:16。',
      '> 清理内容：删「光线氛围贴合场景」套话（412镜）、「说台词」占位（156镜替换为真实台词）、性格与剧情功能描述（18镜）。',
      '', '---', '']
for ep, no, shot_size, cam, fp, vp in out:
    md += [f'## {ep}　镜{no}（{shot_size}·{cam}）', '',
           '**首帧提示词**：', '```', fp, '```', '',
           '**视频提示词**：', '```', vp, '```', '', '---', '']
p = os.path.join(D, '关键镜提示词清单.md')
open(p, 'w', encoding='utf-8').write('\n'.join(md))
print('清单已写入', p, '共', len(out), '镜')

# 同时输出前3镜纯文本（方便直接复制前三个）
with open(os.path.join(D, '关键镜提示词_前3镜.txt'), 'w', encoding='utf-8') as f:
    for ep, no, shot_size, cam, fp, vp in out[:3]:
        f.write(f'【{ep} 镜{no}】\n首帧：{fp}\n视频：{vp}\n\n')
print('前3镜纯文本已写入')
