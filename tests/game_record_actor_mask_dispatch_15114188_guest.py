"""Independent byte-level record/actor scheduler, effectful providers and ABI."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_record_actor_mask_dispatch_15114188_compile as r
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests import test_game_actor_burst_consumer_match as faults
ENTRY,HELPER=0x15114188,0x1511473c
COUNT,BASE,MASKS,ACTORS=0x800dbef0,0x800dbef4,0x800dbf94,0x800cc2d0
RECORDS,OTHER_RECORDS,MASK0,MASK1,MARK=0x30000,0x40000,0x50000,0x51000,0x70000
SERVICES=(0x11010000,0x11020000);N=3;ACTOR_BYTES=26*0x32c
u32=lambda x:x&0xffffffff
s32=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
 count:int=1;pending:tuple=(1,0,0);flags:int=4;dispatch:int=0;callback:int=1;tag:int=0xff;mode:int=0;seed:int=0;phase:int=0;alias:int=0;lazy:int=0
def record_base(c):return ACTORS+0xd8 if c.alias==1 else RECORDS
def fixture(c):
 home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 for base,length in((ACTORS,ACTOR_BYTES),(RECORDS,N*160),(OTHER_RECORDS,N*160),(MASK0,12),(MASK1,12),(MARK,16)):m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(length)})
 rb=record_base(c)
 for bank in(rb,OTHER_RECORDS):
  for i in range(N):
   p=bank+i*160;put(m,p+0x4f,c.flags,1);put(m,p+0x92,c.dispatch,1);put(m,p+0x78,SERVICES[(i+c.seed)&1]if c.callback else 0)
 for j in range(26):put(m,ACTORS+j*0x32c+0x127,c.tag if j%3 else(c.tag^0x55),1)
 masks=rb+0x4c if c.alias==2 else MASK0
 for bank in(masks,MASK1):
  for i,word in enumerate(c.pending):put(m,bank+4*i,word)
 for p,v in((COUNT,c.count),(BASE,rb),(MASKS,masks)):put(m,p,v)
 for i in range(16):m[MARK+i]=0
 if c.lazy and s32(c.count)<=0:
  for p in(BASE,MASKS):
   for j in range(4):m.pop(p+j)
 if c.lazy and not c.callback:
  for j in range(26):m.pop(ACTORS+j*0x32c+0x127,None)
 return m
def effect(m,c,target,args,ordinal):
 indirect=target in SERVICES
 if indirect:
  p,actor,context,_=args;index=(p-context)//160
 else:
  actor,index=args;p=read(m,BASE)+index*160
 j=(actor-ACTORS)//0x32c;assert 0<=index<N and 0<=j<25,(target,args,index,j)
 put(m,MARK,ordinal);put(m,MARK+4,u32(read(m,MARK+4)*33+(1 if indirect else 2)));put(m,MARK+8,u32(index*32+j));put(m,MARK+12,target)
 if c.mode&1:
  put(m,p+0x4f,read(m,p+0x4f,1)^0xc,1);put(m,p+0x92,read(m,p+0x92,1)^1,1);put(m,actor+0x127,read(m,actor+0x127,1)^0xff,1)
  put(m,p+0x78,SERVICES[(ordinal+index)&1])
 if c.mode&2:
  put(m,BASE,OTHER_RECORDS if ordinal&1 else record_base(c));put(m,MASKS,MASK1 if ordinal&1 else(MASK0 if c.alias!=2 else record_base(c)+0x4c))
 if c.mode&4:
  address=read(m,MASKS)+4*index;value=read(m,address)
  if ordinal%3==0:value=0
  else:value|=(1<<j)|0x80000000
  put(m,address,value)
 if c.mode&8:put(m,COUNT,(3,0,1)[ordinal%3])
def reference(initial,c):
 m=dict(initial);calls=[];count=s32(read(m,COUNT));index=0
 while index<count:
  address=read(m,MASKS)+index*4;pending=read(m,address)
  if pending:
   j=0
   while j<25 and pending:
    bit=1<<j
    if pending&bit:
     put(m,address,pending^bit);context=read(m,BASE);p=context+index*160;callback=read(m,p+0x78);actor=ACTORS+j*0x32c
     if callback and(read(m,p+0x92,1)or read(m,actor+0x127,1)!=255):
      args=(p,actor,context,callback);calls.append((callback,args));effect(m,c,callback,args,len(calls))
     p=read(m,BASE)+index*160;flags=read(m,p+0x4f,1)
     if flags&4 and not(flags&8):
      args=(actor,index);calls.append((HELPER,args));effect(m,c,HELPER,args,len(calls))
    j+=1
    if j<25:address=read(m,MASKS)+index*4;pending=read(m,address)
   p=read(m,BASE)+index*160;put(m,p+0x4f,read(m,p+0x4f,1)&~0x8c,1);count=s32(read(m,COUNT))
  index+=1
 return m,calls
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(0xdeadbeef,0x87654321,0x12345678,0xfedcba98));self.c=c;self.provider_count=0;self.visits=set()
 def execute(self,w):
  self.visits.add(self.current_pc);op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
  if op==0 and fn in(4,36,38):
   a,b=u32(self.r[rs]),u32(self.r[rt]);self.r[rd]=u32(b<<(a&31))if fn==4 else a&b if fn==36 else a^b;self.r[0]=0
  else:super().execute(w)
 def get(self,p,n):
  if getattr(self,'recording',False)and self.own_instruction:assert all(u32(p+i)in self.memory for i in range(n)),('Unmapped read',hex(p),n)
  return super().get(p,n)
 def record_call(self,t):
  assert t in(ENTRY,HELPER,*SERVICES),hex(t);a=tuple(map(u32,self.arguments(0 if t==ENTRY else 2 if t==HELPER else 4)));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t!=ENTRY:self.provider_count+=1
 def hook(self,t):
  assert t in(HELPER,*SERVICES);effect(self.memory,self.c,t,self.calls[-1][1],self.provider_count)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=0x98765432
def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>112I',(r.O/'original-func_15114188.bin').read_bytes()))]
 for label,n in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(r.O/n,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 for count,pending,flags,dispatch,callback,mode,phase in itertools.product((0,1,3),((0,0,0),(1,2,4),(0x1000000,0x80000000,0xf0000001)),(0,4,8,12),(0,1),(0,1),(0,1,2,4,8,15),(0,8)):
  yield Case(count=count,pending=pending,flags=flags,dispatch=dispatch,callback=callback,mode=mode,phase=phase,seed=(count+flags+mode)&255)
 for bit,mode in itertools.product(range(32),(0,3,15)):yield Case(pending=(1<<bit,0,0),mode=mode,seed=bit)
 for value in range(256):
  yield Case(flags=value,dispatch=value,tag=value,seed=value,pending=(0x1000001,0,0))
 for count in(-2147483648,-1,0):yield Case(count=count,lazy=1)
 for phase,alias,mode in itertools.product((0,8),(1,2),(0,3,15)):yield Case(count=3,pending=(0x1000001,2,0x80000004),alias=alias,mode=mode,phase=phase,seed=11)
 yield Case(count=1,pending=(1,0,0),callback=0,lazy=1)
def visible(m):return(m.memory,[m.r[i]for i in(*range(16,24),28,29,30,31)],m.f[20:],m.trace,m.calls,m.all_accesses)
def full(m):return(m.memory,m.r,m.f,m.trace,m.calls,m.hi,m.lo,m.current_pc,m.delay_of,m.all_accesses)
def caller_windows(ss):
 executions=0;start,stop=0x150191b0,0x150191b8;window=(0x0d445062,0)
 for count,mode,phase in itertools.product((0,1,3),(0,3,15),(0,8)):
  c=Case(count=count,mode=mode,phase=phase,pending=(0x1000001,2,4));initial=fixture(c);expected,calls=reference(initial,c);models=[]
  for _,body in ss:
   connected=dict(zip(range(ENTRY,ENTRY+448,4),body));connected[stop]=0;m=Oracle(window,initial,c,entry=start,connected=connected);m.code=WindowCode(m.code,m);m.code.ends=(stop,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Caller continuation not reached')
   assert m.calls==[(ENTRY,())]+calls and public(m.memory)==public(expected);models.append(m);executions+=1
  assert all(visible(m)==visible(models[0])for m in models[1:])
 return executions
def main():
 ss=streams();coverage=[set()for _ in ss];cases=executions=0
 for c in corpus():
  initial=fixture(c);expected,calls=reference(initial,c);models=[]
  for j,(label,words)in enumerate(ss):
   m=Oracle(words,initial,c);before=m.r[:];bf=m.f[:];m.run();assert public(m.memory)==public(expected),(cases,label,'public');assert m.calls==calls,(cases,label,'calls',m.calls[:4],calls[:4])
   assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30,31))and m.f[20:]==bf[20:]
   models.append(m);coverage[j]|={p for p in m.visits if ENTRY<=p<ENTRY+448};executions+=1
  assert all(visible(m)==visible(models[0])for m in models[1:]),(cases,'ordinary ABI/access trace')
  assert full(models[0])==full(models[2])==full(models[3]);cases+=1
 connected=caller_windows(ss);fault_executions=0
 for c in(Case(count=0),Case(mode=3),Case(pending=(0x1000000,0,0),callback=0,flags=0)):
  initial=fixture(c);normal=Oracle(ss[0][1],initial,c);normal.run()
  for cut in range(normal.all_accesses):
   models=[]
   for j in(0,2,3):
    m=Oracle(ss[j][1],initial,c);m.cut=cut
    try:m.run()
    except faults.AccessBoundary:pass
    else:raise AssertionError(('Unfired fault boundary',cut))
    models.append(m);fault_executions+=1
   assert full(models[0])==full(models[1])==full(models[2])
 assert [len(x)for x in coverage]==[112]*4
 q=dict(function=r.FN,cases=cases,executions=executions,coverage_words=[len(x)for x in coverage],all_public_bytes_calls_accesses_and_private_frame_equal=True,raw_compared_under_ordinary_void_ABI=True,indirect_all_four_argument_registers_checked=True,callee_saved_registers_and_FPRs_restored=True,provider_mutation_modes=16,original_caller_window_executions=connected,padded_original_fault_prefix_executions=fault_executions,source_installed=False,matching_credit=0,scope='Bounded valid storage for up to three records and25 actors, with callback/base/mask/count mutations. Guest-only overlapping backing is separate from native C object qualification. Raw volatile-register/fault-PC identity is excluded; both padded streams equal original in full state.')
 (r.O/'semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
