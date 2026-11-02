"""对成本改善/低价格/降价代表点做独立参数细化；不改原主配置。"""
from copy import deepcopy
import json
from pathlib import Path
import numpy as np
import pandas as pd
from src.congestion_parameter_search import ROOT,TIES,evaluate

def run():
    seed=2026110202;count=700;rng=np.random.default_rng(seed)
    out=ROOT/'focused_trials';out.mkdir(exist_ok=True)
    (out/'settings.json').write_text(json.dumps(dict(seed=seed,candidates=count,parent_ids=[158,1048,1288],quote_multiplier=[.80,1.20]),indent=2))
    parents={}
    for line in (ROOT/'parameter_trials/candidate_parameters.jsonl').read_text().splitlines():
        try:r=json.loads(line)
        except json.JSONDecodeError:continue
        if r['candidate'] in (158,1048,1288):parents[r['candidate']]=r['parameters']
    allrows=[];best={}
    for k in range(count):
        parent=(1048,158,1288)[k%3]
        c=deepcopy(best.get(parent,dict(parameters=parents[parent]))['parameters'])
        for _ in range(1 if k%5 else 3):
            g=str(rng.choice(['G1','G3','G8','G6','G9']));field=str(rng.choice(['energy_prices','reserve_prices']))
            c[field][g]=np.round(np.array(c[field][g])*rng.uniform(.80,1.20),2).tolist()
        if k%7==0:
            for l in TIES:
                upper=c['line_bounds_mw'][l][1]*rng.uniform(.98,1.03);c['line_bounds_mw'][l]=[-upper,upper]
        m,status=evaluate(c);m=json.loads(json.dumps(m,default=lambda x:x.item()));cid=10000+k
        row=dict(candidate=cid,stage='focused',parent=parent,status1=status['S1'],status2=status['S2'],**m);allrows.append(row)
        with (out/'candidate_parameters.jsonl').open('a') as f:f.write(json.dumps(dict(candidate=cid,parameters=c))+'\n')
        if m:
            if parent==1048:eligible=m['preserved'] and m['saving_fraction']>.03;score=-m['price22']
            elif parent==158:eligible=m['preserved'] and m['saving_fraction']>.05;score=-m['price22']
            else:
                # 价格下降但原始成本效果不足的分支；保持降价方向，改进成本。
                eligible=m['price_drop_fraction']>=.05 and m['flags']['profit'] and m['flags']['congestion'] and m['flags']['network_clear'] and m['flags']['energy_export']
                score=m['saving_fraction']
            if eligible and (parent not in best or score>best[parent]['score']):
                best[parent]=dict(score=score,candidate=cid,parameters=c,metrics=m)
                (out/f'best_{parent}.json').write_text(json.dumps(best[parent],ensure_ascii=False,indent=2)+'\n')
                print('REFINE',parent,cid,{x:m[x] for x in ('saving_fraction','profit2','price12','price22','passed_count')},flush=True)
        if k%50==0:pd.DataFrame(allrows).to_csv(out/'candidates.csv',index=False)
    pd.DataFrame(allrows).to_csv(out/'candidates.csv',index=False)
    print('DONE',len(allrows),flush=True)

if __name__=='__main__':run()
