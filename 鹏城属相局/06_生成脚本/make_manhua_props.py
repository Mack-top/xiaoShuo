# -*- coding: utf-8 -*-
"""漫剧版道具定妆：设定表 + 锚点卡（复用 make_props_scenes_sheets 版式）。
道具图源为漫剧3D+炫酷特效版，存 15_漫剧制作/道具特效/素材/。
"""
import importlib.util, os

BASE = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/06_生成脚本/make_props_scenes_sheets.py'
spec_mod = importlib.util.spec_from_file_location('mp', BASE)
src = open(spec_mod.origin, encoding='utf-8').read()
head = src.split('SPECS=[')[0]
ns = {}
exec(compile(head, '<mp_head>', 'exec'), ns)
build_sheet = ns['build_sheet']; ns_make_card = ns['make_card']

# 漫剧专用锚点卡：原版 make_card 为"640x1000 横图左右两件道具"设计，
# 会 crop(左半) + fit 到 0.71 比例的框，导致单件方图被切一半、右侧留白。
# 这里覆盖为：完整方图铺满左区 + 文字铺满右区。
from PIL import Image, ImageDraw, ImageFont
FA_T = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 46)
FA_B = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 24)
FA_S = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 20)
TXT = (232,236,242); ACC = (232,178,76)

def make_card(s):
    # 紧凑尺寸：去掉原版右侧 500px 空白，图区与文字区都铺满
    W, H = 1340, 1000
    img = Image.new('RGB', (W,H), (15,19,28)); d = ImageDraw.Draw(img)
    d.text((48,26), s['name'], font=FA_T, fill=TXT)
    d.text((50,88), s['cat'], font=FA_S, fill=ACC)
    # 左区：完整方图（不 crop），cover 铺满 600x830
    srcim = Image.open(s['src']).convert('RGB')
    box = (48,140,648,970)
    bw,bh = box[2]-box[0], box[3]-box[1]; iw,ih = srcim.size
    scale = max(bw/iw, bh/ih)
    nw,nh = int(iw*scale), int(ih*scale)
    r = srcim.resize((nw,nh), Image.LANCZOS)
    r = r.crop(((nw-bw)//2,(nh-bh)//2,(nw-bw)//2+bw,(nh-bh)//2+bh))
    img.paste(r, (48,140))
    d.rectangle((48,140,648,970), outline=(58,68,86), width=2)
    # 右区：铺满到画布右缘（x=680..1292，宽 612）
    x, tw = 680, 612
    def sec(title, items, yy):
        d.text((x,yy), title, font=FA_B, fill=ACC); yy += 34
        for it in items:
            for ln in ns['wrap_lines'](d, '· '+it, FA_S, tw):
                d.text((x,yy), ln, font=FA_S, fill=TXT); yy += 27
        return yy + 16
    y = 140
    y = sec('身份锁定', [s['role'], s['id']], y)
    y = sec('必须保留 MUST-PRESERVE', s['anchors'], y)
    y = sec('禁止 EXCLUDE', s['negative'], y)
    y = sec('用途 USAGE', s['usage'], y)
    out = os.path.join(s['outdir'], s['card_out']); img.save(out, quality=95)
    return out

V = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/15_漫剧制作/道具特效/素材'
O = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/15_漫剧制作/道具特效'
ns['OUT'] = O
p = lambda k: os.path.join(V, k + '.png')

SPECS = [
 dict(id='PR-PROP-001', name='断裂牛形玉牌', cat='道具/核心信物·换籍门钥匙【漫剧3D·特效版】',
  role='陆则持有·父掰断的半块玉牌；漫剧版带暗金光脉+相痕粒子',
  src=p('PR-PROP-001_断裂牛形玉牌_特效'),
  sheet_out='PR-PROP-001_断裂牛形玉牌_设定表_漫剧3D.png',
  card_out='PR-PROP-001_断裂牛形玉牌_锚点卡_漫剧3D.png', outdir=O,
  info=['青玉带褐沁','半块断裂·断口清晰','暗金光脉+符文环特效'],
  anchors=['必须是半块断裂玉牌，断口清晰（严禁画成完整牛）',
           '牛头螺旋纹+暗金镶嵌，青白玉质温润带褐沁',
           '断口截面露浅色内玉，边缘不规整',
           '【漫剧特效】玉牌内流转暗金光脉，周围金色粒子+半透明符文光环',
           '【漫剧特效】断口有暗红相痕裂纹闪烁——玉牌本身是被标记物',
           '特效华丽但不遮挡玉牌本体，道具始终是绝对主体'],
  negative=['完整的牛形（错误：必须半块）','特效喧宾夺主遮住道具','现代金属光泽','鲜艳配色','文字水印'],
  palette=[('青玉','#7C9080'),('褐沁','#6A4A32'),('暗金','#A9864F'),('断口','#C2C9BC'),('相痕红','#8C3A32')],
  usage=['适用：换籍门/父亲线/F03主线；漫剧特效镜于开门、追踪时强化。',
         '关联 F03/F05/F07；第1章埋，第10章激活。','出片：特效层单独叠加，保持玉牌识别点不变。']),

 dict(id='PR-PROP-002', name='旧录音笔', cat='道具/证言容器·观测者信物【漫剧3D·特效版】',
  role='苏禾持有·录系统删不掉的声音；漫剧版带全息声波+骨笛虚影',
  src=p('PR-PROP-002_旧录音笔_特效'),
  sheet_out='PR-PROP-002_旧录音笔_设定表_漫剧3D.png',
  card_out='PR-PROP-002_旧录音笔_锚点卡_漫剧3D.png', outdir=O,
  info=['磨砂深灰塑料','十年前便携款','全息声波+骨笛虚影特效'],
  anchors=['旧式深灰录音笔，物理按键+小屏，明显年代磨损（边角磨白）',
           '一端有隐藏夹层暗示（回声骨笛藏其中）',
           '【漫剧特效】顶端投射半透明全息声波与蓝色数据流光点',
           '【漫剧特效】银色回声骨笛虚影从夹层浮现、环绕淡蓝光晕（神话层）',
           '只在苏禾手中有效，他人听残缺版本；特效不遮挡笔身'],
  negative=['现代智能手机造型','崭新无磨损','特效遮住笔身','鲜艳配色','文字水印'],
  palette=[('深灰','#2E3238'),('磨白','#7A7E84'),('全息蓝','#6FB8D6'),('骨笛银','#D6DEE4'),('观测符','#8FA8C0')],
  usage=['适用：真相讨论/苏禾体质/F02；漫剧特效镜于录音播放时启动。',
         '关联 F02/F10；建议第二卷激活。','出片：骨笛虚影只在神话层揭示时出现，平时仅声波。']),

 dict(id='PR-PROP-003', name='半指黑手套', cat='道具/止蚀器物·师徒物证【漫剧3D·特效版】',
  role='闻渺归还·压制相痕信号；漫剧版带青色力场vs暗红相痕对撞',
  src=p('PR-PROP-003_半指黑手套_特效'),
  sheet_out='PR-PROP-003_半指黑手套_设定表_漫剧3D.png',
  card_out='PR-PROP-003_半指黑手套_锚点卡_漫剧3D.png', outdir=O,
  info=['旧皮革+针织','露第一指节','青色压制场vs暗红相痕'],
  anchors=['半指露指设计，黑色皮革+针织拼接，掌面比背面磨得更深',
           '腕口针织罗纹清晰，旧皮质感',
           '【漫剧特效】表面流转暗青色压制能量场，指尖淡青光流环绕',
           '【漫剧特效】暗红相痕裂纹试图透出、被青色力场压制（对撞可视化）',
           '压相痕但戴久自己也被标记；师徒物证——陆则送闻渺的生日礼物'],
  negative=['全指手套','崭新皮革','特效遮住手套本体','鲜艳配色','文字水印'],
  palette=[('炭黑','#25282C'),('旧皮','#3A3733'),('压制青','#4A9E96'),('相痕红','#8C3A32'),('符文青','#6FBFC0')],
  usage=['适用：相痕压制/闻渺倒戈线/F06；漫剧特效镜于追踪将至时强化。',
         '关联 F06/F01；第7章归还。','出片：青红对撞特效是压制失败的视觉信号，剧情关键节点才拉满。']),
]

for s in SPECS:
    print('SHEET:', build_sheet(s))
    print('CARD :', make_card(s))
