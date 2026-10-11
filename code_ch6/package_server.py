"""Package the currently runnable main scenarios without credentials or raw data."""
import importlib.metadata
import json
import tarfile
from .common import ROOT, RESULTS, Progress, sha256


def main():
    destination = ROOT / 'outputs/server_migration'
    destination.mkdir(parents=True, exist_ok=True)
    names = ['centers.csv', 'task_samples.csv', 'network_buses.csv',
             'network_branches.csv', 'network_ptdf.csv', 'wind_box.csv',
             'calibrated_generator_candidates.json', 'DCO_offer_candidates.csv',
             'DR_pool_metrics.csv', 'sensitivity_run_manifest.csv',
             'sensitivity_budget_assessment.json']
    files = sorted((ROOT / 'code_ch6').glob('*.py'))
    files += sorted((ROOT / 'code_ch6').glob('*.json'))
    files += sorted((ROOT / 'code_ch6').glob('*.sh'))
    files += sorted((ROOT / 'code_ch6').glob('*.command'))
    files += [ROOT / 'outputs/ch6_server_handoff.md']
    files += [RESULTS / name for name in names]
    # Preserve completed pre-handoff results without pretending they use the
    # latest exporter schema. The handoff explains the version difference.
    files += sorted(RESULTS.glob('S2_*.csv'))
    files += sorted(RESULTS.glob('S2_*.json'))
    for path in files:
        if not path.is_file():
            raise FileNotFoundError(path)
    manifest = {str(p.relative_to(ROOT)): sha256(p) for p in files}
    (destination / 'sha256.json').write_text(json.dumps(manifest, indent=2)+'\n')
    versions = '\n'.join(f'{name}=={importlib.metadata.version(name)}'
                         for name in ['gurobipy', 'numpy', 'pandas', 'matplotlib', 'PYPOWER'])
    (destination / 'requirements.txt').write_text(versions+'\n')
    (destination / 'README.md').write_text('''# 第六章服务器迁移快照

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
''', encoding='utf-8')
    progress = Progress(len(files)+3, '服务器快照打包')
    with tarfile.open(destination / 'ch6_main_scenarios.tar.gz', 'w:gz') as archive:
        for path in files:
            archive.add(path, arcname=str(path.relative_to(ROOT)))
            progress.step(str(path.relative_to(ROOT)))
        for name in ['sha256.json', 'requirements.txt', 'README.md']:
            archive.add(destination / name, arcname=name)
            progress.step(name)


if __name__ == '__main__':
    main()
