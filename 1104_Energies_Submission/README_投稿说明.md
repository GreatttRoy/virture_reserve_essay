# 投稿文件说明

- `manuscript.tex`：主文件；正文分别位于 `sections/`，附录位于 `appendices/`。
- `manuscript.pdf`：从本文件夹重新编译生成的稿件。
- `references.bib` 和 `manuscript.bbl`：参考文献数据库及生成的参考文献列表。
- `figures/`：正文实际引用的 27 个图文件；`Definitions/`：MDPI 模板文件。

在本文件夹下使用 `latexmk -pdf manuscript.tex` 编译。需要安装支持 MDPI 模板依赖的 LaTeX 发行版和 BibTeX。

投稿前请核对作者、单位、通讯邮箱、正文和图表，并按期刊及投稿系统要求补充或确认作者贡献、资金、数据可用性和利益冲突等声明。现有源稿未包含这些声明；本次整理未自行编造。稿件英文内容仍需作者最终审阅。
