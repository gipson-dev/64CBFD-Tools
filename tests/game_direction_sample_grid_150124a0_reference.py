"""Original versus private C, independent 30-sample semantics, strict helper ABI.

No claim of complete word, fault-prefix, FCSR/trap, hardware, or gameplay parity.
"""
from dataclasses import dataclass
from pathlib import Path
from tools.experiments import game_direction_sample_grid_150124a0_packet as target_packet
import importlib.util,itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_direction_sample_grid_150124a0_compile import payload, bound_blob
from tools.tests import game_direction_sample_grid_150124a0_fp32 as fp
ENTRY=0x150124a0;RNG=0x150ada20;SIN=0x151423d8;RAY=0x150ac9c0;FACTORY=0x151491f4;COPY=0x10022ec0
BASE=0x800dca30;CONFIG=0x8009f920;SCALE=0x80096570;TABLE=0x8009a220;OBJECT=0x50000
SYMBOLS=dict(D_800DCA30=BASE,D_800DCC10=BASE+480,D_8009F920=CONFIG,D_80096570=SCALE,func_150ADA20=RNG,func_151423D8=SIN,func_150AC9C0=RAY,func_151491F4=FACTORY,memcpy=COPY)
u32=lambda x:x&0xffffffff
@dataclass(frozen=True)
class Case:
 seed:int=0;outcome:int=1;status:int=1;mutation:int=0;phase:int=0;rm:int=0;special:int=0
def random_word(seed,index):
 values=(0,1,12,13,0x7fffffff,0x80000000,0xfffffffe,0xffffffff)
 return values[(seed+index)%8]if index<8 else u32((seed+index*0x9e3779b9)*0x85ebca6b)
def hit_bits(c,i):
 if c.special:
  a=(0,0x80000000,1,0x80000001,0x7f7fffff,0xff7fffff,0x7f800000,0xff800000,0x7fc12345,0xffc54321)
  return tuple(a[(i+k+c.seed)%len(a)]for k in range(3))
 return tuple(fp.bits((i*17+k*31+c.seed-240)*.25)for k in range(3))
def status(c,i):return 0 if c.status==0 or(c.status==2 and i%3==0)else (0xffffffff if c.status==3 else 1)
def fixture(c):
 m={STACK+c.phase+i:(i*17+165)&255 for i in range(-1024,256)}
 for p,n in [(BASE-16,512),(OBJECT-16,128)]:m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
 for name,p in [('D_8009F920',CONFIG),('D_80096570',SCALE),('D_8009A220',TABLE)]:m.update({p+i:v for i,v in enumerate((O/(name+'-data.bin')).read_bytes())})
 if c.special:put(m,SCALE,[0x3f7851ec,0,0x80000000,0x7f7fffff,1,0x7fc12345][c.special%6])
 return m
def public(m):return{p:v for p,v in m.items()if not STACK-1024<=p<STACK+512}
def sine(angle,m):
 angle&=255;index=64-(angle&63)if angle&64 else angle&63;v=read(m,TABLE+4*index)
 return v if angle&192 in (0,192)else v^0x80000000
def reference(initial,c):
 m=dict(initial);scale=read(m,SCALE);calls=[];out=[]
 op=lambda a,b,fn:fp.operation(a,b,fn,c.rm)[0]
 for i in range(30):
  row=i//10
  calls.append((RNG,()))
  if c.mutation: m[CONFIG+16*row+12]=(m[CONFIG+16*row+12]+7)&255
  heading=(random_word(c.seed,2*i)%13+m[CONFIG+16*row+12]-134)&255
  calls.append((RNG,()));pitch=(random_word(c.seed,2*i+1)&15)-10
  angles=[(heading-64)&255,heading,(pitch-64)&255,pitch&255]
  trig=[sine(a,m)for a in angles];calls.extend((SIN,(a,))for a in angles)
  radius=op(fp.bits(10.),trig[3],2);dy=op(fp.bits(-10.),trig[2],2);dx=op(radius,trig[0],2);dz=op(radius,trig[1],2)
  args=(0,fp.bits(300.),0,dx,dy,dz,0,0,STACK+c.phase-248+216,STACK+c.phase-248+220,STACK+c.phase-248+224,0,0,0,0);calls.append((RAY,args))
  hit=hit_bits(c,i)
  if c.mutation:put(m,SCALE,fp.bits(2.))
  if status(c,i):xyz=(op(hit[0],scale,2),op(op(op(hit[1],fp.bits(300.),1),scale,2),fp.bits(300.),0),op(hit[2],scale,2))
  else:xyz=(0,0,0)
  out.append(xyz)
  for j,v in enumerate(xyz):put(m,BASE+16*i+4*j,v)
 calls.append((FACTORY,(300,0xffffffff,7,0,0,6,255,0)))
 if c.outcome:
  calls.append((COPY,(OBJECT+40,STACK+c.phase-248+188,6)))
  for j,v in enumerate(bytes.fromhex('001400320000')):m[OBJECT+40+j]=v
 return public(m),calls,out
class Oracle(FactoryOracle):
 def __init__(self,words,c,connected=None,entry=ENTRY):
  self.c=c;self.random_count=0;self.ray_count=0;self.fp_ops=[]
  super().__init__(words,fixture(c),c,entry=entry,arguments=(),connected=connected)
  self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
 def execute(self,w):
  op=w>>26;fmt=w>>21&31;fn=w&63
  if op==17 and fmt==16 and fn in (0,1,2,6,7):
   fs=w>>11&31;ft=w>>16&31;fd=w>>6&31;a=self.f[fs];b=self.f[ft]
   self.f[fd]=fp.operation(a,b,fn,self.c.rm)[0]if fn<3 else(a^0x80000000 if fn==7 else a)
   self.fp_ops.append((fn,a,b,self.f[fd]));return
  return super().execute(w)
 def record_call(self,t):
  if t==RAY:a=(self.f[12],self.f[14],*self.arguments(15)[2:])
  elif t==RNG:a=()
  else:a=tuple(self.arguments({SIN:1,FACTORY:8,COPY:3}[t]))
  self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  a=self.calls[-1][1];result=None
  if t==RNG:
   value=random_word(self.c.seed,self.random_count)
   if self.c.mutation and self.random_count%2==0:
    p=CONFIG+16*(self.random_count//20)+12;self.memory[p]=(self.memory[p]+7)&255
   self.random_count+=1
  elif t==SIN:result=sine(a[0],self.memory);value=0x12345678
  elif t==RAY:
   for p,v in zip(a[8:11],hit_bits(self.c,self.ray_count)):self.put(p,v,4)
   if self.c.mutation:self.put(SCALE,fp.bits(2.),4)
   value=status(self.c,self.ray_count);self.ray_count+=1
  elif t==FACTORY:value=OBJECT if self.c.outcome else 0
  elif t==COPY:
   assert a[2]==6;packet=bytes(self.memory[a[1]+i]for i in range(6));assert packet==bytes.fromhex('001400320000')
   for i,b in enumerate(packet):self.put(a[0]+i,b,1)
   value=a[0]
  else:raise AssertionError(hex(t))
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi=0xa5000010;self.lo=0xa5000011;self.r[2]=u32(value)
  if result is not None:self.f[0]=result
def streams(label='qualified'):
 target_packet.prepare()
 original=list(struct.unpack('>157I',(O/'original-function.bin').read_bytes()));raw=bound_blob(*payload(O/(label+'-owner.o'),'func_150124A0'),SYMBOLS)
 guarded=bound_blob(*payload(O/'proposed-generic.o','func_150124A0'),SYMBOLS);assert guarded==original
 return original,raw,guarded
def literal_state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.all_accesses,m.fp_ops
def check(words,c,connected=None):
 m=Oracle(words,c,connected=connected);m.run();wanted,calls,out=reference(m.initial,c)
 assert public(m.memory)==wanted,('public memory',c)
 assert m.calls==calls,('calls',c,next(((i,a,b)for i,(a,b)in enumerate(zip(m.calls,calls))if a!=b),None),len(m.calls),len(calls))
 assert m.random_count==60 and m.ray_count==30
 assert all(m.r[i]==m.initial_gpr[i]for i in (*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
 return m,out
def corpus():
 for seed,outcome,stat,mutation,phase in itertools.product(range(4),(0,1),range(4),(0,1),(0,8)):yield Case(seed,outcome,stat,mutation,phase)
 for rm,special in itertools.product(range(4),range(1,6)):yield Case(seed=special,outcome=1,status=3,rm=rm,special=special)
def main():
 target_packet.prepare()
 ws=streams();n=0;seen=set();native=[]
 for c in corpus():
  a,out=check(ws[0],c);b,_=check(ws[1],c);d,_=check(ws[2],c);assert public(a.memory)==public(b.memory)and a.calls==b.calls
  assert literal_state(a)==literal_state(d)
  seen|=set(a.visits)&set(range(ENTRY,ENTRY+628,4));n+=1
  native.append(dict(case=c.__dict__,output=[list(x)for x in out],calls=a.calls))
 (O/'native-cases.json').write_text(json.dumps(native,indent=2)+'\n')
 controls=[]
 for name,old,new,c in [('signed-remainder',0x0055001b,0x0055001a,Case(seed=4)),('ray-origin-height',0x3c014396,0x3c014397,Case()),('retained-record-word',0xe6040008,0xe604000c,Case())]:
  w=list(ws[0]);assert w.count(old)==1;w[w.index(old)]=new
  try:check(w,c)
  except (AssertionError,KeyError):controls.append(name)
  else:raise AssertionError(('ineffective control',name))
 code=dict(zip(range(SIN,SIN+108,4),struct.unpack('>27I',(O/'func_151423D8-original.bin').read_bytes())))
 connected=0
 for c in [Case(seed=s,outcome=o,status=t,mutation=1)for s,o,t in itertools.product(range(4),(0,1),range(4))]:
  for w in ws:check(w,c,connected=code);connected+=1
 cuts=0
 for c in [Case(outcome=0,status=0),Case(seed=3,mutation=1,status=2)]:
  end,_=check(ws[0],c)
  for cut in range(0,end.all_accesses,max(1,end.all_accesses//64)):
   pair=[]
   for w in [ws[0],ws[2]]:
    m=Oracle(w,c);m.cut=cut
    try:m.run();raise AssertionError('missed access cut')
    except AccessBoundary:pair.append(m)
   assert literal_state(pair[0])==literal_state(pair[1]);cuts+=1
 q=dict(cases=n,executions=n*3,additional_actual_sine_provider_executions=connected,original_reachable_words=len(seen),helper_calls_per_full_success=212,records_per_case=30,RNG_calls_per_case=60,sine_calls_per_case=120,ray_calls_per_case=30,independent_binary32_model=True,cached_scale_and_fresh_heading_mutations=True,full_saved_state_restored=True,effective_controls=controls,original_and_guarded_complete_literal_state_equal=True,sampled_access_cut_pairs=cuts,raw_unpatched_literal_parity_claimed=False,FCSR_trap_and_hardware_acceptance_claimed=False,source_installed=False,matching_credit=0)
 (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
