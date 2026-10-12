"""Plot the checked one-sided full-SCED reserve price slopes."""
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, Progress, sha256, write_csv


def main():
    tag='diag_demand3p5_fixed'
    source=RESULTS/f'{tag}_full_SCED_price_finite_difference.csv'
    source_manifest=RESULTS/f'{tag}_full_SCED_price_finite_difference_manifest.csv'
    rows=pd.read_csv(source).sort_values('t')
    if (len(rows)!=3 or rows.t.tolist()!=[40,42,47] or
            set(rows.classification)!={'DEGENERATE_OR_KINK'} or
            not rows.exported_within_difference_interval.all() or
            not rows.rebuilt_within_difference_interval.all()):
        raise ValueError('Three audited degenerate service periods required')
    progress=Progress(3,'完整SCED价格退化图')
    progress.step('核对三个时段的CSV与双向差分分类')
    plt.rcParams.update({'font.sans-serif':['Arial Unicode MS','PingFang SC','DejaVu Sans'],
                         'axes.unicode_minus':False,'font.size':11})
    fig,ax=plt.subplots(figsize=(9.4,4.7))
    y=np.arange(3)
    lo=rows.backward_difference_CNY_MWh.to_numpy()
    hi=rows.forward_difference_CNY_MWh.to_numpy()
    ax.hlines(y,lo,hi,color='#abcad4',linewidth=15,label='局部左右差分区间')
    ax.scatter(rows.exported_price_CNY_MWh,y+.13,marker='s',s=110,color='#ba5e30',
               zorder=3,label='原导出对偶价')
    ax.scatter(rows.rebuilt_dual_price_CNY_MWh,y-.13,marker='o',s=100,color='#145f77',
               zorder=3,label='重建LP对偶价')
    for k,row in enumerate(rows.itertuples()):
        ax.text(227,k,f'{row.backward_difference_CNY_MWh:.0f}',ha='right',va='center',fontsize=9)
        ax.text(305,k,f'{row.forward_difference_CNY_MWh:.0f}',ha='left',va='center',fontsize=9)
        if abs(row.rebuilt_dual_price_CNY_MWh-row.exported_price_CNY_MWh)>1:
            ax.annotate(f'{row.rebuilt_dual_price_CNY_MWh:.2f}',
                        (row.rebuilt_dual_price_CNY_MWh,k-.13),xytext=(0,-19),
                        textcoords='offset points',ha='center',fontsize=9,color='#145f77')
    ax.set(yticks=y,yticklabels=[f'{int(t//4):02d}:{int(t%4)*15:02d}（t={t}）' for t in rows.t],
           xlim=(215,322),ylim=(-.55,2.6),
           xlabel='区域3正备用边际费用 / 元·MWh⁻¹',
           title='同一固定整数SCED目标下，边际对偶价可不唯一')
    ax.invert_yaxis()
    ax.grid(axis='x',color='#dfe6ea')
    ax.spines[['top','right']].set_visible(False)
    ax.legend(frameon=False,loc='lower center',bbox_to_anchor=(.5,-.30),ncol=3,fontsize=9)
    fig.text(.5,.015,'每点将备用需求上、下扰动0.01 MW；原导出价用于现有成员结算，图示价格选择的敏感性。',
             ha='center',fontsize=9,color='#51616b')
    fig.subplots_adjust(left=.17,right=.93,top=.82,bottom=.24)
    FIGURES.mkdir(parents=True,exist_ok=True)
    stem='full_SCED_price_degeneracy'
    for ext in ('png','pdf'):
        fig.savefig(FIGURES/f'{stem}.{ext}',dpi=180)
    plt.close(fig)
    progress.step('PNG/PDF输出')
    manifest=FIGURES/f'{stem}_manifest.csv'
    sources=[source,source_manifest,RESULTS/f'{tag}_status.json',RESULTS/f'{tag}_prices.csv',
             Path(__file__)]
    write_csv(manifest,[dict(figure=f'{stem}.png',source=str(path.relative_to(RESULTS.parents[2])),
                             sha256=sha256(path)) for path in sources])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('来源哈希清单完成')


if __name__=='__main__':main()
