"""Independent callback effects, late field reads and defined packet reference."""
from dataclasses import dataclass,replace
import itertools
from tools.tests.game_interpolated_particle_emitter_150d1204_guest import arithmetic,bits,floating
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda n:n&0xffffffff
ENTRY=0x150f695c;DECODE=0x15137f30;RNG=0x150ada68;QUERY=0x1504715c;EMIT=0x151d9014
EMITTER,OTHER,ACTOR,ACTOR2,VECTOR,OUTPUT=0x50000,0x52000,0x70000,0x71000,0x30000,0x74000
GLOBALS=(0x800a1b74,0x800a1b78,0x800a1b7c);SIZE=472
@dataclass(frozen=True)
class Case:
 seed:int=0;group:int=0xab;context:int=0xcd;alias:int=0;mode:int=0;phase:int=0;fcsr:int=0;caller:bool=False
 floats:tuple=(bits(.125),bits(.25),bits(.75));fraction:int=bits(.25)
 lifetime:int=0x8001;alpha:int=255;scale:int=bits(41.25)
def pointers(c):
 if c.caller:return tuple(STACK+c.phase+i for i in(0xd4,0xc8,0xf8,0xec))
 if c.alias==1:return(VECTOR,)*4
 if c.alias==2:return(VECTOR,VECTOR,VECTOR+64,VECTOR+64)
 return tuple(VECTOR+32*i for i in range(4))
def addresses(c):
 h=STACK+c.phase
 return dict(position=h-12,second=h-24,velocity=h-36,parameter=h-40,lifetime=h-42,alpha=h-43,scale=h-48,surface=h-84)
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-1024,2048)}
 for p,n in((VECTOR-16,160),(EMITTER-16,SIZE+32),(OTHER-16,SIZE+32),(ACTOR,16),(ACTOR2,16),(OUTPUT,16)):
  m.update({p+i:(i*19+c.seed+0xa5)&255 for i in range(n)})
 for p,k,ctx,a in((EMITTER,c.group,c.context,ACTOR),(OTHER,0xfe,0x81,ACTOR2)):
  put(m,p+0x1c,a);put(m,p+0x74,bits(2.));m[p+0xc]=k;m[p+1]=ctx
 for i,p in enumerate(pointers(c)):
  for j in range(3):put(m,p+j*4,bits((c.seed%17-8)*.25+i*3+j))
 for p,v in zip(GLOBALS,(0x3f19999a,0xc61c4000,0x3fe66666)):put(m,p,v)
 put(m,STACK+c.phase+16,c.fraction);put(m,STACK+c.phase+20,EMITTER);return m
def public(m):return{a:v for a,v in m.items()if not STACK-1024<=a<STACK+2048}
def decoded(c):
 p=tuple(bits((c.seed%13-6)*.125+j)for j in range(3));v=tuple(bits((c.seed%7-3)*.25-j)for j in range(3))
 return p,tuple(bits(20.+j)for j in range(3)),v,bits(-31.25+c.seed%9),c.lifetime,c.alpha,c.scale
def surface_fields(m,p,active):
 fields=[(0,4),(24,4),(28,1),(29,1),(32,4)]
 if active:fields[1:1]=[(4+i*2,2)for i in range(9)]
 return tuple((at,read(m,p+at,n))for at,n in fields)
def effect(m,c,target,args,ordinal):
 a=addresses(c);h=STACK+c.phase;emitter=read(m,h+20)
 if target==DECODE:
  values=decoded(c)
  for k,p in enumerate(args[6:9]):
   for j,value in enumerate(values[k]):put(m,p+j*4,value)
  for p,value,width in zip(args[9:],values[3:],(4,2,1,4)):put(m,p,value,width)
 elif target==RNG:
  if c.mode&1 and ordinal==1:put(m,a['scale'],bits(42.25));put(m,a['velocity']+8,bits(-9.))
  if c.mode&2 and ordinal==2:put(m,GLOBALS[0],bits(.25));m[emitter+0xc]^=0x55;m[emitter+1]^=0xaa
  if c.mode&16 and ordinal==2:put(m,h+20,OTHER)
  if c.mode&8 and ordinal==3:
   put(m,GLOBALS[2],bits(2.25));put(m,a['surface']+32,0x1357ace0);put(m,a['scale'],bits(4.5));put(m,a['velocity'],bits(99.));m[emitter+0xc]^=0x99;m[emitter+1]^=0x66
  return c.floats[ordinal-1]
 elif target==QUERY:
  p=args[0];put(m,p,bits(120.25+c.seed%7))
  for j in range(9):put(m,p+4+j*2,(c.seed*31+j*1001)&65535,2)
  put(m,p+24,0x89abcdef^c.seed);m[p+28]=7;m[p+29]=2;put(m,p+32,ACTOR)
  if c.mode&4:m[emitter+0xc]=(m[emitter+0xc]+7)&255;m[emitter+1]^=0x33;put(m,emitter+0x1c,ACTOR2)
 elif target==EMIT:put(m,OUTPUT,0x13579bdf);return OUTPUT
 else:raise AssertionError(hex(target))
 return 0xa5a5a5a5
def reference(initial,c):
 m=dict(initial);a=addresses(c);h=STACK+c.phase;calls=[];counts={};steps=[];fcsr=c.fcsr
 def call(t,args):
  counts[t]=counts.get(t,0)+1;args=tuple(map(U,args));calls.append((t,args));snapshot=dict(public(m));answer=effect(m,c,t,args,counts[t]);steps.append(dict(target=t,args=args,before=snapshot));return answer
 call(DECODE,(*pointers(c),c.fraction,EMITTER,a['position'],a['second'],a['velocity'],a['parameter'],a['lifetime'],a['alpha'],a['scale']))
 def calc(x,y,fn):
  nonlocal fcsr
  value,flags=arithmetic(x,y,fn,c.fcsr&3);fcsr=(fcsr&~0x3f000)|flags;return value
 sample=call(RNG,());factor=calc(bits(1.),calc(sample,sample,0),0);put(m,a['scale'],calc(read(m,a['scale']),factor,2))
 sample=call(RNG,());use=floating(sample)<floating(read(m,GLOBALS[0]));fcsr&=~0x3f000
 emitter=read(m,h+20)
 if use:call(QUERY,(a['surface'],read(m,emitter+0x1c)))
 else:
  for off,n in((24,4),(28,1),(29,1),(32,4)):put(m,a['surface']+off,0,n)
  put(m,a['surface'],read(m,GLOBALS[1]))
 alternate=0
 if use:sample=call(RNG,());alternate=floating(sample)<.5;fcsr&=~0x3f000
 emitter=read(m,h+20);duration=read(m,a['lifetime'],2);duration=((duration^32768)-32768)&0xffffffff
 args=(a['position'],a['velocity'],1,read(m,a['parameter']),duration,read(m,a['alpha'],1),read(m,a['scale']),int(use),read(m,GLOBALS[2]),read(m,GLOBALS[2]),1,a['surface'],1,int(alternate),m[emitter+0xc],m[emitter+1])
 packet=dict(position=tuple(read(m,a['position']+4*j)for j in range(3)),velocity=tuple(read(m,a['velocity']+4*j)for j in range(3)),surface=surface_fields(m,a['surface'],use))
 call(EMIT,args);return m,calls,steps,packet,fcsr
def cases(native=False):
 result=[Case(seed=i,group=i,context=255-i,alias=i%3,mode=i%16,floats=(bits((i%8)/8),bits(.25 if i%3 else .875),bits(.25 if i%2 else .75)),lifetime=(i*257)&65535,alpha=i,scale=(bits(0.),0x80000000,bits(41.25),bits(.3))[i%4])for i in range(256)]
 result +=[Case(seed=(s&255)*7+(t&15),mode=mode,fcsr=rm,floats=(bits(.1),s,t),lifetime=0xffff if mode&1 else 0x8000,alpha=mode*17)for s,t,mode,rm in itertools.product((0x3f199999,0x3f19999a,0x3f19999b),(0x3effffff,0x3f000000,0x3f000001),range(16),(0,)if native else range(4))]
 if not native:result +=[Case(mode=16|mode,phase=phase,fcsr=rm,floats=(bits(.5),bits(.125 if mode&1 else .875),bits(.25)))for mode,phase,rm in itertools.product(range(16),(0,8),range(4))]
 return result
