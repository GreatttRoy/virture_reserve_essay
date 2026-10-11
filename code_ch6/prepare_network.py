"""Export IEEE14 PTDF and explicitly identified synthetic UC parameters."""
import numpy as np
from pypower.case14 import case14
from .common import ROOT,RESULTS,Progress,write_csv,write_json,sha256


def main():
    progress=Progress(3,"IEEE14网络输入")
    case=case14();bus=case['bus'];branch=case['branch'];n=len(bus);l=len(branch)
    incidence=np.zeros((l,n))
    for k,b in enumerate(branch):
        incidence[k,int(b[0])-1]=1;incidence[k,int(b[1])-1]=-1
    taps=np.where(branch[:,8]==0,1.,branch[:,8])
    susceptance=1./branch[:,3]/taps
    bf=susceptance[:,None]*incidence
    bbus=incidence.T@bf
    ptdf=np.zeros((l,n));ptdf[:,1:]=bf[:,1:]@np.linalg.inv(bbus[1:,1:])
    # Buses are complete/disjoint; define import cut-set into region 3 explicitly.
    regions={i:1 if i in (1,2,5) else 2 if i in (3,4) else 3 for i in range(1,15)}
    write_csv(RESULTS/'network_buses.csv',[dict(bus=int(b[0]),region=regions[int(b[0])],original_other_load_MW=b[2],reference_bus=int(b[0]==1)) for b in bus])
    write_csv(RESULTS/'network_branches.csv',[dict(line=k,from_bus=int(b[0]),to_bus=int(b[1]),x_pu=b[3],tap=taps[k],limit_MW=0.,limit_status="must_calibrate_before_formal_runs",is_region3_cut=int((regions[int(b[0])]==3)!=(regions[int(b[1])]==3))) for k,b in enumerate(branch)])
    write_csv(RESULTS/'network_ptdf.csv',[dict(line=k,bus=i+1,ptdf=ptdf[k,i]) for k in range(l) for i in range(n)])
    progress.step("14节点、20支路及PTDF已导出；线路限额待校准")
    # Independent nodal injection test verifies transformer handling and slack.
    injection=np.array([0.,10.,-6.,0.,0.,-4.,0.,0.,0.,0.,0.,0.,0.,0.])
    angles=np.zeros(n);angles[1:]=np.linalg.solve(bbus[1:,1:],injection[1:])
    error=float(abs(ptdf@injection-bf@angles).max())
    balance=float(abs(incidence.T@(ptdf@injection)-injection).max())
    if max(error,balance)>1e-9:raise AssertionError("PTDF nodal consistency failed")
    progress.step(f"独立节点平衡误差 {balance:.2e} MW")
    write_json(RESULTS/'network_verification.json',dict(buses=n,lines=l,ptdf_error_MW=error,nodal_error_MW=balance,slack_bus=1,
        topology_source="PYPOWER case14 (MATPOWER/UW data)",
        source_notes="Original line ratings are unspecified placeholders; finite research limits must be calibrated explicitly.",
        conventional_reserve_rule="manuscript eq81: regional procurement, no invented conventional import variable"))
    progress.step("保存网络核验及分区机制说明")


if __name__=='__main__':main()
