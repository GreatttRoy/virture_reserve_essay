"""新版公式(1)—(43)的单时段区域共享备用模型。计算函数不写盘。"""
from copy import deepcopy
from itertools import product
import numpy as np
import pandas as pd
import gurobipy as gp
from gurobipy import GRB
from pypower.case14 import case14
from pypower.ext2int import ext2int
from pypower.makePTDF import makePTDF
from pypower.makeBdc import makeBdc
from scipy.sparse.linalg import spsolve


def prepare(config):
    c = deepcopy(config)
    for scheme,sets in c['reserve_resource_sets'].items():
        ordinary,paired=sets['ordinary_thermal'],sets['paired_thermal']
        if set(ordinary)&set(paired) or sorted(ordinary+paired)!=sorted(c['thermal']):
            raise ValueError(f'{scheme}普通/配套集合必须互斥且覆盖全部火电')
        if not set(sets['virtual']) <= {'V10'}:raise ValueError('未知虚拟资源')
    case = ext2int(case14())
    areas = {1: {1,2,3,4,5,7,8}, 2: {6,9,10,11,12,13,14}}
    bus = c.get('resource_bus',{'G1':1,'G2':2,'G6':6,'G8':8,'V10':10}).copy()
    required=set(c['thermal'])|{g for sets in c['reserve_resource_sets'].values() for g in sets['virtual']}
    if not required<=set(bus):raise ValueError('资源缺少接入节点配置')
    area = {g:next(a for a,b in areas.items() if i in b) for g,i in bus.items()}
    load = np.array([c['node_load_mw'][str(i)] for i in range(1,15)],float)
    wind = np.zeros(14)
    for a in (1,2): wind[c['wind_bus'][str(a)]-1] = c['wind_forecast_mw'][str(a)]
    h = np.asarray(makePTDF(case['baseMVA'],case['bus'],case['branch']))
    bb,bf,pbi,pfi = makeBdc(case['baseMVA'],case['bus'],case['branch'])
    off = np.asarray(pfi).ravel()*case['baseMVA']-h@(np.asarray(pbi).ravel()*case['baseMVA'])
    labels = [f'{int(b[0])+1}-{int(b[1])+1}' for b in case['branch']]
    tie = np.array([1 if int(b[0])+1 in areas[1] and int(b[1])+1 in areas[2] else
                   -1 if int(b[1])+1 in areas[1] and int(b[0])+1 in areas[2] else 0 for b in case['branch']])
    bounds = np.array([c['line_bounds_mw'][label] for label in labels])
    if np.any(bounds[:,0]>=bounds[:,1]) or min(load)<0:raise ValueError('线路限额或节点负荷无效')
    requirements = {(a,d):c['wind_forecast_mw'][str(a)]*c['reserve_requirement_fraction'][str(a)][d]
                    for a in (1,2) for d in ('up','down')}
    intervals = {a:tuple(c['wind_error_bounds_mw'][str(a)]) for a in (1,2)}
    for a in (1,2):
        lo,hi=intervals[a]
        if not (-c['wind_forecast_mw'][str(a)] <= lo <= 0 <= hi):
            raise ValueError('误差区间应包含零且实际新能源出力非负')
        if min(requirements[a,'up'],requirements[a,'down'])<0:
            raise ValueError('备用需求不能为负；需求低于误差幅度时模型仍须采购足够响应容量')
    if load[9] < c['virtual_fixed_load_mw']: raise ValueError('节点10基线不足')
    return dict(config=c,case=case,areas=areas,bus=bus,area=area,load=load,wind=wind,h=h,
                bb=bb,bf=bf,pbi=np.asarray(pbi).ravel(),pfi=np.asarray(pfi).ravel(),off=off,
                labels=labels,tie=tie,bounds=bounds,requirements=requirements,intervals=intervals)


def new_model(data,name):
    m=gp.Model(name)
    for key,value in data['config']['solver_options'].items(): m.setParam(key,value)
    return m


def add_energy(m,data):
    c=data['config']; thermal=c['thermal']; p=m.addVars(thermal,lb=0,ub=c['thermal_max_mw'],name='P')
    e=m.addVars(thermal,range(5),lb=0,ub=c['energy_segment_mw'],name='energy_segment')
    for g in thermal:
        m.addConstr(p[g]==gp.quicksum(e[g,k] for k in range(5)),name=f'eq1_energy_sum_{g}')
        m.addConstr(p[g]-c['initial_power_mw'][g]<=c['ramp_mw'],name=f'eq8_ramp_up_{g}')
        m.addConstr(c['initial_power_mw'][g]-p[g]<=c['ramp_mw'],name=f'eq9_ramp_down_{g}')
    # (2)、(10)：基准状态W=0，w^w=预测值；调用状态见(15)、(19)。
    balance=m.addConstr(gp.quicksum(p.values())==float(data['load'].sum()-data['wind'].sum()),name='eq2_balance')
    f=[gp.quicksum(data['h'][l,data['bus'][g]-1]*p[g] for g in thermal)+
       float((data['h']@(data['wind']-data['load'])+data['off'])[l]) for l in range(len(data['h']))]
    network=[]
    def limits(expr,lo,hi,name,weights):
        upper=m.addConstr(expr<=hi,name=name+'_upper');lower=m.addConstr(expr>=lo,name=name+'_lower')
        network.append((upper,lower,weights))
    for l,expr in enumerate(f): limits(expr,*data['bounds'][l],f'eq10_base_{l}',data['h'][l])
    limits(gp.quicksum(data['tie'][l]*f[l] for l in range(len(f))),*c['section_bounds_mw'],
           'supplement_base_section',data['tie']@data['h'])
    cost=c['dt_hours']*gp.quicksum(c['energy_prices'][g][k]*e[g,k] for g in thermal for k in range(5))
    return dict(p=p,e=e,balance=balance,f=f,network=network,energy_cost=cost)


def add_recourse(m,data,p,scheme):
    c=data['config']; eligible=c['reserve_resource_sets'][scheme]['ordinary_thermal']+c['reserve_resource_sets'][scheme]['virtual']
    # 可选非等宽虚拟档；普通火电仍保留原三档，默认接口与主消融相同。
    widths={g:(c['virtual_segment_widths_mw'] if g=='V10' and 'virtual_segment_widths_mw' in c
               else [c['reserve_segment_mw']]*3) for g in eligible}
    r=m.addVars(eligible,['up','down'],lb=0,
        ub={(g,d):sum(widths[g]) for g in eligible for d in ('up','down')},name='reserve')
    q={(g,d,k):m.addVar(lb=0,ub=w,name=f'reserve_segment[{g},{d},{k}]')
       for g in eligible for d in ('up','down') for k,w in enumerate(widths[g])}
    alloc=m.addVars(eligible,[1,2],['up','down'],lb=0,name='allocation')
    chi=m.addVars(eligible,[1,2],['-','+'],lb=0,ub=1,name='chi')
    for g in eligible:
        for d in ('up','down'):
            m.addConstr(r[g,d]==gp.quicksum(q[g,d,k] for k in range(len(widths[g]))),name=f'eq1_reserve_sum_{g}_{d}')
            m.addConstr(gp.quicksum(alloc[g,a,d] for a in (1,2))==r[g,d],name=f'eq14_no_double_count_{g}_{d}')
            m.addConstr(r[g,d]<=c['ramp_mw'],name=f'eq56_response_ramp_{g}_{d}')
        if g=='V10':
            m.addConstr(r[g,'down']==0,name='eq7_virtual_no_down')
            m.addConstr(r[g,'up']<=c.get('virtual_baseline_mw',data['load'][9])-c['virtual_fixed_load_mw'],name='supplement_virtual_baseline')
            for a in (1,2): m.addConstr(chi[g,a,'+']==0,name=f'eq20_virtual_no_positive_error_{a}')
        for a in (1,2):
            lo,hi=data['intervals'][a]
            # (18)、(24)—(25)补充服务区域索引：同时误差响应由分配容量求和覆盖。
            m.addConstr((-lo)*chi[g,a,'-']<=alloc[g,a,'up'],name=f'eq25_cover_up_{g}_{a}')
            m.addConstr(hi*chi[g,a,'+']<=alloc[g,a,'down'],name=f'eq24_cover_down_{g}_{a}')
    for g in c['thermal']:
        m.addConstr(p[g]+r.get((g,'up'),0)<=c['thermal_max_mw'],name=f'eq3_headroom_{g}')
        m.addConstr(p[g]-r.get((g,'down'),0)>=0,name=f'eq4_footroom_{g}')
    req={}
    for a in (1,2):
        for d,number in [('up',12),('down',13)]:
            req[a,d]=m.addConstr(gp.quicksum(alloc[g,a,d] for g in eligible)>=data['requirements'][a,d],name=f'eq{number}_requirement_{a}_{d}')
        for s in ('-','+'):
            m.addConstr(gp.quicksum(chi[g,a,s] for g in eligible)==1,name=f'eq16_participation_{a}_{s}')
    f=[gp.quicksum(data['h'][l,data['bus'][g]-1]*p[g] for g in c['thermal'])+
       float((data['h']@(data['wind']-data['load'])+data['off'])[l]) for l in range(len(data['h']))]
    network=[]; robust_rows=[]
    for box,signs in enumerate(product(('-','+'),repeat=2)):
        for l in range(len(f)+1):
            is_section=l==len(f)
            weights=data['tie']@data['h'] if is_section else data['h'][l]
            base=gp.quicksum(data['tie'][j]*f[j] for j in range(len(f))) if is_section else f[l]
            lo_limit,hi_limit=c['section_bounds_mw'] if is_section else data['bounds'][l]
            worst_hi=gp.LinExpr();worst_lo=gp.LinExpr()
            for a,s in zip((1,2),signs):
                # (26)—(28)：同一平衡调用表达式，按区域及偏差方向展开。
                coeff=weights[c['wind_bus'][str(a)]-1]-gp.quicksum(weights[data['bus'][g]-1]*chi[g,a,s] for g in eligible)
                yp=m.addVar(lb=0,name=f'yplus_{box}_{l}_{a}')
                yn=m.addVar(lb=-GRB.INFINITY,ub=0,name=f'yminus_{box}_{l}_{a}')
                # (30)—(31)采用1030参考本的等价有符号分解执行形式。
                m.addConstr(yp+yn==coeff,name=f'eq3031_split_{box}_{l}_{a}')
                low,high=(data['intervals'][a][0],0) if s=='-' else (0,data['intervals'][a][1])
                worst_hi+=yp*high+yn*low;worst_lo+=yp*low+yn*high
            prefix='supplement_section' if is_section else 'eq2932_robust'
            upper=m.addConstr(base+worst_hi<=hi_limit,name=f'{prefix}_{box}_{l}_upper')
            lower=m.addConstr(base+worst_lo>=lo_limit,name=f'{prefix}_{box}_{l}_lower')
            network.append((upper,lower,weights));robust_rows.append((l,box,upper,lower))
    cost=c['dt_hours']*gp.quicksum(c['reserve_prices'][g][k]*q[g,d,k] for g in eligible for d in ('up','down') for k in range(len(widths[g])))
    return dict(r=r,q=q,allocation=alloc,chi=chi,requirements=req,reserve_cost=cost,network=network,robust_rows=robust_rows,eligible=eligible)


def solve(data,scheme):
    m=new_model(data,scheme); energy=add_energy(m,data);rec=add_recourse(m,data,energy['p'],scheme)
    if 'paired_support_ratio' in data['config'] and scheme=='S2':
        m.addConstr(energy['p']['G2']+data['config']['paired_support_ratio']*rec['r']['V10','up']
                    <=data['config']['thermal_max_mw'],name='supplement_paired_G2_headroom')
    for key,value in data['config'].get('full_solver_options',{}).items():m.setParam(key,value)
    m.setObjective(energy['energy_cost']+rec['reserve_cost']);m.optimize()
    if m.Status!=GRB.OPTIMAL:
        status=m.Status;m.dispose();return dict(status=status,scheme=scheme)
    dt=data['config']['dt_hours'];net=energy['network']+rec['network']
    # (11)：以最终LP所有含负荷的网络行汇总乘子；Gurobi Pi保留其行方向。
    nodal=np.full(14,energy['balance'].Pi)
    for up,down,weights in net: nodal+=weights*(up.Pi+down.Pi)
    return dict(status=m.Status,scheme=scheme,model=m,data=data,
        p={g:v.X for g,v in energy['p'].items()},r={k:v.X for k,v in rec['r'].items()},
        q={k:v.X for k,v in rec['q'].items()},e={k:v.X for k,v in energy['e'].items()},
        allocation={k:v.X for k,v in rec['allocation'].items()},chi={k:v.X for k,v in rec['chi'].items()},
        energy_price=nodal/dt,reserve_price={k:v.Pi/dt for k,v in rec['requirements'].items()},
        objective=m.ObjVal,energy_cost=energy['energy_cost'].getValue(),reserve_cost=rec['reserve_cost'].getValue(),
        network_duals=[dict(name=u.ConstrName,upper_pi=u.Pi,lower_pi=v.Pi,upper_slack=u.Slack,lower_slack=v.Slack,weights=w.tolist()) for u,v,w in net],
        line_dual=np.array([sum(abs(u.Pi)+abs(v.Pi) for u,v,_ in net if u.ConstrName==f'eq10_base_{l}_upper' or any(u.ConstrName==f'eq2932_robust_{b}_{l}_upper' for b in range(4))) for l in range(len(data['h']))]))


def scenarios(result):
    data=result['data'];c=data['config'];rows=[];deploy=[];line=[]
    base_inj=data['wind']-data['load']
    for g,p in result['p'].items(): base_inj[data['bus'][g]-1]+=p
    base=data['h']@base_inj+data['off']
    for sid,errors in enumerate(product(*[[data['intervals'][a][0],0.,data['intervals'][a][1]] for a in (1,2)])):
        inj=base_inj.copy();response={};remote_up=remote_down=0.
        for a,w in zip((1,2),errors): inj[c['wind_bus'][str(a)]-1]+=w
        for g in c['reserve_resource_sets'][result['scheme']]['ordinary_thermal']+c['reserve_resource_sets'][result['scheme']]['virtual']:
            u=0.
            for a,w in zip((1,2),errors):
                value=-result['chi'][g,a,'-' if w<0 else '+']*w;u+=value
                if data['area'][g]==1 and a==2: remote_up+=max(value,0);remote_down+=max(-value,0)
                deploy.append(dict(scheme=result['scheme'],scenario=sid,resource=g,service_area=a,response_mw=value))
            response[g]=u;inj[data['bus'][g]-1]+=u
        flow=data['h']@inj+data['off']
        theta=np.zeros(14);theta[1:]=spsolve(data['bb'][1:,1:],inj[1:]/data['case']['baseMVA']-data['pbi'][1:])
        angleflow=(data['bf']@theta+data['pfi'])*data['case']['baseMVA']
        area_res=0.
        for a in (1,2):
            local=inj[[i-1 for i in data['areas'][a]]].sum();exchange=(data['tie']@flow)*(1 if a==1 else -1)
            area_res=max(area_res,abs(local-exchange))
        cap_violation=max([0.]+[max(u-result['r'][g,'up'],-u-result['r'][g,'down']) for g,u in response.items()])
        gen_violation=max([0.]+[max(-(result['p'][g]+response.get(g,0)),result['p'][g]+response.get(g,0)-c['thermal_max_mw']) for g in c['thermal']])
        rows.append(dict(scheme=result['scheme'],scenario=sid,error1_mw=errors[0],error2_mw=errors[1],base_tie_mw=float(data['tie']@base),actual_tie_mw=float(data['tie']@flow),reserve_increment_mw=float(data['tie']@(flow-base)),remote_up_mw=remote_up,remote_down_mw=remote_down,balance_residual_mw=abs(inj.sum()),area_balance_residual_mw=area_res,angle_residual_mw=float(abs(angleflow-flow).max()),capacity_violation_mw=max(0,cap_violation),generator_violation_mw=max(0,gen_violation)))
        for l,label in enumerate(data['labels']):
            lo,hi=data['bounds'][l]
            line.append(dict(scheme=result['scheme'],scenario=sid,line=label,is_tie=bool(data['tie'][l]),base_flow_mw=base[l],flow_mw=flow[l],lower_mw=lo,upper_mw=hi,headroom_mw=min(flow[l]-lo,hi-flow[l]),absolute_dual=result['line_dual'][l]))
    return pd.DataFrame(rows),pd.DataFrame(line),pd.DataFrame(deploy)


def benders(data,scheme):
    c=data['config'];mp=new_model(data,scheme+'_MP');energy=add_energy(mp,data)
    theta=mp.addVar(lb=0,name='theta');mp.setObjective(energy['energy_cost']+theta)
    upper=np.inf;history=[];cuts=[]
    for iteration in range(1,c['benders_max_iter']+1):
        mp.optimize()
        if mp.Status!=GRB.OPTIMAL: raise RuntimeError('Benders主问题失败')
        point={g:v.X for g,v in energy['p'].items()};lower=mp.ObjVal
        sp=new_model(data,scheme+'_SP');sp.Params.InfUnbdInfo=1;sp.Params.DualReductions=0
        pc=sp.addVars(c['thermal'],lb=-GRB.INFINITY,name='p_copy')
        fix={g:sp.addConstr(pc[g]==point[g],name=f'fix_{g}') for g in c['thermal']}
        rec=add_recourse(sp,data,pc,scheme);sp.setObjective(rec['reserve_cost']);sp.optimize()
        if sp.Status==GRB.OPTIMAL:
            value=sp.ObjVal;gradient={g:v.Pi for g,v in fix.items()}
            upper=min(upper,energy['energy_cost'].getValue()+value)
            mp.addConstr(theta>=value+gp.quicksum(gradient[g]*(energy['p'][g]-point[g]) for g in point),name=f'eq42_cut_{iteration}')
            cuts.append(dict(kind='optimality',point=point,value=value,gradient=gradient))
        elif sp.Status==GRB.INFEASIBLE:
            # 参考1030本：从原始行与实际变量界重建证书。预处理返回的
            # FarkasProof不一定包含还原后全部有限界贡献，不能直接当割截距。
            rhs=sum(row.FarkasDual*row.RHS for row in sp.getConstrs())
            coefficients={v.index:0. for v in sp.getVars()}
            for row in sp.getConstrs():
                expr=sp.getRow(row)
                for j in range(expr.size()):
                    coefficients[expr.getVar(j).index]+=row.FarkasDual*expr.getCoeff(j)
            bound_minimum=0.
            for v in sp.getVars():
                value=coefficients[v.index]
                if abs(value)<c['certificate_coefficient_tolerance']:continue
                bound=v.LB if value>0 else v.UB
                if not np.isfinite(bound):raise RuntimeError('Farkas原始行证书含非有限界')
                bound_minimum+=value*bound
            proof=bound_minimum-rhs;ray={g:v.FarkasDual for g,v in fix.items()}
            mp.addConstr(gp.quicksum(ray[g]*(energy['p'][g]-point[g]) for g in point)>=proof,name=f'eq43_cut_{iteration}')
            cuts.append(dict(kind='feasibility',point=point,proof=proof,solver_proof=sp.FarkasProof,ray=ray))
        else: raise RuntimeError(f'Benders子问题状态{sp.Status}')
        gap=(upper-lower)/max(1,abs(upper)) if np.isfinite(upper) else np.inf
        history.append(dict(scheme=scheme,iteration=iteration,lower_bound=lower,upper_bound=upper,relative_gap=gap,subproblem_status=sp.Status))
        sp.dispose()
        if np.isfinite(gap) and -c['feasibility_tolerance']<=gap<=c['benders_tolerance']:break
    else: raise RuntimeError('Benders未收敛')
    mp.dispose();return dict(history=pd.DataFrame(history),cuts=cuts,lower=lower,upper=upper)


def price_audit(data,results):
    """固定误差区间、预测风电与报价，仅扰动需求；左右导数保留退化信息。"""
    c=data['config'];eps=c['price_perturbation_mw'];rows=[]
    for scheme,base in results.items():
        for kind,key,dual in [('energy',i,float(base['energy_price'][i-1])) for i in range(1,15)]+[
                ('reserve',(a,d),float(base['reserve_price'][a,d])) for a in (1,2) for d in ('up','down')]:
            values=[]
            for sign in (-1,1):
                altered=deepcopy(data)
                if kind=='energy':altered['load'][key-1]+=sign*eps
                else:altered['requirements'][key]+=sign*eps
                result=solve(altered,scheme)
                if result['status']!=GRB.OPTIMAL:raise RuntimeError('价格微扰不可行')
                values.append((result['objective']-base['objective'])/(sign*eps*c['dt_hours']))
                result['model'].dispose()
            left,right=values
            rows.append(dict(scheme=scheme,kind=kind,key=str(key),dual_price=dual,left_price=left,right_price=right,
                nondifferentiable=abs(right-left)>c['price_audit_tolerance'],
                passed=left-c['price_audit_tolerance']<=dual<=right+c['price_audit_tolerance']))
    return pd.DataFrame(rows)


def collect(data,results,decompositions):
    c=data['config'];scens=[];lines=[];responses=[];energies=[];reserves=[];allocations=[];chis=[];segments=[];prices=[];costs=[];duals=[];price_components=[]
    for scheme,r in results.items():
        a,b,e=scenarios(r);scens.append(a);lines.append(b);responses.append(e)
        for g,p in r['p'].items():energies.append(dict(scheme=scheme,resource=g,area=data['area'][g],bus=data['bus'][g],power_mw=p))
        for (g,d),v in r['r'].items():reserves.append(dict(scheme=scheme,resource=g,area=data['area'][g],direction=d,reserve_mw=v))
        for (g,a,d),v in r['allocation'].items():allocations.append(dict(scheme=scheme,resource=g,source_area=data['area'][g],service_area=a,direction=d,reserve_mw=v))
        for (g,a,s),v in r['chi'].items():chis.append(dict(scheme=scheme,resource=g,service_area=a,error_sign=s,coefficient=v))
        for (g,k),v in r['e'].items():segments.append(dict(scheme=scheme,kind='energy',resource=g,area=data['area'][g],direction='',segment=k+1,offered_mw=c['energy_segment_mw'],price=c['energy_prices'][g][k],awarded_mw=v))
        for (g,d,k),v in r['q'].items():segments.append(dict(scheme=scheme,kind='reserve',resource=g,area=data['area'][g],direction=d,segment=k+1,offered_mw=c['reserve_segment_mw'] if not(g=='V10' and d=='down') else 0.,price=c['reserve_prices'][g][k],awarded_mw=v))
        for i,v in enumerate(r['energy_price'],1):prices.append(dict(scheme=scheme,kind='energy',bus=i,area=next(a for a,bs in data['areas'].items() if i in bs),direction='',price=v,demand_mw=np.nan))
        for (a,d),v in r['reserve_price'].items():prices.append(dict(scheme=scheme,kind='reserve',bus=np.nan,area=a,direction=d,price=v,demand_mw=data['requirements'][a,d]))
        for a in (1,2):
            ec=c['dt_hours']*sum(c['energy_prices'][g][k]*v for (g,k),v in r['e'].items() if data['area'][g]==a)
            up=c['dt_hours']*sum(c['reserve_prices'][g][k]*v for (g,d,k),v in r['q'].items() if data['area'][g]==a and d=='up')
            down=c['dt_hours']*sum(c['reserve_prices'][g][k]*v for (g,d,k),v in r['q'].items() if data['area'][g]==a and d=='down')
            costs.append(dict(scheme=scheme,area=a,energy_cost=ec,up_reserve_cost=up,down_reserve_cost=down,total_cost=ec+up+down))
        duals.extend(dict(scheme=scheme,**row) for row in r['network_duals'])
        # 价格分项保留约束来源：式(10)、式(29)/(32)及实验补充断面。
        balance_component=r['model'].getConstrByName('eq2_balance').Pi/c['dt_hours']
        for bus in range(1,15):
            parts={'base_line':0.,'robust_line':0.,'section':0.}
            for row in r['network_duals']:
                name=row['name']
                kind='base_line' if name.startswith('eq10_base_') else ('robust_line' if name.startswith('eq2932_robust_') else 'section')
                parts[kind]+=(row['upper_pi']+row['lower_pi'])*row['weights'][bus-1]/c['dt_hours']
            price_components.append(dict(scheme=scheme,bus=bus,balance_component=balance_component,
                base_line_component=parts['base_line'],robust_line_component=parts['robust_line'],
                section_component=parts['section'],reconstructed_price=balance_component+sum(parts.values()),
                nodal_price=r['energy_price'][bus-1]))
    frames=dict(scenarios=pd.concat(scens,ignore_index=True),scenario_lines=pd.concat(lines,ignore_index=True),responses=pd.concat(responses,ignore_index=True),
        energy_dispatch=pd.DataFrame(energies),reserve_awards=pd.DataFrame(reserves),allocations=pd.DataFrame(allocations),participation=pd.DataFrame(chis),
        segments=pd.DataFrame(segments),prices=pd.DataFrame(prices),regional_costs=pd.DataFrame(costs),network_duals=pd.DataFrame(duals),
        energy_price_components=pd.DataFrame(price_components))
    frames['congestion_table']=frames['scenario_lines'].groupby(['scheme','line','is_tie'],sort=False).agg(
        base_flow_mw=('base_flow_mw','first'),min_flow_mw=('flow_mw','min'),max_flow_mw=('flow_mw','max'),lower_mw=('lower_mw','first'),upper_mw=('upper_mw','first'),
        headroom_mw=('headroom_mw','min'),absolute_dual=('absolute_dual','max')).reset_index()
    table=frames['congestion_table'];table['active']=table.headroom_mw<=c['feasibility_tolerance'];table['economic_congestion']=table.absolute_dual>c['dual_tolerance']
    frames['benders_history']=pd.concat([v['history'] for v in decompositions.values()],ignore_index=True)
    # 同一个区域1零误差、区域2最大负误差场景；禁止每方案挑不同顶点。
    frames['transfer_comparison']=frames['scenarios'].query('error1_mw == 0').loc[lambda t:t.error2_mw==data['intervals'][2][0]].copy()
    checks=[]
    def check(name,value,bound=c['feasibility_tolerance']):checks.append(dict(check=name,value=float(value),tolerance=bound,passed=bool(value<=bound)))
    for scheme,r in results.items():
        sc=frames['scenarios'].query('scheme==@scheme');ln=frames['scenario_lines'].query('scheme==@scheme');bd=decompositions[scheme]
        components=frames['energy_price_components'].query('scheme==@scheme')
        check(scheme+'_nodal_price_components',abs(components.reconstructed_price-components.nodal_price).max())
        for field in ['balance_residual_mw','area_balance_residual_mw','angle_residual_mw','capacity_violation_mw','generator_violation_mw']:check(scheme+'_'+field,sc[field].max())
        check(scheme+'_line_violation',max(0.,-ln.headroom_mw.min()))
        check(scheme+'_section_violation',max(0.,sc.actual_tie_mw.max()-c['section_bounds_mw'][1],c['section_bounds_mw'][0]-sc.actual_tie_mw.min()))
        for g in r['p']:check(f'{scheme}_{g}_ramp',max(0.,abs(r['p'][g]-c['initial_power_mw'][g])-c['ramp_mw']))
        for g in r['p']:
            check(f'{scheme}_{g}_headroom',max(0.,r['p'][g]+r['r'].get((g,'up'),0)-c['thermal_max_mw']))
            check(f'{scheme}_{g}_footroom',max(0.,r['r'].get((g,'down'),0)-r['p'][g]))
        for g,d in r['r']:
            check(f'{scheme}_{g}_{d}_allocation',abs(sum(r['allocation'][g,a,d] for a in (1,2))-r['r'][g,d]))
            check(f'{scheme}_{g}_{d}_capacity',max(0.,r['r'][g,d]-3*c['reserve_segment_mw'],r['r'][g,d]-c['ramp_mw']))
        for a,d in data['requirements']:check(f'{scheme}_{a}_{d}_demand',max(0.,data['requirements'][a,d]-sum(r['allocation'][g,a,d] for g in c['reserve_resource_sets'][scheme]['ordinary_thermal']+c['reserve_resource_sets'][scheme]['virtual'])))
        check(scheme+'_cost_reconstruction',abs(frames['regional_costs'].query('scheme==@scheme').total_cost.sum()-r['objective']))
        check(scheme+'_LP_Benders',abs(bd['upper']-r['objective']),max(c['feasibility_tolerance'],abs(r['objective'])*c['benders_tolerance']))
        h=bd['history'];check(scheme+'_lower_monotone',max(0.,-h.lower_bound.diff().min()));check(scheme+'_upper_monotone',max(0.,h.upper_bound.replace([np.inf,-np.inf],np.nan).diff().max()))
        for k,cut in enumerate(bd['cuts']):
            if cut['kind']=='feasibility':violation=cut['proof']-sum(cut['ray'][g]*(r['p'][g]-cut['point'][g]) for g in r['p'])
            else:violation=cut['value']+sum(cut['gradient'][g]*(r['p'][g]-cut['point'][g]) for g in r['p'])-r['reserve_cost']
            check(f'{scheme}_cut_{k}_valid_at_full',max(0.,violation))
    if ('V10','up') in results['S2']['r']:
        check('S2_virtual_baseline',max(0.,results['S2']['r']['V10','up']-(c.get('virtual_baseline_mw',data['load'][9])-c['virtual_fixed_load_mw'])))
        check('S2_paired_GO_headroom',max(0.,results['S2']['p']['G2']+results['S2']['r']['V10','up']-c['thermal_max_mw'],results['S2']['r']['V10','up']-c['ramp_mw']))
    frames['acceptance']=pd.DataFrame(checks)
    r1,r2=results['S1'],results['S2'];tt=frames['congestion_table'];tr=frames['transfer_comparison'].set_index('scheme')
    p=frames['prices'];targets=[]
    def target(name,passed,detail):targets.append(dict(target=name,passed=bool(passed),detail=str(detail)))
    t1=tt.query('scheme=="S1" and is_tie');t2=tt.query('scheme=="S2" and is_tie')
    target('S1至少一条联络线经济阻塞',t1.economic_congestion.any(),int(t1.economic_congestion.sum()))
    target('S1三条联络线均经济阻塞',t1.economic_congestion.all(),int(t1.economic_congestion.sum()))
    target('两方案内部线路无阻塞',not tt.query('not is_tie').active.any(),tt.query('not is_tie').headroom_mw.min())
    target('S1区域1向区域2送电',tr.loc['S1','base_tie_mw']>0,tr.loc['S1','base_tie_mw'])
    p1=p.query('scheme=="S1" and kind=="energy"').groupby('area').price.mean()
    target('S1区域2平均能量价较高',p1[2]>p1[1]+c['price_tolerance'],p1.to_dict())
    target('S1区域2正备用价较高',r1['reserve_price'][2,'up']>r1['reserve_price'][1,'up']+c['price_tolerance'],r1['reserve_price'])
    target('S2虚拟备用中标',r2['r']['V10','up']>c['feasibility_tolerance'],r2['r']['V10','up'])
    reduction=tr.loc['S1','remote_up_mw']-tr.loc['S2','remote_up_mw']
    target('S2跨区实际正备用支援下降',reduction>c['feasibility_tolerance'],reduction)
    target('S2联合调度成本下降',r2['objective']<r1['objective']-c['feasibility_tolerance'],r1['objective']-r2['objective'])
    target('S2全网能量同价',np.ptp(r2['energy_price'])<=c['price_tolerance'],np.ptp(r2['energy_price']))
    margin=t2.headroom_mw/np.maximum(abs(t2.lower_mw),abs(t2.upper_mw))
    target('S2全部联络线至少10%余量',margin.min()>=c['headroom_fraction_target'],float(margin.min()))
    for a in (1,2):
        vals=p.query('scheme=="S1" and kind=="energy" and area==@a').price
        target(f'S1区域{a}内部能量同价',vals.max()-vals.min()<=c['price_tolerance'],float(vals.max()-vals.min()))
    frames['experiment_targets']=pd.DataFrame(targets)
    return frames


def formula_audit(notebook):
    """逐号保留原始LaTeX；适配说明不回写理论输入。"""
    import json,re
    text=''.join(json.loads(notebook.read_text())['cells'][2]['source'])
    originals={}
    blocks=re.findall(r'\$\$(.*?)\$\$',text,re.S)+re.findall(r'\\begin\{array\}.*?\\end\{array\}',text,re.S)
    for block in blocks:
        ids=re.findall(r'\((\d+)\)',block)
        if ids:originals.setdefault(int(ids[-1]),block.strip())
    groups=[(range(1,2),'分段报价乘中标容量乘时长；电能量只遍历全部火电，备用遍历本方案资源','add_energy / add_recourse','成本分项回算'),
      (range(2,3),'基准W=0，w^w解释为预测值；lambda不额外限制非负','add_energy:eq2_balance','基准及场景功率守恒'),
      (range(3,10),'火电出力空间与爬坡；虚拟资源用可削减基线限额且无负备用','add_energy / add_recourse','资源容量及调用后出力残差'),
      (range(10,11),'基准节点PTDF安全；线路与断面分别设独立双向限额','add_energy:eq10 / supplement_base_section','PTDF与相角法复核'),
      (range(11,12),'汇总基准、鲁棒及独立断面全部负荷相关行的乘子；按dt换算价格','solve:energy_price','节点负荷双向微扰'),
      (range(12,15),'按服务区域采购，容量跨区域分配求和等于资源总量','add_recourse:eq12 / eq13 / eq14','需求覆盖和不重复分配'),
      (range(15,21),'补全chi[g,a,sigma]；按新能源偏差方向分别归一；实际偏差加响应进入潮流，不叠加全量备用','add_recourse / scenarios','九个偏差顶点与资源响应重构'),
      (range(21,22),'原>=需求行Pi/dt为需求边际价，不等同于资源增发边际价','solve:reserve_price','区域需求双向微扰及左右导数'),
      (range(22,26),'误差在各区域内聚合；每区域一个风电节点；端点响应由该服务区域分配容量覆盖','prepare / add_recourse:eq24 / eq25','偏差上下端点容量覆盖'),
      (range(26,33),'按四个偏差符号区间由平衡潮流推导系数；统一线路下标；参考1030本采用y+ + y-=A的等价有符号分解','add_recourse:eq2932 / eq3031','顶点潮流与原始节点响应独立校验'),
      (range(33,38),'固定p的备用LP；全部x依赖通过无界出力复制变量的固定等式进入','benders:add_recourse / fix','完整LP与分解目标一致'),
      (range(38,40),'最优固定等式Pi为子问题次梯度','benders:optimality','完整LP最优点满足全部最优性割'),
      (range(40,41),'用原始行和实际变量界重构Farkas证书','benders:feasibility','割排除不可行点且不排除完整LP最优点'),
      (range(41,44),'主问题包含基准网络约束作为有效强化；追加最优性割和可行性割','benders / add_energy','上下界单调及最终间隙')]
    rows=[]
    for number in range(1,44):
        group=next(g for g in groups if number in g[0])
        rows.append(dict(formula_id=number,original_relation=originals.get(number,''),execution_relation=group[1],implementation=group[2],verification=group[3],authority='本轮用户确认的执行适配；原Markdown不改',symbols_units='功率/容量MW；费用元；时长h；边际价格元/(MW·h)'))
    if any(not r['original_relation'] for r in rows):raise ValueError('原式编号提取不完整')
    return pd.DataFrame(rows)


def run_experiment(config,notebook):
    """实验编排负责输出；计算与绘图配置分别在笔记本入口提供。"""
    import json,hashlib,sys
    from pathlib import Path
    out=Path(config['output_dir']);out.mkdir(parents=True,exist_ok=True)
    data=prepare(config);results={s:solve(data,s) for s in config['reserve_resource_sets']}
    if any(r['status']!=GRB.OPTIMAL for r in results.values()):raise RuntimeError('主实验不可行，请检查容量及能量边界')
    decompositions={s:benders(data,s) for s in results}
    frames=collect(data,results,decompositions);frames['price_audit']=price_audit(data,results)
    frames['formula_audit']=formula_audit(Path(notebook))
    # 原式和主配置的完整哈希，避免将旧试验误认本轮结果。
    frames['acceptance']=pd.concat([frames['acceptance'],pd.DataFrame([dict(check='价格双向微扰包络',value=int((~frames['price_audit'].passed).sum()),tolerance=0,passed=bool(frames['price_audit'].passed.all()))])],ignore_index=True)
    for name,frame in frames.items():frame.to_csv(out/f'{name}.csv',index=False)
    for s,r in results.items():
        r['model'].write(str(out/f'{s}_full.lp'))
        (out/f'{s}_benders_cuts.json').write_text(json.dumps(decompositions[s]['cuts'],ensure_ascii=False,indent=2)+'\n')
    (out/'simulation_parameters.json').write_text(json.dumps(config,ensure_ascii=False,indent=2)+'\n')
    hashes={str(p):hashlib.sha256(p.read_bytes()).hexdigest() for p in [Path(notebook),Path(__file__),Path(__file__).with_name('congestion_figures.py')]}
    md=[cell['source'] for cell in json.loads(Path(notebook).read_text())['cells'] if cell['cell_type']=='markdown']
    manifest=dict(python=sys.executable,gurobi=list(gp.gurobi.version()),input_sha256=hashlib.sha256(json.dumps(config,sort_keys=True).encode()).hexdigest(),
        source_sha256=hashes,markdown_sha256=hashlib.sha256(json.dumps(md,ensure_ascii=False).encode()).hexdigest(),
        calculation_passed=bool(frames['acceptance'].passed.all()),benders_iterations={s:len(v['history']) for s,v in decompositions.items()},
        total_cost={s:r['objective'] for s,r in results.items()},search_rerun=False)
    (out/'run_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2)+'\n')
    if not frames['acceptance'].passed.all():raise AssertionError(frames['acceptance'].query('not passed').to_string(index=False))
    return dict(data=data,results=results,benders=decompositions,frames=frames,out=out,manifest=manifest)
