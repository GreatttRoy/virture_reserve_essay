"""Check all eight three-consortium membership input sets without SCUC solves."""
import itertools

from .common import Progress
from .experiment_inputs import consortium_inputs
from .membership import select_active_consortia


def main():
    base=consortium_inputs()
    names=sorted(base['consortia'])
    progress=Progress(2*(2**len(names)),'联合体成员集合输入核验')
    for size in range(len(names)+1):
        for subset in itertools.combinations(names,size):
            active=set(subset)
            data=select_active_consortia(base,list(subset))
            inactive=set(names)-active
            expected_fixed={u for m in inactive for u in base['consortia'][m]['source']+base['consortia'][m]['destination']}
            assert set(data['consortia'])==active
            assert data['fixed_centers']==expected_fixed
            assert set(data['centers'])==set(base['centers'])
            assert {g.name for g in data['generators']}=={g.name for g in base['generators']}
            assert all(o['consortium'] in active for o in data['dc_offers'])
            assert all(g.consortium not in inactive for g in data['generators'])
            assert {m for m in data['markup']}==active
            assert {m for m in data['delivery_windows']}==active
            assert {o['generator'] for o in data['go_offers']}<=set(g.name for g in data['generators'] if g.consortium in active)
            progress.step(f'{list(subset) or "无联合体"}：非成员固定基线')
            flexible=select_active_consortia(base,list(subset),inactive_center_policy='flexible')
            assert flexible['fixed_centers']==set()
            assert flexible['consortia']==data['consortia']
            assert flexible['dc_offers']==data['dc_offers']
            assert flexible['links']==data['links']
            progress.step(f'{list(subset) or "无联合体"}：非成员可本地调度，但虚拟报价/链路不增加')


if __name__=='__main__':main()
