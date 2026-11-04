# 1104论文翻译与排版工作记录

## 当前状态

处理计划和 translate-journal 术语门禁已通过。摘要及第1—4章获用户确认；第5、6章已同时翻译并排版，等待审阅。`../manuscript_ch05_06_review.pdf` 为55页累计稿，含全文93个公式、12张正文表、22张图片和40条参考文献。分章逐句对照、校核报告与原稿疑点已生成。

首批为原稿已有摘要及第1章。题名和6项关键词已按用户随后提供的英文填入，来源记录见 `frontmatter.json`；关键词中的 joint pricing 保留用户原文，正文仍按已确认术语使用 joint bidding。此后逐章提交，每章经用户确认后继续。

## 文件

- `翻译对应表.md`：已确认的完整术语、承接词与归并决策；原门禁2审阅稿保存在 `review/gate2_submitted/`。
- `terminology_approval.json`：用户本轮修改及Q1—Q11的逐项决策。
- `terminology.json`、`connectors.json`：可检索的译法、全部原文命中位置及本地英文用例证据。
- `source/中文原文索引.md`：原文段落和表格单元格的稳定定位。
- `source/paragraphs.json`、`source/tables.json`：原文、样式、章节、单元格结构。
- `source/document.xml`、`source/math_objects.json`：原始 Word 内容及366个数学对象的 OMML，供保真转换。
- `alignment/sentences.json`：全文逐句对照记录；首批59个单元已获确认，第二章32个非空单元（29个文字单元＋3个标题）已翻译，另保留1个纯空白记录；第三章123个单元已翻译（71个文字单元、12个标题、2个表题、38个单元格），第四章43个单元已翻译（39个文字单元和4个标题），第五、六章共433个单元已翻译并等待审阅。
- `alignment/摘要与第1章逐句对照.md`：本批全部中英对照。
- `review/摘要与第1章校核报告.md`：本批完整性、术语、引用及5页PDF视觉校核结果。
- `alignment/第2章逐句对照.md`、`review/第2章校核报告.md`：第二章文字、23个公式及当前附录的对照与校核。
- `source/chapter_02_math_map.json`：115个数学对象的原始转换、目标LaTeX、排版变更说明和OMML哈希。
- `../appendices/nomenclature.tex`、`../appendices/registry.json`：159个符号条目，以及56组已明确数值的登记与排版；式(23)后原有疑似错误的q条目已按用户指示移除。
- `review/待确认问题.md`：术语以外的原稿问题，不自动修正。
- `source/figure_assets.json`：图片副本的初始路径和哈希；术语修订后的导出路径和哈希见 `source/english_figure_exports.json`。
- `review/自校核0至4.md`：当前阶段校核结果与指标。

段落编号 `P0001` 起，与指定 Word 的393个正文段落顺序一致，空段也保留。表格编号 `T01` 起，单元格定位例如 `T01-R02C03-P01`。句子编号如 `P0005-S01`；以中文句号、问号、叹号断句，分号不拆句，数学对象用稳定占位符保留。数学对象编号 `M0001` 起，可回查 OMML。原文索引未进行术语归并。

## 后续生成文件

- `../manuscript.tex`：以 Definitions/mdpi 为类的 Energies 英文主文件，保留模板示例 `template.tex`。
- `../sections/`：逐章译文；一次只推进获授权的批次。
- `../appendices/`：文末符号和参数表；按三大类、四小类组织，符号重用按章节分别定义。
- `alignment/`：每批可直接审阅的逐句中英对照。
- `review/`：逐章完整性、术语、数值、引用及版式校核。

模板已包含三线表及 tabularx 支持。原稿12张正文表已全部重建；当前附录包含A1—A24符号表和B1—B10参数值表，均为可编辑三线表。

## 可复现准备

在项目根目录执行：

```sh
python 1104MDPI_template_ACS/translation/tools/prepare_source.py
python 1104MDPI_template_ACS/translation/tools/build_terminology.py
```

准备脚本验证保护文件哈希，不覆盖已修订的图片；已有英文或非初始状态的逐句记录不会被清空。术语构建脚本不修改正文或对照记录；正式批准后修改术语必须经过版本复核。

首批构建命令保留供历史复现；获确认后不再运行该脚本覆盖当前引用库或登记表。重建当前第五、六章、编译及核对（早期批次构建脚本仅供历史复现，不覆盖当前稿）：

```sh
python 1104MDPI_template_ACS/translation/tools/build_batch_05_06.py
cd 1104MDPI_template_ACS
latexmk -pdf -silent -interaction=nonstopmode -halt-on-error -outdir=build manuscript.tex
cd ..
python 1104MDPI_template_ACS/translation/tools/audit_batch_05_06.py
```

编译输出位于 `build/manuscript.pdf`；根目录 `manuscript.pdf` 是已校验的审阅副本。修改译文后须重新编译、执行核对并渲染全部页面检查，才更新审阅副本。PDF文本检查使用当前环境已有的PyMuPDF；LaTeX工程本身只依赖模板、章节文件及引用库。

仅把本地文献的英文字符串命中视为英文用例，未据此声称已核验双语映射。引用库及旧稿仅作为术语辅助资料，不作为待翻译正文，不直接沿用旧稿的引用编号。

第三章交付：`alignment/第3章逐句对照.md`、`review/第3章校核报告.md`、`source/chapter_03_math_map.json`。s 已按用户确认使用 data volume per task，GB/task。新审阅PDF逐页验证为A4竖版、旋转值0，使用新文件名便于避开阅读器旧缓存。

第四章交付：`alignment/第4章逐句对照.md`、`review/第4章校核报告.md`、`source/chapter_04_math_map.json`。本章含公式(46)—(88)，没有正文图表。原稿符号疑点按原式保留，详见校核报告。

第四章用户后续修订见 `review/第4章修订记录.md`；原Word和手工修改前快照均保留。

第五、六章：`alignment/第5章逐句对照.md`、`alignment/第6章逐句对照.md`；分章报告及原稿疑点位于 `review/`，全文汇总为 `review/全文校对报告_待审阅.md`。当前重建脚本为 `tools/build_batch_05_06.py`，编译后执行 `tools/audit_batch_05_06.py`。早期批次脚本仅供历史复现。
