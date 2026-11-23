# -*- coding: utf-8 -*-
"""道具3件+场景3处：设定表(严格复用角色图图1版式坐标) + 锚点卡。"""
from PIL import Image, ImageDraw, ImageFont
import os

F_KAI=r'C:\Windows\Fonts\simkai.ttf'; F_HEI=r'C:\Windows\Fonts\simhei.ttf'; F_YA=r'C:\Windows\Fonts\msyh.ttc'
F_YAB=r'C:\Windows\Fonts\msyhbd.ttc'
f_title=ImageFont.truetype(F_KAI,46); f_sec=ImageFont.truetype(F_HEI,20)
f_lab=ImageFont.truetype(F_YA,13); f_small=ImageFont.truetype(F_YA,11)
fa_t=ImageFont.truetype(F_YAB,44); fa_b=ImageFont.truetype(F_YAB,22); fa_s=ImageFont.truetype(F_YA,17)
BG=(200,200,200); INK=(20,20,20); SUB=(70,70,70)
TXT=(232,236,242); SUB2=(160,172,190); ACC=(232,178,76); LINE=(58,68,86)

V = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/05_去水印素材/道具场景'
OUT = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/03_成品视觉'
for sub in ('道具','场景'): os.makedirs(os.path.join(OUT,sub),exist_ok=True)

def fit(im, box, cover=True):
    im=im.convert('RGB'); bw,bh=box[2]-box[0],box[3]-box[1]; iw,ih=im.size
    scale=max(bw/iw,bh/ih) if cover else min(bw/iw,bh/ih)
    nw,nh=int(iw*scale),int(ih*scale); im=im.resize((nw,nh),Image.LANCZOS)
    if cover:
        return im.crop(((nw-bw)//2,(nh-bh)//2,(nw-bw)//2+bw,(nh-bh)//2+bh))
    c=Image.new('RGB',(bw,bh),BG); c.paste(im,((bw-nw)//2,(bh-nh)//2)); return c

def wrap_lines(d,text,font,maxw):
    out=[]; cur=''
    for ch in text:
        if d.textbbox((0,0),cur+ch,font=font)[2]>maxw and cur:
            out.append(cur); cur=ch
        else: cur+=ch
    if cur: out.append(cur)
    return out

def build_sheet(s):
    W,H=1600,980
    img=Image.new('RGB',(W,H),BG); d=ImageDraw.Draw(img)
    d.text((40,26),s['name'],font=f_title,fill=INK)
    # 左信息栏 (x=42, width=140) —— 与角色图完全一致
    yy=88
    for label,val in [('名称',s['name']),('编号',s['id']),('类别',s['cat']),('定位',s['role'])]:
        for ln in wrap_lines(d,f'{label}/{val}',f_small,142):
            d.text((42,yy),ln,font=f_small,fill=INK); yy+=14
        yy+=3
    for line in s['info']:
        for ln in wrap_lines(d,line,f_small,142):
            d.text((42,yy),ln,font=f_small,fill=SUB); yy+=14
        yy+=3
    # 主图	x=190-530 (与角色图一致)：源图主体裁左半
    srcim=Image.open(s['src']).convert('RGB'); sw,sh=srcim.size
    main=srcim.crop((0,0,sw//2,sh))   # 整个左半 = 主视+侧视两格
    img.paste(fit(main,(190,88,530,600)),(190,88))
    d.text((196,606),'主视 / 正面与材质',font=f_lab,fill=INK)
    # 三视图取源图不同区域，x从555起
    crops=[('正视',(0,0,sw//2,sh//2)),('侧视',(sw//2,0,sw,sh//2)),('背视/细节',(sw//2,sh//2,sw,sh))]
    for i,(lab,box) in enumerate(crops):
        bx=555+i*195
        cell=srcim.crop(box)
        img.paste(fit(cell,(bx,110,bx+185,520)),(bx,110))
        d.text((bx+5,86),lab,font=f_lab,fill=INK)
    d.line((545,110,545,520),fill=(90,90,90),width=1)
    # 识别锚点 区 (与角色图"毛发分层"区同y=640)
    d.text((40,640),'识别锚点 / MUST-PRESERVE',font=f_sec,fill=INK)
    yy=672
    for a in s['anchors']:
        for ln in wrap_lines(d,'· '+a,f_small,390):
            d.text((42,yy),ln,font=f_small,fill=SUB); yy+=16
    # 色板 右区
    d.text((1165,640),'配色 / PALETTE',font=f_sec,fill=INK)
    for i,(nm,hx) in enumerate(s['palette']):
        yy=672+i*30
        h=hx.lstrip('#'); col=tuple(int(h[j:j+2],16) for j in (0,2,4))
        d.rectangle((1165,yy,1200,yy+24),fill=col,outline=(100,100,100))
        d.text((1208,yy+4),f'{nm} {hx}',font=f_small,fill=INK)
    # 底部用途 (y=... 但注意与色板区/x重叠: 用途放 x=800,y=672)
    d.text((800,640),'用途 / USAGE',font=f_sec,fill=INK)
    yy=672
    for u in s['usage']:
        for ln in wrap_lines(d,'· '+u,f_small,340):
            d.text((802,yy),ln,font=f_small,fill=SUB); yy+=16
    d.line((30,630,W-30,630),fill=(150,150,150),width=1)
    d.text((30,950),'格式严格参照图1：标题/信息栏/主图/多视图/识别锚点/配色/用途。',font=f_small,fill=SUB)
    out=os.path.join(s['outdir'],s['sheet_out']); img.save(out,quality=95)
    return out

def make_card(s):
    W,H=1600,1000
    img=Image.new('RGB',(W,H),(15,19,28)); d=ImageDraw.Draw(img)
    d.text((50,36),s['name'],font=fa_t,fill=TXT)
    d.text((52,96),s['cat'],font=fa_s,fill=ACC)
    srcim=Image.open(s['src']).convert('RGB'); sw,sh=srcim.size
    img.paste(fit(srcim.crop((0,0,sw//2,sh)),(50,140,620,940)),(50,140))
    x=660
    def sec(title,items,yy):
        d.text((x,yy),title,font=fa_b,fill=ACC); yy+=34
        for it in items:
            for ln in wrap_lines(d,'· '+it,fa_s,900):
                d.text((x,yy),ln,font=fa_s,fill=TXT); yy+=26
        return yy+16
    y=140
    y=sec('身份锁定',[s['role'],s['id']],y)
    y=sec('必须保留 MUST-PRESERVE',s['anchors'],y)
    y=sec('禁止 EXCLUDE',s['negative'],y)
    y=sec('用途 USAGE',s['usage'],y)
    out=os.path.join(s['outdir'],s['card_out']); img.save(out,quality=95)
    return out

SPECS=[
 dict(id='PR-PROP-001',name='断裂牛形玉牌',cat='道具/核心信物·换籍门钥匙',role='陆则持有·父掰断的半块玉牌',
  src=os.path.join(V,'道具','PR-PROP-001_断裂牛形玉牌_源图.png'),
  sheet_out='PR-PROP-001_断裂牛形玉牌_设定表_图1格式.png',card_out='PR-PROP-001_断裂牛形玉牌_锚点卡.png',outdir=os.path.join(OUT,'道具'),
  info=['青玉带褐沁','手掌一半','断口粗糙'],
  anchors=['必须是半块断裂玉牌，断口清晰（不可画成完整牛）','牛头螺旋纹+暗金镶嵌，玉质温润带褐沁','断口截面露浅色内玉，边缘不规整','断口加剧相痕追踪——玉牌本身是被标记物'],
  negative=['完整的牛形（错误：必须半块）','现代金属光泽','鲜艳配色','文字水印'],
  palette=[('青玉','#7C9080'),('褐沁','#6A4A32'),('暗金','#A9864F'),('断口','#C2C9BC')],
  usage=['适用：换籍门/父亲线/F03主线。','关联F03/F05/F07；第1章埋，第10章激活。']),
 dict(id='PR-PROP-002',name='旧录音笔',cat='道具/证言容器·观测者信物',role='苏禾持有·录系统删不掉的声音',
  src=os.path.join(V,'道具','PR-PROP-002_旧录音笔_源图.png'),
  sheet_out='PR-PROP-002_旧录音笔_设定表_图1格式.png',card_out='PR-PROP-002_旧录音笔_锚点卡.png',outdir=os.path.join(OUT,'道具'),
  info=['磨砂深灰塑料','十年前便携款','边角磨损'],
  anchors=['旧式深灰录音笔，小单色屏+物理按键','明显年代磨损（边角磨白、按键磨损）','一端有隐藏夹层暗示（骨笛藏其中）','只在苏禾手中有效，他人听残缺版本'],
  negative=['现代智能手机造型','崭新无磨损','鲜艳配色','文字水印'],
  palette=[('深灰','#2E3238'),('磨白','#7A7E84'),('屏幕','#A8B0A0'),('按键','#1E2226')],
  usage=['适用：真相讨论/苏禾体质/F02。','关联F02/F10；建议第二卷激活。']),
 dict(id='PR-PROP-003',name='半指黑手套',cat='道具/止蚀器物·师徒物证',role='闻渺归还·压制相痕信号',
  src=os.path.join(V,'道具','PR-PROP-003_半指黑手套_源图.png'),
  sheet_out='PR-PROP-003_半指黑手套_设定表_图1格式.png',card_out='PR-PROP-003_半指黑手套_锚点卡.png',outdir=os.path.join(OUT,'道具'),
  info=['旧皮革+针织','露第一指节','掌面磨深'],
  anchors=['半指露指设计，黑色皮革+针织拼接','掌面比背面磨得更深，腕口针织罗纹','压相痕但戴久自己也被标记','师徒物证——陆则送闻渺的生日礼物'],
  negative=['全指手套','崭新皮革','鲜艳配色','文字水印'],
  palette=[('炭黑','#25282C'),('旧皮','#3A3733'),('针织','#4A4844'),('磨痕','#6A6560')],
  usage=['适用：相痕压制/闻渺倒戈线/F06。','关联F06/F01；第7章归还。']),
 dict(id='SC-SCENE-001',name='深夜便利店',cat='场景/内景·盟友据点',role='24h便利店·罗喜观察位',
  src=os.path.join(V,'场景','SC-SCENE-001_深夜便利店_源图.png'),
  sheet_out='SC-SCENE-001_深夜便利店_设定表_图1格式.png',card_out='SC-SCENE-001_深夜便利店_锚点卡.png',outdir=os.path.join(OUT,'场景'),
  info=['深夜24h白光','顶灯冷白','孤独不设防'],
  anchors=['24小时冷白荧光，咖啡机+饭团冷藏货架','卷帘门+玻璃门雨痕，塑料凳座位区','柜台内罗喜观察位（盟友情报点）','打烊时刻=密谈信号——服务真实主题'],
  negative=['白天暖光','豪华装修','拥挤人群','文字水印'],
  palette=[('冷白','#DDE3E0'),('货架','#8A9490'),('水泥','#6A706C'),('暗部','#2A302E')],
  usage=['适用：删帖/父亲电话/盟友交锋。','关联：罗喜/夏梨/陆则；第1章起。']),
 dict(id='SC-SCENE-002',name='清辉大厦',cat='场景/外景+内景·权力中枢',role='玻璃幕墙·双入口动线',
  src=os.path.join(V,'场景','SC-SCENE-002_清辉大厦_源图.png'),
  sheet_out='SC-SCENE-002_清辉大厦_设定表_图1格式.png',card_out='SC-SCENE-002_清辉大厦_锚点卡.png',outdir=os.path.join(OUT,'场景'),
  info=['雨夜黄昏','冷蓝幕墙反光','看不见里面'],
  anchors=['玻璃幕墙+正门旋转门（体面通道）','侧门员工通道+送货坡道（隐身通道）','高层办公室落地窗俯瞰城市','看得见外面看不见里面——结局玻璃破碎'],
  negative=['暖色调','老式建筑','单一入口','文字水印'],
  palette=[('幕墙蓝','#4A6478'),('雨灰','#8A949C'),('冷白光','#C8D4DC'),('暗部','#1E2A34')],
  usage=['适用：权力场/潜入/结局对峙。','关联：周瑾/陆则前身份；第1/5章。']),
 dict(id='SC-SCENE-003',name='清零档案库',cat='场景/地下内景·体系黑暗核心',role='地下档案库·掌印门所在',
  src=os.path.join(V,'场景','SC-SCENE-003_清零档案库_源图.png'),
  sheet_out='SC-SCENE-003_清零档案库_设定表_图1格式.png',card_out='SC-SCENE-003_清零档案库_锚点卡.png',outdir=os.path.join(OUT,'场景'),
  info=['地下潮湿低顶','冷白灯+数据光','低温·真相'],
  anchors=['成排金属档案架+旧纸档案','掌印门：圆形凹槽（换籍门入口）','最里层单桌——被存者所在','低温数据冷光+潮湿地面雾气'],
  negative=['明亮干燥','现代办公室','暖色调','文字水印'],
  palette=[('冷灰','#5A6266'),('金属','#7A8288'),('数据光','#5AA8B0'),('暗部','#1A2024')],
  usage=['适用：真相揭露/救父线/换籍门。','关联F03/F05/F07；第10章。']),
]

for s in SPECS:
    print('SHEET:',build_sheet(s)); print('CARD :',make_card(s))
