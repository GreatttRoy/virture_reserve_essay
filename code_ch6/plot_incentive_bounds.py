"""Show whether audited joint revenue can support both member outside options."""
import hashlib

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.patches import Patch

from .common import FIGURES, RESULTS, Progress, write_csv


def main():
    progress=Progress(3,'联合体参与边界图')
    source=RESULTS/'incentive_feasibility_bounds.csv'
    bounds=pd.read_csv(source)
    tags=['diag_demand3_bw1_fixed','diag_demand3p5_fixed','diag_demand3p55_fixed']
    demands=[105,122.5,124.25]
    member_sources=[RESULTS/f'{tag}_member_economics.csv' for tag in tags]
    members=pd.concat([pd.read_csv(path) for path in member_sources],ignore_index=True)
    required={(tag,name) for tag in tags for name in ['CRVRC-1','CRVRC-2']}
    if not required.issubset(set(zip(bounds.run_id,bounds.consortium))):
        raise ValueError('Missing required member/bound rows')
    progress.step('三需求点双边边界与成员收益核对')
    plt.rcParams['font.sans-serif']=['Arial Unicode MS','PingFang SC','DejaVu Sans']
    plt.rcParams['axes.unicode_minus']=False
    fig,axes=plt.subplots(1,2,figsize=(11.2,4.7))
    colors={'CRVRC-1':'#19647e','CRVRC-2':'#d98731'}
    x=np.arange(3);width=.34
    for offset,name in [(-width/2,'CRVRC-1'),(width/2,'CRVRC-2')]:
        for j,tag in enumerate(tags):
            row=bounds[(bounds.run_id==tag)&(bounds.consortium==name)].iloc[0]
            p=x[j]+offset
            if row.participation!='awarded':
                for ax in axes:ax.text(p,0,'未中标',rotation=90,ha='center',va='bottom',fontsize=8,color='#8a9298')
                continue
            surplus=float(row.simultaneous_surplus_bid_proxy_CNY)
            axes[0].bar(p,surplus,width,color=colors[name])
            axes[0].annotate(f'{surplus:+.0f}',(p,surplus),xytext=(0,5 if surplus>=0 else -13),
                             textcoords='offset points',ha='center',fontsize=9)
            member=members[(members.scenario==tag)&(members.consortium==name)].iloc[0]
            ratio=float(member.DCO_net_before_opportunity/member.DR_outside_option_CNY)
            axes[1].bar(p,ratio,width,color=colors[name])
            axes[1].annotate(f'{ratio:.2f}',(p,ratio),xytext=(0,5),textcoords='offset points',ha='center',fontsize=9)
    axes[0].axhline(0,color='#576873',lw=1)
    axes[0].set(title='固定总收入下的双边参与剩余空间',ylabel='收入减双边最低要求 / 元')
    axes[0].set_ylim(-3450,750)
    axes[0].legend(handles=[Patch(facecolor=colors[name],label=name) for name in colors],
                   frameon=False,loc='upper left',fontsize=9)
    axes[1].axhline(1,color='#a84a34',ls='--',lw=1,label='DR外部收益门槛')
    axes[1].set(title='现行分配下DCO相对DR的收益',ylabel='DCO净收益 / DR外部收益',ylim=(0,1.2))
    axes[1].legend(frameon=False,fontsize=9)
    for ax in axes:
        ax.set_xticks(x,[f'{d:g}' for d in demands])
        ax.set_xlabel('区域3正备用需求 / MW')
        ax.grid(axis='y',color='#dbe3e9')
        ax.set_axisbelow(True)
        ax.spines[['top','right']].set_visible(False)
    fig.suptitle('中标不等于双方参与激励均可满足',fontsize=14)
    fig.text(.07,.012,'左图GO成本仅按备用报价代理；正值表示存在另一种分配，不能证明现行分配或真实成本下已获利。',
             fontsize=9,color='#465765')
    fig.tight_layout(rect=(0,.06,1,.94))
    FIGURES.mkdir(parents=True,exist_ok=True)
    fig.savefig(FIGURES/'incentive_feasibility_bounds.png',dpi=180)
    fig.savefig(FIGURES/'incentive_feasibility_bounds.pdf')
    plt.close(fig)
    progress.step('PNG/PDF双栏对比图')
    paths=[source,*member_sources,*[RESULTS/f'{tag}_period_settlement.csv' for tag in tags],
           *[RESULTS/f'{tag}_independent_audit.json' for tag in tags]]
    manifest=FIGURES/'incentive_feasibility_bounds_manifest.csv'
    write_csv(manifest,
              [dict(path=str(path.relative_to(RESULTS.parents[2])),
                    sha256_lf=hashlib.sha256(path.read_bytes().replace(b'\r\n',b'\n')).hexdigest())
               for path in paths])
    manifest.write_bytes(manifest.read_bytes().replace(b'\r\n',b'\n'))
    progress.step('逐文件来源哈希')


if __name__=='__main__':main()
