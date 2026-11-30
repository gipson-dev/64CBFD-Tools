from tools.experiments import game_surface_effect_spawn_151cf898_packet as target_packet
"""Independent surface-spawn protocol, original factory/copy and literal states."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,math,struct
from tools.experiments import game_surface_effect_spawn_151cf898_compile as m
from tools.tests.game_owner_float_payload_oracle import FactoryOracle,helper_code
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.game_interpolated_particle_emitter_150d1204_guest import arithmetic
from tools.tests.game_paired_actor_initializer_151951e0_guest import bits,floating
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
O=m.O;R=m.R;ENTRY=0x151cf898
FRNG,RNG,POSITION,HEADING,QUERY=0x150ada68,0x150ada20,0x15144b34,0x15144aa8,0x15046c80
FACTORY,ALLOC,ZERO,COPY=0x15149130,0x15167a68,0x100226f0,0x10022ec0
SIN,COS=m.symbol_table['sinf'],m.symbol_table['cosf']
OWNER,ATT,ALT,ORIGIN,OUTPUT,DESC=0x100000,0x110000,0x120000,0x130000,0x140000,0x150000
GATE,FACTOR,SURFACE=0x800ab020,0x800ab024,0x800d9860
OWNER_SIZE,ATT_SIZE,OUT_SIZE=0x340,0x260,96
u32=lambda v:v&0xffffffff
calc=lru_cache(maxsize=65536)(arithmetic)
COUNTS={FRNG:0,RNG:0,POSITION:1,HEADING:1,SIN:1,COS:1,QUERY:4,FACTORY:9,ALLOC:6,ZERO:2,COPY:3}
DEFAULT_GATE,DEFAULT_FACTOR=struct.unpack('>2I',(O/'original-constants.bin').read_bytes())
GATES=(bits(.1),DEFAULT_GATE,DEFAULT_GATE-1,DEFAULT_GATE+1,0x7fc00000,0x80000000,bits(1.),bits(-.25))
@dataclass(frozen=True)
class Case:
 seed:int=0;identity:int=128;attached:int=1;gate_index:int=0;hit:int=1;outcome:int=1
 mode:int=0;phase:int=0;fcsr:int=0;alias:int=0;rng:int=0xffffffff
 height:int=bits(7.);lower:int=bits(-9.);owner:int=OWNER

def outptr(c):return OUTPUT if c.alias==0 else c.owner+0x100 if c.alias==1 else ATT+0x100
def regions(c):return((c.owner-16,OWNER_SIZE+32),(ATT-16,ATT_SIZE+32),(ALT-16,ATT_SIZE+32),(ORIGIN-16,48),(OUTPUT-16,OUT_SIZE+32),(DESC,16),(GATE,8),(SURFACE,36))
def public(mem,c):return {a:v for a,v in mem.items()if not STACK-1024<=a<STACK+2048}
def public_hash(mem,c):
 h=2166136261
 for p,n in regions(c):
  for i in range(n):h=u32((h^mem[p+i])*16777619)
 return h
def data(mem,p,n):return bytes(mem[p+i]for i in range(n))
def vector(mem,p,n=3):return tuple(read(mem,p+4*i)for i in range(n))
def fixture(c):
 mem={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-1024,2048)}
 for p,n in regions(c):
  for i in range(n):mem[p+i]=(i*29+c.seed*11+90)&255
 put(mem,c.owner+0x318,ATT if c.attached else 0);put(mem,c.owner+0x18,bits((c.seed-128)*.5))
 mem[ATT+0x23d]=c.identity&255;mem[ALT+0x23d]=(c.identity^85)&255
 for i,v in enumerate(((c.seed-128)*.5,20.,(c.seed%17-8)*.25)):put(mem,ORIGIN+4*i,bits(v))
 put(mem,GATE,0 if c.mode&1 else DEFAULT_GATE);put(mem,FACTOR,0 if c.mode&1 else DEFAULT_FACTOR)
 return mem

class Service:
 def __init__(self,mem,c,home=None):
  self.mem=mem;self.c=c;self.home=STACK+c.phase if home is None else home
  self.point=self.home-16;self.packet=self.home-48;self.exposed=False
  self.counts={};self.calls=[];self.observations=[];self.steps=[];self.fcsr=c.fcsr
 def observe(self,t,args):
  args=tuple(map(u32,args));self.counts[t]=self.counts.get(t,0)+1
  if t==QUERY:assert args==(self.point,0,read(self.mem,self.home+8),SURFACE);self.exposed=True
  vec=vector(self.mem,self.point)if self.exposed else()
  packet=vector(self.mem,args[1],4)if t==COPY else()
  before=public_hash(self.mem,self.c)
  self.calls.append((t,args));self.observations.append((t,args,before,vec,packet,self.fcsr))
  step=dict(target=t,args=args,before_hash=before,vector=vec,packet=packet,fcsr=self.fcsr,writes=[],answer=0)
  self.steps.append(step);return step
 def effect(self,t,args,step=None):
  c=self.c;mem=self.mem;n=self.counts[t];old=dict(mem)if step is not None else None
  value=0
  if t==FRNG:
   if n==1:
    if c.mode&1:put(mem,GATE,DEFAULT_GATE);put(mem,c.owner+0x318,ALT)
    if c.mode&8:put(mem,self.home+4,bits(17.));put(mem,self.home+8,bits(-19.))
    value=GATES[c.gate_index]
   elif n==2:
    if c.mode&1:put(mem,FACTOR,bits(.03125))
    value=(bits(.125),bits(.75),bits(-.25),0x80000000)[c.seed%4]
   else:
    assert n==3
    value=(bits(.5),bits(.25),0,0x80000000)[c.seed%4]
  elif t==POSITION:
   if c.mode&1:mem[ATT+0x23d]=(mem[ATT+0x23d]+37)&255
   value=ORIGIN
  elif t==HEADING:value=bits((c.seed%13-6)*7.5)
  elif t in(SIN,COS):
   if c.mode&2:
    put(mem,ORIGIN if t==SIN else ORIGIN+8,bits(99.+c.seed if t==SIN else 77.-c.seed))
   value=(bits(.25),0x80000000,bits(-.5),bits(.75))[c.seed%4]if t==SIN else(bits(.5),bits(-.25),0,bits(1.))[c.seed%4]
  elif t==QUERY:
   if c.mode&4:
    for i,v in enumerate((3.25,-4.5,6.75)):put(mem,self.point+4*i,bits(v+c.seed*.125))
   put(mem,SURFACE,bits(-55.25+c.seed*.25))
   for i in range(4,36):mem[SURFACE+i]=(i*7+c.seed)&255
   value=u32(c.hit)
  elif t==RNG:
   if c.mode&4:
    for i,v in enumerate((21.,22.,23.)):put(mem,self.point+4*i,bits(v))
    put(mem,SURFACE,bits(501.))
   value=u32(c.rng)
  elif t==ALLOC:
   assert args==(35,1,56,1,255,1)
   if c.mode&4:put(mem,self.point,bits(-777.));mem[ATT+0x23d]^=85
   value=outptr(c)if c.outcome else 0
  elif t==ZERO:
   assert args==(outptr(c)+20,16)
   for i in range(16):mem[args[0]+i]=0
  elif t==COPY:
   assert args==(outptr(c)+40,self.packet,16)
   blob=data(mem,args[1],args[2])
   for i,b in enumerate(blob):mem[args[0]+i]=b
   value=args[0]
  else:assert t==FACTORY
  if step is not None:
   step.update(answer=value,writes=[(a,mem[a])for a in sorted(mem)if mem[a]!=old.get(a)])
  return value
 def invoke(self,t,args):
  step=self.observe(t,args);return self.effect(t,args,step)

def reference(initial,c,home=None):
 mem=dict(initial);service=Service(mem,c,home);home=service.home
 put(mem,home+4,c.height);put(mem,home+8,c.lower)
 def fp(a,b,fn):
  value,flags=calc(a,b,fn,service.fcsr&3);service.fcsr=(service.fcsr&~0x3f000)|flags;return value
 attachment=read(mem,c.owner+0x318)
 if not attachment:return mem,service
 value=service.invoke(FRNG,());gate=read(mem,GATE);condition=floating(value)<floating(gate)
 invalid=math.isnan(floating(value))or math.isnan(floating(gate))
 service.fcsr=(service.fcsr&~(0x3f000|0x800000))|(0x10040 if invalid else 0)|(0x800000 if condition else 0)
 if not condition:return mem,service
 origin=service.invoke(POSITION,(mem[attachment+0x23d],));heading=service.invoke(HEADING,(mem[attachment+0x23d],))
 noise=service.invoke(FRNG,());angle=fp(fp(noise,bits(80.),2),fp(heading,bits(40.),1),0);angle=fp(angle,read(mem,FACTOR),2)
 radius=fp(service.invoke(FRNG,()),bits(2000.),2)
 sine=service.invoke(SIN,(angle,));x=fp(read(mem,origin),fp(sine,radius,2),1)
 put(mem,service.point,x);put(mem,service.point+4,read(mem,home+4))
 cosine=service.invoke(COS,(angle,));z=fp(read(mem,origin+8),fp(cosine,radius,2),1);put(mem,service.point+8,z)
 if not service.invoke(QUERY,(service.point,0,read(mem,home+8),SURFACE)):return mem,service
 put(mem,service.point+4,read(mem,SURFACE))
 for i,v in enumerate((*vector(mem,service.point),0)):put(mem,service.packet+4*i,v)
 life=service.invoke(RNG,())%131+51
 service.invoke(FACTORY,(life,0xffffffff,32,0xffffffff,1,0,16,255,1))
 output=service.invoke(ALLOC,(35,1,56,1,255,1))
 if output:
  put(mem,output+14,life,2)
  for off,v in((13,1),(16,255),(17,32),(18,255),(19,0)):mem[output+off]=v
  service.invoke(ZERO,(output+20,16));service.invoke(COPY,(output+40,service.packet,16))
 return mem,service

@lru_cache(maxsize=1)
def helpers():
 rom=(R/'conker/conker.us.bin').read_bytes();elf=(m.B/'conker/build/conker.us.elf').read_bytes()
 for va,off,n in((FACTORY,0x1765e0,49),(COPY,0x22ec0,11)):
  at=elf_slot_offset(elf,va,n*4);assert elf[at:at+n*4]==rom[off:off+n*4]
 return helper_code(rom)
class Machine(FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,extra=None,home=None):
  code=dict(helpers());code.update(extra or{})
  super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,
                   arguments=(c.owner,c.height,c.lower)if arguments is None else arguments,connected=code)
  self.c=c;self.initial=dict(self.memory);self.before_f=self.f[:];self.fcsr=c.fcsr
  self.service=Service(self.memory,c,home);self.entries=[]
 def execute(self,w):
  op,fmt,rt,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
  if op==17 and fmt==16 and fn in(0,1,2):
   self.f[fd],flags=calc(self.f[fs],self.f[rt],fn,self.fcsr&3);self.fcsr=(self.fcsr&~0x3f000)|flags
  elif op==17 and fmt==16 and fn==60:
   x,y=map(floating,(self.f[fs],self.f[rt]));self.condition=x<y
   self.fcsr=(self.fcsr&~(0x3f000|0x800000))|(0x10040 if math.isnan(x)or math.isnan(y)else 0)|(0x800000 if self.condition else 0)
  else:super().execute(w)
  self.r[0]=0
 def record_call(self,t):
  if t==ENTRY:
   a=tuple(map(u32,self.arguments(3)));assert a==(self.c.owner,self.c.height,self.c.lower),('caller ABI',a,self.c)
   self.entries.append(a);self.events.append(('ENTRY',t,a));return
  assert t in COUNTS,hex(t)
  a=(self.f[12],)if t in(SIN,COS)else tuple(map(u32,self.arguments(COUNTS[t])))
  self.service.fcsr=self.fcsr;self.service.observe(t,a);self.events.append(('CALL',t,a));self.calls.append((t,a))
 def hook(self,t):
  a=self.service.calls[-1][1];value=self.service.effect(t,a)
  for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
  for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=u32(value)
  if t in(FRNG,HEADING,SIN,COS):self.f[0]=value

def state(x):return(x.memory,x.r,x.f,x.fcsr,x.hi,x.lo,x.calls,x.service.observations,x.trace,x.condition,x.entries,x.all_accesses)
def check(words,c,initial=None):
 initial=fixture(c)if initial is None else initial;expected,service=reference(initial,c)
 x=Machine(words,c,initial).run()
 assert x.calls==service.calls,('calls',c,x.calls,service.calls)
 assert x.service.observations==service.observations,('observations',c,[(i,a,b)for i,(a,b)in enumerate(zip(x.service.observations,service.observations))if a!=b][:1])
 assert public(x.memory,c)==public(expected,c),('public memory',c,[(hex(a),x.memory.get(a),v)for a,v in public(expected,c).items()if x.memory.get(a)!=v][:8])
 assert x.fcsr==service.fcsr,('FCSR',c,hex(x.fcsr),hex(service.fcsr))
 assert x.r[16:24]==x.before[16:24]and x.r[28:]==x.before[28:]and x.f[20:]==x.before_f[20:]
 return x
def streams():
 result=[list(struct.unpack('>109I',(O/'original-function.bin').read_bytes()))]
 for p in('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):result.append(m.bound_blob(*m.payload(O/p,m.FN),m.symbol_table))
 assert all(v==result[0]for v in result);return result
def cases():
 for identity,flags,mode,phase in itertools.product(range(256),range(8),(0,7),(0,8)):
  yield Case(seed=identity,identity=identity,attached=not(flags&1),hit=(flags>>1)&1,outcome=(flags>>2)&1,mode=mode,phase=phase,rng=(0,130,131,0x80000000,0xffffffff)[identity%5])
 for gate,mode,hit,outcome,phase in itertools.product(range(8),(0,7),(0,256),(0,1),(0,8)):
  yield Case(gate_index=gate,mode=mode,hit=hit,outcome=outcome,phase=phase)
 for rm,alias,height,mode,phase in itertools.product(range(4),range(3),(0,0x80000000,bits(-17.25),0x7fc00000),(0,7),(0,8)):
  yield Case(seed=7,identity=255,alias=alias,height=height,lower=0x7fc00000,fcsr=rm,mode=mode,phase=phase)
 for rng,phase in itertools.product(range(131),(0,8)):yield Case(rng=rng,phase=phase,mode=7)
 for mode,phase,hit,outcome in itertools.product((8,15),(0,8),(0,1),(0,1)):yield Case(mode=mode,phase=phase,hit=hit,outcome=outcome)
def main():
 target_packet.prepare()
 programs=streams();seen=set();count=0
 for c in cases():
  initial=fixture(c);xs=[check(w,c,initial)for w in programs]
  assert all(state(x)==state(xs[0])for x in xs[1:]);seen.update(xs[0].visits);count+=1
  if count%2048==0:print(json.dumps(dict(guest_cases_qualified=count)),flush=True)
 missing=[i for i in range(109)if ENTRY+4*i not in seen];assert not missing,missing
 prefixes=0
 for c in(Case(attached=0),Case(gate_index=1),Case(mode=15,phase=8,alias=1),Case(outcome=0)):
  complete=check(programs[0],c)
  for cut in range(complete.all_accesses):
   xs=[]
   for w in programs:
    x=Machine(w,c);x.cut=cut
    try:x.run();raise RuntimeError('missing fired access cut')
    except AccessBoundary:pass
    xs.append(x)
   assert all(state(x)==state(xs[0])for x in xs[1:]);prefixes+=1
 controls=[]
 for label,old,new in(('wrong-gate-direction',0x4502005b,0x4503005b),('signed-identity',0x9064023d,0x8064023d),('wrong-modulus',0x24010083,0x24010082),('wrong-kind',0x24060020,0x24060021),('wrong-priority',0x240f00ff,0x240f00fe),('wrong-zero-slot',0xe7b00044,0xe7b00040)):
  bad=programs[0][:];at=bad.index(old);bad[at]=new
  try:check(bad,Case(seed=3,identity=200,mode=7));raise RuntimeError('ineffective control '+label)
  except(AssertionError,KeyError):pass
  controls.append(label)
 q=dict(cases_per_stream=count,streams=4,executions=count*4,all109_natural_words=True,
        actual49_word_factory_and11_word_copy_connected=True,all256_unsigned_identities=True,
        all131_lifetime_remainders=True,four_rounding_modes=True,valid_output_aliases=3,
        gate_equality_nan_and_signed_zero=True,private_homes_guest_only=True,
        all_public_bytes_calls_payloads_and_mutable_provider_order=True,
        bounded_surface_math_allocator_contracts=True,fault_prefix_quads=prefixes,
        effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
