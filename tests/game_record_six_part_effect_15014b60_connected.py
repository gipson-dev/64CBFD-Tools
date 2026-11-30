"""Original dispatcher, child wrapper, destructor, factory and memcpy paths."""
from tools.experiments import game_record_six_part_effect_15014b60_packet as target_packet
from dataclasses import replace
from unittest.mock import patch
import itertools,json,struct
from tools.tests import game_record_six_part_effect_15014b60_reference as g
CALLER=0x15013000;TABLE=0x80082e30;COUNT=0x800d3094;BASE=0x800d3098;ACCUM=0x800dcdc4;SUM=0x800dcd90
ACTOR=0x1515d5f8;WRAP=0x1516037c;RELEASE=0x1515f10c;PREDELETE=0x151696dc;DEFAULTDELETE=0x15169804;METHOD=0x1f001040;METHODS=0x8008b4d0;ALLOC=0x15167a68;ZERO=0x100226f0
ORIGINAL_EFFECT=g.effect
def initialize_child(m,c,i,header):
 p=c.child(i)
 if p:
  data=[g.get(m,header+j,1)for j in range(6)];g.store(m,p,2,1)
  for j,v in enumerate(data):g.store(m,p+14+j,v,1)
  g.store(m,p+14,g.get(m,p+14,1)|2,1);g.store(m,p+20,0x70000+256*i)
def effect(m,c,t,index=0,header=None,position=None):
 if t==g.CHILD:initialize_child(m,c,index,header)
 ORIGINAL_EFFECT(m,c,t,index,header,position)
class Connected(g.Oracle):
 def __init__(self,words,c,wrap_fail=False,empty=False,null=False):
  super().__init__(words,c);self.entry=CALLER;self.current_pc=CALLER;self.wrap_fail=wrap_fail;self.active_child=-1;self.active_args=None
  for name,entry in(('func_15013000',CALLER),('func_151602C0',g.CHILD),('func_1516972C',g.DELETE),('func_15149130',g.FACTORY),('memcpy',g.COPY)):
   b=(g.O/(name+'-original.bin')).read_bytes();self.code.update(zip(range(entry,entry+len(b),4),struct.unpack('>%dI'%(len(b)//4),b)))
  for p,n in((COUNT-16,48),(BASE-16,48),(ACCUM-16,48),(SUM-16,48),(TABLE-16,160),(METHODS-16,160)):
   self.memory.update({p+i:(i*29+90)&255 for i in range(n)})
  for p,v in((COUNT,0 if empty else 1),(BASE,c.record),(ACCUM,0x87654321),(SUM,0x421c0000),(TABLE+88,0 if null else g.ENTRY),(METHODS+2*52,METHOD if c.mode==64 else 0)):g.put(self.memory,p,v)
  self.initial=dict(self.memory);self.r[4]=0xabcdef01
 def record_call(self,t):
  counts={CALLER:0,g.ENTRY:1,ACTOR:10,WRAP:5,RELEASE:1,PREDELETE:1,DEFAULTDELETE:1,METHOD:1,ALLOC:6,ZERO:2}
  if t in counts:
   a=tuple(map(g.u32,self.arguments(counts[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
  else:
   super().record_call(t)
   if t==g.CHILD:self.active_child+=1;self.active_args=self.calls[-1][1]
 def hook(self,t):
  external=(ACTOR,WRAP,RELEASE,PREDELETE,DEFAULTDELETE,METHOD,ALLOC,ZERO)
  if t not in external:return super().hook(t)
  c=self.c;m=self.memory;a=self.calls[-1][1];result=0xa5000002;i=self.active_child
  if t==ACTOR:
   result=0x70000+256*i if self.wrap_fail or c.child(i)else 0
   if not result:ORIGINAL_EFFECT(m,c,g.CHILD,i,self.active_args[0],self.active_args[1])
  elif t==WRAP:
   result=c.child(i);initialize_child(m,c,i,a[0]);ORIGINAL_EFFECT(m,c,g.CHILD,i,self.active_args[0],self.active_args[1])
  elif t in(DEFAULTDELETE,METHOD):ORIGINAL_EFFECT(m,c,g.DELETE,self.deleted);self.deleted+=1
  elif t==ALLOC:result=c.output if c.outcome else 0
  elif t==ZERO:
   assert a[1]==16
   for j in range(16):g.store(m,a[0]+j,0,1)
  for j in range(4):self.put(self.r[29]+4*j,0xb5000000+j,4)
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j
  self.f[:20]=[0xa5000000+j for j in range(20)];self.r[2]=g.u32(result);self.hi,self.lo=0xa5000010,0xa5000011
def expected(c,initial,wrap_fail=False,empty=False,null=False):
 memory=dict(initial);g.put(memory,ACCUM,0);g.put(memory,SUM,0)
 if empty or null:return g.public(memory),[],[],[]
 model=g.Semantics(replace(c,phase=c.phase-40),initial=memory)
 with patch.object(g,'effect',effect):model.run()
 calls=[(g.ENTRY,(c.record,))];i=0
 for t,a in model.calls:
  calls.append((t,a))
  if t==g.CHILD:
   pos=model.children[i][1];actor=0x70000+256*i;calls.append((ACTOR,(*pos,*a[2:8],0)))
   if wrap_fail or c.child(i):
    calls.append((WRAP,(a[0],actor,*a[8:])))
    if not c.child(i):calls.append((RELEASE,(actor,)))
   i+=1
  elif t==g.FACTORY:
   calls.append((ALLOC,(35,0,112,1,255,1)))
   if c.outcome:calls.append((ZERO,(c.output+20,16)))
  elif t==g.DELETE:calls.extend([(PREDELETE,a),(METHOD if c.mode==64 else DEFAULTDELETE,a)])
 return g.public(model.m),calls,model.observed,model.children
def main():
 target_packet.prepare()
 streams=g.streams();visits=[set()for _ in streams];count=0
 for mask,mode,outcome,phase,wrap_fail,mutation in itertools.product((0,1,21,63),(0,64),(0,1),(0,8),(False,True),(0,4)):
  c=g.Case(mask=mask,mode=mode,outcome=outcome,phase=phase,mutation=mutation);machines=[]
  for i,w in enumerate(streams):
   m=Connected(w,c,wrap_fail);wanted=expected(c,m.initial,wrap_fail);failure=g.finish(m);assert failure is None,(i,c,failure,m.calls)
   assert(g.public(m.memory),m.calls,m.observed,m.children)==wanted,(i,c,wrap_fail,'connected',m.calls,wanted[1],m.observed,wanted[2])
   assert all(m.r[j]==m.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
   visits[i].update(m.visits);machines.append(m)
  assert g.state(machines[0])==g.state(machines[2]);count+=1
 for empty,null in((True,False),(False,True)):
  for i,w in enumerate(streams):
   c=g.Case();m=Connected(w,c,empty=empty,null=null);assert g.finish(m)is None;assert(g.public(m.memory),m.calls,m.observed,m.children)==expected(c,m.initial,empty=empty,null=null);visits[i].update(m.visits)
 regions={'caller':(CALLER,45),'target':(g.ENTRY,259),'child_wrapper':(g.CHILD,47),'destructor':(g.DELETE,28),'factory':(g.FACTORY,49),'copy':(g.COPY,11)};reached={n:len({p for p in visits[0]if a<=p<a+4*k})for n,(a,k)in regions.items()}
 assert reached['caller']==45 and reached['target']==236 and reached['copy']==11,reached
 q=dict(cases=count,executions=3*count,empty_or_null_callback_executions=6,original_words_present={n:k for n,(_,k)in regions.items()},original_words_reached=reached,original_dispatcher_child_wrapper_destructor_factory_and_memcpy_executed=True,actor_failure_wrapper_failure_release_and_destructor_method_fallback_paths=True,external_clock_PRNG_actor_wrapper_allocator_and_free_contracts_explicit=True,all72_payload_bytes_and6_header_bytes_including_padding_equal=True,original_guarded_complete_machine_and_trace_equal=True,complete_heap_or_CP0_provider_path_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
