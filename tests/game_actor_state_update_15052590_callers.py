"""Actual direct/indirect entry windows and fixed one-word actor input ABI."""
from tools.experiments import game_actor_state_update_15052590_match as p
from tools.tests import game_actor_state_update_15052590_guest as g
import json,struct
from dataclasses import replace
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments.game_framebuffer_outline_15040fcc_registers import effects
def main():
 rows=json.loads((p.O/'original-callers.json').read_text());rom=(p.R/'conker/conker.us.bin').read_bytes();streams=g.programs();count=0;observed=[]
 class Window(g.Machine):
  def record_call(self,target):
   if target==g.ENTRY:self.entries.append(tuple(self.arguments(1)));return
   super().record_call(target)
 for row in rows:
  call=int(row['call_VA'],16);at=call-0x15000000+0x2d4b0;words=struct.unpack_from('>2I',rom,at)
  for c in (g.Case(),g.Case(flags=0x80,mutation=31,phase=8,rm=3,seed=7),g.Case(mode=1,gate=0),g.Case(mode=1,abort=-1),g.Case(stun=0,kind=255,final=-1)):
   models=[]
   for target in streams:
    m=Window(words,c,entry=call);m.entries=[];m.r[16]=m.before[16]=g.ACTOR;m.r[4]=g.ACTOR;m.code.update(dict(zip(range(g.ENTRY,g.ENTRY+464,4),target)));m.code[call+8]=0;m.code=WindowCode(m.code,m);m.code.ends=(call+8,)
    expected,calls,obs,env=g.reference(m.initial,c)
    try:m.run();raise AssertionError('Caller window did not stop')
    except WindowBoundary:pass
    assert m.entries==[(g.ACTOR,)] and m.calls==calls and m.observations==obs and g.public(m.memory)==g.public(expected) and m.env.value()==env
    assert m.r[29]==g.STACK+c.phase and m.r[16:24]==m.before[16:24] and m.f[20:]==m.before_f[20:];models.append(m);count+=1
   assert all((m.memory,m.r,m.f,m.calls,m.observations,m.trace)==(models[0].memory,models[0].r,models[0].f,models[0].calls,models[0].observations,models[0].trace) for m in models[1:])
  observed.append(dict(function=row['function'],call_VA=row['call_VA'],delay_word=hex(words[1])))
 # Include the real pointer-table loads and JALR, rather than injecting a call.
 first=0x1504ab10;end=0x1504ab34;at=first-0x15000000+0x2d4b0;window=struct.unpack_from('>9I',rom,at);indirect=0
 for state,c in ((2,g.Case()),(17,g.Case(flags=0x80,mutation=31,seed=7,phase=8,rm=3))):
  for target in streams:
   m=Window(window,c,entry=first);m.entries=[];m.r[16]=m.before[16]=g.ACTOR;g.put(m.memory,g.ACTOR,state);g.put(m.memory,0x80086014+state*4,g.ENTRY);m.initial=dict(m.memory);m.code.update(dict(zip(range(g.ENTRY,g.ENTRY+464,4),target)));m.code[end]=0;m.code=WindowCode(m.code,m);m.code.ends=(end,);expected,calls,obs,env=g.reference(m.initial,c)
   try:m.run();raise AssertionError('Dispatcher window did not stop')
   except WindowBoundary:pass
   assert m.entries==[(g.ACTOR,)] and m.calls==calls and m.observations==obs and g.public(m.memory)==g.public(expected) and m.env.value()==env;assert m.r[16]==g.ACTOR and m.r[29]==g.STACK+c.phase;indirect+=1
 # Read-before-definition proof over every actual target path, including
 # branch-likely delay behavior and all opaque provider clobber boundaries.
 words=streams[0];assert words[1]==0xafb00020 and words[2]==0x00808025 and words[-4]==0x8fb00020
 todo=[(0,frozenset((0,4,16,29,31)),frozenset())];seen=set();returns=set()
 def step(i,gr,fr):
  reads,writes,freads,fwrites,_,_=effects(words[i]);assert reads<=gr and freads<=fr,(i,reads-gr,freads-fr);return gr|writes,fr|fwrites
 while todo:
  i,gr,fr=todo.pop()
  if (i,gr,fr) in seen:continue
  seen.add((i,gr,fr));gr,fr=step(i,gr,fr);w=words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
  if op==3:
   gr,fr=step(i+1,gr,fr);todo.append((i+2,gr|frozenset((1,2,3,*range(4,16),24,25,31)),fr|frozenset(range(20))));continue
  if op==0 and fn==8:step(i+1,gr,fr);returns.add(i);continue
  if op in (4,5,20,21) or op==17 and rs==8:
   dg,df=step(i+1,gr,fr);dest=i+1+(((w&65535)^32768)-32768)
   if op in (4,20) and rs==rt:todo.append((dest,dg,df))
   elif op in (5,21) and rs==rt:todo.append((i+2,gr,fr))
   else:todo.extend(((dest,dg,df),(i+2,gr,fr) if op in (20,21) or op==17 and rt&2 else (i+2,dg,df)))
  else:todo.append((i+1,gr,fr))
 assert returns=={114};report=dict(function=p.FN,actual_direct_call_windows=observed,direct_window_executions=count,actual_table_dispatch_executions=indirect,table_indices=[2,17],table_addresses=['0x8008601C','0x80086058'],original_JALR='0x1504AB2C',only_A0_SP_RA_semantic_entry_inputs=True,incoming_S0_only_saved_then_replaced_with_A0_and_restored=True,read_before_definition_CFG_states=len(seen),C_caller_void_SDK_actor_boundary=True,complete_unrelated_parent_functions_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'callers.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
