# -*- coding: utf-8 -*-
"""Generate two format sheets x three villains.
Layout parameters copied verbatim from make_unified_sheets.py / make_anchor_cards.py.
Only content fields swapped.
"""
from PIL import Image, ImageDraw, ImageFont
import os, re

ROOT = r"D:\Work\xiaoshuo\shenMiFuSu"
GEN = os.path.join(ROOT, "鹏城属相局", "05_去水印素材", "三反派")
OUT = os.path.join(ROOT, "鹏城属相局", "03_成品视觉", "反派")
os.makedirs(OUT, exist_ok=True)

# ---------- 设定表_图1格式 参数（照抄模板） ----------
F_KAI = r"C:\Windows\Fonts\simkai.ttf"
F_HEI = r"C:\Windows\Fonts\simhei.ttf"
F_YA = r"C:\Windows\Fonts\msyh.ttc"
f_title = ImageFont.truetype(F_KAI, 46)
f_sec = ImageFont.truetype(F_HEI, 20)
f_lab = ImageFont.truetype(F_YA, 13)
f_small = ImageFont.truetype(F_YA, 11)
BG = (200, 200, 200); INK = (20, 20, 20); SUB = (70, 70, 70)


def fit(im, box, cover=True):
    im = im.convert("RGB")
    bw, bh = box[2]-box[0], box[3]-box[1]
    iw, ih = im.size
    scale = max(bw/iw, bh/ih) if cover else min(bw/iw, bh/ih)
    nw, nh = int(iw*scale), int(ih*scale)
    im = im.resize((nw, nh), Image.LANCZOS)
    if cover:
        left = (nw-bw)//2; top = (nh-bh)//2
        return im.crop((left, top, left+bw, top+bh))
    canvas = Image.new("RGB", (bw, bh), BG)
    canvas.paste(im, ((bw-nw)//2, (bh-nh)//2))
    return canvas


def skeleton(d, box, color=(60,60,60)):
    x,y,w,h = box
    cx,cy = x+w/2, y+h/2
    s = min(w,h)/100
    pts=[(cx-34*s,cy-24*s),(cx-10*s,cy-30*s),(cx+18*s,cy-26*s),(cx+36*s,cy-16*s),
         (cx+28*s,cy+6*s),(cx+8*s,cy+16*s),(cx-18*s,cy+14*s),(cx-32*s,cy+2*s)]
    for i in range(len(pts)):
        d.line((pts[i],pts[(i+1)%len(pts)]),fill=color,width=2)
    for px,py in [pts[0],pts[2],pts[4],pts[6]]:
        d.ellipse((px-5*s,py-5*s,px+5*s,py+5*s),outline=color,width=2)
    for px,py in [(cx-24*s,cy-28*s),(cx+26*s,cy-20*s),(cx+20*s,cy+18*s),(cx-22*s,cy+16*s)]:
        d.line((px,py,px+(6*s if px<cx else -6*s),py+28*s),fill=color,width=3)
    d.text((x+4,y+h-18),"骨骼 / 肌肉走向示意",font=f_small,fill=SUB)


def human_scale(d, box, label="人物 178cm"):
    x,y,w,h = box
    d.line((x+10,y+h-18,x+w-10,y+h-18),fill=(80,80,80),width=2)
    hx=x+90
    d.ellipse((hx-12,y+28,hx+12,y+58),outline=(60,60,60),width=2)
    d.line((hx,y+58,hx,y+128),fill=(60,60,60),width=3)
    d.line((hx,y+74,hx-24,y+98),fill=(60,60,60),width=2)
    d.line((hx,y+74,hx+24,y+98),fill=(60,60,60),width=2)
    d.line((hx,y+128,hx-16,y+180),fill=(60,60,60),width=2)
    d.line((hx,y+128,hx+16,y+180),fill=(60,60,60),width=2)
    d.line((hx,y+20,hx,y+8),fill=(90,90,90),width=1)
    d.line((hx-8,y+14,hx+8,y+14),fill=(90,90,90),width=1)
    d.text((hx-32,y+h-34),label,font=f_small,fill=SUB)
    d.text((x+8,y+40),"比例关系",font=f_small,fill=SUB)


def build_sheet(spec):
    W,H=1600,980
    img=Image.new("RGB",(W,H),BG); d=ImageDraw.Draw(img)
    d.text((40,26),spec["name"],font=f_title,fill=INK)
    def wrapped_line(text,yy,font,fill,maxw=140,step=15):
        cur=""
        for ch in text:
            t=cur+ch
            if d.textbbox((0,0),t,font=font)[2]>maxw and cur:
                d.text((42,yy),cur,font=font,fill=fill); yy+=step; cur=ch
            else: cur=t
        if cur: d.text((42,yy),cur,font=font,fill=fill)
        return yy+step
    yy=wrapped_line("名称 / "+spec["name"],88,f_lab,INK)
    yy=wrapped_line("英文 / "+spec["en"],yy+2,f_small,INK)
    yy=wrapped_line("类别 / "+spec["cat"],yy+2,f_lab,INK)
    yy=wrapped_line("身份 / "+spec["role"],yy+2,f_lab,INK)
    y=yy+8
    for line in spec["info"]:
        cur=""
        for ch in line:
            t=cur+ch
            if d.textbbox((0,0),t,font=f_small)[2]>140 and cur:
                d.text((42,y),cur,font=f_small,fill=SUB); y+=14; cur=ch
            else: cur=t
        if cur: d.text((42,y),cur,font=f_small,fill=SUB); y+=14
        y+=4
    portrait=fit(Image.open(spec["src"]),(190,88,530,600))
    img.paste(portrait,(190,88))
    d.text((196,606),"主视 / 头部与肩部特征",font=f_lab,fill=INK)
    multi=Image.open(spec["multi"]).convert("RGB"); mw,mh=multi.size
    labels=["正视图","侧视图","背视图"]
    for i,src_idx in enumerate(spec["view_order"]):
        cell=multi.crop((src_idx*mw//3,0,(src_idx+1)*mw//3,mh))
        box=(555+i*195,110,555+i*195+185,520)
        img.paste(fit(cell,box),(box[0],box[1]))
        d.text((box[0]+5,86),labels[i],font=f_lab,fill=INK)
    d.line((545,110,545,520),fill=(90,90,90),width=1)
    d.line((540,110,550,110),fill=(90,90,90),width=1)
    d.line((540,520,550,520),fill=(90,90,90),width=1)
    d.text((500,300),"体高",font=f_small,fill=SUB)
    d.text((500,420),"肩高",font=f_small,fill=SUB)
    d.text((1165,66),"细节特写",font=f_sec,fill=INK)
    det=Image.open(spec["det"]).convert("RGB"); dw,dh=det.size
    for r in range(3):
        for c in range(3):
            cell=det.crop((c*dw//3,r*dh//3,(c+1)*dw//3,(r+1)*dh//3))
            bx,by=1165+c*132,96+r*160
            img.paste(fit(cell,(bx,by,bx+124,by+124)),(bx,by))
            d.text((bx,by+126),spec["detail_labels"][r*3+c],font=f_small,fill=INK)
    d.text((40,640),"毛发与结构分层",font=f_sec,fill=INK)
    lay1=fit(det.crop((0,0,dw//3,dh//3)),(40,672,220,900))
    lay2=fit(det.crop((2*dw//3,2*dh//3,dw,dh)),(232,672,412,900))
    img.paste(lay1,(40,672)); img.paste(lay2,(232,672))
    d.text((40,905),"表层造型 / 内搭层次",font=f_small,fill=SUB)
    d.text((232,905),"配饰与材质纹理",font=f_small,fill=SUB)
    d.text((440,640),"骨骼结构",font=f_sec,fill=INK)
    d.rectangle((440,672,790,916),outline=(150,150,150),width=1)
    skeleton(d,(450,680,330,230))
    d.text((810,640),"比例关系示意图",font=f_sec,fill=INK)
    d.rectangle((810,672,1120,916),outline=(150,150,150),width=1)
    human_scale(d,(820,680,290,230),spec["scale_label"])
    d.text((1165,640),"局部特写 / 毛色纹理",font=f_sec,fill=INK)
    ex1=fit(det.crop((dw//3,0,2*dw//3,dh//3)),(1165,672,1350,916))
    ex2=fit(det.crop((dw//3,dh//3,2*dw//3,2*dh//3)),(1362,672,1547,916))
    img.paste(ex1,(1165,672)); img.paste(ex2,(1362,672))
    d.text((1165,920),"局部结构 A",font=f_small,fill=SUB)
    d.text((1362,920),"局部结构 B",font=f_small,fill=SUB)
    d.line((30,628,W-30,628),fill=(150,150,150),width=1)
    d.text((30,950),"格式严格参照《大黑》设定图：标题 / 信息栏 / 主图 / 三视图 / 细节特写 / 分层 / 骨骼 / 比例 / 局部。",font=f_small,fill=SUB)
    out=os.path.join(OUT,spec["sheet_out"])
    img.save(out,quality=95)
    return out

# ---------- 锚点卡 参数（照抄模板） ----------
FONT=r"C:\Windows\Fonts\msyh.ttc"; FONT_B=r"C:\Windows\Fonts\msyhbd.ttc"
fa_title=ImageFont.truetype(FONT_B,44); fa_h=ImageFont.truetype(FONT_B,28)
fa_b=ImageFont.truetype(FONT,23); fa_s=ImageFont.truetype(FONT,19); fa_xs=ImageFont.truetype(FONT,16)
BG_A=(15,19,28); PANEL=(25,31,43); LINE=(58,68,86); TXT=(232,236,242); SUB_A=(160,172,190); ACC=(232,178,76)


def wrap(draw,text,font,max_w):
    tokens=re.findall(r"[A-Za-z0-9\-_./:#]+|\s+|.",text)
    lines,cur=[],""
    for tok in tokens:
        if tok=="\n": lines.append(cur); cur=""; continue
        t=cur+tok
        if draw.textbbox((0,0),t,font=font)[2]>max_w and cur:
            lines.append(cur.rstrip()); cur=tok.lstrip() if tok.strip() else ""
        else: cur=t
    if cur.strip(): lines.append(cur.rstrip())
    return lines


def text(draw,xy,s,font=fa_b,fill=TXT,max_w=None,spacing=6):
    x,y=xy
    lines=wrap(draw,s,font,max_w) if max_w else [s]
    for ln in lines:
        draw.text((x,y),ln,font=font,fill=fill)
        y+=draw.textbbox((0,0),ln,font=font)[3]+spacing
    return y


def section(draw,x,y,w,title,items,palette=None):
    draw.rounded_rectangle((x,y,x+w,y+44),radius=8,fill=PANEL)
    draw.text((x+14,y+8),title,font=fa_h,fill=ACC)
    y+=58
    for it in items:
        y=text(draw,(x+6,y),"• "+it,font=fa_b,fill=TXT,max_w=w-16,spacing=5)+4
    if palette:
        sw=(w-16)//len(palette)
        for i,(name,hexv) in enumerate(palette):
            bx=x+6+i*sw
            draw.rectangle((bx,y,bx+sw-8,y+44),fill=hexv,outline=LINE,width=1)
            draw.text((bx,y+50),name,font=fa_xs,fill=SUB_A)
            draw.text((bx,y+68),hexv,font=fa_xs,fill=TXT)
        y+=96
    return y+12


def make_card(spec):
    W,H=1600,2100
    img=Image.new("RGB",(W,H),BG_A); d=ImageDraw.Draw(img)
    for gx in range(0,W,80): d.line((gx,0,gx,H),fill=(22,27,37),width=1)
    for gy in range(0,H,80): d.line((0,gy,W,gy),fill=(22,27,37),width=1)
    d.rectangle((0,0,W,130),fill=(20,25,35))
    d.rectangle((0,126,W,130),fill=ACC)
    d.text((60,22),spec["id"],font=fa_h,fill=ACC)
    d.text((60,62),spec["name"],font=fa_title,fill=TXT)
    d.text((880,30),spec["en"],font=fa_h,fill=SUB_A)
    d.text((880,72),spec["cat"],font=fa_b,fill=SUB_A)
    src=Image.open(spec["src"]).convert("RGB")
    target_h=1420; target_w=int(src.width*target_h/src.height)
    src=src.resize((target_w,target_h),Image.LANCZOS)
    d.rounded_rectangle((54,164,60+target_w+6,170+target_h+6),radius=10,fill=PANEL)
    img.paste(src,(60,170))
    d.rectangle((60,170,60+target_w,170+target_h),outline=LINE,width=2)
    d.text((60,170+target_h+16),"源图（一致性视觉锚点） / SOURCE ANCHOR",font=fa_s,fill=SUB_A)
    x,w,y=960,580,170
    y=section(d,x,y,w,"① 身份锁定  IDENTITY LOCK",[
        "编号："+spec["id"],"名称："+spec["name"]+" / "+spec["en"],
        "类别："+spec["cat"],"定位："+spec["role"]])
    y=section(d,x,y,w,"② 必须保留的锚点  MUST-PRESERVE",spec["anchors"])
    y=section(d,x,y,w,"③ 允许变化  VARIABLE",spec["variables"])
    y=section(d,x,y,w,"④ 色板  LOCKED PALETTE",[],spec["palette"])
    y=section(d,x,y,w,"⑤ 提示词锚点  PROMPT ANCHOR",[
        "中文："+spec["prompt_cn"],"EN："+spec["prompt_en"]])
    y=section(d,x,y,w,"⑥ 排除项  NEGATIVE",[spec["negative"]])
    y=section(d,x,y,w,"⑦ 一致性检查  CHECKLIST",spec["checklist"])
    y=section(d,x,y,w,"⑧ 用途与关联  USAGE",spec["usage"])
    d.rectangle((0,H-92,W,H),fill=(20,25,35))
    d.text((60,H-70),"用法：生成时同时输入【源图】+【本锚点卡】+【提示词锚点】，并锁定 MUST-PRESERVE 条目。",font=fa_b,fill=TXT)
    d.text((60,H-38),"文件："+spec["card_out"]+"    源图："+os.path.basename(spec["src"])+"    v1.0",font=fa_s,fill=SUB_A)
    out=os.path.join(OUT,spec["card_out"])
    img.save(out,quality=94)
    return out

SPECS=[
 dict(
  id="AT-01",name="敖玄",en="Ao Xuan",cat="人物 / 帝号级 · 应龙帝",
  role="属相局三席之首，千年体系的最高决策者，外表27岁。",
  src=os.path.join(GEN,"aoxuan_src_clean.png"),multi=os.path.join(GEN,"aoxuan_multi_clean.png"),det=os.path.join(GEN,"aoxuan_det_clean.png"),
  sheet_out="AT-01_敖玄_设定表_图1格式.png",card_out="AT-01_敖玄_锚点卡.png",
  info=["主色：玄黑 / 淡金 / 冷灰","识别：额心金龙纹 · 金瞳 · 龙鳞领","固定：深色长大衣 · 古雅平静神情"],
  view_order=[0,1,2],
  detail_labels=["古雅金瞳","额心龙纹","侧脸轮廓","龙鳞领口","大衣面料","黑衬衫细节","手部袖口","肩部衣褶","长裤与皮鞋"],
  scale_label="外表 27岁",
  anchors=["外表27岁的古雅男性，背梳黑发，气质如古画中人",
           "额心淡金龙纹 + 淡金瞳孔（最强识别点，不可删除）",
           "领口暗龙鳞纹，深色剪裁长大衣 + 黑衬衫，克制无奢华",
           "神情平静无波、近乎非人，说话像宣判",
           "都市写实摄影 + 属相神性细节，低饱和冷调带淡金"],
  variables=["龙纹显隐强度（不可完全消失）","大衣褶皱与明暗","视角：正面 / 侧面 / 半身（龙纹与金瞳常驻）"],
  palette=[("玄黑","#1C1F26"),("淡金","#D8B86A"),("冷灰","#8A9099"),("墨绿","#2A3B38"),("银灰","#C6CBD1")],
  prompt_cn="敖玄，外表27岁，古雅男性，额心淡金龙纹，金色瞳孔，领口龙鳞纹，深色长大衣，平静非人神情，都市写实，低饱和冷调带淡金",
  prompt_en="Ao Xuan, ageless man appearing 27, classical refined face, faint golden dragon sigil on forehead, gold iris, dragon-scale collar, dark long coat, serene inhuman calm, urban realism, desaturated cool tone with faint gold",
  negative="卡通、少年感过度、花哨服饰、写实度不足、真龙实体、其他人物、文字水印",
  checklist=["额心龙纹与金色瞳孔是否同时存在？","领口龙鳞纹与深色长大衣是否保留？","神情是否平静到近乎非人？","主色是否仍为玄黑 + 淡金 + 冷灰？"],
  usage=["适用：帝号级登场、十二席会议、揭示体系真相的终极场景。","关联：与齐悠（齐天帝）理念对立；龙瞑（苍冥尊）为其下级。"],
 ),
 dict(
  id="AT-02",name="齐悠",en="Qi You",cat="人物 / 帝号级 · 齐天帝",
  role="帝号三席之一，主张打破属相枷锁的异端，外表25岁。",
  src=os.path.join(GEN,"qiyou_src_clean.png"),multi=os.path.join(GEN,"qiyou_multi_clean.png"),det=os.path.join(GEN,"qiyou_det_clean.png"),
  sheet_out="AT-02_齐悠_设定表_图1格式.png",card_out="AT-02_齐悠_锚点卡.png",
  info=["主色：浅灰 / 靛蓝 / 淡金","识别：灵动半笑眼 · 猴面具项链 · 硬币","固定：灰卫衣 · 白T · 牛仔裤"],
  view_order=[0,1,2],
  detail_labels=["灵动笑眼","利落短发","侧脸笑意","猴面具项链","卫衣面料","白T领口","抛硬币特写","卫衣肩线","牛仔裤球鞋"],
  scale_label="外表 25岁",
  anchors=["外表25岁的年轻男性，短发微乱，灵动半笑的眼（最强识别点）",
           "银链猴面具吊坠 + 指间翻转的硬币，是身份与性格的标记",
           "灰色连帽卫衣 + 白T + 牛仔裤 + 球鞋，刻意不像其他帝的威严",
           "神情跳脱狡黠，笑里藏锋",
           "都市写实摄影 + 属相神性细节，低饱和冷调带淡金"],
  variables=["笑容幅度（坏笑 / 假笑 / 认真）","硬币翻转姿态","视角：正面 / 侧面 / 半身（猴面具与硬币常驻）"],
  palette=[("浅灰","#9A9EA6"),("靛蓝","#3E5273"),("淡金","#D8B86A"),("米白","#E8E6E0"),("炭黑","#2A2C30")],
  prompt_cn="齐悠，外表25岁，短发微乱，灵动半笑眼，灰卫衣白T牛仔裤，猴面具银项链，指间翻转硬币，跳脱狡黠，都市写实，低饱和冷调",
  prompt_en="Qi You, young man appearing 25, messy short hair, lively half-smiling eyes, gray hoodie white tee jeans, golden monkey-mask pendant, flipping a coin, mischievous sharp wit, urban realism, desaturated cool tone",
  negative="卡通、过度威严、正装精英、写实度不足、真猴实体、其他人物、文字水印",
  checklist=["灵动半笑眼与猴面具项链是否保留？","灰卫衣 + 白T + 牛仔是否一致？","硬币是否在场？","神情是否跳脱而不威严？"],
  usage=["适用：帝号会议反对票、暗中援助陆则、沉沦线诱惑场景。","关联：与敖玄（应龙帝）理念死敌；是陆则危险的潜在盟友。"],
 ),
 dict(
  id="AT-03",name="苏绾",en="Su Wan",cat="人物 / 古尊级 · 蚀骨尊",
  role="清零档案库掌管者，十二尊中唯一女性，28岁。",
  src=os.path.join(GEN,"suwan_src_clean.png"),multi=os.path.join(GEN,"suwan_multi_clean.png"),det=os.path.join(GEN,"suwan_det_clean.png"),
  sheet_out="AT-03_苏绾_设定表_图1格式.png",card_out="AT-03_苏绾_锚点卡.png",
  info=["主色：玄黑 / 银 / 淡金","识别：颈侧银蛇饰 · 高挽长发 · 冷艳笑","固定：黑色高领长裙 · 蛇纹金饰"],
  view_order=[0,1,2],
  detail_labels=["冷艳眼与笑","高挽发髻","侧脸轮廓","颈侧银蛇饰","腕间蛇纹金","高领裙面料","手部袖口","肩部衣褶","高跟鞋裙摆"],
  scale_label="人物 28岁",
  anchors=["28岁冷艳女性，长发高挽，黑色高领长裙",
           "颈侧银蛇形饰品 + 腕间淡金蛇纹（最强识别点，不可删除）",
           "淡淡冷笑、眼神如慢性毒药，声音越轻越危险",
           "黑色高领长裙 + 高跟鞋，克制考究",
           "都市写实摄影 + 属相神性细节，低饱和冷调带淡金"],
  variables=["笑意浓淡（若有似无 / 冰冷）","发髻紧松","视角：正面 / 侧面 / 半身（银蛇饰与蛇纹常驻）"],
  palette=[("玄黑","#181A20"),("银白","#D5D8DD"),("淡金","#C9A86A"),("冷灰","#7C828C"),("暗红","#5A2B2E")],
  prompt_cn="苏绾，28岁冷艳女性，长发高挽，黑色高领长裙，颈侧银蛇饰，腕间淡金蛇纹，淡淡冷笑眼神如毒，都市写实，低饱和冷调带淡金",
  prompt_en="Su Wan, 28-year-old cold elegant woman, long black hair in high bun, black high-neck long dress, silver serpent neck ornament, faint golden serpentine wrist pattern, faint chilling smile, urban realism, desaturated cool tone with faint gold",
  negative="卡通、甜美可爱、暴露服饰、写实度不足、真蛇实体、其他人物、文字水印",
  checklist=["颈侧银蛇饰与腕间蛇纹是否同时存在？","黑色高领长裙是否一致？","神情是否冷艳带毒？","主色是否仍为玄黑 + 银 + 淡金？"],
  usage=["适用：清零档案库、真相揭露、苏禾身世关键场景。","关联：苏禾堂姐（F02）；掌陆父旧籍档案（F05）与十三席秘密（F07）。"],
 ),
]

for s in SPECS:
    print("SHEET:", build_sheet(s))
    print("CARD :", make_card(s))
