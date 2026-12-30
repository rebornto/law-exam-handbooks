#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 10-索引.md：索引 A 公约条款 / B 易错密度 / C 五星考点。"""
import os, re, json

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
RE_HEAD = re.compile(r"^###\s+(.+?)\s*$")
RE_H2 = re.compile(r"^##\s+(.+?)\s*$")
RE_STAR = re.compile(r"\s*[★☆]+\s*$")
RE_SEC = re.compile(r"^(\d+)\.(\d+)\s+")
TREATY = re.compile(r"(ICCPR|ICESCR|CAT|CERD|CEDAW|CRC|CRPD|ICRMW|CPED|UDHR|ECHR|ACHPR)\s*第\s*(\d+)\s*条")

def clean(t): return RE_STAR.sub("", t).strip()

def main():
    art, warn, stars, titles = {}, {}, [], {}
    for fn, sec in BOARDS:
        p = os.path.join(DIR, fn)
        if not os.path.exists(p): continue
        lines = open(p, encoding="utf-8").read().splitlines()
        title = sec
        for ln in lines:
            m = RE_H2.match(ln)
            if m: title = clean(m.group(1)); break
        titles[sec] = title
        pairs, w = set(), 0
        for ln in lines:
            if ln.startswith("**条文**"):
                for t, n in TREATY.findall(ln):
                    pairs.add((t.upper(), int(n)))
            if ln.startswith("▲"): w += 1
            m = RE_HEAD.match(ln)
            if m and ln.rstrip().endswith("★★★★★"):
                h = clean(m.group(1)); mm = RE_SEC.match(h)
                tag = f"{sec}.{mm.group(2)}" if mm else sec
                stars.append((sec, tag, RE_SEC.sub("", h).strip()))
        for k in pairs: art.setdefault(k, []).append(sec)
        warn[sec] = w

    out = ["## 索引 A　公约条款索引（条约＋条号 → 本册小节）\n",
           "> 只记得条号时先看这一页，再按首页目录的页码翻正文；条文原文查附件里的联合国中文全文本。\n",
           "| 条约 | 条号 | 出现在 |", "|---|---|---|"]
    for (t, n) in sorted(art):
        out.append(f"| {t} | {n} | {'、'.join(dict.fromkeys(art[(t, n)]))} |")
    out.append("")
    out.append("## 索引 B　易错密度（▲ 越多越该先看）\n")
    out.append("| 板块 | ▲ 条数 |")
    out.append("|---|---|")
    for _fn, sec in BOARDS:
        if sec in titles:
            out.append(f"| {titles[sec]} | {warn.get(sec, 0)} |")
    out.append("")
    out.append("## 索引 C　五星考点（时间不够只看这些）\n")
    cur = None
    for sec, tag, name in stars:
        if sec != cur:
            out.append(f"**{titles.get(sec, sec)}**")
            cur = sec
        out.append(f"- {tag}｜{name}")
    out.append("")
    out.append("## 版权与项目信息（翻到这里说明你已经在用最后一页）\n")
    out.append("作者：**哪里连梦路**（GitHub ID：rebornto）")
    out.append("项目地址：https://github.com/rebornto/human-rights-handbook")
    out.append("联系：QQ QQ 1591807286 ／ 邮箱 1591807286@qq.com")
    out.append("许可：允许个人学习与打印自用；**禁止商业使用**；未经作者书面许可，禁止任何形式的分发、转载、镜像、再发布与摘编后分发。引用请注明项目地址。")
    out.append("")
    open(os.path.join(DIR, "10-索引.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(json.dumps({"articles": len(art), "warnings": sum(warn.values()), "stars": len(stars)}, ensure_ascii=False))

main()