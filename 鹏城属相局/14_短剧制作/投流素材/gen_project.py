#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""《鹏城属相局》项目专属投流文案生成：里程表进位法 × 项目词库 → 去重 → 字数/极限词合规。"""
import os, re, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.utils import get_column_letter

BASE = os.path.dirname(os.path.abspath(__file__))
CFG = os.path.join(BASE, "素材配置.txt")
OUT = os.path.join(BASE, "文案矩阵.xlsx")
TITLE_MAX, INTRO_MAX = 30, 60

# ---- 词库：全部围绕本项目设定 ----
# 反差/身份（c）
CONTRASTS = [
    "被清零那天我头顶只剩两个字无相",
    "落魄打工人能看见全城人体面值",
    "鹏城首富的体面值被我改成零",
    "父亲被冻结后我觉醒了观相",
    "我头顶无相却看穿所有人面具",
    "人人头顶挂着属相唯独我是无相",
    "被清零后我能篡改所有体面值",
    "全城笑我落魄我看穿他们虚高体面",
]
# 冲突（f）
CONFLICTS = [
    "被清零跌到谷底", "被当众撕下体面面具", "父亲突然被冻结",
    "被同事拿体面值踩在脚下", "被升至虚高体面值捧杀", "被全村人嘲笑无相",
    "被前女友用体面值羞辱", "被老板用体面值逼下跪",
]
# 悬念（h），{n} 用集数
HOOKS = [
    "第{n}集我改了全城人的体面值", "第{n}集观相全开看穿全场",
    "第{n}集把所有人的体面清零", "第{n}集无相者反杀全场",
    "第{n}集父亲冻结真相曝光", "第{n}集体面面具被当场撕碎",
    "第{n}集我看见他们头顶属相", "第{n}集虚高体面值集体归零",
    "第{n}集鹏城首富当场傻眼", "第{n}集一改数字全场打脸",
]
CTA = [
    "点击左下角看全集", "全集免费看", "关注追剧不迷路", "评论区蹲大结局",
    "点关注明天爆更", "主页看全集", "合集已更新一口气看完", "转发给爱看都市爽文的朋友",
]
CROWDS = ["都市爽文读者", "18到35岁男人", "爱看打脸的兄弟", "通勤路上追剧的人"]
# 极限词库（沿用脚本26词）+ 人工补充高频拒因词
BANNED = ["最","第一","唯一","首个","首选","顶级","极致","国家级","世界级","100%","百分百",
          "保证","根治","治愈","特效","神效","包治","绝对","永久","万能","无敌","史上",
          "全网最低","仅此一家","天花板","封神","霸榜","史上最强"]
KEYWORDS = ["清零","体面值","观相","无相","属相","鹏城","篡改","面具","看穿"]
# 模板（{c}反差 {f}冲突 {h}悬念 {d}剧名 {p}人群 {cta}行动号）
TITLE_TPL = ["{c}，{h}","{f}？{c}！","都市异能爽文：{c}","{p}都在熬夜追：{c}",
             "一口气刷完：{c}，{h}","{f}之后，{h}"]
INTRO_TPL = ["《{d}》{c}。{f}之后，他选择用清零还回去……{cta}",
             "《{d}》：{c}。{h}，打脸爽文爱好者速来。{cta}",
             "别划走！《{d}》{c}，{f}，{h}。{cta}"]
PIN_TPL = ["{h}，不信你看完不点关注","看到第{n}集你会回来谢我：{c}",
           "{p}必看！{c}，{cta}"]

def load_cfg(path):
    cfg = {}
    for line in open(path, encoding="utf-8-sig").read().splitlines():
        s = line.strip()
        if not s or s.startswith("#"): continue
        if "=" in s: k, v = s.split("=", 1)
        elif "：" in s: k, v = s.split("：", 1)
        else: continue
        if k.strip() and v.strip(): cfg[k.strip()] = v.strip()
    return cfg

def check_banned(t):
    return [w for w in BANNED if w in t]

def has_keyword(t):
    return [k for k in KEYWORDS if k in t]

def main():
    cfg = load_cfg(CFG)
    drama, ep = cfg["剧名"], cfg.get("集数", "10")
    nc, nf, nh = len(CONTRASTS), len(CONFLICTS), len(HOOKS)
    np_, ncta = len(CROWDS), len(CTA)
    rows, seen = [], set()

    def push(tp, text):
        text = " ".join(text.split())
        if text in seen: return False
        seen.add(text)
        kw = has_keyword(text)
        rows.append({"type":tp, "text":text, "chars":len(text),
                     "banned":check_banned(text), "kw":kw})
        return True

    def slots(i):
        n = (i % 9) + 2
        return {"c":CONTRASTS[(i//nf)%nc], "f":CONFLICTS[i%nf],
                "h":HOOKS[(i//(nc*nf))%nh].format(n=n),
                "p":CROWDS[(i//(nc*nf*nh))%np_],
                "cta":CTA[(i//(nc*nf*nh*np_))%ncta], "d":drama, "n":n}

    def fill(tpls, tp, target):
        made, i, cap = 0, 0, len(tpls)*nc*nf*nh*np_*ncta*9
        while made < target and i < cap:
            if push(tp, tpls[i%len(tpls)].format(**slots(i))): made += 1
            i += 1
        return made

    fill(TITLE_TPL, "标题", 60)
    fill(INTRO_TPL, "简介", 20)
    fill(PIN_TPL, "置顶评论", 20)

    # 统计
    def cnt(tp): return sum(1 for r in rows if r["type"]==tp)
    st = {"total":len(rows), "title":cnt("标题"), "intro":cnt("简介"), "pin":cnt("置顶评论"),
          "banned":sum(1 for r in rows if r["banned"]),
          "overlong_title":sum(1 for r in rows if r["type"]=="标题" and r["chars"]>TITLE_MAX),
          "overlong_intro":sum(1 for r in rows if r["type"]=="简介" and r["chars"]>INTRO_MAX),
          "nokw":sum(1 for r in rows if not r["kw"])}
    print("统计:", st)
    for tp in ("标题","简介","置顶评论"):
        for r in [x for x in rows if x["type"]==tp][:3]:
            print(f"  [{tp}] {r['text']}")

    # 合规检查列 + 改写建议
    def suggest(text, tp):
        t = text
        for w in check_banned(t):
            t = t.replace(w, {"天花板":"精品","封神":"惊艳","霸榜":"热追","史上最强":"超燃"}.get(w,""))
        t = t.replace("一口气刷完：","")
        if tp=="标题" and len(t)>TITLE_MAX: t = re.sub(r"第\d+集","",t)
        if tp=="简介" and len(t)>INTRO_MAX: t = t.replace("……点击左下角看全集","。")
        return t

    matrix, flags, adv = [], [], []
    for i, r in enumerate(rows, 1):
        notes = []
        if r["banned"]: notes.append("疑似极限词："+"、".join(r["banned"]))
        if r["type"]=="标题" and r["chars"]>TITLE_MAX: notes.append(f"标题超{TITLE_MAX}字")
        if r["type"]=="简介" and r["chars"]>INTRO_MAX: notes.append(f"简介超{INTRO_MAX}字")
        flag = "yellow" if notes else None
        matrix.append([i, r["type"], r["text"], r["chars"], "；".join(notes) or "通过"])
        flags.append(flag)
        if notes:
            adv.append([i, r["type"], r["text"], r["chars"], "；".join(notes),
                        suggest(r["text"], r["type"]), "；".join(has_keyword(suggest(r["text"],r["type"]))) or "无"])

    # 写 xlsx
    wb = Workbook(); wb.remove(wb.active)
    HF = PatternFill("solid", fgColor="1F4E79"); HFont = Font(bold=True, color="FFFFFF", size=11)
    YF = PatternFill("solid", fgColor="FFEB9C"); WRAP = Alignment(wrap_text=True, vertical="top")
    def sheet(name, headers, data, flgs, widths):
        ws = wb.create_sheet(name); ws.append(headers)
        for c in ws[1]: c.fill=HF; c.font=HFont
        for row, fl in zip(data, flgs):
            ws.append(row)
            if fl=="yellow":
                for c in ws[ws.max_row]: c.fill=YF
        for j,w in enumerate(widths,1): ws.column_dimensions[get_column_letter(j)].width=w
        for row in ws.iter_rows(min_row=2):
            for c in row: c.alignment=WRAP
        ws.freeze_panes="A2"
        return ws

    sheet("文案矩阵", ["编号","类型","文案","字数","合规检查"], matrix, flags, [7,10,62,7,30])
    summary = [["总条数",st["total"]],["标题",st["title"]],["简介",st["intro"]],["置顶评论",st["pin"]],
               ["极限词待改",st["banned"]],["超长标题",st["overlong_title"]],["超长简介",st["overlong_intro"]],
               ["题材关键词缺失",st["nokw"]],["——",""]] + [[k,v] for k,v in cfg.items()]
    sheet("汇总", ["项目","值"], summary, [None]*len(summary), [18,70])
    if adv:
        sheet("黄标改写建议", ["编号","类型","原文案","原字数","黄标原因","建议改写","改后命中关键词"],
              adv, ["yellow"]*len(adv), [7,8,58,9,30,58,18])
    wb.save(OUT)
    print(f"\n已覆盖写入: {OUT}")
    print("黄标数:", len(adv))
    return st, rows

if __name__=="__main__":
    main()
