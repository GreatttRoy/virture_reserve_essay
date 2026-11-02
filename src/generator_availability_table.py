"""Build readable S2 per-resource award tables for each figure 15 scenario."""
from pathlib import Path
import pandas as pd


def build_table(result, area_map):
    out = Path(result['output_dir'])
    metrics = result['metrics']
    resources = ['G1', 'G2', 'G3', 'G6', 'G8', 'G9', 'V10']
    rows = []
    for removed in [''] + result['orders'][1]:
        case = metrics[(metrics.scheme == 'S2') & (metrics.removed.fillna('') == removed)].iloc[0]
        directory = out / (removed or 'baseline') / 'S2'
        if not case.feasible:
            for resource in resources:
                rows.append({'退出情景': removed or '未剔除', '资源': resource,
                             '区域': f'区域{area_map[resource]}', '身份': '不可行',
                             '正备用中标档位（MW @ 报价）': '—', '正备用出清价': '—',
                             '负备用中标档位（MW @ 报价）': '—', '负备用出清价': '—'})
            continue
        segments = pd.read_csv(directory / 'segments.csv')
        prices = pd.read_csv(directory / 'prices.csv')
        paired = str(case.paired).split(',') if pd.notna(case.paired) else []
        for resource in resources:
            area = area_map[resource]
            identity = '已剔除' if resource == removed else ('配套机组' if resource in paired else ('虚拟备用' if resource == 'V10' else '普通备用'))
            row = {'退出情景': removed or '未剔除', '资源': resource, '区域': f'区域{area}', '身份': identity}
            for direction, label in [('up', '正备用'), ('down', '负备用')]:
                price = float(prices[(prices.area == area) & (prices.direction == direction)].iloc[0].price_yuan_mwh)
                awarded = segments[(segments.resource == resource) & (segments.direction == direction) & (segments.award_mw > 1e-6)].sort_values('segment')
                entries = []
                for z in awarded.itertuples():
                    marginal = z.award_mw < z.width_mw - 1e-6 and abs(z.price - price) < 1e-5
                    entries.append(f'{z.segment}档：{z.award_mw:g} @ {z.price:.2f}' + ('【边际档位】' if marginal else ''))
                row[f'{label}中标档位（MW @ 报价）'] = '；'.join(entries) or '—'
                row[f'{label}出清价'] = f'{price:.2f}'
            rows.append(row)
    return pd.DataFrame(rows)
