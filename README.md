# 开卷考试要点手册 · 总仓库

两门法学课的考场开卷手册放在同一个仓库里：`arbitration/` 一本《国际商事仲裁》，`human-rights/` 一本《国际人权法》——都是 20 页 A4 双栏 8.5pt，每个考点按「要件 → 条文 → 易错（▲）→ 可抄句式 → 案例」排列，打印出来带进考场就能翻。

仓库地址：<https://github.com/rebornto/law-exam-handbooks>

## 两本手册

| 两门课 | 页数 | 考点数 | 易错条数 | PDF 直链 | 原仓库 |
| --- | ---: | ---: | ---: | --- | --- |
| 《国际商事仲裁》<br>`arbitration/` | 20 | 127 | 422 | [arbitration/out/国际商事仲裁-开卷手册.pdf](https://github.com/rebornto/law-exam-handbooks/raw/main/arbitration/out/国际商事仲裁-开卷手册.pdf) | [rebornto/icc-arbitration-handbook](https://github.com/rebornto/icc-arbitration-handbook) |
| 《国际人权法》<br>`human-rights/` | 20 | 165 | 272 | [human-rights/out/国际人权法-开卷手册.pdf](https://github.com/rebornto/law-exam-handbooks/raw/main/human-rights/out/国际人权法-开卷手册.pdf) | [rebornto/human-rights-handbook](https://github.com/rebornto/human-rights-handbook) |

- `arbitration/`：127 个考点、422 条 ▲ 易错，另有 78 条条号索引（2025 年《仲裁法》条文序号 → 本册小节）与 58 条五星考点。
- `human-rights/`：165 个考点、272 条 ▲ 易错，另有 89 条公约条款索引（条约＋条号 → 本册小节）与 47 条五星考点。

两份手册的版面与结构同构：第 1 页＝封面＋考场 30 秒定位表＋板块索引＋带真实页码的详细目录；每个考点固定五字段「要件 → 条文 → 易错（▲）→ 可抄句式 → 案例」；最后两页是索引，书末附版权与项目信息。各自的章节、页码表与许可细节见 [arbitration/README.md](arbitration/README.md) 与 [human-rights/README.md](human-rights/README.md)。

## GitHub 的文件夹是怎么回事

- **一个仓库就是一层文件夹。** GitHub 的每个仓库（repository）有自己的根目录，根目录里可以再建任意层级的子文件夹；本仓库的根目录下就放着 `arbitration/` 和 `human-rights/` 两个。
- **仓库之间不能用文件夹归组。** 网页上的仓库列表是平的，没有「新建文件夹、把仓库拖进去」这回事；一个仓库不能成为另一个仓库的子文件夹。想在列表里归类，只有 Pin（置顶）或 Organization／Team 这类按账号分组，不是目录层级。
- **所以有了这个总仓库。** 把两本手册各自的原仓库（README、LICENSE、`out/`、`scripts/`）整份搬进同一个仓库的两个子文件夹：克隆一次就拿到两本，原来的两个仓库地址也照旧可单独访问（两仓库已转为只读归档，仅保留历史与旧链接，后续维护只在本合辑进行）。

```bash
git clone https://github.com/rebornto/law-exam-handbooks.git
```

## 目录结构

```text
law-exam-handbooks/
├── README.md                      本文件（总仓库说明）
├── LICENSE                        总仓库许可全文（覆盖两册）
├── arbitration/                   手册一：《国际商事仲裁》
│   ├── README.md                  说明、页码表、用法、许可摘要
│   ├── LICENSE                    许可全文
│   ├── out/                       成品与源稿：PDF、HTML、00-首页与目录.md … 08-补印速查.md
│   └── scripts/
│       ├── gen-front.py           第 1 页：封面、考场 30 秒定位表、带页码详细目录
│       ├── build-index.py         末两页：条号索引、易错密度、五星考点
│       └── build-pdf.py           Chrome headless 排版 + Swift/PDFKit 两遍回填页码
└── human-rights/                  手册二：《国际人权法》
    ├── README.md                  说明、页码表、用法、许可摘要
    ├── LICENSE                    许可全文
    ├── out/                       成品与源稿：PDF、HTML、00-首页与目录.md … 10-索引.md
    └── scripts/
        ├── gen-front.py           第 1 页：封面、考场定位表、带页码目录
        ├── build-index.py         索引 A 公约条款索引、B 易错密度、C 五星考点
        └── build-pdf.py           排版 → 回填页码 → 输出 out/*.pdf
```

## 怎么打印

两本都是按 A4 纵向双栏 8.5pt 固定分页排的，打印设置错一项，目录页码就对不上：

| 设置项 | 选什么 | 为什么 |
| --- | --- | --- |
| 纸张 | A4 | 版面按 A4 排；换成 Letter 会整体缩放，分页随之变化 |
| 方向 | 纵向 | 双栏是竖向两栏 |
| 缩放 | 100%／「实际大小」 | 不要选「适应页面」「适合可打印区域」「缩小超大页面」；任何自动缩放都会重新分页，第 1 页目录标的页码就和正文对不上 |
| 双面 | 双面打印，沿长边翻转 | 20 页＝10 张纸正反两面 |

1. 打开上表的 PDF 直链，或本地 `arbitration/out/国际商事仲裁-开卷手册.pdf`、`human-rights/out/国际人权法-开卷手册.pdf`。
2. 打印对话框里选纸张 A4、纵向、双面（沿长边翻转）、缩放 100%／实际大小。macOS「预览」里对应的是「实际大小」（不选「缩放以适合」）；Chrome 打印对话框里缩放选「自定义 100%」，并勾选「双面打印」。
3. 打出第一张先核对：按第 1 页详细目录里任一条目的页码翻过去，正文页脚应当就在那一页，对上了再打余下的。

## 怎么用（两本同构，三步）

1. **定位表。** 拿到题先翻第 1 页的「考场 30 秒定位表」，按题干的长相找板块，不按知识体系找。`arbitration/` 按「有没有仲裁协议 → 协议效力够不够 → 程序走没走对 → 裁决能否撤销或不予执行」分流；`human-rights/` 按「题型 → 章节」把题干归进 §1–§8。
2. **目录页码。** 按第 1 页详细目录给的页码直接翻。页码由 `build-pdf.py` 第二遍排版回填，与 PDF 页脚的真实页码一致，不是估的。五星考点（`arbitration/` 58 条、`human-rights/` 47 条）考频最高，时间不够先扫它们，完整清单在索引 C。
3. **抄句式。** 每个考点固定五字段：要件先搭骨架，条文跟上填依据，▲ 易错对照自查别写反，「可抄句式」把案例事实填进括号直接落笔，案例补一句事实与结论。条号记不清就翻末两页索引反查：`arbitration/` 的 78 条条号索引、`human-rights/` 的 89 条公约条款索引；索引 B 是易错密度（▲ 越多越该先看）。

## 重新构建

两个子项目各自独立构建，命令相同，在对应子文件夹里执行一行（顺序不能换）：

```bash
# 在 arbitration/ 或 human-rights/ 目录内
python3 scripts/gen-front.py && python3 scripts/build-index.py && python3 scripts/build-pdf.py
```

依赖：macOS、Google Chrome（headless 排版）、`swift`（PDFKit 两遍回填页码）、`python3`（只用标准库，无需 `pip install`）。产物写回各自的 `out/`：PDF 成品与回填过页码的 Markdown 源稿。

## 许可摘要

总仓库根目录的 [LICENSE](LICENSE) 是覆盖两册的许可全文，两个子文件夹也各带一份同构的许可（[arbitration/LICENSE](arbitration/LICENSE)、[human-rights/LICENSE](human-rights/LICENSE)）；三份条款一致：*Non-Commercial, No Unauthorized Distribution License 1.0*（非商业、禁止未授权分发许可 1.0），属于源码公开（source-available）许可，不是 MIT／Apache-2.0 这类开源许可。要点：

| | |
| --- | --- |
| 允许 | 个人学习、复习备考、打印自用 |
| 禁止 | 商业使用（售卖、付费资料包、培训讲义、付费社群、引流变现等） |
| 禁止 | 未经作者书面许可的分发、转载、镜像、再发布、摘编后分发 |
| 唯一例外 | 保留完整署名与许可全文、非商业、未改动的整册转载（LICENSE 第二条 2.4 项） |
| 引用 | 注明作品名称、作者与仓库地址：[rebornto/law-exam-handbooks](https://github.com/rebornto/law-exam-handbooks)；只引单册时用原仓库 [icc-arbitration-handbook](https://github.com/rebornto/icc-arbitration-handbook) ／ [human-rights-handbook](https://github.com/rebornto/human-rights-handbook) |

完整条款以各自 LICENSE 为准，上表只是便于阅读的摘要。

## 联系方式

| | |
| --- | --- |
| GitHub | [rebornto](https://github.com/rebornto) |
| 昵称 | 哪里连梦路 |
| QQ | QQ 1591807286 |
| 邮箱 | [1591807286@qq.com](mailto:1591807286@qq.com) |
