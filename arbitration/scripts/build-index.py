#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""生成 07-目录与索引.md：索引 A 条号 / B 易错密度 / C 五星考点。（目录已前移到 00-首页与目录.md）"""
import os, re, json, glob

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.pardir, "out")
DIR = os.path.abspath(OUT) if os.path.isdir(OUT) else HERE
BOARDS = [
    ("01-原理与类型.md", "§1"), ("02-仲裁协议.md", "§2"),
    ("03-管辖权与程序.md", "§3"), ("04-撤销承认执行.md", "§4"),
    ("05-2025修订与过渡.md", "§5"), ("06-答题模板.md", "§6"),
    ("08-补印速查.md", "附A"),
]
RE_HEAD = re.compile(r"^###\s+(.+?)\s*$")
RE_H2 = re.compile(r"^##\s+(.+?)\s*$")
RE_STAR = re.compile(r"\s*[★☆]+\s*$")
RE_ART = re.compile(r"第(\d+)条")
RE_SEC = re.compile(r"^(\d+)\.(\d+)\s+")

def clean(t): return RE_STAR.sub("", t).strip()

def main():
    art_idx, warn_cnt, stars, titles = {}, {}, [], {}
    for fn, sec in BOARDS:
        p = os.path.join(DIR, fn)
        if not os.path.exists(p): continue
        lines = open(p, encoding="utf-8").read().splitlines()
        title = sec
        for ln in lines:
            m = RE_H2.match(ln)
            if m: title = clean(m.group(1)); break
        titles[sec] = title
        arts, warns = set(), 0
        for ln in lines:
            if ln.startswith("**条文**"):
                for a in RE_ART.findall(ln): arts.add(int(a))
            if ln.startswith("⚠"): warns += 1
            m = RE_HEAD.match(ln)
            if m and ln.rstrip().endswith("★★★★★"):
                h = clean(m.group(1)); mm = RE_SEC.match(h)
                tag = f"{sec}.{mm.group(2)}" if mm else sec
                stars.append((sec, tag, RE_SEC.sub("", h).strip()))
        for a in arts: art_idx.setdefault(a, []).append(sec)
        warn_cnt[sec] = warns

    out = ["## 索引 A　条号索引（2025 年《仲裁法》条文序号 → 本册小节）\n",
           "> 只记得条号时用这一页：先看右侧小节号，再按首页目录的页码翻正文抄要件与句式。条文原文查必打件 1。\n",
           "| 条号 | 出现在 |", "|---|---|"]
    for a in sorted(art_idx):
        out.append(f"| {a} | {'、'.join(dict.fromkeys(art_idx[a]))} |")
    out.append("")
    out.append("## 索引 B　易错密度（▲ 越多越该先看）\n")
    out.append("| 板块 | ▲ 条数 |")
    out.append("|---|---|")
    for _fn, sec in BOARDS:
        if sec in titles:
            out.append(f"| {titles[sec]} | {warn_cnt.get(sec,0)} |")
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
    out.append("项目地址：https://github.com/rebornto/icc-arbitration-handbook")
    out.append("联系：QQ 1591807286 ／ 邮箱 1591807286@qq.com")
    out.append("许可：允许个人学习与打印自用；**禁止商业使用**；未经作者书面许可，禁止任何形式的分发、转载、镜像、再发布与摘编后分发。引用请注明项目地址。")
    out.append("")
    out.append(f"<!-- 统计：条号 {len(art_idx)} 个、▲ {sum(warn_cnt.values())} 条、五星 {len(stars)} 条 -->")
    open(os.path.join(DIR, "07-目录与索引.md"), "w", encoding="utf-8").write("\n".join(out) + "\n")
    print(json.dumps({"articles": len(art_idx), "warnings": sum(warn_cnt.values()), "stars": len(stars)}, ensure_ascii=False))

main()