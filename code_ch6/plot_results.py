import hashlib, json
from pathlib import Path
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
R = ROOT/'outputs/results/ch6'; F = ROOT/'outputs/figures/ch6'
F.mkdir(parents=True, exist_ok=True)
plt.rcParams.update({'figure.dpi':160,'font.size':9,'axes.spines.top':False,'axes.spines.right':False})
manifest=[]
def save(fig,name,sources):
    p=F/f'{name}.png'; fig.savefig(p,bbox_inches='tight'); plt.close(fig)
    manifest.append({'figure':p.name,'sources':';'.join(sources),'sha256':hashlib.sha256(p.read_bytes()).hexdigest()})

dispatch=pd.read_csv(R/'S3_dispatch.csv'); prices=pd.read_csv(R/'S3_prices.csv')
awards=pd.read_csv(R/'S3_awards.csv'); traj=pd.read_csv(R/'S3_task_trajectory.csv')
econ=pd.read_csv(R/'S3_member_economics.csv')

g=dispatch.groupby('t')[['power','up','down']].sum()
fig,ax=plt.subplots(figsize=(8,3.6)); x=g.index/4
ax.stackplot(x,g.power,g.up,g.down,labels=['Generation','Up reserve','Down reserve'],alpha=.85)
ax.set(xlabel='Time (h)',ylabel='MW',title='S3 cleared generation and reserve'); ax.legend(ncol=3,loc='upper right',frameon=False)
save(fig,'S3_dispatch_reserve',['S3_dispatch.csv'])

p=prices.groupby(['t','direction']).price_CNY_MWh.mean().unstack()
fig,ax=plt.subplots(figsize=(8,3.6)); ax.plot(p.index/4,p.get('up'),label='Up reserve'); ax.plot(p.index/4,p.get('down'),label='Down reserve')
ax.set(xlabel='Time (h)',ylabel='CNY/MWh',title='S3 zonal mean reserve prices'); ax.legend(frameon=False)
save(fig,'S3_reserve_prices',['S3_prices.csv'])

a=awards.groupby('consortium').agg(quantity_MW=('quantity_MW','sum'),price=('price','mean')).sort_values('quantity_MW',ascending=False)
fig,ax=plt.subplots(figsize=(7,3.6)); bars=ax.bar(a.index,a.quantity_MW,color='#17656a'); ax.set_ylabel('Cleared capacity (MW)'); ax.set_title('S3 consortium awards')
for b,v in zip(bars,a.price): ax.text(b.get_x()+b.get_width()/2,b.get_height(),f'{v:.1f}',ha='center',va='bottom',fontsize=8)
ax.set_xlabel('Consortium (labels show mean offer price)'); save(fig,'S3_awards',['S3_awards.csv'])

t=traj.groupby('t').assigned_tasks.sum() if 'assigned_tasks' in traj else traj.groupby('t').size()
fig,ax=plt.subplots(figsize=(8,3.6)); ax.plot(t.index/4,t.values,color='#b14d35'); ax.fill_between(t.index/4,t.values,alpha=.2,color='#b14d35')
ax.set(xlabel='Time (h)',ylabel='Assigned tasks',title='S3 task trajectory'); save(fig,'S3_task_trajectory',['S3_task_trajectory.csv'])

fig,ax=plt.subplots(figsize=(8,3.6)); e=econ.set_index('consortium')[['DCO_income','GO_income','combined_profit_before_DR']]
e.plot.bar(ax=ax); ax.set(xlabel='',ylabel='CNY',title='S3 member and consortium accounting'); ax.legend(frameon=False,ncol=3)
save(fig,'S3_member_economics',['S3_member_economics.csv'])

pd.DataFrame(manifest).to_csv(F/'S3_figure_manifest.csv',index=False)
print(json.dumps({'figures':len(manifest),'output':str(F)},ensure_ascii=False))
