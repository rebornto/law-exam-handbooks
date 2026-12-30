#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 00-首页与目录.md：封面条 + 考场 30 秒定位 + 板块索引 + 逐条目录（页码由 build-pdf 回填）。"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.pardir, "out")
DIR = os.path.abspath(OUT) if os.path.isdir(OUT) else HERE
BOARDS = [
    ("01-原理与类型.md", "§1"), ("02-仲裁协议.md", "§2"),
    ("03-管辖权与程序.md", "§3"), ("04-撤销承认执行.md", "§4"),
    ("05-2025修订与过渡.md", "§5"), ("06-答题模板.md", "§6"),
    ("08-补印速查.md", "附A"),
]
RE_H2 = re.compile(r"^##\s+(.+?)\s*$")
RE_H3 = re.compile(r"^###\s+(.+?)\s*$")
RE_STAR = re.compile(r"\s*[★☆]+\s*$")
RE_SEC = re.compile(r"^(\d+)\.(\d+)\s*")

def clean(t):
    return RE_STAR.sub("", t).strip()

def main():
    blocks = []
    for fn, abbr in BOARDS:
        p = os.path.join(DIR, fn)
        if not os.path.isfile(p):
            continue
        md = open(p, encoding="utf-8").read()
        title = ""
        for ln in md.split("\n"):
            m = RE_H2.match(ln)
            if m:
                title = clean(m.group(1)); break
        items = []
        for ln in md.split("\n"):
            m = RE_H3.match(ln)
            if not m:
                continue
            h = clean(m.group(1))
            mm = RE_SEC.match(h)
            ma = re.match(r"^A(\d+)", h)
            if mm:
                num = f"{abbr}.{mm.group(2)}"
            elif ma and abbr == "附A":
                num = f"附A.{ma.group(1)}"
            else:
                num = abbr
            name = RE_SEC.sub("", h).strip()
            name = re.sub(r"^A\d+\s*", "", name)
            items.append((num, name))
        blocks.append((title, items))

    L = []
    L.append("## 《国际商事仲裁》开卷考试要点手册")
    L.append("")
    L.append("2025 年修订本（2026-03-01 施行）｜127 考点 ＋ 422 条易错｜A4 双栏 8.5pt｜先看第一节定位，再按目录页码翻正文。")
    L.append("")
    L.append("项目 github.com/rebornto/icc-arbitration-handbook｜作者 哪里连梦路（GitHub: rebornto）｜QQ 1591807286｜1591807286@qq.com｜许可：仅限非商业使用，禁止未授权分发。")
    L.append("")
    L.append("### 一、考场 30 秒定位：看题目长相，直接跳到对应节")
    L.append("")
    L.append("| 题目长相 | 跳到 | 抄哪一段 |")
    L.append("|---|---|---|")
    rows = [
        ("给一条仲裁条款，问有效／无效／成立与否", "§2.2–§2.12", "先走效力判断六步，再套 §2.11 六类瑕疵表"),
        ("格式合同／App 用户协议里的仲裁条款", "§2.18–§2.19", "订入控制（民法典 496Ⅱ）＋效力控制（497）两步"),
        ("问没签字的一方为什么受约束", "§2.15", "四种同意形态：真实／推定／拟制／禁反言"),
        ("一方提管辖权异议、两边同时找机构与法院", "§3.4–§3.7", "三路径＋法院优先＋两条时间线"),
        ("仲裁员该不该披露、要不要回避", "§3.13–§3.15", "披露与回避分栏对照表"),
        ("申请撤销裁决／对方申请不予执行", "§4.7、§4.12–§4.13", "双轨四栏表＋公约第五条逐项对照"),
        ("外国裁决到中国承认执行", "§4.16–§4.18", "两大适用标准＋两项保留＋七项事由举证分配"),
        ("问新法改了什么／跨施行日怎么适用", "§5.2–§5.3、§5.17", "两条主线＋过渡期三问判定树"),
        ("论述题", "§5.2、§5.3、§5.16", "制度规定→实践问题→个人评价，四点成段"),
        ("要写异议书／申请书", "§6.6–§6.7", "骨架照抄，理由三选逐句填"),
        ("只记得条号、忘了内容", "索引 A（末页）", "条号→小节，再回正文抄要件"),
    ]
    for a, b, c in rows:
        L.append(f"| {a} | {b} | {c} |")
    L.append("")
    L.append("### 二、板块索引（每板块的页码见下方目录第一条）")
    L.append("")
    L.append("| 板块 | 对应讲次 | 考点数 | 老师标注 |")
    L.append("|---|---|---|---|")
    meta = [
        ("§1 原理与类型", "第 1、2 讲＋第 9 讲", "11", "4 分档"),
        ("§2 仲裁协议", "第 3、4 讲＋第六章", "32", "★★★★★ 全册唯一「（重点）」"),
        ("§3 管辖权与程序", "第 5–8 讲", "31", "4 分档"),
        ("§4 撤销、承认与执行", "第 13、14 讲", "21", "★★★★★"),
        ("§5 2025 修订与过渡", "第 1 讲＋修订专章", "18", "★★★★★"),
        ("§6 答题模板与文书", "全册收口", "8", "★★★★★"),
        ("附 A 补印速查", "考场兜底", "6 组", "无纸条文＋旧→新映射"),
    ]
    for a, b, c, d in meta:
        L.append(f"| {a} | {b} | {c} | {d} |")
    L.append("")
    L.append("### 三、详细目录（页码即正文页）")
    L.append("")
    for title, items in blocks:
        L.append(f"**{title}**")
        L.append("")
        for num, name in items:
            L.append(f"{num}｜{name}")
        L.append("")
    out = "\n".join(L).rstrip() + "\n"
    open(os.path.join(DIR, "00-首页与目录.md"), "w", encoding="utf-8").write(out)
    print("wrote 00-首页与目录.md, entries=%d" % sum(len(i) for _, i in blocks))

main()