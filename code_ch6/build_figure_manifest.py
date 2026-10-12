"""Index every Chapter 6 manuscript figure from the manuscript itself."""
import re

from .common import FIGURES, RESULTS, ROOT, Progress, sha256


PATTERN=re.compile(r'!\[([^]]+)\]\(\.\./outputs/Figures/ch6/([^)]*\.png)\)')
FOCUS={
    'baseline_bandwidth_fixed_outcome': '核对S2/S3均零中标、30元源区价与DCO报价范围、求解目标区间重叠；报价分量不能单独解释中标',
    'diag_demand3_bw1_fixed_market_diagnostic': '核对CRVRC-1的10 MWh与8时段各5 MW、其余两家零中标、源区价与DCO报价分量；价差不是中标因果证明',
    'S1_S2_S3_high_demand_bounds': '核对四组同需求输入、SCUC下界、S2的10.18 MWh与S3的45 MWh；区间重叠不得称严格降本',
    'DR_price_break_even_fixed_market': '核对独立DR名义电量、DCO净收益和临界价；S2机组代理亏损，且改变DR补偿需重新出清',
    'S2_S3_bilateral_incentive_same_demand': '核对相同3.5倍需求、四个中标成员的双边参与缺口；正值仅代表可重分配的报价成本代理空间',
    'membership_high_demand_contrast': '核对八组成员集合、斜线限时解及误差线；仅三成员降幅下界大于零',
    'membership_cost_decomposition': '核对分项总和与SCED目标；报价项不得等同真实资源成本',
    'market_efficiency_three_metrics': '核对采购目标、结算支付与燃料启机代理三种口径不可相加',
    'consistent_price_vector_contrast': '核对8时段两组同一LP解的价格分配、两成员收益符号与GO报价成本代理；未穷尽全部对偶价',
    'deadline_market_bounds': '核对63档爬坡证书、71档松弛模型证书、79档未解和87/95目标界；无解不填零',
    'risk_five_case_market': '核对非零CVaR档求解间隙、严格下界与经验风险轨迹非唯一性',
    'task_load_market_status': '核对2倍档容量不可行证书和其余三个有效市场点',
    'demand_scan': '核对离散需求点与三个时段0容量不可行点；不可跨未求解区间连线',
}


def main():
    manuscript=ROOT/'MDPI_template_ACS_en/manuscript_revised_zh.md'
    lines=manuscript.read_text(encoding='utf-8').splitlines()
    chapter_start=next(i for i,line in enumerate(lines) if line.startswith('## 6.1 '))
    chapter_end=next(i for i,line in enumerate(lines[chapter_start+1:],chapter_start+1)
                     if line.startswith('## 7.') or line.startswith('# 参考文献'))
    entries=[]
    section='第六章'
    for line_no,line in enumerate(lines[chapter_start:chapter_end],chapter_start+1):
        if line.startswith('## 6.'):
            section=line[3:].strip()
        match=PATTERN.search(line)
        if match:
            caption,name=match.groups()
            entries.append((line_no,section,caption,name))
    if not entries:
        raise RuntimeError('No Chapter 6 figure references found')
    progress=Progress(len(entries)+1,'第六章正文图片索引')
    md=['# 第六章图表与正文对应','',
        f'由中文稿第六章的 {len(entries)} 处图片引用生成；每行均检查 PNG、同名 PDF 和来源清单存在。图片是否清晰及论断是否成立仍需人工审阅。',
        '',
        '| 正文图题 | 稿件位置 | 图片 / PDF | 来源清单 | 人工校核重点 |',
        '|---|---|---|---|---|']
    for line_no,section,caption,name in entries:
        stem=name[:-4]
        manifest=('baseline_bandwidth_fixed_figure_manifest.csv'
                  if stem=='baseline_bandwidth_fixed_outcome' else f'{stem}_manifest.csv')
        for file in (FIGURES/name,FIGURES/f'{stem}.pdf',FIGURES/manifest):
            if not file.is_file():
                raise FileNotFoundError(f'正文第{line_no}行引用缺少文件: {file}')
        focus=FOCUS.get(stem,'核对可见数值、图题限定条件与来源清单；未解档位不得当作零值')
        md.append(f'| {caption} | {section}，第{line_no}行 | '
                  f'[PNG](ch6/{name}) / [PDF](ch6/{stem}.pdf) | '
                  f'[CSV](ch6/{manifest}) | {focus} |')
        progress.step(f'{stem}：PNG/PDF/来源清单齐全')
    md.extend(['',
               '九维敏感性的逐点状态及未解问题另见 [第六章九维实验覆盖核对](../ch6_experiment_coverage.md)；'
               '每张图的审稿口径和人工检查顺序另见 [第六章人工审阅清单](../ch6_review_guide.md)。',
               '',
               f'中文稿 SHA256：`{sha256(manuscript)}`。本索引只登记正文实际引用的图片，未引用的诊断图不自动列为论文证据。',
               ''])
    out=RESULTS.parent.parent/'Figures/figure_manifest.md'
    out.write_text('\n'.join(md),encoding='utf-8')
    progress.step(f'保存 {len(entries)} 张正文图片的可点击索引')


if __name__=='__main__':
    main()
