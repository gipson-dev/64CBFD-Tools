"""Independent reference plus original/raw/guarded guest instruction checks."""
from dataclasses import dataclass,replace
import itertools,json,math,struct
from functools import lru_cache
from tools.experiments import game_ground_ring_spawner_1515af90_compile as r
from tools.experiments import game_ground_ring_spawner_1515af90_packet as target_packet
from tools.experiments import game_ground_ring_spawner_1515af90_semantics as proof
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as RngInstructions
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_random_selector_outputs_match import next_seed
ENTRY=0x1515AF90;RNG,RF,SIN,QUERY,CREATE,COPY=proof.RNG,proof.RF,proof.SIN,proof.QUERY,proof.CREATE,proof.COPY
PLAYER,OTHER,OUTPUT,GLOBAL,SEED,SCALE,TABLE=0x30000,0x50000,0x70000,0x800DBFF0,0x800885B0,0x8009F740,0x8009A220
u32=lambda n:n&0xFFFFFFFF
s16=lambda n:((n&65535)^32768)-32768
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
fp=lambda a,b,op:bits({'add':lambda:floating(a)+floating(b),'sub':lambda:floating(a)-floating(b),'mul':lambda:floating(a)*floating(b)}[op]())
COUNTS={RNG:0,RF:0,SIN:1,QUERY:4,CREATE:8,COPY:3,ENTRY:1}
INITIALIZED=tuple(range(16))+tuple(range(36,42))+tuple(range(44,48))
@dataclass(frozen=True)
class Case:
 slot:int=0;gate:int=0;angle:int=0;duration:int=0;sample:int=0;hit1:int=1;hit2:int=1;allocated:int=1;seed:int=0;mutation:int=0;phase:int=0;real_rng:int=0

@lru_cache(maxsize=1)
def table_bytes():
 from tools.experiments.game_actor_classifier_candidates import sections
 base,rodata=sections(r.B/'conker/build/conker.us.elf')['.game_data']
 assert base<=TABLE and TABLE+260<=base+len(rodata)
 return rodata[TABLE-base:TABLE-base+260]
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 for p,n in((PLAYER,0x400),(OTHER,0x400),(OUTPUT,256),(GLOBAL,4)):
  m.update({p+i:(i*29+c.seed*37+91)&255 for i in range(n)})
 for p in(PLAYER,OTHER):
  for off,v in((0x2F8,c.seed*.125-12.),(0x2FC,100.+c.seed*.25),(0x300,-20.-c.seed*.125),(0x380,(c.seed-127)*1.25)):put(m,p+off,bits(v))
 put(m,GLOBAL,u32(PLAYER-s16(c.slot)*0x9A0))
 for p,v in proof.CONSTANTS.items():put(m,p,v)
 put(m,SEED,(0x123456789ABCDEF0^c.seed)&((1<<64)-1),8);put(m,SCALE,0x37800080)
 m.update({TABLE+i:v for i,v in enumerate(table_bytes())})
 return m

def sine(m,a):
 a&=255;index=64-(a&63)if a&64 else a&63;v=read(m,TABLE+index*4)
 return v if a&192 in(0,192)else v^0x80000000
class Service:
 def __init__(self,m,c):self.m=m;self.c=c;self.calls=[];self.obs=[];self.queries=[];self.random=0;self.reals=0;self.query=0
 def invoke(self,t,args=()):
  c,m=self.c,self.m;a=tuple(map(u32,args));qnew=None
  if t==QUERY:
   qnew=a[0];assert a[1]==0 and a[3]==a[0]+12
   self.queries.append(qnew)
  snapshots=tuple((p,tuple((i,m[p+i])for i in(INITIALIZED if p==qnew else range(48))))for p in self.queries)
  payload=data(m,a[1],24)if t==COPY else b''
  self.calls.append((t,a));self.obs.append((snapshots,payload))
  if c.mutation&1:
   n=len(self.calls)
   for p in(PLAYER,OTHER):
    for off,v in((0x2F8,c.seed*.125+n*.75),(0x2FC,100.+c.seed*.25+n),(0x300,-20.-c.seed*.125-n),(0x380,(c.seed-127)*1.25+n)):put(m,p+off,bits(v))
   put(m,GLOBAL,u32((OTHER if n&1 else PLAYER)-s16(c.slot)*0x9A0))
  if c.mutation&2:
   n=len(self.calls)
   for p in self.queries:
    for i in range(48):m[p+i]=(c.seed+n*11+i*3)&255
  if t==RNG:
   if c.real_rng:
    v=next_seed(read(m,SEED,8));put(m,SEED,v,8);v&=0xFFFFFFFF
   else:v=(c.gate,c.angle,c.duration)[self.random]
   self.random+=1;return v
  if t==RF:
   if c.real_rng:
    v=next_seed(read(m,SEED,8));put(m,SEED,v,8);v=fp(bits(float(v&65535)),read(m,SCALE),'mul')
   else:v=c.sample if self.reals==0 else bits(.9375)
   self.reals+=1;return v
  if t==SIN:return sine(m,a[0])
  if t==QUERY:
   # Provider initializes the whole result; opaque input bytes remain unexamined by native C.
   for i in range(36):m[a[3]+i]=(c.seed+self.query*17+i*7)&255
   put(m,a[3],bits(c.seed*.125+17.+self.query*3.5));answer=c.hit1 if self.query==0 else c.hit2;self.query+=1;return u32(answer)
  if t==CREATE:return OUTPUT if c.allocated else 0
  assert t==COPY and a[2]==24
  for i,v in enumerate(data(m,a[1],24)):m[a[0]+i]=v
  return a[0]

def reference(initial,c,home=None):
 m=dict(initial);home=STACK+c.phase if home is None else home;s=Service(m,c)
 q1,q2,p=home-100,home-148,home-28
 if s.invoke(RNG)&15:return m,s
 pos=u32(read(m,GLOBAL)+s16(c.slot)*0x9A0+0x2F8)
 heading=math.trunc(floating(fp(read(m,pos+0x88),read(m,0x800A6420),'mul')))
 angle=s16((s.invoke(RNG)%41+heading-20)&65535)
 radius=fp(fp(s.invoke(RF),read(m,0x800A6424),'mul'),bits(107.),'add')
 si=s.invoke(SIN,(angle&255,));co=s.invoke(SIN,((angle-64)&255,))
 x=fp(read(m,pos),fp(radius,co,'mul'),'sub');z=fp(read(m,pos+8),fp(radius,si,'mul'),'sub')
 put(m,p,x);put(m,p+8,z)
 def query_init(q,y,h):
  put(m,q,read(m,p));put(m,q+4,y);put(m,q+8,read(m,p+8));put(m,q+12,h)
  put(m,q+36,0);m[q+40]=m[q+41]=0;put(m,q+44,0)
 query_init(q1,read(m,0x800A6428),read(m,0x800A642C))
 accepted=s.invoke(QUERY,(q1,0,read(m,pos+4),q1+12))!=0
 if accepted:
  put(m,p+20,read(m,q1+12));lower=fp(read(m,pos+4),bits(-250.),'add')
  query_init(q2,read(m,pos+4),read(m,0x800A6430))
  hit=s.invoke(QUERY,(q2,0,lower,q2+12))
  put(m,p+4,read(m,q2+12)if hit else lower)
 s.invoke(RF);put(m,p+12,fp(bits(195.),read(m,0x800A6434),'mul'));put(m,p+16,0)
 if accepted:
  duration=s16(s.invoke(RNG)%61+5);created=s.invoke(CREATE,(duration,-1,12,1,7,24,255,0))
  if created:s.invoke(COPY,(created+40,p,24))
 return m,s
class Machine(RngInstructions):
 def __init__(self,words,c,memory=None,entry=ENTRY,connected=None,arguments=None,home=None):
  self.c=c;self.service=Service(dict(fixture(c)if memory is None else memory),c)
  FactoryOracle.__init__(self,words,self.service.m,c,entry=entry,s={},connected=connected,arguments=(c.slot,)if arguments is None else arguments)
  self.service.m=self.memory;self.snapshots=[]
 def record_call(self,t):
  assert t in COUNTS,hex(t)
  a=tuple(map(u32,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
 def hook(self,t):
  value=self.service.invoke(t,self.calls[-1][1]);self.snapshots.append(self.service.obs[-1])
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xA5000000+reg
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011
  self.r[2]=u32(value)
  if t in(RF,SIN):self.f[0]=value
 def execute(self,w):
  # Reuse only the independently qualified 64-bit instruction implementation.
  if w>>26==17 and w>>21&31==16 and w&63==7:
   self.f[w>>6&31]=self.f[w>>11&31]^0x80000000;return
  return RngInstructions.execute(self,w)
def streams():
 syms={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 out=[('original',tuple(struct.unpack('>163I',(r.O/('original-'+r.FN+'.bin')).read_bytes())))]
 for label,path in(('raw','typed-selected-owner.o'),('generic','ground-selected-generic-owner.o'),('generated','ground-selected-generated-owner.o')):
  blob,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='generated'and target_packet.installed()else r.O/path,r.FN);out.append((label,tuple(r.bound_blob(blob,refs,syms))))
 return out
def corpus():
 for seed,hit1,hit2,allocated,mutation,phase in itertools.product((0,1,127,255),(0,1),(0,1),(0,1),(0,1,2,3),(0,8)):
  yield Case(slot=seed%4,angle=(0,40,0x80000000,0xFFFFFFFF)[seed%4],duration=(0,60,0x80000000,0xFFFFFFFF)[seed%4],sample=bits(seed/256.),hit1=hit1,hit2=hit2,allocated=allocated,seed=seed,mutation=mutation,phase=phase)
 for gate in range(16):yield Case(gate=0xFFFFFFF0|gate,seed=gate)
 for slot in(0x7FFF,0x8000,0xFFFF,0xABCD0001,0x12348000):yield Case(slot=slot,seed=43,angle=0xFFFFFFFF,duration=0xFFFFFFFF,sample=bits(.5),mutation=3)
def compare(c,programs=None):
 initial=fixture(c);want,s=reference(initial,c);states=[];models=[]
 for label,words in streams()if programs is None else programs:
  m=Machine(words,c,dict(initial));m.run()
  assert public(m.memory)==public(want),('Public memory',label,c)
  assert m.calls==s.calls,('Calls',label,c,m.calls,s.calls)
  assert m.snapshots==s.obs,('Escaped observations',label,c)
  models.append(m)
 return models
def main():
    target_packet.prepare()
    programs=streams();seen={label:set()for label,_ in programs};n=0
    for c in corpus():
     ms=compare(c,programs)
     for (label,_),m in zip(programs,ms):seen[label].update(m.visits)
     n+=1
    report=dict(function=r.FN,cases=n,executions=n*len(programs),streams=[x[0]for x in programs],words_visited={k:len(v)for k,v in seen.items()},original_words=163,all_original_words_visited=len(seen['original'])==163,physical_queries_and_full_payload_checked=True,source_installed=target_packet.installed(),matching_credit=0)
    assert report['all_original_words_visited']
    (r.O/'replay-ground-semantic-guest.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
    return report
