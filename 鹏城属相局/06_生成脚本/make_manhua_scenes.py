# -*- coding: utf-8 -*-
"""漫剧场景氛围定妆卡：设定表 + 锚点卡（复用 make_props_scenes_sheets 版式函数）。
场景图为横版 1536x1024，锚点卡用"左图(横)+色板 / 右文"布局，铺满无留白。
"""
import importlib.util, os

BASE = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/06_生成脚本/make_props_scenes_sheets.py'
spec_mod = importlib.util.spec_from_file_location('mp', BASE)
src = open(spec_mod.origin, encoding='utf-8').read()
head = src.split('SPECS=[')[0]
ns = {}
exec(compile(head, '<mp_head>', 'exec'), ns)
ns_build_sheet = ns['build_sheet']

from PIL import Image, ImageDraw, ImageFont

# 场景专用设定表：横图主视 + 三处局部（标签为"左/中/右区"，非误导性的正侧背视图）
FB_T = ImageFont.truetype(r'C:\Windows\Fonts\simkai.ttf', 46)
FB_L = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 15)
FB_S = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 13)
def build_sheet(s):
    W,H = 1600,980
    img = Image.new('RGB',(W,H),(200,200,200)); d = ImageDraw.Draw(img)
    d.text((40,26), s['name'], font=FB_T, fill=(20,20,20))
    # 左侧信息栏
    yy = 92
    info_lines = ['名称 / '+s['name'], '类别 / '+s['cat'], '身份 / '+s['role']] + s['info']
    for ln in info_lines:
        cur=''
        for ch in ln:
            if d.textbbox((0,0),cur+ch,font=FB_S)[2]>175 and cur:
                d.text((42,yy),cur,font=FB_S,fill=(60,60,60)); yy+=16; cur=ch
            else: cur+=ch
        if cur: d.text((42,yy),cur,font=FB_S,fill=(60,60,60)); yy+=16
        yy+=3
    # 主视横图（铺满左侧大区）
    srcim = Image.open(s['src']).convert('RGB')
    box=(205,90,760,600); bw,bh=box[2]-box[0],box[3]-box[1]; iw,ih=srcim.size
    scale=max(bw/iw,bh/ih); nw,nh=int(iw*scale),int(ih*scale)
    r=srcim.resize((nw,nh),Image.LANCZOS)
    r=r.crop(((nw-bw)//2,(nh-bh)//2,(nw-bw)//2+bw,(nh-bh)//2+bh))
    img.paste(r,(205,90))
    d.text((210,610),'主视 / 场景全貌',font=FB_L,fill=(20,20,20))
    # 三处局部：横图左中右切块
    labels=['左区 / 结构','中心 / 焦点','右区 / 细节']
    for i in range(3):
        cell=srcim.crop((i*iw//3,0,(i+1)*iw//3,ih))
        bx=790+i*265
        cb=(bx,90,bx+250,540)
        cw,ch_=cb[2]-cb[0],cb[3]-cb[1]; ciw,cih=cell.size
        sc=max(cw/ciw,ch_/cih); cnw,cnh=int(ciw*sc),int(cih*sc)
        cr=cell.resize((cnw,cnh),Image.LANCZOS).crop(((cnw-cw)//2,(cnh-ch_)//2,(cnw-cw)//2+cw,(cnh-ch_)//2+ch_))
        img.paste(cr,(bx,90)); d.text((bx,550),labels[i],font=FB_L,fill=(20,20,20))
    d.line((30,628,W-30,628),fill=(150,150,150),width=1)
    # 下方三栏：识别锚点 / 漫剧特效 / 用途+配色
    d.text((40,645),'识别锚点 / MUST-PRESERVE',font=FB_L,fill=(20,20,20))
    d.text((560,645),'漫剧氛围特效 / FX',font=FB_L,fill=(20,20,20))
    d.text((1080,645),'用途 / 配色',font=FB_L,fill=(20,20,20))
    y=672
    for it in s['anchors']:
        for ln in ns['wrap_lines'](d,'· '+it,FB_S,490):
            d.text((40,y),ln,font=FB_S,fill=(60,60,60)); y+=16
    y=672
    for it in s.get('fx',[]):
        for ln in ns['wrap_lines'](d,'· '+it,FB_S,490):
            d.text((560,y),ln,font=FB_S,fill=(60,60,60)); y+=16
    y=672
    for it in s['usage']:
        for ln in ns['wrap_lines'](d,'· '+it,FB_S,480):
            d.text((1080,y),ln,font=FB_S,fill=(60,60,60)); y+=16
    # 配色条
    px=1080; py=y+12
    for name,hexv in s['palette']:
        rgb=tuple(int(hexv[i:i+2],16) for i in (1,3,5))
        d.rectangle((px,py,px+70,py+34),fill=rgb,outline=(120,120,120),width=1)
        d.text((px,py+38),name,font=FB_S,fill=(60,60,60)); px+=88
    d.text((30,952),'格式：主视全貌 / 三处局部 / 识别锚点 / 漫剧特效 / 用途 / 配色。场景图为横版，无正侧背视图。',font=FB_S,fill=(90,90,90))
    out=os.path.join(s['outdir'],s['sheet_out']); img.save(out,quality=95)
    return out
FA_T = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 46)
FA_B = ImageFont.truetype(r'C:\Windows\Fonts\msyhbd.ttc', 24)
FA_S = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 20)
FA_X = ImageFont.truetype(r'C:\Windows\Fonts\msyh.ttc', 17)
TXT = (232,236,242); ACC = (232,178,76); SUB = (160,172,190)

def make_card(s):
    # 场景横图：左区上图下表，右区文字，整体铺满
    W, H = 1400, 960
    img = Image.new('RGB', (W,H), (15,19,28)); d = ImageDraw.Draw(img)
    d.text((48,24), s['name'], font=FA_T, fill=TXT)
    d.text((50,84), s['cat'], font=FA_S, fill=ACC)
    # 左区上半：横图铺满 620x420
    srcim = Image.open(s['src']).convert('RGB')
    box = (48,140,668,560); bw,bh = box[2]-box[0],box[3]-box[1]; iw,ih = srcim.size
    scale = max(bw/iw, bh/ih); nw,nh = int(iw*scale),int(ih*scale)
    r = srcim.resize((nw,nh), Image.LANCZOS)
    r = r.crop(((nw-bw)//2,(nh-bh)//2,(nw-bw)//2+bw,(nh-bh)//2+bh))
    img.paste(r,(48,140)); d.rectangle((48,140,668,560), outline=(58,68,86), width=2)
    d.text((50,570),'场景氛围 / SCENE MOOD', font=FA_B, fill=ACC)
    # 左区下半：色板铺开
    pal = s['palette']; px = 50
    for name,hexv in pal:
        rgb = tuple(int(hexv[i:i+2],16) for i in (1,3,5))
        d.rectangle((px,610,px+108,660), fill=rgb, outline=(90,90,90), width=1)
        d.text((px,668),name,font=FA_X,fill=TXT); d.text((px,690),hexv,font=FA_X,fill=SUB)
        px += 124
    # 右区：文字铺满（x=700..1352，宽652）
    x, tw = 700, 652
    def sec(title, items, yy):
        d.text((x,yy), title, font=FA_B, fill=ACC); yy += 34
        for it in items:
            for ln in ns['wrap_lines'](d, '· '+it, FA_S, tw):
                d.text((x,yy), ln, font=FA_S, fill=TXT); yy += 27
        return yy + 16
    y = 140
    y = sec('身份锁定', [s['role'], s['id']], y)
    y = sec('必须保留 MUST-PRESERVE', s['anchors'], y)
    y = sec('【漫剧氛围特效】', s.get('fx', []), y)
    y = sec('禁止 EXCLUDE', s['negative'], y)
    y = sec('用途 USAGE', s['usage'], y)
    out = os.path.join(s['outdir'], s['card_out']); img.save(out, quality=95)
    return out

V = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/15_漫剧制作/场景氛围/素材'
O = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/15_漫剧制作/场景氛围'
ns['OUT'] = O
p = lambda k: os.path.join(V, k + '.png')

SPECS = [
 dict(id='SC-SCENE-001', name='深夜便利店', cat='场景/内景·盟友据点【漫剧3D·氛围版】',
  role='24h便利店·罗喜观察位；真实不设防的喘息口。漫剧国漫3D氛围图。',
  src=p('SC-SCENE-001_深夜便利店_氛围'),
  sheet_out='SC-SCENE-001_深夜便利店_设定表_漫剧3D.png', card_out='SC-SCENE-001_深夜便利店_锚点卡_漫剧3D.png', outdir=O,
  info=['深夜24h冷白光','孤独喘息口','真实不设防'],
  anchors=['24小时冷白荧光顶灯 + 丁达尔光柱',
           '咖啡机 + 饭团冷藏货架 + 塑料凳座位区',
           '玻璃门雨痕 + 半拉卷帘门；柜台内罗喜观察位',
           '打烊时刻=密谈信号——服务"真实"主题'],
  fx=['冷白灯光轻微光晕与体积光',
      '玻璃门外雨夜霓虹倒影流动',
      '货架间漂浮极淡冷光尘粒',
      '低饱和冷调但温馨——无属相特效（市井层真实感）'],
  negative=['白天暖光','豪华装修','拥挤人群','人物入镜','属相光效','文字水印'],
  palette=[('冷白','#DDE3E0'),('货架','#8A9490'),('水泥','#6A706C'),('暗部','#2A302E'),('霓虹','#7E9AB0')],
  usage=['适用：删帖/父亲电话/盟友交锋全部便利店镜。','关联罗喜/夏梨/陆则；第1章起。','出片：冷白光真实感，严禁加属相特效。']),

 dict(id='SC-SCENE-002', name='清辉大厦', cat='场景/外景+内景·权力中枢【漫剧3D·氛围版】',
  role='玻璃幕墙·双入口动线；看得见外面看不见里面。漫剧国漫3D氛围图。',
  src=p('SC-SCENE-002_清辉大厦_氛围'),
  sheet_out='SC-SCENE-002_清辉大厦_设定表_漫剧3D.png', card_out='SC-SCENE-002_清辉大厦_锚点卡_漫剧3D.png', outdir=O,
  info=['雨夜黄昏','冷蓝幕墙反光','双入口动线'],
  anchors=['玻璃幕墙 + 正门旋转门（体面通道）',
           '侧门员工通道 + 送货坡道（隐身通道）——不可缺失',
           '高层落地窗俯瞰城市；二十三层吸烟区',
           '看得见外面看不见里面——结局玻璃破碎的意象'],
  fx=['幕墙流动半透明数据光纹',
      '隐约的淡光数字光幕漂浮（属相局系统感）',
      '雨丝在冷光中闪烁、地面湿滑倒影',
      '结局镜：玻璃破碎特效在此场景爆发'],
  negative=['暖色调','老式建筑','单一入口','人物入镜','文字水印'],
  palette=[('幕墙蓝','#4A6478'),('雨灰','#8A949C'),('冷白光','#C8D4DC'),('暗部','#1E2A34'),('数据青','#5AA8B0')],
  usage=['适用：权力场/潜入/结局对峙。','关联周瑾/陆则前身份；第1/5章。','出片：双入口动线必须在画面中可辨。']),

 dict(id='SC-SCENE-003', name='清零档案库', cat='场景/地下内景·体系黑暗核心【漫剧3D·氛围版】',
  role='地下档案库·掌印门所在；被抹除的真相。漫剧国漫3D氛围图。',
  src=p('SC-SCENE-003_清零档案库_氛围'),
  sheet_out='SC-SCENE-003_清零档案库_设定表_漫剧3D.png', card_out='SC-SCENE-003_清零档案库_锚点卡_漫剧3D.png', outdir=O,
  info=['地下潮湿低顶','冷白灯+数据光','低温·真相'],
  anchors=['成排金属档案架延伸到深处 + 旧纸档案箱',
           '掌印门：圆形凹槽（换籍门入口）——核心识别点',
           '最里层单桌——被存者（陆父）所在',
           '丙区牌子；低温数据冷光 + 潮湿地面雾气'],
  fx=['档案架间漂浮青蓝数据光粒与全息编号流',
      '掌印门凹槽淡青脉冲光晕（激活时拉满）',
      '地面潮湿雾气与冷光交织',
      '换籍门开启镜：双槽光效 + 玉牌共振'],
  negative=['明亮干燥','现代办公室','暖色调','人物入镜','文字水印'],
  palette=[('冷灰','#5A6266'),('金属','#7A8288'),('数据光','#5AA8B0'),('暗部','#1A2024'),('雾白','#B8C4C8')],
  usage=['适用：真相揭露/救父线/换籍门。','关联F03/F05/F07；第6/10章起。','出片：掌印门脉冲光是"门可开"的视觉信号。']),
]

for s in SPECS:
    print('SHEET:', build_sheet(s))
    print('CARD :', make_card(s))
