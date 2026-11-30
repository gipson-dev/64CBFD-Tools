"""Independent column packet/sound semantics and bounded retail execution."""
from tools.experiments import game_record_column_effect_15013778_packet as target_packet
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
from functools import cache
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x15013778;ROTATE=0x150a8050;TRANSFORM=0x150a7960;FACTORY=0x15149130;COPY=0x10022ec0;SOUND=0x1000fa64;CALLBACK=0x1000ef40
COEFS=(0x80096640,0x80096644);RECORD=0x30000;OUTPUT=0x50000
u32=lambda n:n&0xffffffff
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
def data(m,p,n):return bytes(get(m,p+i,1)for i in range(n))
def public(m):return{p:v for p,v in m.items()if not STACK-3072<=p<STACK+3072}
@cache
def calibration():return json.loads((O/'bindings.json').read_bytes())['retail_float_bits']
@dataclass(frozen=True)
class Case:
 dims:tuple=(23,-17,31);height:int=127;width:int=-32768;angles:tuple=(0x3f800000,0xbf800000)
 endpoint:tuple=(0x42c80000,0x42340000,0xc3480000);coefs:tuple=(0x3e4d053a,0x3d4cdccc)
 mutation:int=0;phase:int=0;seed:int=0;fault:int=0;result:int=0xdeadbeef;flag:int=0xa5;outcome:int=1;alias:int=0
 @property
 def record(self):return RECORD
 @property
 def output(self):return self.record-40 if self.alias==1 else COEFS[0]-40 if self.alias==2 else OUTPUT
def fixture(c):
 m={STACK+c.phase+i:(i*17+165+c.seed*29)&255 for i in range(-2048,2048)}
 for p,n in((COEFS[0]-64,224),(RECORD-64,256),(OUTPUT-32,256)):m.update({p+i:(i*29+90)&255 for i in range(n)})
 for i,v in enumerate((*c.dims,c.width,c.height)):put(m,c.record+2*i,v,2)
 put(m,c.record+12,c.angles[0]);put(m,c.record+16,c.angles[1]);m[c.record+21]=34<<2;m[c.record+22]=c.flag
 for p,v in zip(COEFS,c.coefs):put(m,p,v)
 holes={1:(c.record+8,2),2:(c.record+6,2),3:(c.record+12,4),4:(c.record+16,4),5:(c.record,2),6:(c.record+2,2),7:(c.record+4,2),8:(COEFS[0],4),9:(COEFS[1],4),10:(c.output+50,1)}
 if c.fault:
  p,n=holes[c.fault]
  for i in range(n):m.pop(p+i,None)
 return m
def mutate(m,c,stage):
 if c.mutation&stage:
  for i,v in enumerate((-32768,32767,-1)if stage==1 else(32767,-32768,1234)):store(m,c.record+2*i,v,2)
  store(m,c.record+8,-123 if stage==1 else -32767,2);store(m,c.record+6,stage*13,2)
  store(m,COEFS[0],bits(float(stage)));store(m,COEFS[1],bits(float(-stage)))
def matrix_values(c):return[bits(float(i+1))for i in range(16)]
def endpoint_values(c,m,a):return c.endpoint
def initialize(m,p):
 store(m,p+14,300,2)
 for off,v in((13,0),(16,255),(17,25),(18,255),(19,23)):store(m,p+off,v,1)
 for i in range(16):store(m,p+20+i,0,1)
class Semantics:
 def __init__(self,c,initial=None):self.c=c;self.m=fixture(c)if initial is None else dict(initial);self.calls=[];self.observed=[]
 def run(self):
  c=self.c;m=self.m;r=c.record;frame=STACK+c.phase-200;matrix=frame+80;packet=frame+144
  h=short(get(m,r+8,2))
  if not h:return
  diameter=rounded(float(h)+float(h));inverse=rounded(1.0/diameter);width=short(get(m,r+6,2));coefs=[get(m,p)for p in COEFS]
  angles=[get(m,r+12),get(m,r+16)]
  for i in range(3):store(m,packet+4*i,bits(float(short(get(m,r+2*i,2)))))
  for off,v in((24,bits(diameter)),(28,bits(float(width))),(32,angles[0]),(36,angles[1]),(40,0),(44,coefs[0]),(48,coefs[1])):store(m,packet+off,v)
  self.calls.append((ROTATE,(matrix,get(m,r+12),get(m,r+16),0)))
  for i,v in enumerate(matrix_values(c)):store(m,matrix+4*i,v)
  mutate(m,c,1);a=(matrix,0,bits(diameter),0,packet+12,packet+16,packet+20);self.calls.append((TRANSFORM,a));self.observed.append(('matrix',data(m,matrix,64)))
  for p,v in zip(a[4:],endpoint_values(c,m,a)):store(m,p,v)
  mutate(m,c,2)
  for i in range(3):store(m,packet+12+4*i,bits(floating(get(m,packet+12+4*i))*inverse))
  self.calls.append((FACTORY,(300,0xffffffff,25,0xffffffff,0,23,52,255,0)));mutate(m,c,4)
  if c.outcome:
   initialize(m,c.output);self.calls.append((COPY,(c.output+40,packet,52)));b=data(m,packet,52);self.observed.append(('packet',b))
   for i,v in enumerate(b):store(m,c.output+40+i,v,1)
  h=short(get(m,r+8,2));y=short(get(m,r+2,2));x=short(get(m,r,2));z=short(get(m,r+4,2));half=(abs(h)//2)*(-1 if h<0 else 1)
  self.calls.append((SOUND,tuple(map(u32,(0x67c,x,short(y+h),z,12000,2*h,half,CALLBACK,0,0,8,0)))))
class Oracle(FactoryOracle):
 def __init__(self,words,c):
  self.c=c;self.observed=[]
  super().__init__(words,fixture(c),c,entry=ENTRY,arguments=(c.record,));self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
 def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
 def put(self,p,v,n):
  if self.recording and(p%n or any(p+i not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
  super().put(p,v,n)
 def execute(self,w):
  if w>>26==17 and w>>21&31==16 and w&63==7:self.f[w>>6&31]=self.f[w>>11&31]^0x80000000
  else:super().execute(w)
 def record_call(self,t):
  assert t in(ROTATE,TRANSFORM,FACTORY,COPY,SOUND),hex(t)
  a=tuple(map(u32,self.arguments({ROTATE:4,TRANSFORM:7,FACTORY:9,COPY:3,SOUND:12}[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t==TRANSFORM:self.observed.append(('matrix',data(self.memory,a[0],64)))
  if t==COPY:self.observed.append(('packet',data(self.memory,a[1],52)))
 def hook(self,t):
  c=self.c;m=self.memory;a=self.calls[-1][1];result=c.result
  if t==ROTATE:
   for i,v in enumerate(matrix_values(c)):store(m,a[0]+4*i,v)
   mutate(m,c,1)
  elif t==TRANSFORM:
   for p,v in zip(a[4:],endpoint_values(c,m,a)):store(m,p,v)
   mutate(m,c,2)
  elif t==FACTORY:
   mutate(m,c,4);result=c.output if c.outcome else 0
   if result:initialize(m,result)
  elif t==COPY:
   dest,src,n=a
   for i in range(n):store(m,dest+i,get(m,src+i,1),1)
   result=dest
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(result)
def streams():
 target_packet.prepare()
 original=list(struct.unpack('>125I',(O/'original-function.bin').read_bytes()));out=[original]
 for name in('qualified-owner.o','replay-proposed-generic.o'):
  b,refs=payload(O/name,'func_15013778');syms={n:0x10022ec0 if n=='memcpy'else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};out.append(bound_blob(b,refs,syms))
 assert original==out[2];return out
def cases():
 for h,outcome,mutation,phase in itertools.product((-32768,-32767,-3,-2,-1,0,1,2,3,32767),(0,1),range(8),(0,8)):yield Case(height=h,outcome=outcome,mutation=mutation,phase=phase)
 for flag in range(256):yield Case(flag=flag,seed=flag)
 for axis,v in itertools.product(range(4),(-32768,-1,0,1,32767)):
  d=list(Case().dims)+[Case().width];d[axis]=v;yield Case(dims=tuple(d[:3]),width=d[3])
 for y,h in itertools.product((-32768,-1,0,1,32767),(-32768,-1,1,32767)):yield Case(dims=(1,y,-1),height=h)
 for v,i in itertools.product((0,0x80000000,0x7f800000,0xff800000,0x7fc12345),range(3)):
  p=list(Case().endpoint);p[i]=v;yield Case(endpoint=tuple(p))
 for fault,h,outcome in itertools.product(range(1,11),(0,-1),(0,1)):yield Case(fault=fault,height=h,outcome=outcome)
 for alias,mutation,outcome in itertools.product((1,2),range(8),(0,1)):yield Case(alias=alias,mutation=mutation,outcome=outcome)
 retail=calibration();yield Case(coefs=tuple(retail['D_'+f'{p:08X}']for p in COEFS))
def finish(m):
 try:m.run();return None
 except MemoryBoundary as e:return e.args
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def main():
 target_packet.prepare()
 ws=streams();visits=[set()for _ in ws];count=faults=0
 for c in cases():
  model=Semantics(c)
  try:model.run();wanted=None
  except MemoryBoundary as e:wanted=e.args
  machines=[]
  for i,w in enumerate(ws):
   m=Oracle(w,c);failure=finish(m)
   assert(public(m.memory),m.calls,m.observed,failure)==(public(model.m),model.calls,model.observed,wanted),(i,c,m.calls,model.calls,m.observed,model.observed,failure,wanted)
   if failure is None:assert m.r[2]==1 and all(m.r[j]==m.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
   visits[i].update((p-ENTRY)//4 for p in m.visits if ENTRY<=p<ENTRY+500);machines.append(m)
  assert state(machines[0])==state(machines[2])
  count+=1;faults+=wanted is not None
 assert all(v==set(range(125))for v in visits),[sorted(set(range(125))-v)for v in visits]
 cuts=0
 for c in(Case(),Case(height=0),Case(outcome=0,mutation=7,phase=8)):
  end=Oracle(ws[0],c);assert finish(end)is None
  for cut in range(end.all_accesses):
   pair=[]
   for w in(ws[0],ws[2]):
    m=Oracle(w,c);m.cut=cut
    try:m.run();raise AssertionError('missed cutoff')
    except AccessBoundary:pair.append(m)
   assert state(pair[0])==state(pair[1]);cuts+=1
 q=dict(cases=count,executions=3*count,fault_cases=faults,words_per_stream=125,reachable_words_per_stream=[len(v)for v in visits],provably_unreachable_words=0,access_cut_pairs=cuts,all52_initialized_copied_bytes=True,signed_half_division_and_wrapped_sound_Y=True,sound_submitted_after_failed_effect_allocation=True,raw_original_public_effects_equal=True,original_guarded_complete_machine_and_trace_equal=True,helper_mutations_aliases_and_caller_clobbers=True,saved_state_and_return1_checked=True,hardware_FCSR_or_gameplay_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
