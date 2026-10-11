# 第六章服务器迁移快照

本快照支持基于已准备输入运行 S2、S3；九维敏感性目前只有设计清单，批处理执行器尚未完成。不是最终实验交付包。

在服务器解压到独立目录，创建 Python 环境，安装 requirements.txt，并通过服务器管理员配置有效 Gurobi 许可证。包内不含许可证或凭据。各文件校验值见 sha256.json。

从解压后的根目录执行：

```sh
python -m code_ch6.verify_joint
python -u -m code_ch6.run_consortium --scenario S2
python -u -m code_ch6.evaluate_consortium --scenario S2
python -u -m code_ch6.run_consortium --scenario S3
python -u -m code_ch6.evaluate_consortium --scenario S3
```

仅在对应求解和 SCED 成功、结果文件齐全后执行收益评价。默认仍保留每次 900 秒和 4 线程；服务器资源评估后再调整 code_ch6/config.json。完整扫描按当前串行实现的报价子问题估时约 3.3 小时，尚不含主模型求解。

依赖版本来自本地环境，服务器平台安装兼容性尚未验证。原始数据处理、文献下载和原始输入重建不属于本快照支持范围。正式结论还需要物理约束复核、价格核验、成员结算检查及完整扫描。
