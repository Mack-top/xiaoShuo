# -*- coding: utf-8 -*-
"""2位年长角色：周瑾(AT-18) + 陆父(AL-04)。设定表+锚点卡，复用 make_villain_sheets 版式。"""
import importlib.util, os

# 载入模板函数（只取 SPECS= 之前的部分）
tpl_path = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/06_生成脚本/make_villain_sheets.py'
src = open(tpl_path, encoding='utf-8').read()
head = src.split('SPECS=[')[0]
ns = {'__name__': 'villain_tpl'}
exec(compile(head, tpl_path, 'exec'), ns)
build_sheet = ns['build_sheet']
make_card = ns['make_card']

C = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/05_去水印素材/年长角色2位'
DIR_FOE = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/03_成品视觉/反派'
DIR_ALLY = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/03_成品视觉/配角'
os.makedirs(DIR_FOE, exist_ok=True)
os.makedirs(DIR_ALLY, exist_ok=True)
p = lambda k, s: os.path.join(C, f'{k}_{s}_clean.png')

# ============ 周瑾 AT-18 ============
zhoug = dict(
 id='AT-18', name='周瑾', en='Zhou Jin', cat='人物 / 古尊级 · 裂坤尊',
 role='清辉合伙人，上半部主反派，实际52岁（属相驻颜，外貌约38岁）。',
 src=p('zhoug','src'), multi=p('zhoug','multi'), det=p('zhoug','det'),
 sheet_out='AT-18_周瑾_设定表_图1格式.png', card_out='AT-18_周瑾_锚点卡.png',
 info=['主色：深棕 / 炭灰 / 暗金','识别：暗金牛角领带夹 · 怀表 · 眼角细纹','固定：炭灰三件套 · 沉稳棋手神情'],
 view_order=[0,1,2],
 detail_labels=['棋手眼与细纹','鬓角微白','侧脸轮廓','暗金牛角领带夹','炭灰西装翻领','深棕马甲','金色怀表与链','皮鞋裤线','背面剪裁'],
 scale_label='外貌约38岁 / 实际52岁',
 anchors=['外貌约38岁、实际52岁，属相神性驻颜，眼角细纹与鬓角微白（不是年轻人，也不是普通老头）',
          '暗金牛角领带夹 + 金色怀表（低调属相标识，最强识别点，不可删除）',
          '炭灰三件套西装 + 深棕马甲，旧秩序的极致克制',
          '沉稳老辣，棋手心态，说话留半句，口头禅"我的时间，从来不是我的"',
          '都市写实 + 属相神性细节，颜值低于主角'],
 variables=['神情松紧','领带夹角度','视角：正面 / 侧面 / 半身（怀表常驻）'],
 palette=[('深棕','#5A4632'),('炭灰','#2E3034'),('暗金','#A9864F'),('象牙','#E4DFD4'),('墨黑','#1C1E22')],
 prompt_cn='周瑾，外貌38岁实际52岁，沉稳老辣，眼角细纹鬓角微白，炭灰三件套深棕马甲，暗金牛角领带夹，金色怀表，棋手神情，都市写实，低饱和冷调带暗金',
 prompt_en='Zhou Jin, ageless man appearing 38 but actually 52, weathered composed elder statesman, faint crow feet and graying temples, charcoal three-piece suit with dark brown waistcoat, dark gold ox-horn tie clip, gold pocket watch, chess-player calm, urban realism, desaturated cool tone with dark gold',
 negative='卡通、写实度不足、年轻偶像脸、显老过度、真牛实体、其他人物、文字水印',
 checklist=['眼角细纹与鬓角微白是否保留（驻颜但有年纪感）？','暗金牛角领带夹与怀表是否同时在场？','炭灰三件套是否克制考究？','颜值是否低于主角？'],
 usage=['适用：清辉权力场、代际对冲（vs 厉焚30岁）、父亲旧案追问。','关联：陆则清零元凶；F05 陆父旧案；与厉焚"新人烧旧秩序"对立。'],
)

# ============ 陆铁戍 AL-04 ============
lufu = dict(
 id='AL-04', name='陆铁戍', en='Lu Tieshu', cat='人物 / 旧籍 · 铁戍（冻结中）',
 role='陆则父亲，56岁，旧属籍铁戍已注销/冻结，情感线核心。',
 src=p('lufu','src'), multi=p('lufu','multi'), det=p('lufu','det'),
 sheet_out='AL-04_陆铁戍_设定表_图1格式.png', card_out='AL-04_陆铁戍_锚点卡.png',
 info=['主色：藏蓝 / 米灰 / 旧牛皮','识别：磨损旧徽章 · 旧皮腰带 · 眼角深纹','固定：藏蓝旧工装夹克 · 腰背挺直'],
 view_order=[0,1,2],
 detail_labels=['父辈眼与深纹','正脸与花白鬓角','侧脸轮廓','翻领内旧徽章','旧皮腰带扣','藏蓝工装面料','米灰针织衫领','手背老年斑','旧皮鞋'],
 scale_label='人物 56岁',
 anchors=['56岁真实衰老，眼角深纹、鬓角斑白、发量略稀（真实的父亲，不是老年人装扮）',
          '翻领内侧一枚磨损旧徽章（暗示被注销的旧属籍铁戍，最强识别点）',
          '藏蓝旧工装夹克 + 米灰针织衫，父亲的温度与体面',
          '腰背挺直，眼神温和带倔强，"我儿子在大城市当总监"的叙事执念',
          '都市写实 + 旧物质感，暖灰调，颜值低于主角'],
 variables=['笑意浓淡','徽章露出角度','视角：正面 / 侧面 / 半身（旧徽章常驻）'],
 palette=[('藏蓝','#2A3A4A'),('米灰','#C8C3B6'),('旧牛皮','#8A6242'),('炭灰','#3A3E44'),('暖灰','#A8A298')],
 prompt_cn='陆铁戍，56岁父亲，眼角深纹鬓角斑白，藏蓝旧工装夹克米灰针织衫，旧皮腰带，翻领内磨损旧徽章，腰背挺直眼神温和倔强，都市写实，暖灰调',
 prompt_en='Lu Tieshu, 56-year-old father, deep age lines and graying temples, worn navy work jacket over beige knit sweater, old leather belt, tarnished badge inside lapel, sturdy upright posture, kind determined eyes, urban realism, desaturated warm-gray tone',
 negative='卡通、写实度不足、显年轻、偶像脸、老态龙钟、真狗实体、其他人物、文字水印',
 checklist=['眼角深纹与鬓角斑白是否符合56岁真实衰老？','翻领内旧徽章是否在场？','藏蓝工装与米灰针织是否一致？','腰背是否挺直（父辈版落魄不狼狈）？'],
 usage=['适用：父亲电话、旧案追问、父子情感对峙、换籍门救父线。','关联：F05 旧籍注销；F11 清运路线；F14 与屠九同乡；一年前换陆则"未激活"。'],
)

# 模板函数通过模块全局 OUT 定位输出目录
for spec, out_dir in [(zhoug, DIR_FOE), (lufu, DIR_ALLY)]:
    ns['OUT'] = out_dir
    ns['build_sheet'].__globals__['OUT'] = out_dir
    ns['make_card'].__globals__['OUT'] = out_dir
    print('SHEET:', ns['build_sheet'](spec))
    print('CARD :', ns['make_card'](spec))
