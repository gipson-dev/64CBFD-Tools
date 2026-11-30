"""Independent strip packet semantics and bounded original/compiled execution."""
from tools.experiments import game_record_strip_span_150156f4_packet as target_packet
from pathlib import Path
from dataclasses import dataclass
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x150156f4;ROTATE=0x150a8050;TRANSFORM=0x150a7960;SUBMIT=0x151acbd4;MODE=0x800be9f0;RECORD=0x30000
u32=lambda n:n&0xffffffff
short=lambda n:((n&65535)^32768)-32768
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
@dataclass(frozen=True)
class Case:
 mode:int=0;index:int=0x123456a5;dims:tuple=(23,-17,31);height:int=-32768
 angles:tuple=(0x3f800000,0xbf800000);endpoint:tuple=(0x42c80000,0x42340000,0xc3480000)
 mutation:int=0;phase:int=0;seed:int=0;fault:int=0;result:int=0xdeadbeef;flag:int=0xa5
 @property
 def record(self):return RECORD
def fixture(c):
 m={STACK+c.phase+i:(i*17+165+c.seed*29)&255 for i in range(-2048,2048)}
 for p,n in((MODE-16,48),(RECORD-32,192)):m.update({p+i:(i*29+90)&255 for i in range(n)})
 for i,v in enumerate(c.dims):put(m,c.record+2*i,v,2)
 put(m,c.record+8,c.height,2);put(m,c.record+12,c.angles[0]);put(m,c.record+16,c.angles[1]);put(m,c.record+24,c.index);put(m,MODE,c.mode)
 m[c.record+21]=44<<2;m[c.record+22]=c.flag
 holes={1:(MODE,4),2:(c.record+24,4),3:(c.record+12,4),4:(c.record+16,4),5:(c.record,2),6:(c.record+2,2),7:(c.record+4,2),8:(c.record+8,2)}
 if c.fault:
  p,n=holes[c.fault]
  for i in range(n):m.pop(p+i,None)
 return m
def mutate(m,c,stage):
 if c.mutation&stage:
  for i,v in enumerate((-32768,32767,-1)if stage==1 else(32767,-32768,1234)):store(m,c.record+2*i,v,2)
  store(m,c.record+8,123 if stage==1 else -123,2);store(m,c.record+24,0xabcdef12 if stage==1 else 0x987654e3)
  store(m,MODE,44 if stage==1 else 11)
def matrix_values(c):return [bits(float(i+1))for i in range(16)]
def endpoint_values(c,m,a):return c.endpoint
class Semantics:
 def __init__(self,c,initial=None):self.c=c;self.m=fixture(c)if initial is None else dict(initial);self.calls=[];self.observed=[]
 def run(self):
  c=self.c;m=self.m;r=c.record;frame=STACK+c.phase-176;matrix=frame+88;points=frame+152;packet=frame+52
  mode=get(m,MODE);threshold={11:6,44:7,38:2}.get(mode)
  if threshold is not None and get(m,r+24)<threshold:return
  self.calls.append((ROTATE,(matrix,get(m,r+12),get(m,r+16),0)))
  for i,v in enumerate(matrix_values(c)):store(m,matrix+4*i,v)
  mutate(m,c,1)
  for i in range(3):store(m,matrix+48+4*i,bits(float(short(get(m,r+2*i,2)))))
  a=(matrix,0,bits(float(short(get(m,r+8,2)))),0,points+12,points+16,points+20)
  self.calls.append((TRANSFORM,a));self.observed.append(('matrix',data(m,matrix,64)))
  for i,v in enumerate(endpoint_values(c,m,a)):store(m,points+12+4*i,v)
  mutate(m,c,2)
  for i in range(3):store(m,points+4*i,bits(float(short(get(m,r+2*i,2)))))
  store(m,packet,get(m,r+24),1);y0=floating(get(m,points+4));y1=floating(get(m,points+16))
  for dst,choose in ((packet+4,y0<y1),(packet+16,y1<y0)):
   b=data(m,points+12*int(choose),12)
   for i,v in enumerate(b):store(m,dst+i,v,1)
  store(m,packet+28,bits(y1-y0)&0x7fffffff);store(m,packet+32,0,1)
  self.calls.append((SUBMIT,(packet,0)));self.observed.append(('packet',data(m,packet,36)))
class Oracle(FactoryOracle):
 def execute(self,w):
  if w>>26==17 and w>>21&31==16 and w&63 in(5,7):
   value=self.f[w>>11&31];self.f[w>>6&31]=value&0x7fffffff if w&63==5 else value^0x80000000
  else:super().execute(w)
 def __init__(self,words,c):
  self.c=c;self.observed=[]
  super().__init__(words,fixture(c),c,entry=ENTRY,arguments=(c.record,));self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
 def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
 def put(self,p,v,n):
  if self.recording and(p%n or any(p+i not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
  super().put(p,v,n)
 def record_call(self,t):
  assert t in(ROTATE,TRANSFORM,SUBMIT),hex(t)
  a=tuple(map(u32,self.arguments({ROTATE:4,TRANSFORM:7,SUBMIT:2}[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t==TRANSFORM:self.observed.append(('matrix',data(self.memory,a[0],64)))
  if t==SUBMIT:self.observed.append(('packet',data(self.memory,a[0],36)))
 def hook(self,t):
  c=self.c;m=self.memory;a=self.calls[-1][1]
  if t==ROTATE:
   for i,v in enumerate(matrix_values(c)):store(m,a[0]+4*i,v)
   mutate(m,c,1)
  elif t==TRANSFORM:
   for p,v in zip(a[4:],endpoint_values(c,m,a)):store(m,p,v)
   mutate(m,c,2)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(c.result)
def streams():
 target_packet.prepare()
 original=list(struct.unpack('>134I',(O/'original-function.bin').read_bytes()));out=[original]
 for name in('qualified-owner.o','replay-proposed-generic.o'):
  b,refs=payload(O/name,'func_150156F4');syms={n:int(n[2:],16)if n.startswith('D_')else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};out.append(bound_blob(b,refs,syms))
 assert all(w==original for w in out);return out
def cases():
 for mode,index in itertools.product((0,11,44,38,0xffffffff),(0,1,2,5,6,7,8,255,256,0x7fffffff,0x80000000,0xffffffff)):yield Case(mode=mode,index=index)
 for seed in range(256):yield Case(seed=seed,flag=seed,result=seed)
 for axis,v in itertools.product(range(4),(-32768,-1,0,1,32767)):
  a=list(Case().dims)+( [Case().height]);a[axis]=v;yield Case(dims=tuple(a[:3]),height=a[3])
 for y,mutation,phase in itertools.product((0,0x80000000,bits(-17),bits(-18),bits(-16),0x7f800000,0xff800000,0x7fc12345,0xffc23456),range(4),(0,8)):
  yield Case(endpoint=(bits(-1),y,bits(1)),mutation=mutation,phase=phase)
 for fault,mode,index in itertools.product(range(1,9),(0,11,44,38),(0,7)):yield Case(fault=fault,mode=mode,index=index)
def finish(m):
 try:m.run();return None
 except MemoryBoundary as e:return e.args
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def main():
 target_packet.prepare()
 ws=streams();visits=[set()for _ in ws];count=faults=0;padding=set()
 for c in cases():
  model=Semantics(c)
  try:model.run();wanted=None
  except MemoryBoundary as e:wanted=e.args
  machines=[]
  for i,w in enumerate(ws):
   m=Oracle(w,c);failure=finish(m)
   assert(public(m.memory),m.calls,m.observed,failure)==(public(model.m),model.calls,model.observed,wanted),(i,c,m.observed,model.observed,failure,wanted)
   if failure is None:assert m.r[2]==1 and all(m.r[j]==m.initial_gpr[j]for j in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
   visits[i].update((p-ENTRY)//4 for p in m.visits if ENTRY<=p<ENTRY+536);machines.append(m)
  assert state(machines[0])==state(machines[1])==state(machines[2])
  if model.observed and model.observed[-1][0]=='packet':padding.add(bytes(model.observed[-1][1][i]for i in(1,2,3,33,34,35)))
  count+=1;faults+=wanted is not None
 # Three redundant block-opening instructions have no incoming CFG edge.
 dead={15,24,33};w=ws[0];targets={i+1+(((v&65535)^32768)-32768)for i,v in enumerate(w)if v>>26 in(1,4,5,6,7,20,21,22,23)}
 assert not targets&dead and all(w[i-2]>>26==4 and w[i-2]>>21&31==0 and w[i-2]>>16&31==0 for i in dead)
 assert all(v==set(range(134))-dead for v in visits),[sorted(set(range(134))-v)for v in visits]
 cuts=0
 for c in(Case(),Case(mode=44,index=0),Case(mutation=3,phase=8)):
  end=Oracle(ws[0],c);assert finish(end)is None
  for cut in range(end.all_accesses):
   pair=[]
   for w in(ws[0],ws[2]):
    m=Oracle(w,c);m.cut=cut
    try:m.run();raise AssertionError('missed cutoff')
    except AccessBoundary:pair.append(m)
   assert state(pair[0])==state(pair[1]);cuts+=1
 q=dict(cases=count,executions=3*count,fault_cases=faults,words_per_stream=134,reachable_words_per_stream=[len(v)for v in visits],provably_unreachable_words=sorted(dead),access_cut_pairs=cuts,payload_padding_patterns=len(padding),all36_copied_bytes_including6_unwritten_bytes=True,all16_matrix_words_and7_transform_arguments=True,unsigned_thresholds_signed_coordinates_low_byte_selector=True,ties_and_unordered_choose_first_point_twice=True,helper_mutations_and_caller_clobbers=True,saved_state_and_return1_checked=True,hardware_FCSR_or_gameplay_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
