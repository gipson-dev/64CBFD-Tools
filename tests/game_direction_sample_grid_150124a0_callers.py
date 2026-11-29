"""Complete 38-word original parent, original target JAL, selected private child."""
from dataclasses import replace
from pathlib import Path
from tools.experiments import game_direction_sample_grid_150124a0_packet as target_packet
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_direction_sample_grid_150124a0_reference as g
PARENT=0x1500ed80;OTHER=0x15177410
class Oracle(g.Oracle):
 def record_call(self,t):
  if t in (OTHER,g.ENTRY):
   a=tuple(self.arguments(16))if t==OTHER else ();self.calls.append((t,a));self.events.append(('CALL',t,a))
  else:super().record_call(t)
 def hook(self,t):
  if t!=OTHER:return super().hook(t)
  assert self.calls[-1][1]==(1,0xd8,(-0xdac)&0xffffffff,0,0x4bb,0,15000,g.fp.bits(30.),0x4d,0xf,127,127,127,127,127,127)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=0xfedcba98
def main():
 target_packet.prepare()
 parent=struct.unpack('>38I',(O/'func_1500ED80-original.bin').read_bytes());frame=(-parent[0])&65535
 executions=0;ws=g.streams()
 for c in [g.Case(seed=s,outcome=o,status=t,mutation=m,phase=p)for s,o,t,m,p in itertools.product(range(4),(0,1),range(4),(0,1),(0,8))]:
  models=[]
  for w in ws:
   code=dict(zip(range(g.ENTRY,g.ENTRY+len(w)*4,4),w));q=Oracle(parent,c,connected=code,entry=PARENT);q.run()
   wanted,calls,_=g.reference(q.initial,replace(c,phase=c.phase-frame))
   assert g.public(q.memory)==wanted and q.calls[1:]==[(g.ENTRY,())]+calls
   assert all(q.r[i]==q.initial_gpr[i]for i in (*range(16,24),26,27,28,29,30,31))and q.f[20:]==q.initial_fpr[20:]
   models.append(q);executions+=1
  assert g.public(models[0].memory)==g.public(models[1].memory)and models[0].calls==models[1].calls
  assert g.literal_state(models[0])==g.literal_state(models[2])
 q=dict(executions=executions,complete_original_parent_words=38,frame=frame,other_16_word_provider_interface_checked=True,actual_target_JAL_executed=True,target_return_channel_consumed_by_parent=False,parent_incidental_V0_F0_forwarding_not_invented_as_C_return=True,source_installed=False,matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
