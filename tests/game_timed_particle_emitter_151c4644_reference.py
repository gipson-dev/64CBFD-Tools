"""Independent timer/packet contract with explicit binary32 and unsigned domains."""
from dataclasses import dataclass,replace
import itertools,struct
from functools import lru_cache
from tools.tests.game_animation_timeline_oracle import bits,floating,signed
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x151c4644;FLOAT=0x150ada68;INTEGER=0x150ada20;FACTORY=0x15149130;COPY=0x10022ec0
ACTOR=0x30000;CREATED=0x50000;COORDS=0x60000;MARK=0x70000
TICKS=0x800be9e4;FIRST=0x800aaa80;SECOND=0x800aaa84
U=lambda n:n&0xffffffff
H=lambda n:((n&65535)^32768)-32768
F=lambda v:floating(bits(v))
FLOAT_VALUES=(0.,-0.,.125,.5,.875,1.,floating(1))
INPUT_FLOATS=(0.,-0.,.25,-.5,1.,-2.,17.25,-91.5,10000.125)
@dataclass(frozen=True)
class Case:
 seed:int=0
 outcome:int=1
 mutation:int=0
 phase:int=0
 alias:int=0
 zero:int=0
def params(c):
 i=c.seed
 return dict(timer=(0,1,0xffffffff,0x80000000,0x7fffffff,30)[i%6],ticks=(1,0,0xffffffff,0x80000000,0x7fffffff,30)[i//6%6],minimum=(0,1,0xfffffff0,0x7fffffff)[i//3%4],span=(0,1,31,0x7fffffff,0xfffffffe)[i//5%5],life=H((0,1,32767,32768,65535)[i//7%5]),life_span=(-32768,-2,0,1,31,32767)[i//11%6],category=(0,1,127,128,255)[i//13%5],identity=(255,128,127,1,0)[i//17%5],coords=((-32768,0,32767),(32767,-12345,-32768),(17,-91,255))[i%3],fields=tuple(bits(INPUT_FLOATS[(i+j*3)%len(INPUT_FLOATS)])for j in range(9)),floats=tuple(bits(FLOAT_VALUES[(i+j)%len(FLOAT_VALUES)])for j in range(5)),integers=((0,1,0xffffffff,0x80000000,0x7fffffff)[i%5],(0xffffffff,0,1,0x7fffffff,0x80000000)[i//5%5]))
@lru_cache(None)
def constants():
 # Pinned independently from the original linked data, not guessed defaults.
 from tools.experiments import game_timed_particle_emitter_151c4644_match as p
 from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
 data=(p.B/'conker/build/conker.us.elf').read_bytes()
 return tuple(struct.unpack_from('>I',data,elf_slot_offset(data,va,4))[0]for va in (FIRST,SECOND))
def context(c):
 actor=ACTOR;created={0:CREATED,1:ACTOR,2:ACTOR+16,3:ACTOR-16}.get(c.alias,CREATED)
 coords=ACTOR+8 if c.alias==4 else CREATED+40 if c.alias==5 else COORDS
 return actor,created,coords
def fixture(c):
 v=params(c);actor,created,coords=context(c);m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-1024,1024)}
 for base,n in ((ACTOR-64,640),(CREATED-64,640),(COORDS-16,64),(MARK,32)):
  m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
 data=actor+40;put(m,data,coords);put(m,data+4,v['timer']);put(m,data+8,v['minimum']);put(m,data+12,0xffffffff if c.zero==2 else v['span']);put(m,data+16,v['life'],2);put(m,data+18,-1 if c.zero==1 else v['life_span'],2)
 for j,value in enumerate(v['fields']):put(m,data+20+4*j,value)
 m[actor+1]=v['identity'];m[actor+12]=v['category'];m[actor+13]=0;put(m,actor+14,60,2);m[actor+16]=255;m[actor+17]=42
 for j,value in enumerate(v['coords']):put(m,coords+2*j,value,2)
 a,b=constants();put(m,FIRST,a);put(m,SECOND,b);put(m,TICKS,v['ticks']);put(m,MARK,0)
 # The authentic parent dispatches this leaf through the original table slot.
 put(m,0x8008a590,ENTRY);return m
def mutate(m,c,stage):
 data=ACTOR+40
 if c.mutation==1 and stage=='factory':
  put(m,data+8,0xfffffff0);put(m,data+12,7);m[ACTOR+1]^=0x55;put(m,TICKS,0x87654321)
 elif c.mutation==2 and stage=='copy':put(m,data+8,0x80000000);put(m,data+12,31)
def public(m):return {a:b for a,b in m.items()if not STACK-1024<=a<STACK+1024}
def reference(initial,c,home=None):
 m=dict(initial);actor,created,coords=context(c);data=actor+40;v=params(c);calls=[];packets=[];counter=0;fi=ii=0;home=STACK+c.phase if home is None else home;packet_address=home-144+72
 def call(target,args=()):
  nonlocal counter,fi,ii
  args=tuple(U(a)for a in args);calls.append((target,args));counter+=1;put(m,MARK,counter)
  if target==FLOAT:value=v['floats'][fi];fi+=1;return floating(value)
  if target==INTEGER:value=v['integers'][ii];ii+=1;return value
  if target==FACTORY:mutate(m,c,'factory');return created if c.outcome else 0
  assert target==COPY
  blob=bytes(m[args[1]+i]for i in range(args[2]));packets.append(blob)
  for i,byte in enumerate(blob):m[args[0]+i]=byte
  mutate(m,c,'copy');return args[0]
 result=U(read(m,data+4)-read(m,TICKS));put(m,data+4,result)
 if signed(result)>=0:return m,calls,packets,None
 values=[read(m,data+28),read(m,data+32)]
 values.append(bits(call(FLOAT)*floating(read(m,data+36))));values.append(bits(call(FLOAT)*floating(read(m,data+36))))
 values.append(bits(call(FLOAT)*floating(read(m,FIRST))));values.append(bits(call(FLOAT)*floating(read(m,SECOND))))
 values.extend((read(m,data+40),read(m,data+40),0));sample=call(FLOAT);values.append(bits(F(sample*floating(read(m,data+24)))+floating(read(m,data+20))));values.append(0)
 for i in range(3):values.append(bits(float(H(read(m,read(m,data)+2*i,2)))))
 values.extend(read(m,data+44+4*i)for i in range(3));assert len(values)==17
 for i,value in enumerate(values):put(m,packet_address+4*i,value)
 r=call(INTEGER);divisor=U(H(read(m,data+18,2))+1);duration=U((r if divisor==0 else r%divisor)+H(read(m,data+16,2)))
 if divisor==0:return m,calls,packets,'duration'
 args=(U(H(duration)),0xffffffff,43,0xffffffff,1,0,68,m[actor+12],m[actor+1]);obj=call(FACTORY,args)
 if obj:call(COPY,(obj+40,packet_address,68))
 r=call(INTEGER);divisor=U(read(m,data+12)+1);put(m,data+4,U((r if divisor==0 else r%divisor)+read(m,data+8)))
 return m,calls,packets,'timer'if divisor==0 else None
def cases(native=False):
 for seed,outcome,mutation in itertools.product(range(96),(0,1),(0,1,2)):
  yield Case(seed=seed,outcome=outcome,mutation=mutation)
