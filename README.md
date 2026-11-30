# 基于数据中心可空间转移负荷的虚拟备用服务设计

本仓库收录论文 *Design of Virtual Reserve Services Based on Spatially Transferable Loads in Data Centers* 的稿件、仿真代码、算例数据及实验记录。研究利用数据中心之间的任务迁移提供电力系统虚拟备用，并分析通信带宽、任务截止时间及电网约束对备用供给的影响。

## 仓库结构

| 路径 | 内容 |
| --- | --- |
| [论文稿件](Design_of_Virtual_Reserve_Services_Based_on_Spatially_Transferable_Loads_in_Data_Centers/template.tex) | LaTeX 主文件。图表和参考文献位于同一目录。 |
| [code_ch6/](code_ch6/) | 第六章实验，包括数据准备、任务队列、通信、机组组合、鲁棒网络约束和联合优化。 |
| [code/](code/) 和 [code_en/](code_en/) | 早期仿真代码和场景脚本。 |
| [data/](data/) | 算例数据。 |
| [outputs/](outputs/) | 实验协议、诊断记录和结果。 |

## 运行第六章实验

如需完整下载仓库中的大文件，请先安装 Git LFS，再克隆仓库：

```sh
git lfs install
git clone https://github.com/GreatttRoy/virture_reserve_essay.git
cd virture_reserve_essay
```

第六章实验使用配置了 Gurobi 的 Python 环境。激活环境后，从仓库根目录运行：

```sh
python -m code_ch6.prepare_data
python -m code_ch6.verify_task_queue
```

完整命令、求解设置和核验范围见[第六章实验说明](code_ch6/README.md)和[实验协议](outputs/ch6_experiment_protocol.md)。
