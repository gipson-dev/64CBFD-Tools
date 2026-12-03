"""Execute the actual independent GNU links using the same semantic oracle."""
from dataclasses import replace
import json
from tools.experiments import game_actor_record_launch_15071fdc_compile as q
from tools.tests import game_actor_record_launch_15071fdc_guest as g
def main():
 raw=json.loads((q.O/'raw-linked-rebases.json').read_text());truth=json.loads((q.O/'normalized-linked-rebases.json').read_text());assert len(raw)==len(truth)==4
 names=('PLAYERS','SLOT','MODE','TAG','CONST','ENTRY','HELPER');saved={n:getattr(g,n)for n in names};executions=0
 try:
  for a,b in zip(raw,truth):
   assert a['entry']==b['entry']and a['places']==b['places'];s=a['places']
   g.PLAYERS=s['D_800CC2D0'];g.SLOT=s['D_800D154C'];g.MODE=s['D_800D1580'];g.TAG=s['D_800C3E78'];g.CONST=s['D_80099F48'];g.ENTRY=a['entry'];g.HELPER=s['func_1505E650']
   cases=[g.Case(),g.Case(tag=255,selected=-1,marker=0),g.Case(selected=-1,marker=1),g.Case(selected=24,marker=25,alias=2),g.Case(selected=25,marker=26),g.Case(mode=1,counter=113,mutation=3),g.Case(mode=1,counter=112,aux=255,mutation=1),g.Case(mode=1,counter=0x80000000,aux=1,height=0x7fc12345,alias=1),g.Case(f0=0x7f812345,f1=0x80000000,f2=1)]
   for c0 in cases:
    for phase in(0,8):
     c=replace(c0,phase=phase);initial=g.fixture(c);expected,calls,obs=g.reference(initial,c);models=[]
     for row in(a,b):
      m=g.Oracle(row['words'],initial,c,entry=g.ENTRY);saved_regs=m.r[:];m.run()
      assert g.public(m.memory)==g.public(expected)and m.calls==calls and m.observations==obs
      assert all(m.r[i]==saved_regs[i]for i in(*range(16,24),28,29,30,31));models.append(m);executions+=1
     assert g.visible(models[0])==g.visible(models[1])
 finally:
  for n,v in saved.items():setattr(g,n,v)
 return q.report('rebased-guest-screen',dict(function=q.FN,placement_groups=4,cases_per_group=18,executions=executions,actual_GNU_raw_and_original_streams=True,table_alias_family_kept_coincident=True,independent_slot_mode_tag_constant_and_helper=True,callee_saved_state_and_all_public_bytes_equal=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
