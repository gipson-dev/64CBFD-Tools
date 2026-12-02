"""Independent actor lifetime model, effectful callbacks and original caller."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_actor_lifetime_dispatch_151321d0_compile as r
from tools.experiments import game_actor_lifetime_dispatch_151321d0_packet as target_packet
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests import test_game_actor_burst_consumer_match as faults
from tools.experiments.game_actor_classifier_candidates import sections
ENTRY,PRED,REMOVE=0x151321d0,0x1514672c,0x1516972c
ACTOR,SIZE,TICKS,MARK=0x30000,0x200,0x800be9e4,0x70000
TABLES=(0x800898b0,0x80089914,0x8008997c,0x80089988);COUNTS=(25,26,3,1)
SERVICES=(0x11010000,0x11020000,0x11030000,0x11040000);TABLE_WORDS=310
DEPTH,SLOTS,DESCRIPTORS=0x800dd190,0x800dd198,0x8008b4a8
u32=lambda x:x&0xffffffff
s16=lambda x:((x&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
 flags:int=0x2000;gate:int=0;first:int=1;second:int=1;special:int=0;removal:int=1;timer:int=5;threshold:int=10;multiplier:int=2;cap:int=100;ticks:int=1;answers:tuple=(1,1,0xdeadbeef,1);valid:int=1;mutation:int=0;phase:int=0;seed:int=0;extended:int=0;real:int=0;position:tuple=(0,0,0)
@lru_cache(None)
def original_value(address):
 for base,blob in sections(r.B/'conker/build/conker.us.elf').values():
  if base<=address and address+4<=base+len(blob):return int.from_bytes(blob[address-base:address-base+4],'big')
 raise AssertionError(hex(address))
def table_service(i):return SERVICES[0 if i<25 else 1 if i<51 else 2 if i<54 else 3 if i==54 else(0,1,3)[i%3]]
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)};m.update({ACTOR+i:(i*29+c.seed*11+90)&255 for i in range(SIZE)})
 for p,v in ((ACTOR+0x60,c.flags),(TICKS,c.ticks),(ACTOR+8,0x40000)):put(m,p,v)
 for p,v in ((0x64,c.timer),(0x82,c.threshold),(0x84,c.multiplier)):put(m,ACTOR+p,v,2)
 for p,v in ((0,c.seed%2+25),(0x70,c.cap),(0x71,c.first),(0x72,c.second),(0x76,c.removal),(0x77,c.special),(0x148,c.gate)):put(m,ACTOR+p,v,1)
 for i,v in enumerate(c.position):put(m,ACTOR+0x38+4*i,v)
 for i in range(TABLE_WORDS):put(m,TABLES[0]+i*4,table_service(i))
 for p in (0x800a56c4,0x800a56c8):put(m,p,original_value(p))
 for i in range(16):m[MARK+i]=0
 put(m,MARK+8,c.seed)
 return m
def effect(m,c,number):
 put(m,MARK,number);put(m,MARK+4,u32(read(m,MARK+4)*33+number))
 if c.mutation&1:
  put(m,ACTOR+0x60,read(m,ACTOR+0x60)^(0x80|0x2000|0x80000));put(m,ACTOR+0x64,s16(read(m,ACTOR+0x64,2))+number-2,2);put(m,ACTOR+0x70,(number*31+c.seed)&255,1)
 if c.mutation&2:
  put(m,ACTOR+0x71,(c.first+number)%25,1);put(m,ACTOR+0x72,(c.second+number)%26,1);put(m,ACTOR+0x76,(c.removal+number)%3,1);put(m,ACTOR+0x148,(number*13)&255,1);put(m,TICKS,u32(c.ticks+number*0x10001));put(m,ACTOR+0x82,number*3-5,2);put(m,ACTOR+0x84,number-3,2)
 if c.mutation&4:
  for i in range(TABLE_WORDS):
   value=SERVICES[2]if 51<=i<54 else SERVICES[(0,1,3)[(i+number)%3]];put(m,TABLES[0]+i*4,value)
def predicate(m,p):
 x,y,z=(floating(read(m,p+4*i))for i in range(3));upper=floating(read(m,0x800a56c4));lower=floating(read(m,0x800a56c8));return int(not(upper<abs(x)or upper<abs(z)or upper<y or y<lower))
def answer(c,t,m,p):
 if t==PRED:return predicate(m,p)if c.real else c.valid
 if t==REMOVE:return 0xdeadbeef
 assert t in SERVICES,hex(t);return u32(c.answers[SERVICES.index(t)])
def reference(initial,c):
 m=dict(initial);calls=[]
 def call(t,p):
  calls.append((t,(p,)));result=answer(c,t,m,p);effect(m,c,len(calls));return result
 def cb(base,index):return call(read(m,base+4*index),ACTOR)
 put(m,ACTOR+0x60,read(m,ACTOR+0x60)&~0x200000);expired=False
 if read(m,ACTOR+0x60)&0x10 and read(m,ACTOR+0x148,1)&0x18:expired=not cb(TABLES[3],read(m,ACTOR+0x77,1))
 elif read(m,ACTOR+0x71,1):expired=not cb(TABLES[0],read(m,ACTOR+0x71,1))
 if read(m,ACTOR+0x72,1)and not expired:expired=not cb(TABLES[1],read(m,ACTOR+0x72,1))
 if read(m,ACTOR+0x60)&0x80 and not expired:
  put(m,ACTOR+0x64,s16(read(m,ACTOR+0x64,2))-read(m,TICKS),2);expired=s16(read(m,ACTOR+0x64,2))<0
 if read(m,ACTOR+0x60)&0x2000 and not expired:
  remaining=s16(read(m,ACTOR+0x64,2))
  if remaining<s16(read(m,ACTOR+0x82,2)):
   value=remaining*s16(read(m,ACTOR+0x84,2))
   if value<read(m,ACTOR+0x70,1):put(m,ACTOR+0x70,value,1)
 if not expired and not read(m,ACTOR+0x60)&0x80000:expired=not call(PRED,ACTOR+0x38)
 if expired:
  if read(m,ACTOR+0x76,1):cb(TABLES[2],read(m,ACTOR+0x76,1))
  call(REMOVE,ACTOR)
 return m,calls
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(ACTOR,));self.c=c;self.provider_count=0
 def execute(self,w):
  if w>>26==17 and w>>21&31==16 and w&63==5:self.f[w>>6&31]=self.f[w>>11&31]&0x7fffffff
  else:super().execute(w)
 def record_call(self,t):
  assert t in (ENTRY,PRED,REMOVE,*SERVICES),hex(t);a=tuple(map(u32,self.arguments(1)));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t!=ENTRY:self.provider_count+=1
  if t==PRED and self.c.real:effect(self.memory,self.c,self.provider_count)
 def hook(self,t):
  p=self.calls[-1][1][0];result=answer(self.c,t,self.memory,p);effect(self.memory,self.c,self.provider_count)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=result
@lru_cache(None)
def helper_words():
 blob=(r.O/'original-func_1514672C.bin').read_bytes();return {PRED+4*i:w for i,w in enumerate(struct.unpack('>30I',blob))}
@lru_cache(None)
def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>119I',(r.O/'original-func_151321D0.bin').read_bytes()))]
 for label,name in (('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='generated'and target_packet.installed()else r.O/name,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 for flags_tuple,returns in itertools.product(itertools.product((0,1),repeat=6),range(16)):
  flags=sum(bit*mask for bit,mask in zip(flags_tuple,(0x10,0x80,0x2000,0x80000,0x200000,0x80000000)));yield Case(flags=flags,gate=0x18,answers=(returns&1,returns>>1&1,0xdeadbeef,returns>>2&1),valid=returns>>3&1,mutation=returns%8,ticks=(0,1,-1,0x80000000)[returns%4],phase=(returns&1)*8,seed=returns,timer=(returns%5)-2)
 for gate,phase in itertools.product(range(256),(0,8)):yield Case(flags=0x10|0x80|0x2000,gate=gate,mutation=gate%8,phase=phase,seed=gate)
 for timer,ticks,mult,cap in itertools.product((-32768,-1,0,1,32767),(0,1,-1,0x7fffffff,0x80000000,0xffffffff),(-32768,-1,0,1,32767),(0,1,255)):
  yield Case(flags=0x2000|(0x80 if ticks&1 else 0),first=0,second=0,timer=timer,threshold=min(timer+1,32767),multiplier=mult,cap=cap,ticks=ticks,valid=(cap&1),seed=mult&255)
 for field,limit in (('first',25),('second',26),('removal',3),('special',1)):
  for value,mode in itertools.product(range(limit),range(8)):
   c=Case(flags=0x10 if field=='special'else 0,gate=0x18 if field=='special'else 0,valid=0,answers=(1,1,0,1),mutation=mode,seed=value);yield replace(c,**{field:value})
 for bit in range(32):yield Case(flags=1<<bit,gate=0xff,mutation=bit%8,answers=(0xffffffff,0x80000000,0,0x12345678),seed=bit)
 # Deliberately enlarged callable backing allows all byte indices in guest only.
 for field in ('first','second','removal','special'):
  for value,phase in itertools.product(range(256),(0,8)):
   c=Case(flags=0x10 if field=='special'else 0,gate=0x18 if field=='special'else 0,valid=value&1,extended=1,phase=phase,seed=value);yield replace(c,**{field:value})
 upper=original_value(0x800a56c4);lower=original_value(0x800a56c8)
 for position in ((0,0,0),(upper,upper,upper),(upper+1,0,0),(0,0,upper+1),(0,lower-1,0),(0,lower+1,0),(0x7fc12345,0,0),(0,0x7fc12345,0),(0,0,0x7f800000),(0x80000000,0,0)):
  for first,second,phase in itertools.product((0,1),(0,1),(0,8)):yield Case(flags=0,first=first,second=second,position=position,real=1,phase=phase)
def compare(c,images):
 initial=fixture(c);want,calls=reference(initial,c);models=[]
 for label,words in images:
  model=Oracle(words,dict(initial),c,connected=helper_words()if c.real else None).run();assert (public(model.memory),model.calls)==(public(want),calls),('State',label,c,model.calls,calls,[(hex(p),v,want.get(p))for p,v in public(model.memory).items()if want.get(p)!=v][:6]);models.append(model)
 traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models];assert traces.count(traces[0])==len(traces),('Ordered trace',c)
 return models
def callers(images):
 body=(r.O/'original-func_151670C0.bin').read_bytes();start,end=0x15167164,0x15167188;window=struct.unpack_from('>9I',body,start-0x151670c0);count=0
 for col,depth,mutation in itertools.product((25,72),(1,5),(0,7)):
  c=Case(flags=0x10|0x80,gate=0x18,valid=0,mutation=mutation);initial=fixture(c);put(initial,DESCRIPTORS+52*col,ENTRY);put(initial,DEPTH,depth,1);put(initial,SLOTS+4*depth,0)
  want,calls=reference(initial,c);put(want,SLOTS+4*depth,read(initial,ACTOR+8))
  for label,words in images:
   code={ENTRY+4*i:w for i,w in enumerate(words)};code[end]=0;m=Oracle(window,dict(initial),c,entry=start,connected=code);m.r[16]=ACTOR;m.r[17]=SLOTS+4*depth;m.r[18]=DESCRIPTORS+52*col;m.r[19]=DEPTH;m.r[20]=SLOTS;m.before=m.r[:];m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing caller boundary')
   assert public(m.memory)==public(want)and m.calls==[(ENTRY,(ACTOR,))]+calls and m.r[16]==read(initial,ACTOR+8),(label,col,depth,mutation);count+=1
 return count
def fault_prefixes(images):
 count=0
 for c in (Case(first=0,second=0),Case(flags=0x10|0x80,gate=0x18,answers=(1,0,0,1),mutation=7),Case(flags=0x80|0x2000,timer=-32768,ticks=0xffffffff,first=0,second=0)):
  initial=fixture(c);full=Oracle(images[0][1],dict(initial),c).run()
  for cut in range(full.all_accesses+1):
   obs=[]
   for label,words in images:
    m=Oracle(words,dict(initial),c);m.cut=cut;stopped=False
    try:m.run()
    except faults.AccessBoundary:stopped=True
    obs.append((stopped,m.trace,public(m.memory),m.calls));count+=1
   assert obs.count(obs[0])==len(obs),('Fault prefix',c,cut)
 return count
def main():
 target_packet.prepare()
 images=streams();seen={n:set()for n,_ in images};count=connected=0
 for c in corpus():
  models=compare(c,images)
  for(n,_),m in zip(images,models):seen[n].update(m.visits)
  count+=1;connected+=bool(c.real)
 missing={n:sorted(ENTRY+4*i for i in range(119)if ENTRY+4*i not in seen[n])for n,_ in images};assert not any(missing.values()),missing
 q=dict(function=r.FN,cases=count,executions=count*4,coverage={n:119-len(v)for n,v in missing.items()},all_public_bytes_calls_and_ordered_accesses_equal=True,helper_mutation_modes=8,all_byte_callback_selectors_guest_only=True,connected_original_predicate_cases=connected,connected_original_predicate_executions=connected*4,original_caller_window_executions=callers(images),guest_fault_prefix_executions=fault_prefixes(images),source_installed=target_packet.installed(),matching_credit=0,scope='Original 30-word position predicate is connected for bounded and quiet exceptional coordinate cases; other callbacks/removal remain opaque ordinary-ABI providers. Guest-only enlarged callable backing qualifies byte index mechanics, not validity of every index in actual finite tables. Fault prefixes qualify emitted accesses, not portable C fault behavior or hardware FCSR.')
 (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
