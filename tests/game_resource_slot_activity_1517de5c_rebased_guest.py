"""Execute the actual GNU-linked raw and original streams at independent parents."""
import json,struct
from tools.experiments import game_resource_slot_activity_1517de5c_compile as q
from tools.tests import game_resource_slot_activity_1517de5c_guest as g
from tools.experiments.game_actor_classifier_candidates import sections
def main():
 saved={n:getattr(g,n) for n in ('ENTRY','HELPER','DEST','SLOTS','COUNT','ACTOR','VIEWPTR','REGIONS')};count=0
 try:
  for row in json.loads((q.O/'raw-linked-rebases.json').read_bytes()):
   s=row['places'];g.ENTRY=row['entry'];g.HELPER=s['func_1517BBAC'];g.DEST=s['D_800DD478'];g.SLOTS=s['D_800DDA90'];g.COUNT=s['D_800DDD20'];g.ACTOR=s['D_800CC2D0'];g.VIEWPTR=s['D_800DBFF0']
   g.REGIONS=((g.DEST,1560),(g.SLOTS,240),(g.COUNT,4),(g.ACTOR,0x32c),(g.VIEWPTR,4),(g.VIEW,0x9a0),(g.OTHER,0x9a0))
   at,text=sections(q.O/('rebase-'+str(row['group'])+'-original.elf'))['.text'];assert at==g.ENTRY;original=struct.unpack('>128I',text[:512])
   for c in (g.Case(gate=0),g.Case(mode=0),g.Case(mode=15,state=128,float_case=6),g.Case(gate=0x10000,mode=7,state=255,phase=8,float_case=9)):
    initial=g.fixture(c);expected,calls,observations=g.reference(initial,c);models=[]
    for words in (original,tuple(row['words'])):
     m=g.Oracle(words,initial,c,entry=g.ENTRY);m.run();assert g.public(m.memory)==g.public(expected) and m.calls==calls and m.observations==observations;models.append(m);count+=1
    assert g.visible(models[0])==g.visible(models[1])
 finally:
  for n,v in saved.items():setattr(g,n,v)
 return q.report('rebased-guest-screen',dict(function=q.FN,executions=count,groups=4,actual_GNU_raw_relocation_order=True,independent_parent_carry_boundaries=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
