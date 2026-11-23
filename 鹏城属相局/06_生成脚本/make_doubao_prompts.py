# -*- coding: utf-8 -*-
"""把可灵风格标签提示词转成豆包/即梦生视频叙事式提示词（自然语句版）。"""
import re, os

D = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/14_短剧制作'
s = open(os.path.join(D, '关键镜提示词清单.md'), encoding='utf-8').read()

pat = re.compile(r'## ([^\n]+)\n\n\*\*首帧提示词\*\*：\n```\n(.*?)\n```\n\n\*\*视频提示词\*\*：\n```\n(.*?)\n```', re.S)
shots = pat.findall(s)
print('解析到镜数', len(shots))

CAM = {'固定':'镜头固定','缓移':'镜头缓慢移动','推':'镜头缓慢推进','拉':'镜头缓缓拉远',
       '摇':'镜头平稳摇转','移':'镜头平稳横移','跟镜':'镜头跟随人物移动','跟':'镜头跟随',
       '俯':'俯拍','仰':'仰拍','环绕':'镜头环绕主体'}

def to_doubao(video_prompt, first_prompt):
    v = video_prompt.strip(); f = first_prompt.strip()
    # 摄法
    cam = next((k for k in CAM if v.startswith(k)), None)
    body = v[len(cam):].lstrip('，，') if cam else v
    body = body.replace('竖屏9:16','').strip('，。 ').strip()
    # 场景：从首帧"景别，视角，场景，..."提取第三段（兼容中英文逗号）
    scene = ''
    m = re.split(r'[,，]', f)
    if len(m) >= 3: scene = m[2].strip()
    # 分离角色外观与后续动作：角色名后接"在[场景][动作]"
    body = re.sub(r'（([^）]+)）', r'，\1，', body)  # （罗喜）→，罗喜，
    body = re.sub(r'，{2,}', '，', body)
    # 把"罗喜，在便利店·深夜·内扬声"整理成"罗喜在便利店内扬声"
    body = body.replace('，在', '在')
    body = re.sub(r'([，。])\1+', r'\1', body).strip('，。 ')
    # 组装：镜头 + 场景 + 主体动作 + 画质
    head = CAM.get(cam, '镜头稳定')
    if scene:
        # 去掉 body 开头重复的场景词
        body = re.sub(r'^' + re.escape(scene) + r'[,，]?', '', body).strip('， ')
        txt = f'{head}，画面设置在{scene}。{body}。'
    else:
        txt = f'{head}。{body}。'
    txt += ' 竖屏9:16真人短剧风格，光线自然贴合场景氛围，电影质感，画面清晰稳定，人物动作连贯。'
    txt = txt.replace('。。','。').replace('，。','。')
    return txt

out = ['# 《鹏城属相局》豆包生视频提示词 · 关键镜54条', '',
       '> 适配豆包 / 即梦视频生成：叙事式自然语言（把谁、在哪、做什么、镜头怎么动写成连贯段落），不是标签堆砌。',
       '> 用法：整段复制到豆包「AI生视频」提示词框，画幅选 9:16。角色外观描述已保留，跨镜不易变脸。',
       '> 由可灵版提示词转换，已清理脚本套话与占位词。', '']

for title, first, video in shots:
    dp = to_doubao(video, first)
    out += [f'## {title}', '', '```', dp, '```', '']

p = os.path.join(D, '豆包生视频提示词.md')
open(p, 'w', encoding='utf-8').write('\n'.join(out))
print('写入', p)

with open(os.path.join(D, '豆包生视频提示词_前3镜.txt'), 'w', encoding='utf-8') as f:
    for title, first, video in shots[:3]:
        f.write(f'【{title}】\n{to_doubao(video, first)}\n\n')
print('前3镜速测版已写入')
