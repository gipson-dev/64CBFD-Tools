"""Execute actual linked code with independent globals and real parent aliases."""
import json
from tools.experiments import game_vertical_motion_1505a770_compile as q
from tools.tests import game_vertical_motion_1505a770_guest as g
def main():
    rows=json.loads((q.O/'linked-rebases.json').read_bytes());saved={n:getattr(g,n) for n in ('ACTOR','TIME_STORAGE','STEP_STORAGE','POOL','REGIONS','ENTRY')};executions=0
    try:
        for group in range(4):
            original=next(r for r in rows if r['group']==group and r['label']=='original');raw=next(r for r in rows if r['group']==group and r['label']=='raw-real-object');assert original['words']==raw['words'];s=original['places']
            g.ENTRY=original['entry'];g.TIME_STORAGE=s['D_800D1550'];g.STEP_STORAGE=s['D_800994DC'];g.POOL=s['D_800994E0']
            for mode in range(3):
                g.ACTOR=0x30000 if mode==0 else g.TIME_STORAGE-32 if mode==1 else g.STEP_STORAGE-24
                g.REGIONS=((g.ACTOR,812),(g.OTHER,812),(g.TIME_STORAGE,4),(g.STEP_STORAGE,4),(g.POOL,16))
                for c in (g.Case(),g.Case(time=g.bits(-.25),velocity=g.bits(-501.)),g.Case(time=0,gate=g.bits(1.),velocity=g.bits(-1000.)),g.Case(gravity=0x7fc12345),g.Case(time=g.bits(.45),gate=g.bits(1.))):
                    initial=g.fixture(c);expected,_,_=g.reference(initial,c);models=[]
                    for row in (original,raw):
                        m=g.Oracle(row['words'],initial,c,entry=g.ENTRY);m.run();assert g.public(m.memory)==g.public(expected);models.append(m);executions+=1
                    assert g.full(models[0])==g.full(models[1])
    finally:
        for n,v in saved.items():setattr(g,n,v)
    return q.report('rebased-guest-screen',dict(function=q.FN,executions=executions,placement_groups=4,actor_parent_modes=3,actual_linked_raw_and_original_streams=True,time_alias_velocity_and_step_alias_height=True,all_full_machine_states_equal=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
