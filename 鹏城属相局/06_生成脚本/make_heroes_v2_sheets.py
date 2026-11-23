# -*- coding: utf-8 -*-
"""Generate two format sheets x two protagonists (v2).
Layout copied verbatim from make_villain_sheets.py; only content swapped.
"""
import importlib.util, os

spec = importlib.util.spec_from_file_location('mv', r'D:\Work\xiaoshuo\shenMiFuSu\.workbuddy\make_villain_sheets.py')
src = open(spec.origin, encoding='utf-8').read()
head = src.split('SPECS=[')[0]
ns = {}
exec(compile(head, '<villain_head>', 'exec'), ns)
build_sheet = ns['build_sheet']; make_card = ns['make_card']
GEN = r'D:\Work\xiaoshuo\shenMiFuSu\鹏城属相局\05_去水印素材\男女主v2'
OUT = r'D:\Work\xiaoshuo\shenMiFuSu\鹏城属相局\03_成品视觉\主角'
os.makedirs(OUT, exist_ok=True)
ns['GEN'] = GEN; ns['OUT'] = OUT
p = lambda k: os.path.join(GEN, k + '.png')

SPECS = [
 dict(id='CH-SUHE-001',name='苏禾',en='Su He',cat='人物 / 女主角 · 无籍者',
  role='调查记者，陆则前妻，全城唯一不受属相体系影响者，24岁。',
  src=p('suhe_src_clean'),multi=p('suhe_multi_clean'),det=p('suhe_det_clean'),
  sheet_out='CH-SUHE-001_苏禾_设定表_图1格式.png',card_out='CH-SUHE-001_苏禾_锚点卡.png',
  info=['主色：米白 / 浅灰 / 银','识别：清亮大眼 · 低马尾 · 旧录音笔','固定：素净不化妆 · 无任何属相饰品'],
  view_order=[0,1,2],scale_label='人物 24岁',
  detail_labels=['清亮大眼','利落眉形','低马尾侧脸','旧录音笔','右腕淡痕','银色细项链','米白衬衫','肩部与碎发','深色长裤平底鞋'],
  anchors=['24岁明艳清冷女性，168cm纤细挺拔，黑发低马尾带碎发',
           '大而清亮的眼睛 + 素净不化妆（最强识别点，不可删除）',
           '手持边缘磨损的旧录音笔，右手腕内侧有极淡旧痕',
           '极简质感穿搭，只戴一条普通银链，绝不戴属相饰品',
           '气质"清醒的明亮"——全城唯一不被标价的美'],
  variables=['神情（清冷 / 坦荡 / 锐利）','马尾松紧与碎发','视角：正面 / 侧面 / 半身（大眼与录音笔常驻）'],
  palette=[('米白','#E8E4D9'),('浅灰','#AEB2B6'),('银白','#D9DCE0'),('墨黑','#2A2C31'),('暖棕','#9C8467')],
  prompt_cn='苏禾，24岁，明艳清冷女性，大而清亮的眼睛，利落眉形，素净不化妆，黑发低马尾，手持旧录音笔，右腕淡痕，米白衬衫，清醒明亮，都市写实，低饱和冷调',
  prompt_en='Su He, 24, bright cold beauty, large luminous clear eyes, sharp arched brows, no makeup, black hair in low ponytail, holding an old worn voice recorder, faint wrist scar, cream shirt, clear-eyed calm, urban realism, desaturated cool tone',
  negative='浓妆、甜美可爱、华丽服饰、任何属相饰品、卡通、写实度不足、其他人物、文字水印',
  checklist=['大而清亮的眼睛与素净面部是否保留？','旧录音笔与右腕淡痕是否可见？','是否完全无属相饰品？','气质是否清醒明亮而非阴沉？'],
  usage=['适用：调查采访、真相揭露、与陆则的情感对峙、姐妹对峙高潮。','关联：陆则前妻；苏绾堂姐（F02）；夏梨"标价之美"的对照。']),

 dict(id='CH-LUZE-001',name='陆则',en='Lu Ze',cat='人物 / 男主角 · 无相者',
  role='前属相局首席架构师，被清零的人设修复师，26岁。',
  src=p('luze_src_clean'),multi=p('luze_multi_clean'),det=p('luze_det_clean'),
  sheet_out='CH-LUZE-001_陆则_设定表_图1格式_v2.png',card_out='CH-LUZE-001_陆则_锚点卡_v2.png',
  info=['主色：风衣灰 / 深邃黑 / 玉牌青','识别：剑眉星目 · 碎发微长 · 左眉淡疤','固定：剪裁极佳的旧风衣 · 断裂玉牌'],
  view_order=[0,1,2],scale_label='人物 26岁',
  detail_labels=['剑眉星目','左眉淡疤','碎发侧脸','断裂玉牌','摩挲断面','深灰风衣','黑衬衫领','肩部衣褶','长裤皮鞋'],
  anchors=['26岁年轻帅气男性，182cm，剑眉星目、冷白立体、下颌线清晰',
           '碎发微长向后拢，左眉尾一道极淡旧疤（最强识别点）',
           '剪裁极佳但洗旧的深灰风衣 + 黑衬衫，落魄但不狼狈',
           '手持红绳断裂牛形玉牌，拇指常摩挲断面',
           '气质"松弛的锋利"——境遇落魄而气度不减'],
  variables=['神情（松弛 / 锐利 / 似笑非笑）','碎发与风衣褶皱','视角：正面 / 侧面 / 半身（淡疤与玉牌常驻）'],
  palette=[('风衣灰','#4A4843'),('深邃黑','#14161A'),('玉牌青','#A8C4AE'),('冷光蓝','#7E9AB0'),('水泥灰','#8C8C88')],
  prompt_cn='陆则，26岁，年轻帅气男性，剑眉星目，冷白立体，碎发微长，左眉淡疤，剪裁极佳的旧深灰风衣，手持断裂牛形玉牌，气质松弛的锋利，都市写实，低饱和冷调',
  prompt_en='Lu Ze, 26, handsome young man, sharp sword brows and long bright eyes, cool fair refined features, slightly long tousled hair, faint left eyebrow scar, well-tailored worn dark-gray trench coat, cracked jade ox pendant, relaxed sharpness, urban realism, desaturated cool tone',
  negative='疲惫沧桑、胡茬、邋遢、卡通、写实度不足、奇幻铠甲、其他人物、文字水印',
  checklist=['剑眉星目与左眉淡疤是否保留？','旧风衣是否剪裁极佳、落魄不狼狈？','断裂玉牌与摩挲动作是否在场？','气质是否松弛锋利而非疲惫？'],
  usage=['适用：都市日常、职场对峙、观相能力发动、雨夜追踪、情感对峙。','关联：苏禾前妻（真实对照）；周瑾（清零元凶）；夏梨、陈舟、陆父。']),
]

for s in SPECS:
    print('SHEET:', build_sheet(s))
    print('CARD :', make_card(s))
