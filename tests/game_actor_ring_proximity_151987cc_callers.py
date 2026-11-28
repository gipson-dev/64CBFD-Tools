"""Execute the entire original ring updater with its real tick callback table."""
from pathlib import Path
from tools.experiments import game_actor_ring_proximity_151987cc_packet as target_packet
from dataclasses import replace
from unittest.mock import patch
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_actor_ring_proximity_151987cc_behavior as child
from tools.tests import game_actor_effect_update_15196748_guest as parent
PARENT=0x15196748;TABLE=0x8008f880
class Oracle(parent.Oracle):
 def __init__(self,*args,**kwargs):
  super().__init__(*args,**kwargs);self.fcsr=0x1000000
 def record_call(self,target):
  super().record_call(target)
  if target==child.ENTRY:assert self.calls[-1][1]==(parent.OWNER,)

def main():
 target_packet.prepare()
 rom=(R/'conker/conker.us.bin').read_bytes();body=rom[0x1c3bf8:0x1c3ffc];assert len(body)==1028
 table=rom[0x234340:0x23434c];assert struct.unpack('>3I',table)==(0x15198570,0x1519897c,child.ENTRY)
 (O/'original-parent.bin').write_bytes(body);(O/'original-callback-table.bin').write_bytes(table)
 words=struct.unpack('>257I',body);routes=child.streams();coverage=set();runs=0;results=set()
 saved_service=parent.service
 for cap,head,selector,width,offset,phase in itertools.product((2,4,7),(0,1),(-1,2),(0,10),(-1,0),(0,8)):
  c=child.Case(cap=cap,head=head,tail=(head+cap-1)%cap,count=cap-1,width=width,height=1,offset=offset,separation=0,active=1,phase=phase)
  pc=parent.Case(seed=0,cap=cap,head=head,tail=c.tail,count=c.count,flags=0,tick=0,dt=0,sound=-1,nop=-1,tick_callback=selector,mutations=0,stable=1,phase=phase)
  initial=parent.fixture(pc);extra=child.fixture(c)
  for address,value in extra.items():
   if child.ACTORS<=address<child.ACTORS+26*812 or child.COEF<=address<child.COEF+4:initial[address]=value
  parent.put(initial,parent.PAYLOAD,child.END)
  for i in range(cap):
   for axis in range(3):parent.put(initial,parent.RECORDS+36*i+4*axis,parent.read(extra,0x60000+36*i+4*axis))
  initial.update({TABLE+i:b for i,b in enumerate(table)})
  def service(m,case,target,args,home):
   if target!=child.ENTRY:return saved_service(m,case,target,args,home)
   expected=child.reference(m,c);m.update(expected);return 1
  with patch.object(parent,'service',service):wanted,calls,result=parent.reference(initial,pc)
  models=[]
  for name,w in routes:
   connected=dict(zip(range(child.ENTRY,child.ENTRY+len(w)*4,4),w))
   m=Oracle(words,initial,pc,entry=PARENT,connected=connected).run();models.append(m)
   assert child.public(m.memory,c)==child.public(wanted,c),('caller public',cap,head,selector,width,offset,name)
   assert m.calls==calls and m.r[2]==result==1,(m.calls,calls,result)
   assert sum(t==child.ENTRY for t,_ in m.calls)==(selector==2)
   coverage.update(m.visits);runs+=1;results.add((m.memory[parent.OWNER+0x2c],m.memory[parent.OWNER+0x2d]))
  assert all(child.state(m)==child.state(models[0])for m in models[2:])
 bad=list(routes[2][1]);assert bad[103]==0x24020001;bad[103]=0x24020000
 connected=dict(zip(range(child.ENTRY,child.ENTRY+len(bad)*4,4),bad));negative=Oracle(words,initial,pc,entry=PARENT,connected=connected).run()
 assert negative.r[2]==0 and any(t==child.ENTRY for t,_ in negative.calls)
 q=dict(connected_runs=runs,original_parent_words_pinned=257,parent_words_executed=len({pc for pc in coverage if PARENT<=pc<PARENT+1028}),child_words_executed=len({pc for pc in coverage if child.ENTRY<=pc<child.ENTRY+432}),actual_table_entries=3,actual_table_index=2,signed_selector_minus_one_skip=True,original_parent_consumes_nonzero_child_return=True,effective_zero_child_return_control=True,distinct_owner_results=len(results),other_parent_providers_explicitly_bounded=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
