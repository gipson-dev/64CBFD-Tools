"""Original 45-word dispatcher, 49-word factory and 11-word memcpy."""
from tools.experiments import game_record_quad_effect_1501474c_packet as target_packet
from dataclasses import replace
import itertools,json,struct
from tools.tests import game_record_quad_effect_1501474c_reference as g
CALLER=0x15013000;TABLE=0x80082e30;COUNT=0x800d3094;BASE=0x800d3098;ACCUM=0x800dcdc4;SUM=0x800dcd90
ALLOC=0x15167a68;ZERO=0x100226f0
class Connected(g.Oracle):
 def __init__(self,words,c,empty=False,null=False):
  super().__init__(words,c);self.entry=CALLER;self.current_pc=CALLER
  for name,entry in(('func_15013000',CALLER),('func_15149130',g.FACTORY),('memcpy',g.COPY)):
   b=(g.O/(name+'-original.bin')).read_bytes();self.code.update(zip(range(entry,entry+len(b),4),struct.unpack('>%dI'%(len(b)//4),b)))
  for p,n in((COUNT-16,48),(BASE-16,48),(ACCUM-16,48),(SUM-16,48),(TABLE-16,160)):self.memory.update({p+i:(i*29+90)&255 for i in range(n)})
  for p,v in((COUNT,0 if empty else 1),(BASE,c.record),(ACCUM,0x87654321),(SUM,0x421c0000),(TABLE+84,0 if null else g.ENTRY)):g.put(self.memory,p,v)
  self.initial=dict(self.memory);self.r[4]=0xabcdef01
 def record_call(self,t):
  if t in(CALLER,g.ENTRY,ALLOC,ZERO):
   a=tuple(map(g.u32,self.arguments({CALLER:0,g.ENTRY:1,ALLOC:6,ZERO:2}[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
  else:return super().record_call(t)
 def hook(self,t):
  if t not in(ALLOC,ZERO):return super().hook(t)
  a=self.calls[-1][1];value=0xa5000002
  if t==ALLOC:value=self.c.output if self.c.outcome else 0
  else:
   assert a[1]==16
   for i in range(16):g.store(self.memory,a[0]+i,0,1)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=g.u32(value);self.hi,self.lo=0xa5000010,0xa5000011
def expected(c,initial,empty=False,null=False):
 memory=dict(initial);g.put(memory,ACCUM,0);g.put(memory,SUM,0)
 if empty or null:return g.public(memory),[],[]
 model=g.Semantics(replace(c,phase=c.phase-40),initial=memory);model.run();calls=[(g.ENTRY,(c.record,))]
 for t,args in model.calls:
  calls.append((t,args))
  if t==g.FACTORY:
   calls.append((ALLOC,(35,0,104,1,255,1)))
   if c.outcome:calls.append((ZERO,(c.output+20,16)))
 return g.public(model.m),calls,model.observed
def main():
 target_packet.prepare()
 streams=g.streams();visits=[set()for _ in streams];count=0
 for dims,flag,outcome,phase,mutation in itertools.product(((23,-17,31,9,5,13),(-32768,32767,32767,-32768,-32768,32767)),(0,4),(0,1),(0,8),range(4)):
  c=g.Case(dims=dims,flag=flag,outcome=outcome,phase=phase,mutation=mutation);machines=[]
  for i,w in enumerate(streams):
   m=Connected(w,c);wanted=expected(c,m.initial);failure=g.finish(m);assert failure is None,(i,c,failure,m.calls)
   assert(g.public(m.memory),m.calls,m.observed)==wanted,(i,c,'effects/calls',m.calls,wanted[1])
   assert all(m.r[j]==m.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
   visits[i].update(m.visits);machines.append(m)
  assert g.state(machines[0])==g.state(machines[2]);count+=1
 for empty,null in((True,False),(False,True)):
  for i,w in enumerate(streams):
   c=g.Case();m=Connected(w,c,empty=empty,null=null);assert g.finish(m)is None;assert(g.public(m.memory),m.calls,m.observed)==expected(c,m.initial,empty=empty,null=null);visits[i].update(m.visits)
 regions={'caller':(CALLER,45),'target':(g.ENTRY,261),'factory':(g.FACTORY,49),'copy':(g.COPY,11)};reached={n:len({p for p in visits[0]if a<=p<a+4*k})for n,(a,k)in regions.items()}
 assert reached['caller']==45 and reached['target']==249 and reached['copy']==11,reached
 q=dict(cases=count,executions=3*count,empty_or_null_callback_executions=6,original_words_present={n:k for n,(_,k)in regions.items()},original_words_reached=reached,actual_original_caller_factory_memcpy_executed=True,programmable_trig_allocator_zero_hooks_explicit=True,independent_quad_payload_float_model_equal=True,original_guarded_complete_machine_and_trace_equal=True,full_provider_path_or_retail_trigonometric_accuracy_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-connected.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
