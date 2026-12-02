"""Independent binary32 model, aliases, helper mutations and original RNG/caller."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,math,struct
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_compile as r
from tools.experiments import game_randomized_owner_edge_sampler_150b0a60_packet as target_packet
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_random_selector_outputs_match import next_seed
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests import test_game_actor_burst_consumer_match as faults
ENTRY,RNG,ARENA,CONSTANT,SEED,SCALE=0x150B0A60,0x150ADA68,0x30000,0x8009F870,0x800885B0,0x8009F740
SIZE=0xC00
u32=lambda x:x&0xFFFFFFFF
s16=lambda x:((x&65535)^32768)-32768
fp=lambda a,b,op:bits(floating(a)+floating(b)if op=='add'else floating(a)-floating(b)if op=='sub'else floating(a)*floating(b))
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
@dataclass(frozen=True)
class Case:
 first:int=0;second:int=0;angle:int=0;alias:int=0;mutation:int=0;seed:int=0;phase:int=0;mode:int=0
def addresses(c):
 owner,context,forward,side,position,heading=(ARENA+x for x in(0,0x400,0x800,0x840,0x880,0x8C0))
 if c.alias==1:context=owner
 elif c.alias==2:side=forward
 elif c.alias==3:forward=position
 elif c.alias==4:side=position
 elif c.alias==5:forward=position+4
 elif c.alias==6:side=position+4
 elif c.alias==7:position=owner+20
 elif c.alias==8:context=position-0x118
 elif c.alias==9:position=owner+0x40
 elif c.alias==10:heading=position+4
 elif c.alias==11:heading=forward
 elif c.alias==12:side=forward+4
 return owner,context,forward,side,position,heading
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 for i in range(0,SIZE,4):put(m,ARENA+i,bits(((i*13+c.seed*17)%257-128)*0.25))
 owner,context,forward,side,pos,heading=addresses(c)
 for p,v in((owner+20,bits(10.25)),(owner+28,bits(-20.5)),(owner+64,c.angle),(context+0x118,bits(15.75)),(forward,bits(0.75)),(forward+4,bits(-0.25)),(side,bits(0.5)),(side+4,bits(0.875))):put(m,p,v)
 if c.alias not in(10,11):put(m,heading,0xF123,2)
 put(m,CONSTANT,0x3F360B61);put(m,SEED,c.seed,8);put(m,SCALE,bits(1./65536.))
 return m
def effect(m,c,number):
 owner,context,forward,side,pos,heading=addresses(c)
 if c.mutation&1:
  for p,v in((owner+20,bits(31.5+number)),(owner+28,bits(-41.25-number)),(owner+64,bits(90.)),(context+0x118,bits(-17.25+number))):put(m,p,v)
  put(m,CONSTANT,bits(3.))
 if c.mutation&2:
  for p,v in((forward,bits(-0.75)),(forward+4,bits(0.25)),(side,bits(1.25)),(side+4,bits(-0.5))):put(m,p,v)
 if c.mutation&4:
  for i,v in enumerate((bits(7.5),bits(-8.25),bits(9.75))):put(m,pos+4*i,v)
 if c.mutation&8:put(m,heading,0x7FE0+number,2)
def reference(initial,c):
 m=dict(initial);owner,context,forward,side,pos,heading=addresses(c);calls=[];snapshots=[];number=0
 value=fp(fp(read(m,owner+64),read(m,CONSTANT),'mul'),bits(128.),'sub');put(m,heading,math.trunc(floating(value)),2)
 def random():
  nonlocal number
  calls.append((RNG,()));snapshots.append(read(m,heading,2))
  if c.mode:
   seed=next_seed(read(m,SEED,8));put(m,SEED,seed,8);value=fp(bits(float(seed&65535)),read(m,SCALE),'mul')
  else:
   effect(m,c,number);value=(c.first,c.second)[number]
  number+=1;return value
 edge=fp(random(),bits(248.),'mul');fraction=fp(random(),bits(-.5),'add')
 if floating(edge)<122.:
  offset=bits(-31.5)
  a=fp(fp(read(m,side),fraction,'mul'),bits(122.),'mul');b=fp(read(m,forward),offset,'mul')
  put(m,pos+4,0);put(m,pos,fp(a,b,'add'))
  a=fp(fp(read(m,side+4),fraction,'mul'),bits(122.),'mul');b=fp(read(m,forward+4),offset,'mul');put(m,pos+8,fp(a,b,'add'))
 else:
  edge=fp(edge,bits(122.),'sub')
  if floating(edge)<63.:offset=bits(-61.);put(m,heading,s16(read(m,heading,2))+64,2)
  else:offset=bits(61.);put(m,heading,s16(read(m,heading,2))-64,2)
  a=fp(read(m,side),offset,'mul');b=fp(fp(read(m,forward),bits(63.),'mul'),fraction,'mul')
  put(m,pos+4,0);put(m,pos,fp(a,b,'add'))
  a=fp(read(m,side+4),offset,'mul');b=fp(fp(read(m,forward+4),bits(63.),'mul'),fraction,'mul');put(m,pos+8,fp(a,b,'add'))
 put(m,pos,fp(read(m,pos),read(m,owner+20),'add'))
 put(m,pos+4,fp(read(m,pos+4),read(m,context+0x118),'add'))
 put(m,pos+8,fp(read(m,pos+8),read(m,owner+28),'add'))
 return m,calls,snapshots
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=addresses(c));self.c=c;self.number=0;self.heading_snapshots=[]
 def execute(self,word):
  if word>>26==17 and word>>21&31==16 and word&63==7:
   self.f[word>>6&31]=self.f[word>>11&31]^0x80000000
  else:super().execute(word)
 def record_call(self,t):
  assert t in(ENTRY,RNG),hex(t);a=tuple(map(u32,self.arguments(6 if t==ENTRY else 0)));self.calls.append((t,a));self.events.append(('CALL',t,a))
  if t==RNG:self.heading_snapshots.append(read(self.memory,addresses(self.c)[5],2))
 def hook(self,t):
  assert t==RNG and not self.c.mode;effect(self.memory,self.c,self.number);value=(self.c.first,self.c.second)[self.number];self.number+=1
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xA5000000+j
  self.f[:20]=[0xA5000000+i for i in range(20)];self.f[0]=value;self.hi,self.lo=0xA5000010,0xA5000011
@lru_cache(None)
def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>117I',(r.O/'original-func_150B0A60.bin').read_bytes()))]
 for label,name in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='generated'and target_packet.installed()else r.O/name,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def connected(c):return dict(zip(range(RNG,RNG+100,4),struct.unpack('>25I',(r.O/'original-func_150ADA68.bin').read_bytes())))if c.mode else{}
def corpus():
 first=[bits(x)for x in(0.,-.25,.1,.49,.5,.7,.75,.9999847412109375,1.,1.25)]
 for x in(122./248.,185./248.):first.extend((bits(x)-1,bits(x),bits(x)+1))
 for a,b,alias in itertools.product(first,(bits(0.),bits(.5),bits(1.)),range(13)):
  yield Case(a,b,angle=bits((alias%5)*90.),alias=alias,mutation=alias%4,seed=alias+17,phase=(alias&1)*8)
 for mutation,alias,a in itertools.product(range(16),range(10),(0.,.5,.9)):
  yield Case(bits(a),bits(.33333334),angle=bits(-90.),alias=alias,mutation=mutation,seed=mutation+29)
 for angle in(-1000000.,-180.,-0.,.25,359.9,1000000.):yield Case(bits(.8),bits(.9999),angle=bits(angle),seed=31)
 for seed,alias in itertools.product((0,1,0xFFFFFFFFFFFFFFFF,0x123456789ABCDEF0,0x8000000000000000,0x0001000100010001),range(13)):
  yield Case(angle=bits(180.),alias=alias,mode=1,seed=seed,phase=(alias&1)*8)
def compare(c,images):
 initial=fixture(c);want,calls,snapshots=reference(initial,c);models=[]
 for label,words in images:
  m=Oracle(words,dict(initial),c,connected=connected(c)).run()
  assert(m.calls,public(m.memory),m.heading_snapshots)==(calls,public(want),snapshots),('State',label,c,m.calls,calls,[(hex(p),v,want.get(p))for p,v in public(m.memory).items()if want.get(p)!=v][:6],m.heading_snapshots,snapshots)
  models.append(m)
 traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models];assert all(t==traces[0]for t in traces),('Ordered public access',c)
 return models
def callers(images):
 parent=(r.O/'original-func_150B0D20.bin').read_bytes();start,end=0x150B0F10,0x150B0F2C;body=struct.unpack_from('>7I',parent,start-0x150B0D20);count=0
 for c in(Case(bits(.1),bits(.2),angle=bits(180.)),Case(bits(.5),bits(.8),alias=7,mutation=3),Case(bits(.9),bits(.25),alias=5,mutation=15),Case(angle=bits(90.),mode=1,seed=0x123456789ABCDEF0)):
  initial=fixture(c);home=STACK+c.phase;args=addresses(c);put(initial,home+256,args[0]);put(initial,home+164,args[1]);want,calls,snapshots=reference(initial,c)
  for label,words in images:
   code=connected(c);code.update({ENTRY+4*i:w for i,w in enumerate(words)});code[end]=0;m=Oracle(body,dict(initial),c,entry=start,connected=code)
   for j,v in((22,args[2]),(23,args[3]),(18,args[4]),(30,args[5])):m.r[j]=v
   m.before=m.r[:];m.code=WindowCode(m.code,m);m.code.ends=(end,)
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing caller boundary')
   assert(m.calls,public(m.memory),m.heading_snapshots)==([(ENTRY,args)]+calls,public(want),snapshots),('Caller',label,c)
  count+=1
 return count*len(images)
def fault_prefixes(images):
 executions=0
 for c in(Case(bits(.1),bits(.25)),Case(bits(.5),bits(.75),alias=5,mutation=3),Case(bits(.9),bits(.5),alias=7,mutation=15)):
  initial=fixture(c);full=Oracle(images[0][1],dict(initial),c).run()
  for cut in range(full.all_accesses+1):
   obs=[]
   for label,words in images:
    m=Oracle(words,dict(initial),c);m.cut=cut;stopped=False
    try:m.run()
    except faults.AccessBoundary:stopped=True
    obs.append((stopped,m.trace,public(m.memory),m.calls));executions+=1
   assert obs.count(obs[0])==len(obs),('Fault prefix',c,cut)
 return executions
def main():
 target_packet.prepare()
 images=streams();seen={n:set()for n,_ in images};count=0;connected_count=0
 for c in corpus():
  models=compare(c,images)
  for(n,_),m in zip(images,models):seen[n].update(m.visits)
  count+=1;connected_count+=bool(c.mode)
 missing={label:sorted(ENTRY+4*i for i in range(len(words))if ENTRY+4*i not in seen[label])for label,words in images}
 assert all(len(v)==1 for v in missing.values()),missing
 q=dict(function=r.FN,cases=count,executions=count*len(images),full_body_coverage={k:117-len(v)for k,v in missing.items()},unreachable_branch_likely_duplicate_loads=missing,all_public_bytes_and_ordered_accesses_equal=True,helper_mutation_modes=16,alias_placements=13,original_RNG_connected_cases=connected_count,original_caller_window_executions=callers(images),guest_fault_prefix_executions=fault_prefixes(images),source_installed=target_packet.installed(),matching_credit=0,scope='Binary32 value and ordered-memory oracle with ordinary finite heading conversion; not a complete hardware FCSR or floating-point exception emulator')
 (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
