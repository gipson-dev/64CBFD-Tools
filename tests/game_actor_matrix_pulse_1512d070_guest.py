"""Independent matrix-pulse state model, provider boundaries and original helper code."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,math,struct
from tools.experiments import game_actor_matrix_pulse_1512d070_compile as r
from tools.experiments import game_actor_matrix_pulse_1512d070_packet as target_packet
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.game_random_colored_effect_descriptor_oracle import Oracle as Instructions
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_fixed_matrix_oracle import integer,reference as fixed_reference
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests import test_game_actor_burst_consumer_match as faults
ENTRY,SPRING,IDENT,SIN,COS,CONVERT,CONCAT=0x1512d070,0x150495b0,0x150a7bc0,0x150ad78c,0x150ad780,0x150a7790,0x151f00e0
ACTOR,SIZE,PAGE,TICKS,TABLE=0x30000,0x900,0x800be9c0,0x800be9e4,0x800dc2a0
BANKS=(0x50000,0x51000,0x52000,0x53000);CONSTANTS=tuple(range(0x800a36c0,0x800a36dc,4))
u32=lambda x:x&0xffffffff
signed=lambda x:((x&0xffffffff)^0x80000000)-0x80000000
data=lambda m,p,n:bytes(m[u32(p+i)]for i in range(n))
public=lambda m:{p:v for p,v in m.items()if not STACK-4096<=p<STACK+4096}
fp=lambda a,b,op:bits(floating(a)+floating(b)if op=='add'else floating(a)-floating(b)if op=='sub'else floating(a)*floating(b))
@dataclass(frozen=True)
class Case:
 flags:int=0;state:int=8;active:int=0;half:int=0;angle:int=0;delta:int=0x3f000000;velocity:int=0;amplitude:int=0x3e800000;ticks:int=1;page:int=0;slot:int=0;alias:int=0;mutation:int=0;first:int=0x3f000000;second:int=0xbe800000;phase:int=0;seed:int=0;real:int=0
@lru_cache(None)
def original_value(address,n=4):
 for base,blob in sections(r.B/'conker/build/conker.us.elf').values():
  if base<=address and address+n<=base+len(blob):return int.from_bytes(blob[address-base:address-base+n],'big')
 raise AssertionError(hex(address))
def private(c,home=None):
 home=STACK+c.phase if home is None else home;return home-184+0x38,home-184+0x78
def pointers(c):return BANKS if c.alias==0 else(BANKS[0],)*4 if c.alias==1 else tuple(base+64 for base in BANKS)
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
 m.update({ACTOR+i:(i*29+c.seed*11+90)&255 for i in range(SIZE)})
 for bank,base in enumerate(BANKS):m.update({base+i:(bank*41+i*13+c.seed*19+85)&255 for i in range(256)})
 for p,v in ((ACTOR+0x2c,c.flags),(ACTOR+0x5f0,c.state),(ACTOR+0x7b0,c.angle),(ACTOR+0x7b4,c.delta),(ACTOR+0x7d8,c.velocity),(ACTOR+0x7dc,c.amplitude),(TICKS,c.ticks)):put(m,p,v)
 put(m,ACTOR+0x298,c.half,2);put(m,ACTOR+0x23c,c.active,1);put(m,ACTOR+0x23d,c.slot,1);put(m,PAGE,c.page,1)
 for p in CONSTANTS:put(m,p,original_value(p))
 for i,p in enumerate(pointers(c)):put(m,TABLE+i*4,p)
 for p in range(0x8009f710,0x8009f740,4):put(m,p,original_value(p))
 return m
def effect(m,c,stage):
 if c.mutation&1:
  put(m,ACTOR+0x7b0,bits(.25*stage));put(m,ACTOR+0x7dc,bits((stage-3)*.0625));put(m,ACTOR+0x7d8,bits(-.125))
 if c.mutation&2:
  put(m,PAGE,(c.page+stage)%4,1);put(m,TICKS,stage+1)
  for i,p in enumerate(CONSTANTS):put(m,p,bits((i+1)*.03125))
 if c.mutation&4:
  put(m,ACTOR+0x23d,(c.slot+stage)%3,1);put(m,ACTOR+0x23c,stage&1,1)
  if stage==5:
   for i in range(4):put(m,TABLE+4*i,BANKS[0] if c.alias==1 else BANKS[(i+1)%4])
def spring(m,args):
 pos,target,vel,strength,damping,delta=args
 difference=fp(target,read(m,pos),'sub');direction=-1 if floating(difference)<0 else 1
 difference=fp(difference,strength,'mul')
 v=fp(read(m,vel),fp(fp(fp(difference,read(m,vel),'sub'),damping,'mul'),delta,'mul'),'add');put(m,vel,v)
 nxt=fp(fp(read(m,vel),delta,'mul'),read(m,pos),'add');next_direction=-1 if floating(target)<floating(nxt)else 1
 if next_direction==direction:put(m,pos,nxt)
 else:put(m,pos,target);put(m,vel,0)
def identity(m,p):
 for i in range(16):put(m,p+i*4,bits(1.)if i%5==0 else 0)
def reference(initial,c,home=None):
 m=dict(initial);matrix,fixed=private(c,home);calls=[];observations=[]
 def call(t,args,stage):
  calls.append((t,tuple(map(u32,args))))
  if t==SPRING:spring(m,args)
  elif t==IDENT:identity(m,args[0])
  elif t==CONVERT:
   observations.append(tuple(read(m,args[0]+i*4)for i in range(16)))
   if c.real:m.update(fixed_reference(m,args[1],0,args[0])[0])
   else:
    for i in range(64):m[args[1]+i]=m[args[0]+i]
  elif t==CONCAT:
   observations.append(data(m,args[1],64))
   for i in range(64):m[args[2]+i]=m[args[1]+i]
  if not c.real:effect(m,c,stage)
 flags=read(m,ACTOR+0x2c)
 amplitude=read(m,CONSTANTS[0])if flags&0x80000 else read(m,CONSTANTS[1])if read(m,ACTOR+0x298,2)!=0 else read(m,CONSTANTS[2])
 state=read(m,ACTOR+0x5f0)
 if flags&0x80000 or state&1 or(flags!=0x40000 and state&8):
  angle=fp(read(m,ACTOR+0x7b0),fp(read(m,CONSTANTS[3]),bits(float(signed(read(m,TICKS)))),'mul'),'add');put(m,ACTOR+0x7b0,angle)
  if floating(angle)>floating(read(m,CONSTANTS[4])):put(m,ACTOR+0x7b0,fp(angle,read(m,CONSTANTS[5]),'sub'))
 else:amplitude=0
 if read(m,ACTOR+0x23c,1)or read(m,ACTOR+0x5f0)&4:put(m,ACTOR+0x7dc,amplitude)
 else:call(SPRING,(ACTOR+0x7dc,amplitude,ACTOR+0x7d8,bits(.2),read(m,CONSTANTS[6]),read(m,ACTOR+0x7b4)),1)
 call(IDENT,(matrix,),2)
 angle=read(m,ACTOR+0x7b0);call(SIN,(angle,),3);wave=trig_result(SIN,angle)if c.real else c.first
 a=read(m,ACTOR+0x7dc);product=fp(wave,a,'mul');value=fp(fp(fp(product,product,'add'),fp(a,a,'add'),'add'),bits(1.),'add');put(m,matrix,value)
 angle=read(m,ACTOR+0x7b0);call(COS,(angle,),4);wave=trig_result(COS,angle)if c.real else c.second
 a=read(m,ACTOR+0x7dc);put(m,matrix+20,fp(fp(fp(wave,a,'mul'),a,'add'),bits(1.),'add'))
 call(CONVERT,(matrix,fixed),5)
 dest=read(m,TABLE+4*read(m,PAGE,1))+64*read(m,ACTOR+0x23d,1);call(CONCAT,(dest,fixed,dest),6)
 return m,calls,observations
class Oracle(Instructions):
 def __init__(self,words,m,c,entry=ENTRY,connected=None):
  FactoryOracle.__init__(self,words,m,c,entry=entry,s={},connected=connected,arguments=(ACTOR,));self.c=c;self.observations=[]
 def execute(self,w):
  if w>>26==17 and w>>21&31==16 and w&63==7:self.f[w>>6&31]=self.f[w>>11&31]^0x80000000
  elif w>>26==17 and w>>21&31==16 and w&63==36:self.f[w>>6&31]=integer(self.f[w>>11&31],0)
  else:super().execute(w)
 def record_call(self,t):
  counts={ENTRY:1,SPRING:6,IDENT:1,CONVERT:2,CONCAT:3};assert t in counts or t in(SIN,COS),hex(t)
  args=(self.f[12],)if t in(SIN,COS)else tuple(map(u32,self.arguments(counts[t])))
  self.calls.append((t,args));self.events.append(('CALL',t,args))
  if t==CONVERT:self.observations.append(tuple(read(self.memory,args[0]+4*i)for i in range(16)))
  if t==CONCAT:self.observations.append(data(self.memory,args[1],64))
 def hook(self,t):
  c=self.c;a=self.calls[-1][1];stage={SPRING:1,IDENT:2,SIN:3,COS:4,CONVERT:5,CONCAT:6}[t]
  result=0xa5000002
  if t==SPRING:spring(self.memory,a)
  elif t==IDENT:identity(self.memory,a[0])
  elif t in(SIN,COS):result=c.first if t==SIN else c.second
  elif t==CONVERT:
   for i in range(64):self.memory[a[1]+i]=self.memory[a[0]+i]
  else:
   assert t==CONCAT
   for i in range(64):self.memory[a[2]+i]=self.memory[a[1]+i]
  if not c.real:effect(self.memory,c,stage)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa5000000+i
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011
  if t in(SIN,COS):self.f[0]=result
@lru_cache(None)
def helper_words():
 out={}
 for fn,start in (('func_150495B0',SPRING),('guMtxIdentF',IDENT),('func_150AD780',COS),('func_150AD78C',SIN),('guMtxF2L',CONVERT)):
  blob=(r.O/('original-'+fn+'.bin')).read_bytes();out.update({start+i*4:w for i,w in enumerate(struct.unpack('>%dI'%(len(blob)//4),blob))})
 return out
@lru_cache(None)
def trig_result(fn,angle):
 c=Case();memory=fixture(c);code=helper_words();count=3 if fn==COS else 70;words=tuple(code[fn+i*4]for i in range(count));m=Oracle(words,memory,c,entry=fn,connected=code);m.f[12]=angle;m.run();return m.f[0]
@lru_cache(None)
def streams():
 syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};out=[('original',struct.unpack('>114I',(r.O/'original-func_1512D070.bin').read_bytes()))]
 for label,name in(('raw','selected-owner.o'),('generic','selected-generic-owner.o'),('generated','selected-generated-owner.o')):
  b,refs=r.payload(target_packet.ROOT/target_packet.MANIFEST['object']if label=='generated'and target_packet.installed()else r.O/name,r.FN);out.append((label,tuple(r.bound_blob(b,refs,syms))))
 return out
def corpus():
 states=(0,1,4,8,9,12,0xffffffff);flags=(0,0x40000,0x80000,0xc0000,1)
 for active,phase in itertools.product(range(256),(0,8)):
  yield Case(active=active,flags=flags[active%5],state=states[active%7],half=(-1,0,1)[active%3],page=active%4,slot=active%3,alias=active%3,mutation=active%8,angle=bits((active%17)-8.),phase=phase,seed=active)
 for state,flag,half,mutation in itertools.product(states,flags,(0,-1,32767,-32768),(0,3,7)):
  yield Case(state=state,flags=flag,half=half,mutation=mutation,page=state%4,slot=mutation%3,alias=half%3,angle=bits(1.25),velocity=bits(-.125),delta=bits(.75),ticks=-2,phase=(mutation&1)*8)
 boundary=original_value(CONSTANTS[4])
 for angle,ticks,first,second in itertools.product((bits(-1.),0,boundary-1,boundary,boundary+1),(0,1,4),(0,0x80000000,bits(.75),bits(-.75)),(bits(.5),bits(-.25))):
  yield Case(angle=angle,ticks=ticks,first=first,second=second,flags=0x80000,active=ticks&1,delta=bits(.25),amplitude=bits(-.125),velocity=bits(.125),seed=17)
 for bit in range(32):
  yield Case(flags=1<<bit,state=1<<((bit+3)%32),half=bit&1,active=bit&1,angle=bits(-2.),delta=bits(0.),mutation=bit%8,first=1 if bit&1 else 0x80000001)
 # Connected-provider cases use bounded phases and no synthetic mutations.
 for flag,state,angle,slot,page in itertools.product((0,0x40000,0x80000),(0,8),(0.,.5,6.25),(0,2),(0,3)):
  yield Case(flags=flag,state=state,angle=bits(angle),slot=slot,page=page,delta=bits(.5),ticks=1,real=1,amplitude=bits(.25),velocity=bits(.125))
def compare(c,images):
 initial=fixture(c);want,calls,observations=reference(initial,c);models=[]
 for label,words in images:
  model=Oracle(words,dict(initial),c,connected=helper_words()if c.real else None).run()
  assert (public(model.memory),model.calls,model.observations)==(public(want),calls,observations),('State',label,c,model.calls,calls,model.observations,observations,[(hex(p),v,want.get(p))for p,v in public(model.memory).items()if want.get(p)!=v][:6])
  models.append(model)
 traces=[[e for e in m.trace if not STACK-4096<=e[1]<STACK+4096]for m in models];assert traces.count(traces[0])==len(traces),('Trace',c)
 return models
def callers(images):
 parent=(r.O/'original-func_1512C490.bin').read_bytes();count=0
 for start in (0x1512c93c,0x1512c9a8,0x1512cf9c):
  end=start+8;body=struct.unpack_from('>2I',parent,start-0x1512c490)
  for c in (Case(),Case(flags=0x40000,state=0,active=1),Case(mutation=7,page=3,alias=2),Case(real=1,angle=bits(.5))):
   initial=fixture(c);want,calls,observations=reference(initial,c)
   for label,words in images:
    code=dict(helper_words())if c.real else{};code.update({ENTRY+4*i:w for i,w in enumerate(words)});code[end]=0;m=Oracle(body,dict(initial),c,entry=start,connected=code);m.r[16]=ACTOR;m.before=m.r[:];m.code=WindowCode(m.code,m);m.code.ends=(end,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missing caller boundary')
    assert (public(m.memory),m.calls,m.observations)==(public(want),[(ENTRY,(ACTOR,))]+calls,observations),(label,start,c);count+=1
 return count
def fault_prefixes(images):
 count=0
 for c in (Case(),Case(flags=0x40000,state=0,active=1),Case(flags=0x80000,mutation=7,page=3,alias=2)):
  initial=fixture(c);full=Oracle(images[0][1],dict(initial),c).run()
  for cut in range(full.all_accesses+1):
   obs=[]
   for label,words in images:
    m=Oracle(words,dict(initial),c);m.cut=cut;stopped=False
    try:m.run()
    except faults.AccessBoundary:stopped=True
    obs.append((stopped,m.trace,public(m.memory),m.calls,m.observations));count+=1
   assert obs.count(obs[0])==len(obs),('Fault prefix',c,cut)
 return count
def main():
 target_packet.prepare()
 return replay(streams(), target_packet.installed())

def replay(images, installed):
 seen={n:set()for n,_ in images};count=connected=0
 for c in corpus():
  models=compare(c,images)
  for(n,_),m in zip(images,models):seen[n].update(m.visits)
  count+=1;connected+=bool(c.real)
 missing={label:sorted(ENTRY+4*i for i in range(len(words))if ENTRY+4*i not in seen[label])for label,words in images}
 assert not any(missing.values()),missing
 q=dict(function=r.FN,cases=count,executions=count*len(images),coverage={k:114-len(v)for k,v in missing.items()},all_public_bytes_calls_private_matrix_packets_and_ordered_accesses_equal=True,helper_mutation_modes=8,output_table_alias_placements=3,connected_original_helper_cases=connected,connected_original_helper_executions=connected*len(images),connected_original_helpers=['spring','identity','sine_fallthrough_and_shared_return','fixed_matrix_converter'],matrix_concatenation_provider_opaque=True,original_caller_window_executions=callers(images),guest_fault_prefix_executions=fault_prefixes(images),source_installed=installed,matching_credit=0,scope='Finite game-state fields and finite trig returns. Connected conversion uses current-rounding nearest-even with finite in-range matrix values; no complete FCSR/hardware-emulation or surrounding-parent claim. Concatenation is an opaque read/copy/write provider.')
 (r.O/'replay-semantic-guest-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
