#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 00-首页与目录.md：封面 + 考场 30 秒定位 + 板块索引 + 逐条目录（页码由 build-pdf 回填）。"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.pardir, "out")
DIR = os.path.abspath(OUT) if os.path.isdir(OUT) else HERE

BOARDS = [
    ("01-导论.md", "§1"), ("02-国际人权宪章.md", "§2"),
    ("03-专门条约.md", "§3"), ("04-ICCPR权利.md", "§4"),
    ("05-ICESCR权利.md", "§5"), ("06-联合国机制.md", "§6"),
    ("07-国内实施.md", "§7"), ("08-答题模板.md", "§8"),
    ("09-条约速查.md", "附A"),
]
RE_H2 = re.compile(r"^##\s+(.+?)\s*$")
RE_H3 = re.compile(r"^###\s+(.+?)\s*$")
RE_STAR = re.compile(r"\s*[★☆]+\s*$")
RE_SEC = re.compile(r"^(\d+)\.(\d+)\s*")


def clean(t):
    return RE_STAR.sub("", t).strip()


def main():
    blocks = []
    total = 0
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
        total += len(items)
        blocks.append((title, items))

    L = []
    L.append("## 《国际人权法》开卷考试要点手册")
    L.append("")
    L.append(f"上海政法学院《国际人权法》｜按刘恩媛课件（第一章至第七章）整理｜{total} 个考点｜A4 双栏 8.5pt｜先看本节定位，再按目录页码翻正文。")
    L.append("")
    L.append("项目 github.com/rebornto/human-rights-handbook｜作者 哪里连梦路（GitHub: rebornto）｜QQ QQ 1591807286｜1591807286@qq.com｜许可：仅限非商业使用，禁止未授权分发。")
    L.append("")
    L.append("### 一、考场 30 秒定位：看题目长相，直接跳到对应节")
    L.append("")
    L.append("| 题目长相 | 跳到 | 抄哪一段 |")
    L.append("|---|---|---|")
    rows = [
        ("问某权利受不受保护、限制是否正当", "§4.15–§4.16", "三段式：法定→合法目的→必要性与比例"),
        ("问生命权、酷刑、人身自由、公平审判", "§4.1–§4.9", "逐条要件＋ICCPR 一般性意见口径"),
        ("问表达自由、宗教、集会结社的边界", "§4.14–§4.19", "第 19 条第 3 款限制三要件"),
        ("问国家义务、逐渐实现、最低核心义务", "§5.2–§5.3、§5.17", "第 2 条第 1 款＋第 11 号一般性意见"),
        ("问世宣的性质、两公约的区别与议定书", "§2.4–§2.17", "世宣非条约；两公约一揽子对照"),
        ("问酷刑、种族、妇女、儿童、残疾人、移徙工人、强迫失踪", "§3.1–§3.21", "每部给核心义务＋机构＋来文"),
        ("问条约机构、个人来文、国家间指控、调查程序", "§6.12–§6.17", "十个委员会＋四类程序"),
        ("问 UPR、特别程序、人权理事会", "§6.7–§6.10", "周期、结果、国别与主题"),
        ("问中国履约、条约在国内怎么用", "§7.3–§7.4、§7.9–§7.11", "转化/纳入＋宪法第 33 条＋UPR"),
        ("论述题：普遍性与文化相对主义、人权的性质", "§1.3–§1.5 ＋ §8.3", "四点成段：制度—实践—争议—评价"),
        ("只记得条约名、忘了条号", "附 A（末页）", "九部核心公约＋机构＋年份速查"),
    ]
    for a, b, c in rows:
        L.append(f"| {a} | {b} | {c} |")
    L.append("")
    L.append("### 二、板块索引（每板块起始页码见目录第一条）")
    L.append("")
    L.append("| 板块 | 对应课件 | 星级 |")
    L.append("|---|---|---|")
    meta = [
        ("§1 导论", "第一章", "★★★★"),
        ("§2 国际人权宪章", "第三章", "★★★★★"),
        ("§3 专门性条约", "第四章", "★★★★"),
        ("§4 ICCPR 实体权利", "第五章", "★★★★★"),
        ("§5 ICESCR 权利", "第六章", "★★★★"),
        ("§6 联合国人权机制", "第二章", "★★★★★"),
        ("§7 国内实施", "第七章", "★★★☆"),
        ("§8 答题模板", "全册收口", "★★★★★"),
        ("附 A 条约速查", "考场兜底", "—"),
    ]
    for a, b, c in meta:
        L.append(f"| {a} | {b} | {c} |")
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
    print("wrote 00-首页与目录.md, entries=%d" % total)


main()