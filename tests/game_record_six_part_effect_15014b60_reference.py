"""Independent six-child ownership model, including copied indeterminate padding."""
from tools.experiments import game_record_six_part_effect_15014b60_packet as target_packet
from pathlib import Path
from dataclasses import dataclass,replace
import itertools,json,math,struct,sys
from functools import cache
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x15014b60;CLOCK=0x10024770;RANDOM=0x150ada20;CHILD=0x151602c0;FACTORY=0x15149130;COPY=0x10022ec0;DELETE=0x1516972c
MODE=0x800be9f0;PALETTE=0x800a0938;PRE=0x80096698;RECORD=0x30000;OUTPUT=0x50000
COEFS=tuple(range(PRE,PRE+28,4));u32=lambda n:n&0xffffffff
short=lambda n:((n&65535)^32768)-32768
rounded=lambda x:floating(bits(x))
class MemoryBoundary(Exception):pass
def get(m,p,n=4):
 p=u32(p)
 if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('R',p,n))
 return read(m,p,n)
def store(m,p,v,n=4):
 p=u32(p)
 if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('W',p,n))
 put(m,p,v,n)
@dataclass(frozen=True)
class Case:
 mode:int=0;flag:int=0;dims:tuple=(23,-17,31);first:int=0x803f017f;second:int=0xff804001
 counts:tuple=(0x12345678,0xffffffff,0x80000001);randoms:tuple=(0x87654321,2,0xffffffff)
 coefs:tuple=(0x37800080,0x37800080,0x3e1c4000,0x3a83126f,0x37800080,0x3eea6000,0x358637bd)
 mask:int=63;outcome:int=1;mutation:int=0;phase:int=0;alias:int=0;fault:int=0;seed:int=0
 @property
 def record(self):return RECORD
 @property
 def output(self):return self.record if self.alias==3 else PALETTE-40 if self.alias==4 else OUTPUT
 def child(self,i):return 0 if not self.mask>>i&1 else self.record if self.alias==2 else 0x60000 if self.alias==1 else 0x60000+256*i
@cache
def calibration():return json.loads((O/'bindings.json').read_bytes())
def fixture(c):
 m={STACK+c.phase+i:(i*17+165+c.seed*29)&255 for i in range(-2048,2048)}
 for p,n in((MODE-16,48),(PALETTE-64,256),(PRE-16,96),(RECORD-32,256),(OUTPUT-32,320),(0x60000-32,2048)):m.update({p+i:(i*29+90)&255 for i in range(n)})
 for i,v in enumerate(c.dims):put(m,c.record+2*i,v,2)
 for p,v in((MODE,c.mode),(c.record+24,c.first),(c.record+28,c.second),*zip(COEFS,c.coefs)):put(m,p,v)
 m[c.record+21]=22<<2;m[c.record+22]=c.flag
 palette=calibration()['retail_palette']
 for i,v in enumerate(palette):m[PALETTE+i]=v
 header=STACK+c.phase-216+116
 holes={1:(c.record+22,1),2:(c.record,2),3:(c.record+2,2),4:(c.record+4,2),5:(PRE,4),6:(PRE+4,4),7:(PRE+8,4),8:(PRE+16,4),9:(c.record+24,4),10:(c.record+28,4),11:(MODE,4),12:(PALETTE+1,1),13:(header+5,1),14:(c.output+65,1)}
 if c.fault:
  p,n=holes[c.fault]
  for i in range(n):m.pop(p+i,None)
 return m
def effect(m,c,t,index=0,header=None,position=None):
 if t==RANDOM and c.mutation&1:
  for i,v in enumerate((-32768,32767,1)):store(m,c.record+2*i,v,2)
  store(m,c.record+24,0xffff8000);store(m,c.record+28,0x7fff0001)
  store(m,COEFS[(index*2)%7],bits((index+1)/32.0))
 if t==CHILD and c.mutation&2:
  store(m,MODE,64 if index%2==0 else 0xffffffff)
  for i in range(18):store(m,PALETTE+i,(i*31+index*17)&255,1)
  store(m,c.record,(index+1)*100,2);store(m,PRE,bits(-1.0))
 if t==CHILD and c.mutation&4:
  for i in range(6):store(m,header+i,(index*19+i+7)&255,1)
  for i in range(3):store(m,position+4*i,index*1000+i)
 if t==FACTORY and c.mutation&8:
  store(m,c.record+24,0xabcdef01);store(m,MODE,64);store(m,PRE,bits(2.0))
 if t==DELETE and c.mutation&16:store(m,MODE,index+99)
def initialize(m,p):
 store(m,p+14,300,2)
 for off,v in((16,255),(17,46),(18,255),(13,0),(19,41)):store(m,p+off,v,1)
 for i in range(16):store(m,p+20+i,0,1)
def public(m):return{p:v for p,v in m.items()if not STACK-3072<=p<STACK+3072}
class Semantics:
 def __init__(self,c,initial=None):self.c=c;self.m=fixture(c)if initial is None else dict(initial);self.calls=[];self.observed=[];self.children=[]
 def run(self):
  c=self.c;m=self.m;r=c.record;frame=STACK+c.phase-216;packet=frame+144;header=frame+116;position=frame+124
  store(m,r+22,get(m,r+22,1)|4,1);store(m,packet+68,1,1);store(m,packet+64,r)
  for i in range(3):store(m,packet+i*4,bits(float(short(get(m,r+2*i,2)))))
  for i,coef in enumerate((COEFS[0],COEFS[1],COEFS[4])):
   self.calls.append((CLOCK,()));self.calls.append((RANDOM,()));effect(m,c,RANDOM,i)
   if i==2:scale0=get(m,COEFS[2]);scale1=get(m,COEFS[3])
   value=(c.counts[i]*c.randoms[i])&65535;angle=rounded(rounded(float(value)*floating(get(m,coef)))*360.0);store(m,packet+12+4*i,bits(angle))
  values=((get(m,r+24)&65535),(get(m,r+24)>>16&65535),(get(m,r+28)&65535))
  for i,v in enumerate(values):store(m,packet+24+i*4,bits(rounded(rounded(float(v)*floating(scale0))*floating(scale1))))
  last=get(m,r+28)>>16&65535;last=rounded(rounded(float(last)*floating(get(m,COEFS[5])))*floating(get(m,COEFS[6])));store(m,packet+60,bits(last))
  for i in range(3):store(m,position+4*i,short(get(m,r+2*i,2)))
  for i in range(6):
   mode=get(m,MODE)
   for off,v,n in((0,2,1),(1,255,1),(2,300,2),(4,0,1)):store(m,header+off,v,n)
   color=(255,0,0)if mode==64 else tuple(get(m,PALETTE+3*i+j,1)for j in range(3))
   self.calls.append((CHILD,(header,position,5,*color,255,0,0,255,0)))
   self.children.append((bytes(get(m,header+j,1)for j in range(6)),tuple(get(m,position+4*j)for j in range(3))))
   effect(m,c,CHILD,i,header,position);store(m,packet+36+4*i,c.child(i))
  self.calls.append((FACTORY,(300,0xffffffff,46,0xffffffff,0,41,72,255,0)));effect(m,c,FACTORY)
  if c.outcome:
   initialize(m,c.output);self.calls.append((COPY,(c.output+40,packet,72)));data=bytes(get(m,packet+i,1)for i in range(72));self.observed.append(data)
   for i,v in enumerate(data):store(m,c.output+40+i,v,1)
  else:
   deleted=0
   for i in range(6):
    child=get(m,packet+36+4*i)
    if child:self.calls.append((DELETE,(child,)));effect(m,c,DELETE,deleted);deleted+=1
class Oracle(FactoryOracle):
 def __init__(self,words,c):
  self.c=c;self.observed=[];self.children=[];self.clock_seen=self.random_seen=self.child_seen=self.deleted=0
  super().__init__(words,fixture(c),c,entry=ENTRY,arguments=(c.record,));self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
 def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
 def put(self,p,v,n):
  if self.recording and(p%n or any(p+i not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
  super().put(p,v,n)
 def record_call(self,t):
  assert t in(CLOCK,RANDOM,CHILD,FACTORY,COPY,DELETE),hex(t)
  a=tuple(map(u32,self.arguments({CLOCK:0,RANDOM:0,CHILD:11,FACTORY:9,COPY:3,DELETE:1}[t])))
  self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t==CHILD:self.children.append((bytes(get(self.memory,a[0]+i,1)for i in range(6)),tuple(get(self.memory,a[1]+4*i)for i in range(3))))
  if t==COPY:self.observed.append(bytes(get(self.memory,a[1]+i,1)for i in range(a[2])))
 def hook(self,t):
  c=self.c;m=self.memory;a=self.calls[-1][1];result=0xa5000002
  if t==CLOCK:result=c.counts[self.clock_seen];self.clock_seen+=1
  elif t==RANDOM:
   result=c.randoms[self.random_seen];effect(m,c,t,self.random_seen);self.random_seen+=1
  elif t==CHILD:
   i=self.child_seen;effect(m,c,t,i,a[0],a[1]);result=c.child(i);self.child_seen+=1
  elif t==FACTORY:
   effect(m,c,t);result=c.output if c.outcome else 0
   if result:initialize(m,result)
  elif t==COPY:
   dest,src,n=a;assert 0<=n<=72
   for i in range(n):store(m,dest+i,get(m,src+i,1),1)
   result=dest
  else:effect(m,c,t,self.deleted);self.deleted+=1
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(result)
def streams():
 target_packet.prepare()
 original=list(struct.unpack('>259I',(O/'original-function.bin').read_bytes()));out=[original]
 for name in('qualified-owner.o','replay-proposed-generic.o'):
  data,refs=payload(O/name,'func_15014B60');special={'osGetCount':CLOCK,'memcpy':COPY};syms={n:special[n]if n in special else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};out.append(bound_blob(data,refs,syms))
 assert original==out[2];return out
def cases():
 for mode,mask,outcome in itertools.product((0,64,0xffffffff),range(64),(0,1)):yield Case(mode=mode,mask=mask,outcome=outcome)
 for flag in range(256):yield Case(flag=flag,mask=flag&63,seed=flag)
 for i in range(3):
  for h in(-32768,-1,0,1,32767):
   d=list(Case().dims);d[i]=h;yield Case(dims=tuple(d))
 words=(0,1,0x7fff,0x8000,0xffff,0x80000000,0xffffffff)
 for a,b in itertools.product(words,words):yield Case(counts=(a,u32(a^b),b),randoms=(b,a,u32(a+b)),first=u32(a*0x10001),second=u32(b*0x10001))
 for mutation,alias,phase,outcome in itertools.product((1,2,4,8,16,31),range(5),(0,8),(0,1)):yield Case(mutation=mutation,alias=alias,phase=phase,outcome=outcome,mask=(mutation*7)&63)
 for index,value in itertools.product(range(7),(0,0x80000000,0x3f800000,0x7f800000,0x7fc12345)):
  c=list(Case().coefs);c[index]=value;yield Case(coefs=tuple(c))
 retail=calibration()['retail_float_bits'];coefs=tuple(retail['D_'+f'{p:08X}']for p in COEFS)
 for first,second in itertools.product(words,words):yield Case(first=first,second=second,coefs=coefs)
 for fault,outcome in itertools.product(range(1,15),(0,1)):yield Case(fault=fault,outcome=outcome)
def finish(m):
 try:m.run();return None
 except MemoryBoundary as e:return e.args
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def unreachable(w):
 dests={i+1+(((x&65535)^32768)-32768)for i,x in enumerate(w)if x>>26 in(1,4,5,6,7,20,21,22,23)};dead=set();branches=0
 for i,x in enumerate(w):
  if x>>26==1 and x>>16&31==1:
   reg=x>>21&31;assert w[i-1]>>26==17 and w[i-2]>>26==12 and w[i-2]&65535==65535 and w[i-2]>>16&31==reg
   target=i+1+(x&65535);assert target-i in(5,6)and not(dests&set(range(i+2,target)));dead.update(range(i+2,target));branches+=1
 assert branches==7 and len(dead)==23;return dead
def main():
 target_packet.prepare()
 ws=streams();dead=[unreachable(w)for w in ws];visits=[set()for _ in ws];count=faults=0;padding=set()
 for c in cases():
  machines=[]
  for index,w in enumerate(ws):
   model=Semantics(c)
   try:model.run();wanted=None
   except MemoryBoundary as e:wanted=e.args
   m=Oracle(w,c);failure=finish(m)
   assert(public(m.memory),m.calls,m.observed,m.children,failure)==(public(model.m),model.calls,model.observed,model.children,wanted),(index,c,'effects/calls/fault',m.calls,model.calls,failure,wanted,m.observed,model.observed)
   if failure is None:assert m.r[2]==1 and all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
   visits[index].update((p-ENTRY)//4 for p in m.visits if ENTRY<=p<ENTRY+1036);machines.append(m)
   if index==0 and m.observed:padding.add(m.observed[0][69:])
  assert state(machines[0])==state(machines[2]),c
  count+=1;faults+=wanted is not None
 assert all(v==set(range(259))-d for v,d in zip(visits,dead)),[len(v)for v in visits]
 cuts=0
 for c in(Case(outcome=0,mask=21),Case(),Case(mutation=31,alias=4,phase=8)):
  end=Oracle(ws[0],c);assert finish(end)is None
  for cut in range(end.all_accesses):
   pair=[]
   for w in(ws[0],ws[2]):
    m=Oracle(w,c);m.cut=cut
    try:m.run();raise AssertionError('missed access cutoff')
    except AccessBoundary:pair.append(m)
   assert state(pair[0])==state(pair[1]),(c,cut);cuts+=1
 q=dict(cases=count,executions=3*count,fault_cases=faults,all64_child_null_masks=True,raw_original_public_effects_and_all72_copied_bytes_equal=True,all6_descriptor_bytes_and12_position_bytes_observed=True,unwritten_padding_bytes_not_zero_initialized=True,payload_padding_triplets_exercised=len(padding),original_guarded_complete_machine_and_trace_equal=True,words_per_stream=259,reachable_words_per_stream=[len(v)for v in visits],provably_unreachable_words=23,access_cut_pairs=cuts,saved_state_and_return1_checked=True,hardware_FCSR_CP0_or_exception_EPC_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
