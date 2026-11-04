本文件夹包含论文图片.ipynb的全部23幅图片：正文图2—图22共21幅，补充图2幅。
每幅提供矢量PDF和600 dpi PNG，依据笔记本绘图代码及已保存数据重新生成，未重新运行仿真。
LaTeX优先使用PDF，坐标、曲线与文字保持矢量；热力图数据层可含栅格，按600 dpi导出。
figure_manifest.csv/json记录图号、标题、笔记本单元格、像素及原路径。
include_figures.tex为插图示例，路径以项目根目录为编译目录，caption需要替换为正文图注。
图1以本目录的最新 figure_01.png 为源图，7 cm 方形版另存于 edited/figure_01_topology.png。
重新导出：/opt/anaconda3/bin/python scripts/export_paper_figures_hd.py
