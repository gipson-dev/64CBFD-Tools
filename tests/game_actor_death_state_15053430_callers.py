"""Original JAL/delay windows and branch-delay-aware semantic entry ABI."""
from tools.experiments import game_actor_death_state_15053430_match as p
from tools.tests import game_actor_death_state_15053430_guest as g
import json,struct
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments.game_framebuffer_outline_15040fcc_registers import effects
def main():
 rows=json.loads((p.O/'original-callers.json').read_text());rom=(p.R/'conker/conker.us.bin').read_bytes();streams=g.programs();count=0;observed=[]
 class Window(g.Machine):
  def record_call(self,target):
   if target==g.ENTRY:self.entries.append(tuple(self.arguments(1)));return
   super().record_call(target)
 for row in rows:
  call=int(row['call_VA'],16);at=call-0x15000000+0x2d4b0;words=struct.unpack_from('>2I',rom,at);actor_register=4
  if words[1]:
   w=words[1];assert w>>26==0 and w&63==37 and w>>11&31==4 and w>>16&31==0;actor_register=w>>21&31
  for c in (g.Case(),g.Case(identity=255),g.Case(counter=1),g.Case(flags=0x64,answer=2,mutation=15,phase=8,rm=3,seed=7),g.Case(flags=4,answer=1)):
   models=[]
   for target in streams:
    m=Window(words,c,entry=call);m.entries=[];m.r[16]=m.before[16]=g.ACTOR;m.r[17]=m.before[17]=g.ACTOR;m.r[4]=g.ACTOR;m.r[actor_register]=g.ACTOR;m.code.update(dict(zip(range(g.ENTRY,g.ENTRY+4*len(target),4),target)));m.code[call+8]=0;m.code=WindowCode(m.code,m);m.code.ends=(call+8,);expected,calls,obs,env,value=g.reference(m.initial,c)
    try:m.run();raise AssertionError('Caller window did not stop')
    except WindowBoundary:pass
    except Exception:
     print(json.dumps(dict(failed_caller=row['function'],case=str(c),target_words=len(target),call_words=[hex(w) for w in words],pc=hex(m.current_pc),registers=[hex(v) for v in m.r],entries=m.entries,calls=m.calls,last_accesses=m.trace[-12:])),flush=True);raise
    assert m.entries==[(g.ACTOR,)] and m.calls==calls and m.observations==obs and g.public(m.memory)==g.public(expected) and m.env.value()==env and m.r[2]==value;assert m.r[29]==g.STACK+c.phase and m.r[16:24]==m.before[16:24] and m.f[20:]==m.before_f[20:];models.append(m);count+=1
   a=models[0]
   for b in models[1:]:assert (a.memory,a.r,a.f,a.calls,a.observations,a.trace)==(b.memory,b.r,b.f,b.calls,b.observations,b.trace)
  observed.append(dict(function=row['function'],call_VA=row['call_VA'],delay_word=hex(words[1]),incoming_actor_GPR=actor_register))
 words=streams[0];assert words[1]==0xafb00020 and words[2]==0x00808025 and words[-4]==0x8fb00020;todo=[(0,frozenset((0,4,16,29,31)),frozenset())];seen=set();returns=set();visited=set()
 def step(i,gr,fr):
  reads,writes,freads,fwrites,_,_=effects(words[i]);assert reads<=gr and freads<=fr,(i,reads-gr,freads-fr);visited.add(i);return gr|writes,fr|fwrites
 while todo:
  i,gr,fr=todo.pop()
  if (i,gr,fr) in seen:continue
  seen.add((i,gr,fr));gr,fr=step(i,gr,fr);w=words[i];op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
  if op==3:gr,fr=step(i+1,gr,fr);todo.append((i+2,gr|frozenset((1,2,3,*range(4,16),24,25,31)),fr|frozenset(range(20))));continue
  if op==0 and fn==8:step(i+1,gr,fr);returns.add(i);continue
  if op in (4,5,20,21):
   dg,df=step(i+1,gr,fr);dest=i+1+(((w&65535)^32768)-32768)
   if op in (4,20) and rs==rt:todo.append((dest,dg,df))
   elif op in (5,21) and rs==rt:todo.append((i+2,gr,fr))
   else:todo.extend(((dest,dg,df),(i+2,gr,fr) if op in (20,21) else (i+2,dg,df)))
  else:todo.append((i+1,gr,fr))
 assert returns=={111} and set(range(113))-visited=={107};assert 's32 func_15053430(struct127 *);' in (p.B/'conker/src/game/generated_C4DC0.c').read_text();assert 's32 func_15053430(struct127 *arg0);' in (p.B/p.SRC).read_text()
 report=dict(function=p.FN,actual_direct_call_windows=observed,direct_window_executions=count,return0_and_return1_at_actual_call_boundary=True,only_A0_SP_RA_semantic_entry_inputs=True,incoming_S0_only_saved_then_replaced_with_A0_and_restored=True,read_before_definition_CFG_states=len(seen),reachable_original_words=len(visited),unreachable_fallback_zero_index=107,existing_C_caller_SDK_actor_and_s32_return_declarations_compatible=True,complete_unrelated_parent_functions_not_claimed=True,source_installed=False,matching_credit=0);(p.O/'callers.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
