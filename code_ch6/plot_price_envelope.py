"""Plot DCO and GO participation sensitivity to local SCED price selection."""
from pathlib import Path

import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from .common import FIGURES, RESULTS, ROOT, Progress, sha256, write_csv


def main():
    source=RESULTS/'diag_demand3p5_fixed_price_envelope_members.csv'
    rows=pd.read_csv(source).set_index('consortium').loc[['CRVRC-1','CRVRC-2']]
    joint_source=RESULTS/'diag_demand3p5_fixed_joint_price_income_bounds.csv'
    joint=pd.read_csv(joint_source).set_index('consortium').loc[['CRVRC-1','CRVRC-2']]
    if (rows.DCO_sign_class.tolist()!=['SIGN_DEPENDS_ON_PRICE_SELECTION',
                                      'NEGATIVE_FOR_ALL_LOCAL_BOUNDS'] or
            rows.GO_proxy_sign_class.tolist()!=['POSITIVE_FOR_ALL_LOCAL_BOUNDS',
                                          'SIGN_DEPENDS_ON_PRICE_SELECTION']):
        raise ValueError('Expected audited sign classifications changed')
    if (joint.upper_DCO_increment_over_DR_CNY>=0).any():
        raise ValueError('Joint directional DCO upper bound changed sign')
    progress=Progress(3,'成员价格选择收益图')
    progress.step('两家中标联合体的逐时价格包络与符号分类已核对')
    plt.rcParams.update({'font.sans-serif':['Arial Unicode MS','PingFang SC','DejaVu Sans'],
                         'axes.unicode_minus':False,'font.size':11})
    fig,axes=plt.subplots(1,2,figsize=(11,4.8))
    y=np.arange(2)
    names=rows.index.tolist()
    panels=[('数据中心净收益减独立DR收益','lower_DCO_increment_over_DR_CNY',
             'upper_DCO_increment_over_DR_CNY','original_DCO_increment_over_DR_CNY'),
            ('机组分配收入减备用报价成本代理','lower_GO_profit_bid_proxy_CNY',
             'upper_GO_profit_bid_proxy_CNY','original_GO_profit_bid_proxy_CNY')]
    for ax,(title,low_key,high_key,original_key) in zip(axes,panels):
        low=rows[low_key].to_numpy(dtype=float)
        high=rows[high_key].to_numpy(dtype=float)
        original=rows[original_key].to_numpy(dtype=float)
        ax.hlines(y,low,high,color=['#2e7990','#c37b39'],linewidth=12,
                  label='局部价格外包络')
        ax.scatter(original,y,color='#263b58',marker='D',s=95,zorder=3,label='原导出价格下的收益')
        if ax is axes[0]:
            ax.hlines(y,joint.lower_DCO_increment_over_DR_CNY.to_numpy(float),
                      joint.upper_DCO_increment_over_DR_CNY.to_numpy(float),
                      color='#673e85',linewidth=6,zorder=4,
                      label='同一LP对偶面的联合方向保守界')
            bounds='联合差分界 / 元\n'+'\n'.join(
                f'{name}：{joint.loc[name,"lower_DCO_increment_over_DR_CNY"]:.0f}～'
                f'{joint.loc[name,"upper_DCO_increment_over_DR_CNY"]:.0f}' for name in names)
            ax.text(.48,.13,bounds,
                    transform=ax.transAxes,fontsize=9,color='#673e85',
                    bbox=dict(facecolor='white',edgecolor='#d7cbe0',boxstyle='round,pad=.4'))
        for k,(lo,hi) in enumerate(zip(low,high)):
            ax.annotate(f'{lo:.0f}',(lo,k),xytext=(0,-20),textcoords='offset points',
                        ha='center',fontsize=9)
            high_offset=18 if hi-lo<500 else -20
            ax.annotate(f'{hi:.0f}',(hi,k),xytext=(0,high_offset),textcoords='offset points',
                        ha='center',fontsize=9)
        ax.axvline(0,color='#8b3331',linestyle='--',linewidth=1.4)
        ax.set(yticks=y,yticklabels=names,title=title,xlabel='相对参与门槛的金额 / 元',
               ylim=(-.55,1.58))
        ax.invert_yaxis()
        ax.grid(axis='x',color='#dde5ea')
        ax.spines[['top','right']].set_visible(False)
        ax.set_xlim(min(low.min(),0)-.13*(high.max()-low.min()),
                    max(high.max(),0)+.13*(high.max()-low.min()))
    handles,labels=axes[0].get_legend_handles_labels()
    fig.legend(handles,labels,loc='lower center',bbox_to_anchor=(.5,.105),ncol=3,frameon=False,fontsize=8.5)
    fig.suptitle('同一出清调度下，成员参与判断的价格稳健性不同',fontsize=14,y=.97)
    fig.text(.5,.025,'宽条为逐时独立外包络；紫线为加权联合差分保守界。均固定中标量；GO成本为报价代理。',
             ha='center',fontsize=9,color='#53636d')
    fig.subplots_adjust(left=.12,right=.98,top=.80,bottom=.27,wspace=.28)
    FIGURES.mkdir(parents=True,exist_ok=True)
    stem='price_envelope_member_incentives'
    for ext in ('png','pdf'):
        fig.savefig(FIGURES/f'{stem}.{ext}',dpi=180)
    plt.close(fig)
    progress.step('PNG/PDF输出')
    sources=[source,RESULTS/'diag_demand3p5_fixed_price_envelope_periods.csv',
             RESULTS/'diag_demand3p5_fixed_price_envelope_manifest.csv',
             joint_source,RESULTS/'diag_demand3p5_fixed_joint_price_income_bounds_manifest.csv',Path(__file__)]
    manifest=FIGURES/f'{stem}_manifest.csv'
    write_csv(manifest,[dict(figure=f'{stem}.png',source=str(path.resolve().relative_to(ROOT.resolve())),
                             sha256=sha256(path)) for path in sources])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('来源哈希清单完成')


if __name__=='__main__':main()
