"""Independent record lifecycle model, live counts, aliasing and helper mutations."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_record_resource_activation_15113c88_compile as r
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests import test_game_actor_burst_consumer_match as faults
ENTRY,PLAYER,GATE,CREATE,REMOVE=0x15113C88,0x150859AC,0x15022B08,0x1510D970,0x1516972C
A,B,STRIDE,CAPACITY,RA,RB=0x30000,0x34000,160,8,0x50000,0x51000
COUNT,TABLE,PLAYERS,SUPPRESS,MODE=0x800DBEF0,0x800DBEF4,0x80082FA0,0x800C3658,0x800C35EA
ARITY={ENTRY:0,PLAYER:2,GATE:2,CREATE:5,REMOVE:1}
u32=lambda x:x&0xFFFFFFFF
s32=lambda x:((x&0xFFFFFFFF)^0x80000000)-0x80000000
s16=lambda x:((x&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
 count:int=1;players:int=0;suppress:int=1;mode:int=0;flags:int=1;state:int=0;active:int=1;mask:int=15;results:int=15;gate:int=1;has:int=0;success:int=1;mutation:int=0;alias:int=0;seed:int=0;phase:int=0
def destination(c):return (B,A,A+STRIDE)[c.alias]
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 for base in(A,B):
  for i in range(CAPACITY*STRIDE):m[base+i]=(base-A+i*29+c.seed*37+91)&255
  for slot in range(CAPACITY):
   p=base+slot*STRIDE;put(m,p+0x4C,c.active,1);put(m,p+0x4F,c.flags,1);put(m,p+0x70,c.state,1);put(m,p+0x94,RA if c.has else 0)
   for j in range(4):put(m,p+0x8B+j,(c.mask>>j)&1,1)
 put(m,COUNT,c.count);put(m,TABLE,A);put(m,PLAYERS,c.players);put(m,SUPPRESS,c.suppress,1);put(m,MODE,c.mode,1)
 return m
def effect(m,c,t,number):
 if c.mutation&1:
  put(m,COUNT,2);put(m,PLAYERS,2);put(m,SUPPRESS,0,1);put(m,MODE,1,1)
 if c.mutation&2:put(m,TABLE,destination(c))
 if c.mutation&4:
  for base in(A,B):
   for i in range(CAPACITY):
    p=base+i*STRIDE;put(m,p+0x4C,1,1);put(m,p+0x4F,read(m,p+0x4F,1)^0x11,1);put(m,p+0x94,RB)
    for j in range(4):put(m,p+0x8B+j,(i+number+j)&1,1)
 if c.mutation&8 and t==GATE:
  for base in(A,B):
   for i in range(CAPACITY):
    p=base+i*STRIDE;put(m,p+0x4F,(read(m,p+0x4F,1)^1)|0x10,1);put(m,p+0x4C,0,1);put(m,p+0x70,read(m,p+0x70,1)|8,1)
def provider(c,t,args):
 if t==PLAYER:return (0x80000000 if c.seed&1 else 1)if(c.results>>(s16(args[0])&3))&1 else 0
 if t==GATE:return 0xFFFFFFFF if c.gate else 0
 if t==CREATE:return (RB if c.seed&1 else RA)if c.success else 0
 assert t==REMOVE;return 0xABCD1234
def reference(initial,c):
 m=dict(initial);calls=[];number=0
 def call(t,args):
  nonlocal number
  args=tuple(map(u32,args));calls.append((t,args));effect(m,c,t,number);number+=1;return provider(c,t,args)
 index=0;offset=0
 while index<s32(read(m,COUNT)):
  record=u32(read(m,TABLE)+offset);blocked=0;player=0
  while player<s32(read(m,PLAYERS)):
   if call(PLAYER,(s16(player),0))!=0 and read(m,record+0x8B+player,1)==0:blocked=1;break
   player+=1;assert player<=4
  enabled=False
  if not(read(m,record+0x70,1)&8)and read(m,record+0x4C,1)!=0:
   flags=read(m,record+0x4F,1)
   if flags&0x10!=0x10 and not blocked:
    accepted=True
    if read(m,SUPPRESS,1)==0 and read(m,MODE,1)==1:
     accepted=call(GATE,(index,0))!=0
     if accepted:flags=read(m,record+0x4F,1)
    enabled=accepted and bool(flags&1)
  resource=read(m,record+0x94)
  if enabled:
   if not resource:put(m,record+0x94,call(CREATE,(1,record,0,1,0)))
  elif resource:call(REMOVE,(resource,));put(m,record+0x94,0)
  index+=1;offset=u32(offset+STRIDE);assert index<=4
 return m,calls
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=());self.c=c;self.number=0
 def execute(self,w):
  if w>>26==0 and w&63==42:self.r[w>>11&31]=int(s32(self.r[w>>21&31])<s32(self.r[w>>16&31]));self.r[0]=0
  else:super().execute(w)
 def record_call(self,t):
  assert t in ARITY,hex(t);a=tuple(map(u32,self.arguments(ARITY[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  assert t!=ENTRY;a=self.calls[-1][1];effect(self.memory,self.c,t,self.number);self.number+=1;v=provider(self.c,t,a)
  for j in range(max(4,ARITY[t])):self.put(self.r[29]+4*j,0xB5000000+j,4)
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xA5000000+j
  self.f[:20]=[0xA5000000+j for j in range(20)];self.r[2]=v;self.hi,self.lo=0xA5000010,0xA5000011
@lru_cache(None)
def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>115I',(r.O/'original-func_15113C88.bin').read_bytes()))]
 for label,name in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='generated'and target_packet.installed()else r.O/name,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 for flags,has in itertools.product(range(256),(0,1)):yield Case(flags=flags,has=has,seed=flags)
 for state,has in itertools.product(range(256),(0,1)):yield Case(state=state,has=has,seed=state+3)
 for active in range(256):yield Case(active=active,has=active&1,seed=active+7)
 for players,results,mask,suppress,mode,has in itertools.product((-1,0,1,2,4),(0,1,5,15),(0,1,5,15),(0,1),(0,1,255),(0,1)):
  yield Case(count=2,players=players,results=results,mask=mask,suppress=suppress,mode=mode,has=has,seed=players+11)
 for mutation,players,flags,has,alias in itertools.product(range(16),(0,4),(0,1,17),(0,1),range(3)):
  yield Case(count=2,players=players,flags=flags,has=has,mutation=mutation,alias=alias,suppress=0,mode=1,seed=mutation+13,phase=(mutation&1)*8)
 for count,has,mutation in itertools.product((-0x80000000,-1,0,4),(0,1),(0,15)):
  yield Case(count=count,players=4,has=has,mutation=mutation,seed=23)
 for success,has,flags in itertools.product((0,1),(0,1),(0,1)):
  yield Case(count=4,players=0,mutation=6,has=has,flags=flags,success=success,seed=18)
 for gate,flags,has,mutation in itertools.product((0,1),(0,1,17),(0,1),(0,8,15)):
  yield Case(gate=gate,flags=flags,has=has,mutation=mutation,suppress=0,mode=1,seed=29)
def compare(c,images):
 initial=fixture(c);want,calls=reference(initial,c);models=[]
 for label,words in images:
  m=Oracle(words,dict(initial),c).run();assert(m.calls,public(m.memory))==(calls,public(want)),('State',label,c,m.calls,calls,[(hex(p),v,want.get(p))for p,v in public(m.memory).items()if want.get(p)!=v][:6]);models.append(m)
 traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models];assert all(t==traces[0]for t in traces),('Access order',c)
 return models
def callers(images):
 parent=(r.O/'original-func_15019130.bin').read_bytes();start,end=0x15019334,0x1501933C;body=struct.unpack_from('>2I',parent,start-0x15019130);count=0
 cases=[Case(count=n,players=p,has=h,mutation=m,flags=f,alias=m%3,suppress=0,mode=1)for n,p,h,m,f in((0,0,0,0,1),(1,0,0,0,1),(1,0,1,0,0),(4,4,1,3,1),(2,4,0,15,1),(4,0,1,6,0),(1,0,0,8,0),(2,0,0,6,1))]
 for c in cases:
  initial=fixture(c);want,calls=reference(initial,c)
  for label,words in images:
   code={ENTRY+4*i:w for i,w in enumerate(words)};code[end]=0;m=Oracle(body,dict(initial),c,entry=start,connected=code);before=m.r[:];m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing original caller boundary')
   assert(m.calls,public(m.memory))==([(ENTRY,())]+calls,public(want)),('Caller',label,c)
   assert all(m.r[j]==before[j]for j in(*range(16,24),28,29,30))
  count+=1
 return count*len(images)
def fault_prefixes(images):
 executions=0
 for c in(Case(),Case(flags=0,has=1,mutation=6),Case(players=4,mask=0,has=1,mutation=3),Case(suppress=0,mode=1,mutation=8,flags=0),Case(suppress=0,mode=1,gate=0,has=1)):
  initial=fixture(c);full=Oracle(images[0][1],dict(initial),c).run()
  for cut in range(full.all_accesses+1):
   out=[]
   for label,words in images:
    m=Oracle(words,dict(initial),c);m.cut=cut;stopped=False
    try:m.run()
    except faults.AccessBoundary:stopped=True
    out.append((stopped,m.trace,public(m.memory),m.calls));executions+=1
   assert out.count(out[0])==len(out),('Fault-prefix',c,cut)
 return executions
def main():
 target_packet.prepare()
 images=streams();seen={n:set()for n,_ in images};count=0
 for c in corpus():
  models=compare(c,images)
  for(n,_),m in zip(images,models):seen[n].update(m.visits)
  count+=1
 missing={n:sorted(ENTRY+4*i for i in range(len(words))if ENTRY+4*i not in seen[n])for n,words in images}
 assert missing['raw']==[ENTRY+78*4,ENTRY+91*4]and all(missing[n]==[ENTRY+90*4]for n in('original','generic','generated')),missing
 q=dict(function=r.FN,cases=count,executions=count*len(images),coverage={n:len(words)-len(missing[n])for n,words in images},unreachable_raw_boolean_clear=ENTRY+78*4,retained_unreachable_retail_duplicate_resource_load=ENTRY+90*4,all_public_bytes_ordered_accesses_and_calls_equal=True,exhaustive_all256_flag_state_and_active_bytes=True,live_signed_record_and_player_counts=True,helper_mutation_modes=16,table_alias_placements=3,original_caller_window_executions=callers(images),guest_fault_prefix_executions=fault_prefixes(images),source_installed=target_packet.installed(),matching_credit=0,scope='Ordinary valid record tables and at most four player-byte fields; o32 word-valued register/ABI model, not a complete hardware emulator or portable C fault model')
 (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
