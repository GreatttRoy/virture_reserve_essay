本文件夹包含论文图片.ipynb的全部23幅图片：正文图2—图22共21幅，补充图2幅。
每幅提供矢量PDF和600 dpi PNG，依据笔记本绘图代码及已保存数据重新生成，未重新运行仿真。
LaTeX优先使用PDF，坐标、曲线与文字保持矢量；热力图数据层可含栅格，按600 dpi导出。
figure_manifest.csv/json记录图号、标题、笔记本单元格、像素及原路径。
include_figures.tex为插图示例，路径以项目根目录为编译目录，caption需要替换为正文图注。
图号沿用本笔记本。figure_01.png为用户手工新增图，始终保留，不覆盖、不删除；导出时不清空目录。
重新导出：/opt/anaconda3/bin/python scripts/export_paper_figures_hd.py

自动同步：运行论文图片.ipynb初始化单元格后，运行任一绘图单元格即可同步该图；修改后运行全部单元格可更新全部图片。
