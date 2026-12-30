"""Original/raw guest states, ordered accesses, bounded faults and late BREAK7."""
from pathlib import Path
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
from dataclasses import replace
import itertools,json,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests import game_resource_slot_initializer_1500ac14_reference as cases
from tools.experiments import game_resource_slot_initializer_1500ac14_objects as objects
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
U,H=cases.U,cases.H
SLOT,PRESET,ENABLE,OUTPUT,DESC,CALL=(objects.SYMS[n]for n in('D_800DDA90','D_800BE4A0','D_800BE478','D_800DDB80','D_80095CE0','func_1502B020'))
class BreakBoundary(Exception):pass
def fixture(c):
 m={};typed=cases.fixture(c)
 ids={0,1,17,59,254,255,256,32768,65535}|{p[0]for p in typed['presets']};ids|={i^0x8000 for i in ids}
 for identity in sorted(ids):
  p=DESC+identity*10
  for j in range(10):m[p+j]=(identity*10+j)*13+c.seed+0xa5&255
  span,divisor=cases.descriptor(c,identity);put(m,p+2,span,2);put(m,p+8,divisor,1)
 for i in range(15):
  p=SLOT+i*16;a,b,pending,state,tail=typed['slots'][i]
  for off,value,width in((0,a,4),(4,b,4),(8,pending,4),(12,state,1)):put(m,p+off,value,width)
  for j,v in enumerate(tail):put(m,p+13+j,v,1)
  put(m,PRESET+i*4,typed['presets'][i][0],2);put(m,PRESET+i*4+2,typed['presets'][i][1],2);put(m,ENABLE+i*2,typed['enables'][i],2)
  put(m,OUTPUT+i*4,typed['output'][i][0],2);put(m,OUTPUT+i*4+2,typed['output'][i][1],2)
 for i in range(-512,512):m[STACK+c.phase+i]=(i*17+c.seed+0xa5)&255
 return m
def effect(m,c,index,identity,n,size_pointer,home):
 if c.mutation&1:
  span=0 if U(c.seed+n)%4==0 else H(0x8000+c.seed+n*771);divisor=1+U(c.seed^(n*31337))%255
  put(m,DESC+identity*10+2,span,2);put(m,DESC+identity*10+8,divisor,1)
 if c.zero_divisor and n==0:put(m,DESC+identity*10+8,0,1)
 if c.mutation&2:
  nxt=(index+1)%15;put(m,PRESET+index*4,read(m,PRESET+index*4,2)^0x8000,2)
  put(m,PRESET+nxt*4,(255,59,0,65535,32768)[U(c.seed+n)%5],2);put(m,ENABLE+nxt*2,(0,1,0x8000,65535)[U(c.seed+n+1)%4],2)
 if c.mutation&4:
  nxt=(index+1)%15;p=SLOT+index*16;nextp=SLOT+nxt*16
  put(m,p+8,0x34000000|U(c.seed+n*64)&0x00fffffc);put(m,p+12,c.seed+n+0xe0,1)
  off=p+13+n%3;put(m,off,read(m,off,1)^0x5a,1)
  put(m,nextp,U(0x56780000^c.seed^n));put(m,nextp+8,0x45000000|U(c.seed+n*128)&0x00fffffc);put(m,nextp+12,c.seed+n+0xb0,1)
  off=nextp+13+(n+1)%3;put(m,off,read(m,off,1)^0xa5,1)
  put(m,OUTPUT+nxt*4,read(m,OUTPUT+nxt*4,2)^0x3300,2);put(m,OUTPUT+nxt*4+2,c.seed+n*31,2)
 amount=cases.sizes(c,n);put(m,size_pointer,amount)
 for j in range(4):put(m,home+j*4,0xb5000000+j)
 return cases.returned(c,n)
def reference(initial,c,quotient=0xffffffff):
 m=dict(initial);calls=[];trapped=False;home=STACK+c.phase-104;sizep=home+92
 for i in range(15):
  identity=read(m,PRESET+i*4,2);p=SLOT+i*16
  for off,width in((0,4),(8,4),(4,4),(12,1)):put(m,p+off,0,width)
  if identity==255 or not(read(m,ENABLE+i*2,2)or identity==59):continue
  n=len(calls);args=(sizep,2,0,identity);calls.append((CALL,args,i))
  answer=effect(m,c,i,identity,n,sizep,home);amount=read(m,sizep);put(m,p,answer);put(m,p+4,U(amount+15)&~15)
  span=read(m,DESC+identity*10+2,2)
  if amount==0 or span==0:span=0;put(m,p,0)
  divisor=read(m,DESC+identity*10+8,1);q=span//divisor if divisor else U(quotient)
  put(m,OUTPUT+i*4,(divisor<<5)-1,2);put(m,OUTPUT+i*4+2,U(q<<6)//5-1,2)
  if not divisor:trapped=True;break
 return m,calls,trapped
def public(m):return{p:v for p,v in m.items()if not STACK-512<=p<STACK+528}
class Oracle(FactoryOracle):
 def __init__(self,words,c,initial=None,quotient=0xffffffff,connected=None,entry=objects.ENTRY):
  super().__init__(words,fixture(c)if initial is None else initial,c,entry=entry,arguments=(0x12345678,),connected=connected)
  self.before=self.r[:];self.before_f=self.f[:];self.quotient=U(quotient);self.trapped=False;self.break_code=None;self.zero_divisions=0;self.logical_calls=[];self.fcsr=0x1000000;self.condition=False
 def execute(self,w):
  old=self.own_instruction;self.own_instruction=True
  try:
   op,fn,rs,rt=w>>26,w&63,w>>21&31,w>>16&31
   if op==0 and fn==27:
    left,right=U(self.r[rs]),U(self.r[rt])
    if right:self.lo,self.hi=left//right,left%right
    else:self.lo,self.hi=self.quotient,U(left^0x5a5a5a5a);self.zero_divisions+=1
    self.r[0]=0;return
   if op==0 and fn==13:
    # GAS's `break 7` uses its ten-bit code in bits25..16 (0007000D).
    assert w&0xfc00ffff==13
    self.break_code=(w>>16)&1023;self.trapped=True;self.events.append(('BREAK',self.break_code));raise BreakBoundary
   return super().execute(w)
  finally:self.own_instruction=old
 def record_call(self,t):
  assert t==CALL,('Unbounded provider',hex(t));args=tuple(map(U,self.arguments(4)));index=U(self.r[18]);assert index<15
  assert args[0]==STACK+self.case.phase-12 and args[1:3]==(2,0)
  self.calls.append((t,args));self.events.append(('CALL',t,args));self.logical_calls.append((t,args,index))
 def hook(self,t):
  _,args,index=self.logical_calls[-1];value=effect(self.memory,self.case,index,args[3],len(self.logical_calls)-1,args[0],self.r[29])
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
def run(words,c,initial=None,quotient=0xffffffff,cut=None):
 m=Oracle(words,c,initial,quotient);m.cut=cut
 try:m.run()
 except BreakBoundary:assert m.break_code==7
 return m
def compare_streams(retail,raw):
 rows=[replace(c,phase=i%2*8)for i,c in enumerate(cases.corpus())];coverage=[set(),set()];normal=traps=0
 for i,c in enumerate(rows):
  initial=fixture(c);wanted,calls,trap=reference(initial,c);models=[run(ws,c,initial)for ws in(retail,raw)]
  for k,m in enumerate(models):
   assert public(m.memory)==public(wanted)and m.logical_calls==calls and m.trapped==trap,(i,c,k,'public/calls/trap')
   if not trap:assert m.r[16:24]==m.before[16:24]and m.r[28:]==m.before[28:]and m.f[20:]==m.before_f[20:],('ABI',i,k)
   coverage[k].update((p-objects.ENTRY)//4 for p in m.visits if objects.ENTRY<=p<objects.ENTRY+368)
  assert models[0].memory==models[1].memory and models[0].trace==models[1].trace and models[0].events==models[1].events,('ordered complete memory',i,c)
  normal+=not trap;traps+=trap
 zero_cases=0
 for pattern,mutation,phase,q in itertools.product((1,3,5),(0,1,2,4,7),(0,8),(0,1,0x7fffffff,0x80000000,0xffffffff)):
  c=cases.Case(17,pattern,mutation,True,phase);initial=fixture(c);wanted,calls,trap=reference(initial,c,q);assert trap
  models=[run(ws,c,initial,q)for ws in(retail,raw)]
  for k,m in enumerate(models):
   assert m.trapped and m.break_code==7 and m.zero_divisions==1
   assert public(m.memory)==public(wanted)and m.logical_calls==calls
   coverage[k].update((p-objects.ENTRY)//4 for p in m.visits if objects.ENTRY<=p<objects.ENTRY+368)
  assert models[0].memory==models[1].memory and models[0].trace==models[1].trace and models[0].events==models[1].events
  assert models[0].trace[-2][0]=='W'and models[0].trace[-1][0]=='W'and models[0].trace[-2][2]==models[0].trace[-1][2]==2
  zero_cases+=1
 assert coverage[0]==coverage[1]==set(range(92)),[sorted(set(range(92))-s)for s in coverage]
 return normal,traps,zero_cases

def main():
 target_packet.prepare()
 retail=objects.original();raw=objects.bound(O/'selected-owner.o');assert len(raw)==len(retail)==92
 normal,traps,zero_cases=compare_streams(retail,raw)
 faults=0
 for pattern,mutation,phase,zero in itertools.product((0,1,3),(0,1,7),(0,8),(False,True)):
  c=cases.Case(17,pattern,mutation,zero,phase);total=run(retail,c).all_accesses
  for cut in range(total):
   stopped=[]
   for ws in(retail,raw):
    m=Oracle(ws,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError('Access cut did not fire')
    stopped.append(m)
   a,b=stopped;assert a.memory==b.memory and a.trace==b.trace and a.events==b.events and a.calls==b.calls,('fault prefix',c,cut)
   faults+=1
 q=dict(normal_cases=normal,incidental_zero_cases=traps,explicit_zero_cases=zero_cases,streams=2,executions=2*(normal+traps+zero_cases),all92_words_executed=True,complete_normal_memory_equal=True,ordered_memory_accesses_equal=True,ABI_callee_saved_registers_preserved=True,void_return_residual_GPR_not_claimed_equal=True,fault_prefix_pairs=faults,fault_prefix_complete_memory_calls_and_trace_equal=True,fault_prefix_literal_GPR_or_EPC_equal_claimed=False,undefined_zero_quotients_tested=[0,1,0x7fffffff,0x80000000,0xffffffff],both_output_stores_before_BREAK7=True,native_zero_divisor_not_claimed_defined=True,hardware_zero_result_not_assumed=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
