"""Extract local Cai appendix tables; keep source values separate from candidates."""
import re
import xml.etree.ElementTree as ET
from .common import ROOT,RESULTS,Progress,write_csv,write_json,sha256

SOURCE=ROOT/'refs/备用润色论文专用/11_cai_2023_optimization_model.pdf-d1388633-98aa-477c-962d-397c4e082bc5/full.md'


def table_rows(html):
    return [[ ''.join(c.itertext()).strip() for c in r.findall('td')]
            for r in ET.fromstring(html).findall('tr')]


def main():
    progress=Progress(3,'机组参数来源整理')
    content=SOURCE.read_text()
    tables=re.findall(r'<table>.*?</table>',content,re.S)
    physical=next(table_rows(t) for t in tables if '初始状态持续时间' in t)
    prices=next(table_rows(t) for t in tables if '第五段价格' in t)
    names=['pmax_MW','pmin_MW','ramp_up_MW_h','ramp_down_MW_h','min_up_h','min_down_h',
           'startup_CNY','initial_on','initial_power_MW','initial_duration_h']
    price_names=[f'energy_price_{i}_CNY_MWh' for i in range(1,6)]+['load_reserve_price_CNY_MWh','contingency_reserve_price_CNY_MWh']
    price_dict={r[0]:dict(zip(price_names,map(float,r[1:]))) for r in prices[1:]}
    records=[]
    for r in physical[1:]:
        if len(r)!=11:raise ValueError('Unexpected physical table width')
        records.append(dict(source_generator=r[0],**dict(zip(names,map(float,r[1:]))),
                            **price_dict[r[0]],source_table='A1/A2',source_file=str(SOURCE.relative_to(ROOT)),source_sha256=sha256(SOURCE)))
    if len(records)!=23:raise ValueError('Unexpected source generator count')
    write_csv(RESULTS/'generator_source_Cai_A1_A2.csv',records)
    progress.step('提取 23 台原始机组及五段报价')
    mapping={'A1':(1,1,'CRVRC-1'),'A2':(2,1,'CRVRC-2'),'A5':(5,1,'CRVRC-3'),
             'B1':(3,2,''),'B3':(4,2,''),'C1':(6,3,''),'C2':(8,3,''),'C3':(14,3,'')}
    candidates=[]
    for record in records:
        name=record['source_generator']
        if name not in mapping:continue
        bus,region,consortium=mapping[name]
        row=dict(record)
        for col in ['pmax_MW','pmin_MW','ramp_up_MW_h','ramp_down_MW_h','initial_power_MW','startup_CNY']:
            row[col]*=.4
        row.update(generator=name,bus=bus,region=region,consortium=consortium,
                   capacity_ramp_startup_scale=.4,energy_segment_width_MW=row['pmax_MW']/5,
                   parameter_status='candidate_requires_initial_dispatch_and_network_calibration',
                   research_changes='8-unit subset; bus mapping; 0.4 scaling; equal-width five energy segments')
        candidates.append(row)
    write_csv(RESULTS/'generator_candidates.csv',candidates)
    progress.step('保存 8 台候选机组，原始值和研究缩放分开')
    write_json(RESULTS/'generator_parameter_provenance.json',dict(source=str(SOURCE.relative_to(ROOT)),
        source_sha256=sha256(SOURCE),source_tables=['A1','A2'],source_units=23,candidate_units=8,
        total_candidate_capacity_MW=sum(r['pmax_MW'] for r in candidates),
        fixed_across_scenarios=True,status='NOT_FINAL_CALIBRATION',
        remaining=['Verify extracted values against publication PDF before final citation',
                   'Initialize feasible dispatch for the modified load/network; do not copy incompatible original initial outputs',
                   'Calibrate finite line limits and reserve requirement before main comparisons',
                   'Equal energy block widths are research settings, not provided by extracted A2 prices'],
        note='No claim that the source 3xIEEE39 experiment is reproduced; topology and selected resources are modified.'))
    progress.step('记录引用范围及未完成标定项')


if __name__=='__main__':main()
