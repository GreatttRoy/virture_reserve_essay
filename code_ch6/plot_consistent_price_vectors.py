"""Show attained joint service-window price vectors and fixed-award member effects."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, ROOT, Progress, sha256, write_csv


TAG='diag_demand3p5_fixed'
STEM='consistent_price_vector_contrast'


def verify_manifest(path):
    for row in pd.read_csv(path).itertuples():
        if sha256(ROOT/row.path)!=row.sha256:
            raise ValueError(f'Changed provenance input: {row.path}')


def main():
    price_file=RESULTS/f'{TAG}_consistent_price_vectors.csv'
    member_file=RESULTS/f'{TAG}_consistent_price_member_settlement.csv'
    price_manifest=RESULTS/f'{TAG}_consistent_price_vectors_manifest.csv'
    member_manifest=RESULTS/f'{TAG}_consistent_price_member_settlement_manifest.csv'
    progress=Progress(4,'一致价格向量对照图')
    for path in (price_manifest,member_manifest):verify_manifest(path)
    price=pd.read_csv(price_file)
    members=pd.read_csv(member_file)
    service=price[price.vector=='rebuilt_base'].sort_values('t')
    if len(service)!=8 or service.t.tolist()!=list(range(40,48)):
        raise ValueError('Expected eight ordered service periods')
    for name in ('all_up_restored','all_down_restored'):
        probe=price[price.vector==name].sort_values('t')
        if len(probe)!=8 or not np.allclose(probe.price_CNY_MWh,service.price_CNY_MWh,atol=1e-6):
            raise ValueError('Restored price vectors differ; plot text must be revised')
    for name in ('CRVRC-1','CRVRC-2'):
        if set(members[members.consortium==name].price_vector)!=set(price.vector)|{'original_export'}:
            raise ValueError(f'Incomplete member comparison: {name}')
    progress.step('两份结果与来源哈希、三次恢复向量一致性核验完成')
    plt.rcParams.update({'font.sans-serif':['Arial Unicode MS','PingFang SC','DejaVu Sans'],
                         'axes.unicode_minus':False,'font.size':10})
    fig=plt.figure(figsize=(11,7.1),layout='constrained')
    gs=fig.add_gridspec(2,2,height_ratios=[1.2,1],hspace=.12,wspace=.13)
    ax=fig.add_subplot(gs[0,:])
    t=service.t.to_numpy()
    a=service.original_export_price_CNY_MWh.to_numpy()
    b=service.price_CNY_MWh.to_numpy()
    for i in range(8):
        if abs(a[i]-b[i])>1e-5:
            ax.plot([t[i],t[i]],[a[i],b[i]],color='#b9c6cf',linewidth=2,zorder=1)
    ax.plot(t,a,color='#29445e',marker='o',markersize=8,linewidth=1.4,label='原导出价格',zorder=3)
    ax.plot(t,b,color='#b06a38',marker='s',markersize=7,linewidth=1.4,label='重建 LP 价格',zorder=2)
    ax.set(xticks=t,xticklabels=[str(x) for x in t],ylim=(208,325),
           ylabel='区域3正备用价格 / 元·MWh⁻¹',xlabel='服务时段（每时段15分钟）',
           title='同一出清目标下，8个时段的价格分配可以不同')
    ax.grid(axis='y',color='#e3e9ed')
    ax.legend(frameon=False,ncol=2,loc='upper left')
    ax.spines[['top','right']].set_visible(False)
    progress.step('8时段价格对照绘制完成')

    colors={'original_export':'#29445e','rebuilt_base':'#b06a38'}
    metrics=[('DCO相对独立DR的收益差额','DCO_increment_over_DR_CNY',(-3700,100)),
             ('GO分配收入减备用报价成本代理','GO_profit_bid_cost_proxy_CNY',(-40,1000))]
    for panel,(title,key,lim) in enumerate(metrics):
        sub=fig.add_subplot(gs[1,panel])
        for j,name in enumerate(('CRVRC-1','CRVRC-2')):
            pair=members[(members.consortium==name)&
                         members.price_vector.isin(colors)].set_index('price_vector')
            if len(pair)!=2:raise ValueError(f'{name}: two price vectors required')
            for k,(label,color) in enumerate(colors.items()):
                val=float(pair.loc[label,key]);yy=j+(k-.5)*.14
                sub.scatter(val,yy,s=85,marker='o' if k==0 else 's',color=color,zorder=3)
                sub.annotate(f'{val:+,.2f}',(val,yy),xytext=(0,11 if k==0 else -16),
                             textcoords='offset points',ha='center',fontsize=9,color=color)
        sub.axvline(0,color='#98524c',linestyle='--',linewidth=1.2)
        sub.set(yticks=[0,1],yticklabels=['CRVRC-1','CRVRC-2'],ylim=(-.45,1.5),
                xlim=lim,xlabel='金额 / 元',title=title)
        sub.invert_yaxis()
        sub.grid(axis='x',color='#e3e9ed')
        sub.spines[['top','right']].set_visible(False)
    fig.suptitle('两组实际取得的服务时段价格与固定中标量下的成员结算',fontsize=14)
    FIGURES.mkdir(parents=True,exist_ok=True)
    for ext in ('png','pdf'):
        fig.savefig(FIGURES/f'{STEM}.{ext}',dpi=180,bbox_inches='tight')
    plt.close(fig)
    progress.step('PNG/PDF图片输出完成')
    sources=[price_file,member_file,price_manifest,member_manifest,Path(__file__)]
    manifest=FIGURES/f'{STEM}_manifest.csv'
    write_csv(manifest,[dict(figure=f'{STEM}.png',source=str(path.resolve().relative_to(ROOT.resolve())),
                             sha256=sha256(path)) for path in sources])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('图表来源哈希清单完成')


if __name__=='__main__':main()
