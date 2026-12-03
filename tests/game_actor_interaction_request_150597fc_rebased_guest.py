"""N194 execute actual GNU-linked raw and retail streams at independent globals."""
from dataclasses import replace
import json
from tools.experiments import game_actor_interaction_request_150597fc_compile as q
from tools.tests import game_actor_interaction_request_150597fc_guest as g
def main():
    raw=json.loads((q.O/'raw-linked-rebases.json').read_bytes());truth=json.loads((q.O/'normalized-linked-rebases.json').read_bytes());assert len(raw)==len(truth)==4
    names=('PLAYERS','COUNT','MASK','CURRENT','ENTRY','HELPER');saved={n:getattr(g,n) for n in names};executions=0
    try:
        for a,b in zip(raw,truth):
            assert a['entry']==b['entry'] and a['places']==b['places'];s=a['places']
            g.PLAYERS=s['D_800CC2D0'];g.COUNT=s['D_8008FD8C'];g.MASK=s['D_800CC268'];g.CURRENT=s['D_800C3E78'];g.ENTRY=a['entry'];g.HELPER=s['func_1505959C']
            cases=[g.Case(),g.Case(count=0),g.Case(count=255,tag=255),g.Case(count=26,mask=1<<25,eligible=25,mutation=1),g.Case(count=127,mask=1<<30,eligible=126),g.Case(gate=8),g.Case(identity=0xa8,byte128=1),g.Case(fa=0x7fc12345),g.Case(alias=1,actor_mode=1),g.Case(alias=2)]
            for c0 in cases:
                for phase in (0,8):
                    c=replace(c0,phase=phase);initial=g.fixture(c);expected,calls,obs=g.reference(initial,c);models=[]
                    for row in (a,b):
                        m=g.Oracle(row['words'],initial,c,entry=g.ENTRY);saved_regs=m.r[:];m.run()
                        assert g.public(m.memory)==g.public(expected) and m.calls==calls and m.observations==obs
                        assert all(m.r[i]==saved_regs[i] for i in (*range(16,24),28,29,30,31));models.append(m);executions+=1
                    assert g.visible(models[0])==g.visible(models[1])
    finally:
        for n,v in saved.items():setattr(g,n,v)
    return q.report('rebased-guest-screen',dict(function=q.FN,placement_groups=4,cases_per_group=20,executions=executions,actual_GNU_raw_and_original_streams=True,independently_disjoint_globals=True,callee_saved_state_and_all_public_bytes_equal=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
