"""Connect the original 17-word table/argument/return window to both bodies."""
from pathlib import Path
from tools.experiments import game_state_command_update_150f5a54_packet as target_packet
from dataclasses import replace
import json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT;from tools.tests import game_state_command_update_150f5a54_reference as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
START,AFTER,CONTINUE,CLEANUP,END,TABLE=0x15030578,0x150305a0,0x150305bc,0x15030158,0x15030a94,0x800841c0
class Code(WindowCode):
 def __getitem__(self,pc):
  if pc in self.ends:self.owner.boundary=pc
  if pc==AFTER:
   self.owner.return_hits+=1
   if self.owner.poison is not None:self.owner.r[2]=self.owner.poison
  return super().__getitem__(pc)
class Oracle(g.Oracle):
 def __init__(self,window,child,c,initial,poison=None):
  super().__init__(window,c,memory=initial,entry=START,connected=dict(zip(range(g.ENTRY,g.ENTRY+4*len(child),4),child)),args=())
  node,actor,*_=g.addresses(c);self.r[17]=node;self.r[19]=actor;self.r[18]=0;self.before=self.r[:];self.poison=poison;self.return_hits=0;self.code=Code(self.code,self);self.code.ends=(CONTINUE,END)
 def record_call(self,t):
  assert t in(g.ENTRY,CLEANUP),hex(t);args=tuple(self.arguments(2));node,actor,*_=g.addresses(self.c)
  assert args==((node,actor)if t==g.ENTRY else(node,0)),('Actual callback/cleanup arguments',hex(t),args)
  self.calls.append((t,args))
 def hook(self,t):
  assert t==CLEANUP
  for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
def run(m):
 try:m.run()
 except WindowBoundary:return m
 raise AssertionError('Connected caller did not reach its pinned boundary')
def main():
 target_packet.prepare()
 parent=(O/'func_15030468-original.bin').read_bytes();rom=(R/'conker/conker.us.bin').read_bytes();assert parent==rom[0x5d918:0x5dfa4]and len(parent)==419*4
 body=(O/'original-parent-window.bin').read_bytes();assert body==parent[START-0x15030468:CONTINUE-0x15030468];window=list(struct.unpack('>17I',body))
 table=(O/'original-table.bin').read_bytes();elf=(O/'baseline/conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,TABLE,108);assert table==rom[0x228c80:0x228cec]==elf[at:at+108]
 assert struct.unpack_from('>I',table,21*4)[0]==g.ENTRY
 blob,refs=g.payload(O/'selected-owner.o','func_150F5A54');assert not refs;raw=list(struct.unpack('>109I',blob));retail=list(struct.unpack('>109I',(O/'original-function.bin').read_bytes()))
 streams=[retail,raw]
 if(O/'pad-screen/selected-generic.o').is_file():
  from tools.experiments import game_state_command_update_150f5a54_objects as objects
  normalized=objects.bound(O/'pad-screen/selected-generic.o');assert normalized==retail;streams=[retail,normalized,raw]
 rows=[replace(c,seed=i)for i,c in enumerate(g.cases()[::5])];seen=set();executions=0
 for c in rows:
  initial=g.fixture(c);node,actor,*_=g.addresses(c);initial[node+7]=21;initial.update({TABLE+i:v for i,v in enumerate(table)});g.put(initial,g.STACK+c.phase+0x2c8,0x90000)
  expected=g.reference(initial,c)[0];models=[]
  for ws in streams:
   m=run(Oracle(window,ws,c,initial));assert m.return_hits==1 and m.r[18]==0 and m.boundary==CONTINUE,('Boundary',c,m.return_hits,m.r[18],getattr(m,'boundary',None),m.current_pc)
   assert g.public(m.memory)==expected and m.calls==[(g.ENTRY,(node,actor))]
   assert m.r[29]==g.STACK+c.phase and all(m.r[j]==m.before[j]for j in(*range(16,24),28,29,30))and m.f[20:]==m.before_f[20:]
   models.append(m);seen.update(p for p in m.visits if START<=p<CONTINUE);executions+=1
  a=models[0]
  if len(models)==3:assert(a.memory,a.r,a.trace,a.f,a.fcsr,a.hi,a.lo)==(models[1].memory,models[1].r,models[1].trace,models[1].f,models[1].fcsr,models[1].hi,models[1].lo)
  for b in models[1:]:assert(a.memory,a.trace,a.f,a.fcsr,a.hi,a.lo)==(b.memory,b.trace,b.f,b.fcsr,b.hi,b.lo)
 # A nonzero return must take the original cleanup route. The separate zero
 # callback-index gate skips invocation and retains the caller's prior S2=0.
 controls=[]
 for poison in(1,0x80000000,0xffffffff):
  c=g.Case();initial=g.fixture(c);initial[g.NODE+7]=21;initial.update({TABLE+i:v for i,v in enumerate(table)});g.put(initial,g.STACK+0x2c8,0x90000)
  m=run(Oracle(window,retail,c,initial,poison));assert m.boundary==END and m.calls==[(g.ENTRY,(g.NODE,g.ACTOR)),(CLEANUP,(g.NODE,0))]and m.r[17]==0x90000 and m.return_hits==1
  seen.update(p for p in m.visits if START<=p<CONTINUE);controls.append(poison)
 c=g.Case();initial=g.fixture(c);initial[g.NODE+7]=0;initial.update({TABLE+i:v for i,v in enumerate(table)});m=run(Oracle(window,retail,c,initial));assert not m.calls and m.return_hits==0 and m.boundary==CONTINUE
 assert seen==set(range(START,CONTINUE,4))
 q=dict(original_parent_words_pinned=419,original_parent_window_words_executed=17,all17_window_words_visited=True,complete_parent_execution_claimed=False,current_parent_still_placeholder=True,callback_table='D_800841C0',table_entries=27,index=21,actual_callback_argument_words=2,return_consumed_into_S2=True,cases=len(rows),streams=len(streams),connected_executions=executions,nonzero_return_cleanup_controls=controls,zero_callback_index_gate=True,normalized_literal_complete_caller_states_equal=len(streams)==3,complete_memory_trace_FP_agree_between_original_and_raw=True,cleanup_provider_opaque=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'callers.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
