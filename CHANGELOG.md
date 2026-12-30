# 更新日志

本仓库是两部开卷考试要点手册的合辑，记录版本历史与维护约定。

## 仓库结构

- `arbitration/` — 《国际商事仲裁》及其 `out/`、`scripts/` 与 PDF 产物
- `human-rights/` — 《国际人权法》及其 `out/`、`scripts/` 与 PDF 产物
- `LICENSE` — 根许可覆盖两部作品，子文件夹内另有同名许可副本

## v1.0 — 2026-12-30

- 合辑建立：把两本开卷考试要点手册放进两个子文件夹
  - `arbitration/` — 《国际商事仲裁》20 页、127 考点、422 条易错、78 条条号索引、58 条五星考点
  - `human-rights/` — 《国际人权法》20 页、165 考点、272 条易错、89 条公约条款索引、47 条五星考点
- 根 LICENSE 覆盖两部作品（非商业使用；禁止未授权分发；唯一例外为保留完整署名与许可全文的非商业未改动整册转载）
- Release v1.0 附两份 PDF：arbitration-handbook-v1.0.pdf、human-rights-handbook-v1.0.pdf
- 两个单仓库 icc-arbitration-handbook 与 human-rights-handbook 转为**只读归档**，仅保留历史与旧链接；此后维护只在本合辑进行

## 维护约定

- 改版流程：改子文件夹内的 out/*.md → 跑 scripts/gen-front.py、build-index.py、build-pdf.py → 提交 → 在本文件追加一条版本记录 → 发 Release（附件用英文文件名，避免 GitHub 对中文附件名的处理问题）
- 版本号：内容有实质改动升 minor（v1.1），仅修排版/错字升 patch（v1.0.1）
- 两份 PDF 的第 1 页与最后一页都带项目地址、作者、联系方式与许可摘要，改版时不要删
