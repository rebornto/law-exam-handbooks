#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""build-pdf.py —— 六份板块稿 + 索引 → A4 双栏 PDF，两遍页码回填。

工具链（本机 2026-12-29 实测；无 pandoc / weasyprint / wkhtmltopdf / pdftotext / pypdf / reportlab）：
  · HTML 生成与分页排版：Google Chrome 159.0.8154.113 --headless --print-to-pdf（@page size:A4 生效，实测 595x842 pt）
  · 逐页抽文本 + 页脚压印：Swift 6.4.4 + PDFKit / CoreText（系统自带 /usr/bin/swiftc，源码内嵌在 SWIFT_SRC，编译缓存到 /tmp）
  · 其余仅 Python 3.9 标准库（re / json / subprocess / unicodedata / hashlib）
备选顺序（脚本内保留降级分支）：pandoc -> weasyprint -> wkhtmltopdf -> Chrome headless；抽文本 pdftotext -> pypdf -> Swift+PDFKit。
本机前三项都没有，落到 Chrome + Swift。

用法：
  python3 build-pdf.py                     # 生成 合并稿.html / 国际商事仲裁-开卷手册.pdf
  python3 build-pdf.py --out test-build    # 生成 test-build.html / test-build.pdf（管线自测）
  python3 build-pdf.py --write-md-pages    # 额外把页码写回 07-目录与索引.md（默认关闭，不改任何 .md）
"""

import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from html import escape

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, os.pardir, "out")
DIR = os.path.abspath(OUT) if os.path.isdir(OUT) else HERE

# 板块顺序与页脚缩写（07 索引放最后）
BOARDS = [
    ("00-首页与目录.md", "首页", "《国际人权法》开卷考试要点手册"),
    ("01-导论.md", "§1", "导论"),
    ("02-国际人权宪章.md", "§2", "国际人权宪章"),
    ("03-专门条约.md", "§3", "专门性条约"),
    ("04-ICCPR权利.md", "§4", "ICCPR 实体权利"),
    ("05-ICESCR权利.md", "§5", "ICESCR 权利"),
    ("06-联合国机制.md", "§6", "联合国人权机制"),
    ("07-国内实施.md", "§7", "国内实施"),
    ("08-答题模板.md", "§8", "答题模板"),
    ("09-条约速查.md", "附A", "条约速查"),
    ("10-索引.md", "索引", "索引"),
]

CHROME_CANDIDATES = [
    "/Applications/Google Chrome.app/Contents/MacOS/Google Chrome",
    "/Applications/Chromium.app/Contents/MacOS/Chromium",
]

CSS = """
@page { size: A4; margin: 9mm; }
* { box-sizing: border-box; }
html, body { margin: 0; padding: 0; }
body {
  font-family: "Songti SC", "Times New Roman", serif;
  font-size: 8.5pt; line-height: 1.15;
  column-count: 2; column-gap: 6mm; column-fill: auto;
  text-align: justify; orphans: 2; widows: 2;
  -webkit-print-color-adjust: exact; print-color-adjust: exact;
}
h2 {
  font-size: 14pt; font-weight: 700; line-height: 1.15;
  column-span: all; margin: 5pt 0 3pt; padding-bottom: 2pt;
  border-bottom: 1pt solid #333; break-after: avoid;
}
h2:first-child { margin-top: 0; }
h3 { font-size: 9.6pt; font-weight: 700; margin: 2pt 0 0.6pt; break-after: avoid; break-inside: avoid; }
h4 { font-size: 9pt; font-weight: 700; margin: 4pt 0 1.5pt; break-after: avoid; break-inside: avoid; }
td.idc { white-space: nowrap; }
p { margin: 0 0 0.6pt; }
p.field { margin: 0 0 0.4pt; }
p.warn { margin: 0 0 0.2pt; text-indent: 0; }
p.field b { font-weight: 700; }
table { width: 100%; border-collapse: collapse; font-size: 7.2pt; margin: 2pt 0 3pt; }
th, td { border: 0.4pt solid #888; padding: 0.8pt 2pt; vertical-align: top; text-align: left; }
th { background: #ececec; font-weight: 700; }
blockquote { margin: 2pt 0 3pt; padding: 1pt 4pt; border-left: 1.5pt solid #999; }
blockquote p { margin: 0 0 1pt; }
hr { border: 0; border-top: 0.5pt solid #999; margin: 3pt 0; }
ul, ol { margin: 1pt 0 3pt; padding-left: 13pt; }
li { margin: 0 0 0.8pt; }
code { font-family: "Menlo", "Times New Roman", monospace; font-size: 7.4pt; }
"""

# ---------------------------------------------------------------- markdown

RE_H2 = re.compile(r"^##\s+(.+?)\s*$")
RE_H3 = re.compile(r"^###\s+(.+?)\s*$")
RE_H4 = re.compile(r"^####\s+(.+?)\s*$")
RE_FIELD = re.compile(r"^\*\*(要件|条文|易错|句式|案例)\*\*\s*[：:]?\s*(.*)$")
RE_WARN = re.compile(r"^⚠")
RE_UL = re.compile(r"^[-*]\s+(.+)$")
RE_OL = re.compile(r"^(\d+)\.\s+(.+)$")
RE_HR = re.compile(r"^-{3,}\s*$")
RE_QUOTE = re.compile(r"^>\s?(.*)$")
RE_TABLE_SEP = re.compile(r"^\|?[\s:|-]+\|[\s:|-]*$")
RE_COMMENT = re.compile(r"<!--.*?-->", re.S)
RE_STARS = re.compile(r"\s*[★☆]+\s*$")
RE_REF = re.compile(r"^(§\d+\.\d+|§\d+|附A\.\d+)(?![\d])")


def inline(text):
    # U+26A0 在 Songti SC 无字形（实测 1151 个字里唯一缺字），渲染时换成同字体的 ▲
    t = escape(text.replace("\u26a0", "\u25b2"))
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<![*\w])\*([^*\n]+?)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"\x60([^\x60]+)\x60", r"<code>\1</code>", t)
    return t


def add_prose_pages(s, pages):
    """目录用散文列（索引 I）时，在每个 §N.k 条目后补 ·pN。"""
    if not pages or not (s.startswith("§") or s.startswith("附A.")):
        return s
    segs = s.split("　")
    out = []
    carry = None
    for seg in segs:
        bare = re.sub(r"\s*·p\d+\s*$", "", seg.rstrip()).rstrip()  # 先剥旧页码，重跑才幂等
        m = RE_REF.match(bare.strip())
        if m:
            ref = m.group(1)
            key = "附录A" + ref[2:] if ref.startswith("附A.") else ref
            pg = pages.get(key)
            if pg:
                if len(bare.strip()[m.end():]) <= 4:
                    carry = pg          # "附A.1 A1" 这类只剩标号，页码挪到下一段标题末尾
                    seg = bare
                else:
                    seg = bare + " ·p%d" % pg
            else:
                seg = bare
        elif carry is not None:
            seg = bare + " ·p%d" % carry
            carry = None
        out.append(seg)
    if carry is not None:
        out[-1] = re.sub(r"\s*·p\d+\s*$", "", out[-1].rstrip()) + " ·p%d" % carry
    return "　".join(out)


def split_row(line):
    s = line.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [c.strip() for c in s.split("|")]


def render_table(rows, pages=None, add_page_col=False):
    if not rows:
        return ""
    head = split_row(rows[0])
    body = [split_row(r) for r in rows[1:]]
    cols = len(head)
    pages = pages or {}
    extra = add_page_col
    out = ["<table>", "<thead><tr>"]
    for i, cell in enumerate(head):
        out.append("<th>%s</th>" % inline(cell))
        if extra and i == 0:
            out.append("<th>页</th>")
    out.append("</tr></thead><tbody>")
    for r in body:
        if cols:
            r = (r + [""] * cols)[:cols]
        out.append("<tr>")
        for i, cell in enumerate(r):
            cls = ' class="idc"' if (extra and i == 0) else ""
            out.append("<td%s>%s</td>" % (cls, inline(cell)))
            if extra and i == 0:
                key = cell.strip()
                val = pages.get(key)
                out.append('<td class="pg">%s</td>' % escape(str(val if val else "—")))
        out.append("</tr>")
    out.append("</tbody></table>")
    return "\n".join(out)


def convert_md(text, board_abbr, pages=None, index_board=False):
    """markdown -> HTML 片段。契约：## -> h2，### -> h3，#### -> h4，表格 -> table，
    **要件** 等字段行 -> p.field，⚠ 行保持原文，引用块 -> blockquote。"""
    text = RE_COMMENT.sub("", text)
    lines = text.replace("\r\n", "\n").split("\n")
    out = []
    i = 0
    n = len(lines)
    while i < n:
        ln = lines[i]
        s = ln.rstrip()
        if not s.strip():
            i += 1
            continue
        m = RE_H4.match(s)
        if m:
            out.append("<h4>%s</h4>" % inline(m.group(1)))
            i += 1
            continue
        m = RE_H3.match(s)
        if m:
            out.append("<h3>%s</h3>" % inline(m.group(1)))
            i += 1
            continue
        m = RE_H2.match(s)
        if m:
            out.append("<h2>%s</h2>" % inline(m.group(1)))
            i += 1
            continue
        if s.startswith("# "):
            out.append("<h2>%s</h2>" % inline(s[2:].strip()))
            i += 1
            continue
        m = RE_FIELD.match(s)
        if m:
            label, body = m.group(1), m.group(2)
            if body.strip():
                out.append('<p class="field"><b>%s</b>：%s</p>' % (label, inline(body)))
            else:
                out.append('<p class="field"><b>%s</b>：</p>' % label)
            i += 1
            continue
        if RE_WARN.match(s):
            out.append('<p class="warn">%s</p>' % inline(s.strip()))
            i += 1
            continue
        if s.lstrip().startswith("|"):
            block = []
            while i < n and lines[i].lstrip().startswith("|"):
                if RE_TABLE_SEP.match(lines[i].strip()) and len(block) >= 1:
                    i += 1
                    continue
                block.append(lines[i])
                i += 1
            head = split_row(block[0]) if block else []
            add_col = bool(index_board and head == ["小节", "考点"])
            out.append(render_table(block, pages=pages, add_page_col=add_col))
            continue
        m = RE_QUOTE.match(s)
        if m:
            buf = []
            while i < n:
                qm = RE_QUOTE.match(lines[i].rstrip())
                if not qm:
                    break
                buf.append(qm.group(1).strip())
                i += 1
            inner = "<br>".join(inline(x) for x in buf if x)
            out.append("<blockquote><p>%s</p></blockquote>" % inner)
            continue
        if RE_HR.match(s.strip()):
            out.append("<hr>")
            i += 1
            continue
        m = RE_UL.match(s.strip())
        if m:
            items = []
            while i < n:
                um = RE_UL.match(lines[i].strip())
                if not um:
                    break
                items.append("<li>%s</li>" % inline(um.group(1).strip()))
                i += 1
            out.append("<ul>%s</ul>" % "".join(items))
            continue
        m = RE_OL.match(s.strip())
        if m:
            items = []
            while i < n:
                om = RE_OL.match(lines[i].strip())
                if not om:
                    break
                items.append("<li>%s</li>" % inline(om.group(2).strip()))
                i += 1
            out.append("<ol>%s</ol>" % "".join(items))
            continue
        body = s.strip()
        if index_board:
            body = add_prose_pages(body, pages or {})
        out.append("<p>%s</p>" % inline(body))
        i += 1
    return "\n".join(out)


def board_title(md_text, fallback):
    for ln in md_text.split("\n"):
        m = RE_H2.match(ln.strip())
        if m:
            return RE_STARS.sub("", m.group(1)).strip()
    return fallback


def board_headings(md_text):
    """按顺序返回该板块的 ### 标题（去星级），供页码定位。"""
    heads = []
    for ln in md_text.split("\n"):
        s = ln.strip()
        if s.startswith("####"):
            continue
        m = RE_H3.match(s)
        if m:
            heads.append(RE_STARS.sub("", m.group(1)).strip())
    return heads


def load_boards():
    loaded, missing = [], []
    for fn, abbr, title in BOARDS:
        p = os.path.join(DIR, fn)
        if not os.path.isfile(p):
            missing.append(fn)
            sys.stderr.write("[skip] %s 不存在，跳过\n" % fn)
            continue
        with open(p, encoding="utf-8") as f:
            md = f.read()
        if not md.strip():
            missing.append(fn)
            sys.stderr.write("[skip] %s 为空，跳过\n" % fn)
            continue
        loaded.append({
            "file": fn, "abbr": abbr, "title": board_title(md, title),
            "md": md, "heads": board_headings(md),
            "index": fn.startswith("10") or fn.startswith("00"),  # 首页目录也要回填页码
        })
    return loaded, missing


def assemble(boards, pages, meta):
    chunks = []
    for b in boards:
        chunks.append(convert_md(b["md"], b["abbr"], pages=pages, index_board=b["index"]))
    html_doc = """<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8">
<title>%s</title>
<style>%s</style></head>
<body>
%s
</body></html>
""" % (escape(meta["title"]), CSS, "\n".join(chunks))
    return html_doc


# ---------------------------------------------------------------- chrome

def find_chrome():
    for p in CHROME_CANDIDATES:
        if os.path.isfile(p):
            return p
    return shutil.which("google-chrome") or shutil.which("chromium")


def print_pdf(html_path, pdf_path):
    chrome = find_chrome()
    if not chrome:
        raise RuntimeError("找不到 Chrome / Chromium，无法导出 PDF")
    profile = tempfile.mkdtemp(prefix="build-pdf-chrome-")
    cmd = [
        chrome, "--headless=new", "--disable-gpu", "--no-sandbox", "--no-first-run",
        "--disable-extensions", "--disable-crash-reporter", "--disable-sync",
        "--user-data-dir=" + profile,
        "--no-pdf-header-footer",
        "--virtual-time-budget=8000",
        "--print-to-pdf=" + pdf_path,
        "file://" + os.path.abspath(html_path),
    ]
    r = subprocess.run(cmd, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    shutil.rmtree(profile, ignore_errors=True)
    err = (r.stderr or b"").decode("utf-8", "replace")
    if not os.path.isfile(pdf_path) or os.path.getsize(pdf_path) < 1024:
        raise RuntimeError("Chrome 导出失败：\n" + err[-2000:])
    return err


# ---------------------------------------------------------------- swift helper

SWIFT_SRC = r'''
import Foundation
import PDFKit
import CoreGraphics
import CoreText

func fail(_ m: String) -> Never {
    FileHandle.standardError.write((m + "\n").data(using: .utf8)!)
    exit(1)
}

let args = CommandLine.arguments
let cmd = args.count > 1 ? args[1] : ""

func fontName(_ t: String) -> String {
    for u in t.unicodeScalars where u.value > 0x2E80 { return "Songti SC" }
    return "Times New Roman"
}

func draw(_ text: String, x: CGFloat, y: CGFloat, size: CGFloat, ctx: CGContext) {
    if text.isEmpty { return }
    let font = CTFontCreateWithName(fontName(text) as CFString, size, nil)
    let attr = NSAttributedString(string: text, attributes: [
        NSAttributedString.Key(kCTFontAttributeName as String): font,
        NSAttributedString.Key(kCTForegroundColorAttributeName as String): CGColor(gray: 0.25, alpha: 1.0),
    ])
    let line = CTLineCreateWithAttributedString(attr)
    ctx.textPosition = CGPoint(x: x, y: y)
    CTLineDraw(line, ctx)
}

func textWidth(_ text: String, size: CGFloat) -> CGFloat {
    let font = CTFontCreateWithName(fontName(text) as CFString, size, nil)
    let attr = NSAttributedString(string: text, attributes: [NSAttributedString.Key(kCTFontAttributeName as String): font])
    return CGFloat(CTLineGetTypographicBounds(CTLineCreateWithAttributedString(attr), nil, nil, nil))
}

if cmd == "extract" {
    guard args.count > 2, let doc = PDFDocument(url: URL(fileURLWithPath: args[2])) else { fail("open failed") }
    var pages: [[String: Any]] = []
    for i in 0..<doc.pageCount {
        let page = doc.page(at: i)
        let s = page?.string ?? ""
        var w: CGFloat = 0
        var h: CGFloat = 0
        if let b = page?.bounds(for: .mediaBox) { w = b.width; h = b.height }
        pages.append(["n": i + 1, "chars": s.count, "w": Double(w), "h": Double(h), "text": s])
    }
    let obj: [String: Any] = ["count": doc.pageCount, "pages": pages]
    let data = try JSONSerialization.data(withJSONObject: obj)
    FileHandle.standardOutput.write(data)
} else if cmd == "stamp" {
    guard args.count > 4 else { fail("usage: stamp in.pdf out.pdf labels.json") }
    let inPath = args[2], outPath = args[3], labelsPath = args[4]
    guard let doc = PDFDocument(url: URL(fileURLWithPath: inPath)) else { fail("open failed") }
    let raw = try Data(contentsOf: URL(fileURLWithPath: labelsPath))
    let obj = try JSONSerialization.jsonObject(with: raw) as? [String: Any] ?? [:]
    let labels = obj["pages"] as? [[String: Any]] ?? []
    var first = CGRect(x: 0, y: 0, width: 595.276, height: 841.89)
    if let p0 = doc.page(at: 0) { first = p0.bounds(for: .mediaBox) }
    guard let ctx = CGContext(URL(fileURLWithPath: outPath) as CFURL, mediaBox: &first, nil) else { fail("ctx failed") }
    let size: CGFloat = 7.5
    for i in 0..<doc.pageCount {
        guard let page = doc.page(at: i) else { continue }
        var box = page.bounds(for: .mediaBox)
        ctx.beginPage(mediaBox: &box)
        page.draw(with: .mediaBox, to: ctx)
        let lab = i < labels.count ? labels[i] : [:]
        let center = lab["center"] as? String ?? ""
        let right = lab["right"] as? String ?? ""
        let cy = CGFloat(16.0)
        if !center.isEmpty {
            let w = textWidth(center, size: size)
            draw(center, x: (box.width - w) / 2, y: cy, size: size, ctx: ctx)
        }
        if !right.isEmpty {
            let w = textWidth(right, size: size)
            draw(right, x: box.width - 34.0 - w, y: cy, size: size, ctx: ctx)
        }
        ctx.endPage()
    }
    ctx.closePDF()
} else {
    fail("usage: pdfkit extract <pdf> | stamp <in> <out> <labels.json>")
}
'''


def swift_helper():
    root = os.path.join(tempfile.gettempdir(), "build-pdf-swift")
    os.makedirs(root, exist_ok=True)
    h = hashlib.sha1(SWIFT_SRC.encode("utf-8")).hexdigest()[:12]
    src = os.path.join(root, "pdfkit_%s.swift" % h)
    binp = os.path.join(root, "pdfkit_%s" % h)
    if not os.path.isfile(binp):
        with open(src, "w", encoding="utf-8") as f:
            f.write(SWIFT_SRC)
        r = subprocess.run(["/usr/bin/swiftc", "-O", src, "-o", binp],
                           stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        if r.returncode != 0:
            raise RuntimeError("swiftc 编译失败：\n" + r.stderr.decode("utf-8", "replace")[-2000:])
    return binp


def extract_pages(helper, pdf_path):
    r = subprocess.run([helper, "extract", pdf_path], stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise RuntimeError("PDFKit 抽文本失败：" + r.stderr.decode("utf-8", "replace")[-1000:])
    return json.loads(r.stdout.decode("utf-8"))


def stamp(helper, pdf_in, pdf_out, labels):
    tmp = os.path.join(tempfile.gettempdir(), "build-pdf-labels.json")
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump({"pages": labels}, f, ensure_ascii=False)
    r = subprocess.run([helper, "stamp", pdf_in, pdf_out, tmp],
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    if r.returncode != 0:
        raise RuntimeError("页脚压印失败：" + r.stderr.decode("utf-8", "replace")[-1000:])


# ---------------------------------------------------------------- 页码

def norm(s):
    s = unicodedata.normalize("NFKC", s)
    return re.sub(r"\s+", "", s)


def locate(pages_norm, needle):
    key = norm(needle)
    if not key:
        return None
    for idx, txt in enumerate(pages_norm):
        if key in txt:
            return idx + 1
    cut = key[:12]
    if cut and cut != key:
        for idx, txt in enumerate(pages_norm):
            if cut in txt:
                return idx + 1
    return None


def build_id_map(boards):
    """§N.k / 附录A.k -> 标题文本，用于目录回填。"""
    idmap = {}
    for b in boards:
        for k, h in enumerate(b["heads"], 1):
            idmap["%s.%d" % (b["abbr"], k)] = h
    return idmap


def resolve_pages(extracted, boards):
    pages_norm = [norm(p["text"]) for p in extracted["pages"]]
    # 首页的目录条写成「§1.1｜考点名」，与正文标题「1.1 考点名」不同串，
    # 所以用正文首个考点定位正文起始页，之前的页一律视作首页/目录页。
    body_start = 0
    for b in boards:
        if b["heads"]:
            probe = norm(b["heads"][0])
            for i, t in enumerate(pages_norm):
                if probe in t:
                    body_start = i
                    break
            break
    idx_map = list(range(body_start, len(pages_norm)))
    idmap = build_id_map(boards)
    resolved, missing = {}, []
    for key, title in idmap.items():
        pg = locate([pages_norm[i] for i in idx_map], title)
        if pg is None:
            missing.append(key)
        else:
            resolved[key] = pg
    return resolved, missing, pages_norm


def page_labels(extracted, boards):
    """每页页脚：中 — N —，右端当前板块缩写。"""
    pages_norm = [norm(p["text"]) for p in extracted["pages"]]
    # 用板块首个考点名推进页码标签：板块名也会出现在首页目录里，会把标签拉错
    titles = [(b["abbr"], norm(b["heads"][0]) if b["heads"] else norm(b["title"])) for b in boards]
    # 首页/目录页不参与板块推进，否则目录里出现的板块名会把页脚一路拉到最后一节
    body_start = 0
    for b in boards:
        if b.get("heads"):
            probe = norm(b["heads"][0])
            for i, t in enumerate(pages_norm):
                if probe in t:
                    body_start = i
                    break
            break
    labels = []
    ptr = 0  # 板块按文档顺序出现，只向前推进，避免目录里重复的板块名把页脚拉回去
    for idx, txt in enumerate(pages_norm):
        if idx < body_start:
            labels.append({"center": "— %d —" % (idx + 1), "right": "目录"})
            continue
        while ptr + 1 < len(titles) and titles[ptr + 1][1] and titles[ptr + 1][1] in txt:
            ptr += 1
        labels.append({"center": "— %d —" % (idx + 1), "right": titles[ptr][0] if titles else ""})
    return labels


def write_md_pages(pages):
    """把 ·pN 写回 10-索引.md 的目录行（先备份 .bak）。"""
    idx_path = os.path.join(DIR, "10-索引.md")
    if not os.path.isfile(idx_path) or not pages:
        return None
    with open(idx_path, encoding="utf-8") as f:
        src = f.read()
    lines = src.split("\n")
    changed = 0
    for i, ln in enumerate(lines):
        st = ln.strip()
        if st.startswith("§") or st.startswith("附A."):
            new = add_prose_pages(ln, pages)
            if new != ln:
                lines[i] = new
                changed += 1
    if not changed:
        return None
    back = idx_path + ".bak"
    shutil.copy2(idx_path, back)
    with open(idx_path, "w", encoding="utf-8") as f:
        f.write("\n".join(lines))
    return {"backup": back, "lines": changed}


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=None, help="输出基名；给 test-build 则生成 test-build.html/.pdf")
    ap.add_argument("--html", default=None)
    ap.add_argument("--pdf", default=None)
    ap.add_argument("--write-md-pages", action="store_true",
                    help="把页码写回 07-目录与索引.md（默认关闭：不改任何 .md 稿）")
    ap.add_argument("--keep-intermediate", action="store_true")
    args = ap.parse_args()

    base = args.out or "国际人权法-开卷手册"
    html_name = args.html or (base + ".html")
    pdf_name = args.pdf or (base + ".pdf")
    html_path = os.path.join(DIR, html_name)
    pdf_path = os.path.join(DIR, pdf_name)

    boards, missing = load_boards()
    if not boards:
        sys.stderr.write("没有可读的板块稿，退出\n")
        return 2

    helper = swift_helper()
    meta = {"title": "《国际人权法》开卷考试要点手册"}
    scratch = tempfile.mkdtemp(prefix="build-pdf-")
    tmp_html = os.path.join(scratch, "pass1.html")
    tmp_pdf = os.path.join(scratch, "pass1.pdf")

    # ---- pass 1：无页码导出，抽文本定位每个考点首现页
    with open(tmp_html, "w", encoding="utf-8") as f:
        f.write(assemble(boards, {}, meta))
    print_pdf(tmp_html, tmp_pdf)
    ext1 = extract_pages(helper, tmp_pdf)
    pages1, miss1, _ = resolve_pages(ext1, boards)

    # ---- pass 2：页码回填目录后重排
    with open(html_path, "w", encoding="utf-8") as f:
        f.write(assemble(boards, pages1, meta))
    print_pdf(html_path, tmp_pdf)
    ext2 = extract_pages(helper, tmp_pdf)
    pages2, miss2, _ = resolve_pages(ext2, boards)

    drift = {k: [pages1.get(k), pages2.get(k)] for k in set(pages1) | set(pages2)
             if pages1.get(k) != pages2.get(k)}
    # 目录加了页列导致换页时，用第二遍结果再排一轮，最多两轮
    if drift:
        for _ in range(2):
            pages1 = dict(pages2)
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(assemble(boards, pages1, meta))
            print_pdf(html_path, tmp_pdf)
            ext2 = extract_pages(helper, tmp_pdf)
            pages2, miss2, _ = resolve_pages(ext2, boards)
            drift = {k: [pages1.get(k), pages2.get(k)] for k in set(pages1) | set(pages2)
                     if pages1.get(k) != pages2.get(k)}
            if not drift:
                break

    # ---- 页脚压印：中 — N —，右端板块缩写
    labels = page_labels(ext2, boards)
    stamp(helper, tmp_pdf, pdf_path, labels)

    # ---- 回执
    per_page = []
    for i, p in enumerate(ext2["pages"]):
        txt = p["text"]
        per_page.append({"page": i + 1, "chars": len(norm(txt)), "raw": len(txt),
                         "section": labels[i]["right"], "w": p.get("w"), "h": p.get("h")})
    receipt = {
        "toolchain": {
            "chrome": find_chrome(),
            "pdf_text": "Swift PDFKit (embedded %s)" % os.path.basename(helper),
            "python": sys.version.split()[0],
        },
        "boards": [{"file": b["file"], "h3": len(b["heads"]), "chars": len(b["md"])} for b in boards],
        "missing": missing,
        "html": html_path,
        "pdf": pdf_path,
        "pages": ext2["count"],
        "per_page_chars": per_page,
        "toc_pages": pages2,
        "toc_missing": miss2,
        "pass_drift": drift,
        "page_fill_consistent": (not drift) and (not miss2),
    }
    print(json.dumps(receipt, ensure_ascii=False, indent=1))

    if args.write_md_pages:
        info = write_md_pages(pages2)
        if info:
            receipt["md_writeback"] = info
            sys.stderr.write("已写回页码：%d 行，备份 %s\n" % (info["lines"], info["backup"]))
        else:
            receipt["md_writeback"] = None
            sys.stderr.write("07 无目录行或没有可写页码\n")
        print(json.dumps({"md_writeback": receipt["md_writeback"]}, ensure_ascii=False))

    if not args.keep_intermediate:
        shutil.rmtree(scratch, ignore_errors=True)
    return 0


if __name__ == "__main__":
    sys.exit(main())