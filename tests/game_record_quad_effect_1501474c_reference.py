"""Independent binary32 quad model, raw/retail/guarded guest and access prefixes."""
from tools.experiments import game_record_quad_effect_1501474c_packet as target_packet
from pathlib import Path
from dataclasses import dataclass,replace
import itertools,json,math,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
ENTRY=0x1501474c;SIN=0x15047d60;COS=0x15047c00;FACTORY=0x15149130;COPY=0x10022ec0
PRE=0x80096690;POST=0x80096694;RECORD=0x30000;OUTPUT=0x50000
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
@dataclass(frozen=True)
class Case:
 dims:tuple=(23,-17,31,9,5,13);flag:int=0;first:int=0x803f017f;second:int=0xff804001
 angle:int=0x42340000;pre:int=0x3c8efa35;post:int=0x3c8efa35;sine:int=0x3f000000;cosine:int=0x3f400000
 outcome:int=1;mutation:int=0;phase:int=0;alias:int=0;fault:int=0
 @property
 def record(self):return PRE-16 if self.alias==3 else RECORD
 @property
 def output(self):return self.record if self.alias==1 else PRE-40 if self.alias==2 else OUTPUT
def fixture(c):
 m={STACK+c.phase+i:(i*17+165)&255 for i in range(-2048,2048)}
 for p,n in((PRE-64,256),(RECORD-32,256),(OUTPUT-32,320)):m.update({p+i:(i*29+90)&255 for i in range(n)})
 for i,v in enumerate(c.dims):put(m,c.record+2*i,v,2)
 for p,v in((c.record+16,c.angle),(c.record+24,c.first),(c.record+28,c.second),(PRE,c.pre),(POST,c.post)):put(m,p,v)
 m[c.record+21]=21<<2;m[c.record+22]=c.flag
 holes={1:(c.record,2),2:(c.record+4,2),3:(c.record+22,1),4:(PRE,4),5:(c.record+16,4),6:(POST,4),7:(c.record+6,2),8:(c.record+10,2),9:(c.record+2,2),10:(c.record+8,2),11:(c.record+28,4),12:(c.record+24,4),13:(c.output+65,1)}
 if c.fault:
  p,n=holes[c.fault]
  for i in range(n):m.pop(p+i,None)
 return m
def effect(m,c,t):
 if t==SIN and c.mutation&1:
  store(m,c.record,0x8000,2);store(m,c.record+4,0x7fff,2);store(m,c.record+16,0xc2340000);store(m,POST,0x3e800000)
 if t==COS and c.mutation&2:
  for i,v in enumerate((32767,1,-32768,-32768,32767,32767)):store(m,c.record+2*i,v,2)
  store(m,c.record+24,0x12345678);store(m,c.record+28,0x80ff017f)
 if t==FACTORY and c.mutation&4:
  store(m,PRE,0xbf800000);store(m,POST,0x40400000);m[c.record+22]^=0x5a
def initialize(m,p):
 store(m,p+14,300,2)
 for off,v in((16,255),(17,44),(18,255),(13,0),(19,0)):store(m,p+off,v,1)
 for i in range(16):store(m,p+20+i,0,1)
def public(m):return{p:v for p,v in m.items()if not STACK-3072<=p<STACK+3072}
class Semantics:
 def __init__(self,c,initial=None):self.c=c;self.m=fixture(c)if initial is None else dict(initial);self.calls=[];self.observed=[]
 def run(self):
  c=self.c;m=self.m;r=c.record;frame=STACK+c.phase-176;packet=frame+112
  x=float(short(get(m,r,2)));z=float(short(get(m,r+4,2)));store(m,r+22,get(m,r+22,1)|4,1)
  coef=get(m,PRE);arg=bits(floating(get(m,r+16))*floating(coef));self.calls.append((SIN,(arg,)));effect(m,c,SIN);s=floating(c.sine)
  coef=get(m,POST);arg=bits(floating(get(m,r+16))*floating(coef));self.calls.append((COS,(arg,)));effect(m,c,COS);co=floating(c.cosine)
  # Repeated signed loads and integer negation precede each float conversion.
  corners=[]
  for sx,sz in((1,1),(1,-1),(-1,-1),(-1,1)):
   hx=float(sx*short(get(m,r+6,2)));hz=float(sz*short(get(m,r+10,2)))
   px=rounded(rounded(rounded(hx*co)+x)+rounded(hz*s))
   hz=float(sz*short(get(m,r+10,2)));hx=float(sx*short(get(m,r+6,2)))
   pz=rounded(rounded(rounded(hz*co)+z)-rounded(hx*s));corners.append((px,pz))
  values=[*corners[1],*corners[2],*(rounded(a-b)for a,b in zip(corners[0],corners[1])),*(rounded(a-b)for a,b in zip(corners[3],corners[2]))]
  values.extend((float(short(get(m,r+2,2))+short(get(m,r+8,2))),float(short(get(m,r+2,2)))))
  values.extend((rounded(rounded(float(get(m,r+28)&255)/256)*.5),rounded(rounded(float(get(m,r+28)>>8&255)/256)*.5),0.0,rounded(rounded(float(get(m,r+28)>>16&255)/256)*250),rounded(rounded(float(get(m,r+28)>>24&255)/256)*250)))
  data=struct.pack('>15I',*map(bits,values))+bytes((get(m,r+24)>>(8*i))&255 for i in range(4));assert len(data)==64
  self.calls.append((FACTORY,(300,0xffffffff,44,0xffffffff,0,0,64,255,0)));effect(m,c,FACTORY)
  if not c.outcome:return
  initialize(m,c.output);self.calls.append((COPY,(c.output+40,packet,64)));self.observed.append(data)
  for i,v in enumerate(data):store(m,c.output+40+i,v,1)
class Oracle(FactoryOracle):
 def __init__(self,words,c):
  self.c=c;self.observed=[];super().__init__(words,fixture(c),c,entry=ENTRY,arguments=(c.record,));self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
 def get(self,p,n):get(self.memory,p,n);return super().get(p,n)
 def put(self,p,v,n):
  if self.recording and(p%n or any(p+i not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
  super().put(p,v,n)
 def record_call(self,t):
  assert t in(SIN,COS,FACTORY,COPY),hex(t)
  a=(self.f[12],)if t in(SIN,COS)else tuple(map(u32,self.arguments(9 if t==FACTORY else 3)))
  self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t==COPY:self.observed.append(bytes(self.memory[a[1]+i]for i in range(a[2])))
 def hook(self,t):
  c=self.c;m=self.memory;a=self.calls[-1][1];result=0xa5000002
  if t==FACTORY:
   effect(m,c,t);result=c.output if c.outcome else 0
   if result:initialize(m,result)
  elif t==COPY:
   dest,src,n=a;assert 0<=n<=64
   for i in range(n):store(m,dest+i,get(m,src+i,1),1)
   result=dest
  else:effect(m,c,t)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(result)
  if t in(SIN,COS):self.f[0]=c.sine if t==SIN else c.cosine
def streams():
 target_packet.prepare()
 original=list(struct.unpack('>261I',(O/'original-function.bin').read_bytes()));out=[original]
 for name in('qualified-owner.o','replay-proposed-generic.o'):
  data,refs=payload(O/name,'func_1501474C');special={'memcpy':COPY,'sinf':SIN,'cosf':COS};syms={n:special[n]if n in special else int(n.rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};out.append(bound_blob(data,refs,syms))
 assert original==out[2];return out
def cases(retail=None):
 for flag in range(256):yield Case(flag=flag,second=(flag<<24)|(flag<<16)|(flag<<8)|flag,outcome=flag&1)
 for i in range(6):
  for h in(-32768,-1,0,1,32767):
   d=list(Case().dims);d[i]=h;yield Case(dims=tuple(d))
 packed=(0,1,255,0xff000000,0x80008000,0xffffffff,0x12345678)
 for a,b in itertools.product(packed,packed):yield Case(first=a,second=b)
 for mutation,alias,phase,outcome in itertools.product(range(8),range(4),(0,8),(0,1)):yield Case(mutation=mutation,alias=alias,phase=phase,outcome=outcome)
 fs=(0,0x80000000,0x3f800000,0xbf800000,0x7f800000,0x7fc12345)
 for a,b in itertools.product(fs,fs):yield Case(sine=a,cosine=b)
 for a,b in itertools.product(fs,fs):yield Case(pre=a,post=b)
 if retail is None:retail=json.loads((O/'bindings.json').read_bytes())['retail_float_bits']
 for angle in fs:yield Case(angle=angle,pre=retail['D_80096690'],post=retail['D_80096694'])
 for fault,outcome in itertools.product(range(1,14),(0,1)):yield Case(fault=fault,outcome=outcome)
def finish(m):
 try:m.run();return None
 except MemoryBoundary as e:return e.args
def state(m):return m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls,m.events,m.current_pc,m.delay_of,m.all_accesses
def unreachable(w):
 dests={i+1+(((x&65535)^32768)-32768)for i,x in enumerate(w)if x>>26 in(1,4,5,6,7,20,21,22,23)};dead=set()
 for i,x in enumerate(w):
  if x>>26==1 and x>>16&31==1:
   reg=x>>21&31;assert w[i-1]>>26==17 and w[i-2]>>26==12 and w[i-2]&65535==255 and w[i-2]>>16&31==reg
   target=i+1+(x&65535);assert target==i+5 and not(dests&set(range(i+2,target)));dead.update(range(i+2,target))
 assert len(dead)==12;return dead
def main():
 target_packet.prepare()
 ws=streams();dead=[unreachable(w)for w in ws];visits=[set()for _ in ws];count=faults=0
 for c in cases():
  machines=[]
  for index,w in enumerate(ws):
   model=Semantics(c)
   try:model.run();wanted=None
   except MemoryBoundary as e:wanted=e.args
   m=Oracle(w,c);failure=finish(m)
   assert(public(m.memory),m.calls,m.observed,failure)==(public(model.m),model.calls,model.observed,wanted),(index,c,'effects/calls/fault',m.calls,model.calls,failure,wanted,m.observed,model.observed)
   if failure is None:assert m.r[2]==1 and all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
   visits[index].update((p-ENTRY)//4 for p in m.visits if ENTRY<=p<ENTRY+1044);machines.append(m)
  assert state(machines[0])==state(machines[2]),c
  count+=1;faults+=wanted is not None
 assert all(v==set(range(261))-d for v,d in zip(visits,dead)),[len(v)for v in visits]
 cuts=0
 for c in(Case(outcome=0),Case(),Case(mutation=7,alias=2,phase=8)):
  end=Oracle(ws[0],c);assert finish(end)is None
  for cut in range(end.all_accesses):
   pair=[]
   for w in(ws[0],ws[2]):
    m=Oracle(w,c);m.cut=cut
    try:m.run();raise AssertionError('missed access cutoff')
    except AccessBoundary:pair.append(m)
   assert state(pair[0])==state(pair[1]),(c,cut);cuts+=1
 q=dict(cases=count,executions=3*count,fault_cases=faults,raw_original_public_effects_and_payload_equal=True,original_guarded_complete_machine_and_trace_equal=True,words_per_stream=261,reachable_words_per_stream=[len(v)for v in visits],provably_unreachable_words=12,access_cut_pairs=cuts,saved_state_and_return1_checked=True,trig_hooks_are_programmable_contracts=True,hardware_FCSR_or_exception_EPC_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
