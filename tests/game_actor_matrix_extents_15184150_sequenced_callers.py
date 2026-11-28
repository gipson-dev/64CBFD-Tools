"""Connect the complete original distance gate to the complete recovered child."""
from pathlib import Path
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_packet as target_packet
from dataclasses import replace
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_actor_matrix_extents_15184150_sequenced_guest as child
PARENT=0x15184df0;CALL=0x15184eec;NORM=0x150ad9a0;STATE=0x800dbff0;COEF=0x800a7378;NEAR=0x800d3688;FAR=0x800d368c
class Code(dict):
 def __init__(self,original,owner):super().__init__(original);self.original=original;self.owner=owner
 def __getitem__(self,pc):
  if pc==CALL+8 and self.owner.poison is not None:self.owner.r[2]=self.owner.poison
  return self.original[pc]

def fixture(c,record):
 m=child.fixture(c);base=(0x70000,0x80070000,0xfffca000)[c.realm];child.put(m,STATE,base)
 for row,i in itertools.product(range(3),range(3)):child.put(m,child.U(base+row*2464+760+i*4),child.cases.bits((1.5,-3.25,4.5)[i]+row))
 for p,v in((COEF,0x3fa66666),(NEAR,0x40500000),(FAR,0xc1880000)):child.put(m,p,v)
 return m

def reference(initial,c,record,distance):
 m=dict(initial);actor,_,_=child.bases(c);base=child.read(m,STATE);args=tuple(child.U(int(child.cases.floating(child.cases.bits(child.cases.floating(child.read(m,child.U(actor+20+i*4)))-child.cases.floating(child.read(m,child.U(base+record*2464+760+i*4)))))))for i in range(3));calls=[(NORM,args)]
 if child.cases.signed(distance)>=2001:child.put(m,NEAR,0);child.put(m,FAR,child.read(m,NEAR));return m,0,calls
 m,inside=child.reference(m,c);calls.append((child.ENTRY,(child.U(c.actor),*child.pointers(c))));calls.extend(inside);scale=child.cases.floating(child.read(m,COEF))
 for p in child.pointers(c):child.put(m,p,child.cases.bits(child.cases.floating(child.read(m,p))*scale))
 answer=child.U(distance)
 if any(child.cases.floating(child.read(m,p))==0. for p in child.pointers(c)):child.put(m,NEAR,0);child.put(m,FAR,child.read(m,NEAR));answer=0
 return m,answer,calls

def machine(parent,words,c,record,distance,poison=None):
 initial=fixture(c,record);wanted,answer,calls=reference(initial,c,record,distance);connected={child.ENTRY+4*i:w for i,w in enumerate(words)};m=child.Oracle(parent,c,initial,entry=PARENT,connected=connected,arguments=(child.U(c.actor),record,*child.pointers(c)));m.poison=poison;m.code=Code(m.code,m);original_record=m.record_call;original_hook=m.hook
 def record_call(t):
  if t in(NORM,child.ENTRY):
   args=tuple(map(child.U,m.arguments(3 if t==NORM else 4)));m.calls.append((t,args));m.events.append(('CALL',t,args))
  else:original_record(t)
 def hook(t):
  if t!=NORM:return original_hook(t)
  for i in range(4):child.put(m.memory,m.r[29]+4*i,0xb5000000+i)
  for reg in(1,2,3,*range(4,16),24,25):m.r[reg]=0xa5000000+reg
  m.f[:20]=[0xa5000000+i for i in range(20)];m.hi,m.lo=0xa5000010,0xa5000011;m.r[2]=child.U(distance)
 m.record_call=record_call;m.hook=hook;m.run()
 assert child.public(m.memory)==child.public(wanted)and m.r[2]==answer and m.calls==calls,(c,record,hex(child.U(distance)),m.calls,calls,m.r[2],answer)
 assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:]
 return m

def main():
 target_packet.prepare()
 parent=list(struct.unpack('>109I',(O/'func_15184DF0-original.bin').read_bytes()));routes=child.streams();raw=child.objects.bound(O/'selected-owner.o');seen=set();rows=[]
 for i,(count,pattern,alias,distance,mutation,phase)in enumerate(itertools.product((0,2,8),(0,1,2,6),range(12),(0x80000000,0xffffffff,0,1,2000,2001,0x7fffffff),(0,1),(0,8))):rows.append((child.cases.Case((0,1,25)[i%3],(0,59,117,186)[i%4],1,0,count,alias,mutation,pattern,phase,i%3),(i//3)%3,distance))
 for i,(gate_has,alias,mutation,phase)in enumerate(itertools.product(((1,1),(0,0),(255,1)),(0,3,4),(0,1),(0,8))):
  gate,has=gate_has;rows.append((child.cases.Case((0,1,25)[i%3],(0,59,186)[i%3],has,gate,2,alias,mutation,1,phase,i%3),i%3,1))
 for c,record,distance in rows:
  models=[machine(parent,ws,c,record,distance)for _,ws in routes];assert all(child.state(m)==child.state(models[0])for m in models[1:]);seen.update(models[0].visits)
  m=machine(parent,raw,c,record,distance);assert child.public(m.memory)==child.public(models[0].memory)and m.r==models[0].r and m.f==models[0].f and child.public_trace(m)==child.public_trace(models[0])
 c=child.cases.Case(1,59,1,0,2,0,0,1,0,0);baseline=machine(parent,routes[0][1],c,1,1);poisons=[]
 for value in(0,0xffffffff,0x7fc00000):m=machine(parent,routes[0][1],c,1,1,value);assert child.state(m)==child.state(baseline);poisons.append(hex(value))
 controls=[]
 for label,index,value in(('wrong-z-pointer',parent.index(0x8fa70038),0x8fa70034),('lost-saved-distance',95,0)):
  bad=parent[:];bad[index]=value
  try:machine(bad,routes[0][1],c,1,1)
  except AssertionError:controls.append(label)
  else:raise AssertionError(('Ineffective caller control',label))
 parent_seen={(p-PARENT)//4 for p in seen if PARENT<=p<PARENT+436};child_seen={(p-child.ENTRY)//4 for p in seen if child.ENTRY<=p<child.ENTRY+536};assert parent_seen==child.CFG(parent)and child_seen==child.CFG(routes[0][1]),(sorted(child.CFG(parent)-parent_seen),sorted(child.CFG(routes[0][1])-child_seen))
 q=dict(original_parent_words_pinned=109,original_parent_reachable_words_executed=len(parent_seen),parent_retained_unreachable_word_indices=sorted(set(range(109))-parent_seen),complete_original_parent_qualified=True,child_reachable_words_executed=len(child_seen),caller_cases=len(rows),connected_normalized_executions=4*len(rows),connected_raw_public_equivalence_cases=len(rows),four_original_argument_words_qualified=True,child_return_ignored=True,child_return_poison_values_ignored=poisons,caller_saved_distance_return_preserved=True,all_three_outputs_checked=True,effective_controls=controls,norm_and_count_providers_opaque=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()