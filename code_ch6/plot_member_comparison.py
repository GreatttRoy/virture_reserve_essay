"""Compare consortium member returns against their explicit outside options."""
import argparse,json,os,re
from pathlib import Path
from .common import RESULTS,FIGURES,Progress,write_csv,sha256


def main():
    p=argparse.ArgumentParser();p.add_argument('--run-id',required=True);a=p.parse_args();tag=a.run_id
    if not re.fullmatch(r'[A-Za-z0-9_-]+',tag):p.error('Invalid run id')
    src=RESULTS/f'{tag}_member_economics.csv'
    if not src.exists():raise FileNotFoundError(src)
    FIGURES.mkdir(parents=True,exist_ok=True)
    os.environ.setdefault('MPLCONFIGDIR',str(FIGURES/'.mplconfig'))
    import matplotlib
    matplotlib.use('Agg')
    import matplotlib.pyplot as plt
    import pandas as pd
    plt.rcParams['font.sans-serif']=['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus']=False
    e=pd.read_csv(src).set_index('consortium')
    progress=Progress(3,f'{tag}成员收益图')
    names=e.index.tolist();v=e.loc[names]
    if not all(abs(v.DCO_income-v.migration_cost_CNY-v.incremental_risk_cost_CNY-v.DCO_net_before_opportunity)<1e-5):raise AssertionError('DCO net identity')
    if not all(abs(v.DCO_net_before_opportunity-v.DR_outside_option_CNY-v.DCO_increment_over_DR)<1e-5):raise AssertionError('Outside option identity')
    write_csv(RESULTS/f'{tag}_member_plot_metrics.csv',[dict(consortium=n,DCO_net_CNY=float(row.DCO_net_before_opportunity),DR_outside_option_CNY=float(row.DR_outside_option_CNY),DCO_difference_CNY=float(row.DCO_increment_over_DR),GO_income_CNY=float(row.GO_income),GO_bid_cost_proxy_CNY=float(row.GO_income-row.GO_profit_using_bid_cost_proxy),GO_bid_proxy_profit_CNY=float(row.GO_profit_using_bid_cost_proxy)) for n,row in v.iterrows()])
    mp=RESULTS/f'{tag}_member_plot_metrics.csv';mp.write_bytes(mp.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('成员收益和机会收益恒等式、指标CSV')
    fig,axes=plt.subplots(1,2,figsize=(11,4.5),layout='constrained')
    x=list(range(len(names)));width=.35
    axes[0].bar([i-width/2 for i in x],v.DCO_net_before_opportunity,width,label='虚拟备用净收益',color='#3484a0')
    axes[0].bar([i+width/2 for i in x],v.DR_outside_option_CNY,width,label='需求响应收益',color='#d2963c')
    axes[0].set(xticks=x,xticklabels=names,ylabel='元',title='(a) 数据中心：虚拟备用与需求响应');axes[0].legend(fontsize=9)
    axes[0].set_ylim(0,max(v.DR_outside_option_CNY)*1.23)
    for i,row in enumerate(v.itertuples()):
        axes[0].text(i,row.DR_outside_option_CNY+95,f'差额 {row.DCO_increment_over_DR:,.0f}',ha='center',fontsize=9)
    axes[1].bar([i-width/2 for i in x],v.GO_income,width,label='分配收入',color='#669277')
    go_cost=v.GO_income-v.GO_profit_using_bid_cost_proxy
    axes[1].bar([i+width/2 for i in x],go_cost,width,label='报价成本代理',color='#c56a5f')
    axes[1].set(xticks=x,xticklabels=names,ylabel='元',title='(b) 机组：收入与报价成本代理');axes[1].legend(fontsize=9)
    axes[1].set_ylim(0,max(1,max(v.GO_income),max(go_cost))*1.25)
    for i,row in enumerate(v.itertuples()):
        if abs(row.GO_income)>1e-7:
            axes[1].text(i,max(row.GO_income,row.GO_income-row.GO_profit_using_bid_cost_proxy)+40,
                         f'差额 {row.GO_profit_using_bid_cost_proxy:+,.0f}',ha='center',fontsize=9)
    status=json.loads((RESULTS/f'{tag}_status.json').read_text())
    demand_factor=float(status.get('sensitivity_changes',{}).get('reserve_demand_factor',1))
    fig.suptitle(f'{demand_factor:g}倍备用需求下的成员收益比较',fontsize=13)
    fig.supxlabel('机组成本使用备用报价代理；真实增发成本尚未独立核实。',fontsize=9)
    for ext in ['png','pdf']:fig.savefig(FIGURES/f'{tag}_member_comparison.{ext}',dpi=180)
    plt.close(fig);progress.step('PNG/PDF图像')
    manifest=FIGURES/f'{tag}_member_comparison_manifest.csv'
    write_csv(manifest,[dict(figure=f'{tag}_member_comparison.png',source_csv=src.name,sha256=sha256(src),question='Do DCO and GO gain compared with their outside options?',limitation='GO true cost not measured')])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('来源与审阅限制')


if __name__=='__main__':main()
