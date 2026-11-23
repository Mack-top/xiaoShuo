# -*- coding: utf-8 -*-
"""男女主 v3 明星形象版：设定表 + 锚点卡。版式复用 make_villain_sheets.py。"""
import importlib.util, os
spec = importlib.util.spec_from_file_location('mv', r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/06_生成脚本/make_villain_sheets.py')
src = open(spec.origin, encoding='utf-8').read()
head = src.split('SPECS=[')[0]
ns = {}
exec(compile(head, '<villain_head>', 'exec'), ns)
build_sheet = ns['build_sheet']; make_card = ns['make_card']
C = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/05_去水印素材/男女主v3'
O = r'D:/Work/xiaoshuo/shenMiFuSu/鹏城属相局/03_成品视觉/主角'
ns['GEN'] = C; ns['OUT'] = O
p = lambda k: os.path.join(C, k + '.png')

SPECS = [
 dict(id='CH-LUZE-001',name='陆则',en='Lu Ze',cat='人物 / 男主角 · 无相者',
  role='前属相局首席架构师，被清零的人设修复师，21岁（形象18-22岁）。',
  src=p('luze_v3_src_clean'),multi=p('luze_v3_multi_clean'),det=p('luze_v3_det_clean'),
  sheet_out='CH-LUZE-001_陆则_设定表_图1格式_v3.png',card_out='CH-LUZE-001_陆则_锚点卡_v3.png',
  info=['主色：风衣灰 / 深邃黑 / 玉牌青','识别：明星脸 · 剑眉星目 · 左眉淡疤','固定：剪裁极佳旧风衣 · 断裂玉牌'],
  view_order=[0,1,2],scale_label='人物 21岁',
  detail_labels=['剑眉星目','冷白无瑕肤','碎发侧脸','断裂玉牌','摩挲断面','深灰风衣','黑衬衫领','肩部衣褶','长裤皮鞋'],
  anchors=['21岁（形象18-22岁），偶像剧男主级明星脸，182cm，剑眉星目、冷白无瑕、下颌线利落',
           '碎发微长向后拢，左眉尾极淡旧疤——视觉冲击力必须压过全体配角',
           '剪裁极佳但洗旧的深灰风衣 + 黑衬衫，童颜老成、落魄而不狼狈',
           '手持红绳断裂牛形玉牌，拇指常摩挲断面',
           '气质"松弛的锋利"——看着像大学生，履历却深得可怕'],
  variables=['神情（松弛 / 锐利 / 似笑非笑）','碎发与风衣褶皱','视角：正面 / 侧面 / 半身（淡疤与玉牌常驻）'],
  palette=[('风衣灰','#4A4843'),('深邃黑','#14161A'),('玉牌青','#A8C4AE'),('冷光蓝','#7E9AB0'),('水泥灰','#8C8C88')],
  prompt_cn='陆则，21岁，偶像剧男主级明星脸，剑眉星目，冷白无瑕，碎发微长，左眉淡疤，剪裁极佳旧风衣，手持断裂牛形玉牌，松弛的锋利，都市写实，低饱和冷调',
  prompt_en='Lu Ze, 21, A-list idol-level handsome face, sharp sword brows, bright eyes, flawless fair skin, slightly long tousled hair, faint left eyebrow scar, well-tailored worn dark-gray trench coat, cracked jade ox pendant, relaxed sharpness, urban realism, desaturated cool tone',
  negative='沧桑疲惫、胡茬、邋遢、卡通、写实度不足、奇幻铠甲、其他人物、文字水印',
  checklist=['明星级颜值与左眉淡疤是否保留？','形象是否18-22岁、压过配角？','断裂玉牌与摩挲动作是否在场？','旧风衣是否落魄不狼狈？'],
  usage=['适用：都市日常、职场对峙、观相发动、雨夜追踪、情感对峙。','关联：苏禾前妻（真实对照）；周瑾（清零元凶）；配角颜值须低于主角。']),

 dict(id='CH-SUHE-001',name='苏禾',en='Su He',cat='人物 / 女主角 · 无籍者',
  role='调查记者，陆则前妻，全城唯一不受属相体系影响者，20岁（形象18-22岁）。',
  src=p('suhe_v3_src_clean'),multi=p('suhe_v3_multi_clean'),det=p('suhe_v3_det_clean'),
  sheet_out='CH-SUHE-001_苏禾_设定表_图1格式_v3.png',card_out='CH-SUHE-001_苏禾_锚点卡_v3.png',
  info=['主色：米白 / 浅灰 / 银','识别：明星脸 · 清亮大眼 · 旧录音笔','固定：素净无妆 · 无任何属相饰品'],
  view_order=[0,1,2],scale_label='人物 20岁',
  detail_labels=['清亮大眼','利落眉形','低马尾侧脸','旧录音笔','银色细项链','无瑕冷白肤','米白衬衫','肩部碎发','深色长裤'],
  anchors=['20岁（形象18-22岁），偶像剧女主级明星脸，168cm纤细挺拔，冷白无瑕肌',
           '大而清亮的眼睛、双眼皮清晰 + 素净不化妆（最强识别点）',
           '手持边缘磨损的旧录音笔；右手腕内侧极淡旧痕',
           '极简质感穿搭，只戴普通银链，绝不戴属相饰品',
           '气质"清醒的明亮"——视觉冲击力必须压过全体配角'],
  variables=['神情（清冷 / 坦荡 / 锐利）','马尾松紧与碎发','视角：正面 / 侧面 / 半身（大眼与录音笔常驻）'],
  palette=[('米白','#E8E4D9'),('浅灰','#AEB2B6'),('银白','#D9DCE0'),('墨黑','#2A2C31'),('暖棕','#9C8467')],
  prompt_cn='苏禾，20岁，偶像剧女主级明星脸，大而清亮的眼睛，冷白无瑕，素净不化妆，黑发低马尾，手持旧录音笔，米白衬衫，清醒明亮，都市写实，低饱和冷调',
  prompt_en='Su He, 20, A-list idol-level beautiful face, large luminous clear eyes, flawless fair skin, no makeup, black hair in low ponytail, old worn voice recorder, cream shirt, clear-eyed calm, urban realism, desaturated cool tone',
  negative='浓妆、甜美可爱、华丽服饰、任何属相饰品、卡通、写实度不足、其他人物、文字水印',
  checklist=['明星级颜值与大眼是否保留？','形象是否18-22岁、压过配角？','旧录音笔与无属相饰品是否在场？','气质是否清醒明亮？'],
  usage=['适用：调查采访、真相揭露、情感对峙、姐妹对峙高潮。','关联：陆则前妻；苏绾堂姐（F02）；夏梨"标价之美"的对照。']),
]
for s in SPECS:
    print('SHEET:', build_sheet(s))
    print('CARD :', make_card(s))
