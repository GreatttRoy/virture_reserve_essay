"""Publication-style redraw of the saved arrival-sensitivity experiments."""
from pathlib import Path
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.colors import Normalize
import matplotlib.patheffects as pe

STYLE={'font.family':'DejaVu Sans','font.size':8,'axes.labelsize':8,'axes.titlesize':9,
       'xtick.labelsize':7.5,'ytick.labelsize':7.5,'legend.fontsize':7,
       'axes.linewidth':.7,'figure.facecolor':'white','axes.facecolor':'white','savefig.facecolor':'white'}
SOURCE=[.25,.30,.35,.40,.45,.50,.75,1.,1.25,1.5,1.75,2.]
TARGET=[.25,.50,.75,.80,.85,.90,.95,1.,1.05,1.10,1.15,1.20,1.25,1.5,1.75,2.]


def plot_capacity_profit(root):
    root=Path(root); out=root/'outputs/paper_figures/edited/figure_14_arrival_capacity_profit.png'
    directory=root/'outputs/ch6_congestion_1103/arrival_diagnostics'
    grid=pd.read_csv(directory/'capacity_grid.csv')
    frames=[grid[grid.group.eq('original')],grid[grid.group.eq('relaxed')],
            pd.read_csv(directory/'profit_grid.csv'),pd.read_csv(directory/'profit_grid_relaxed.csv')]
    fields=['capacity_mw','capacity_mw','dco_profit_yuan','dco_profit_yuan']
    names=['(a) Capacity: original','(b) Capacity: relaxed','(c) Profit: original','(d) Profit: relaxed']
    cap=np.concatenate([f.capacity_mw.to_numpy(float) for f in frames[:2]])
    profit=np.concatenate([f.dco_profit_yuan.to_numpy(float) for f in frames[2:]])
    norms=[Normalize(0,np.nanmax(cap)),Normalize(np.nanmin(profit),np.nanmax(profit))]
    with plt.rc_context(STYLE):
        fig,axes=plt.subplots(2,2,figsize=(18.46/2.54,5.9),layout='constrained',sharex=True,sharey=True)
        cmap=plt.get_cmap('viridis').copy();cmap.set_bad('#d9d9d9')
        xticks=[SOURCE.index(v) for v in [.25,.5,1.,1.5,2.]]
        yticks=[TARGET.index(v) for v in [.25,.75,1.,1.5,2.]]
        for i,(ax,frame,field,name) in enumerate(zip(axes.flat,frames,fields,names)):
            table=frame.pivot(index='target_scale',columns='source_scale',values=field).reindex(index=TARGET,columns=SOURCE)
            im=ax.imshow(table.to_numpy(),origin='lower',aspect='auto',interpolation='nearest',cmap=cmap,norm=norms[i//2])
            ax.set_title(name,loc='left',pad=4);ax.set_xticks(xticks,[f'{SOURCE[j]:g}' for j in xticks])
            ax.set_yticks(yticks,[f'{TARGET[j]:g}' for j in yticks]);ax.tick_params(length=3,width=.7)
            line=ax.axvline(SOURCE.index(1.),color='white',lw=1.,ls=(0,(3,2)))
            line.set_path_effects([pe.Stroke(linewidth=1.8,foreground='black',alpha=.65),pe.Normal()])
            if i%2==0:ax.set_ylabel('Task-importing side\narrival multiplier')
            if i//2==1:ax.set_xlabel('Task-exporting side\narrival multiplier')
            if i%2==1:
                bar=fig.colorbar(im,ax=axes[i//2,:],shrink=.90,pad=.025,aspect=24)
                bar.set_label('Capacity (MW)' if i==1 else 'Net profit (CNY)');bar.ax.tick_params(length=3,width=.6)
        fig.savefig(out,dpi=300);plt.close(fig)
    return out


def plot_target_effect(root):
    root=Path(root);out=root/'outputs/paper_figures/edited/figure_15_arrival_target_effect.png'
    e=pd.read_csv(root/'outputs/ch6_congestion_1103/arrival_diagnostics/economic_scan.csv')
    e=e[np.isclose(e.source_scale,1.)].sort_values('target_scale')
    with plt.rc_context(STYLE):
        fig,axes=plt.subplots(1,3,figsize=(18.46/2.54,2.65),layout='constrained',sharex=True)
        ax=axes[0]
        ax.plot(e.target_scale,e.available_capacity_mw,'-o',label='Offerable',color='#173A63',lw=1.35,ms=2.8)
        ax.plot(e.target_scale,e.awarded_mw,'--x',label='Awarded capacity',color='#E69F00',lw=1.35,ms=3.4)
        ax.set_ylim(0,70);ax.set_ylabel('Capacity (MW)')
        ax.legend(loc='lower right',frameon=True,edgecolor='#777777',framealpha=1,borderpad=.3)
        axes[1].plot(e.target_scale,e.dco_profit_yuan,'-o',color='#285943',lw=1.35,ms=2.8)
        axes[1].set_ylabel('Net profit (CNY)')
        axes[2].plot(e.target_scale,e.full_activation_additional_rejected/1000,'-o',color='#D62728',lw=1.35,ms=2.8)
        axes[2].set_ylabel('Rejected tasks (×10³)')
        for ax,title in zip(axes,['(a) Capacity','(b) Net profit','(c) Additional rejection']):
            ax.set_title(title,loc='left',pad=4);ax.set_xlabel('Task-importing side\narrival multiplier')
            ax.set_xticks([.25,1.,1.5,2.]);ax.tick_params(length=3,width=.7)
            ax.grid(color='#c6c6c6',alpha=.4,lw=.5);ax.set_axisbelow(True)
        fig.savefig(out,dpi=300);plt.close(fig)
    return out
