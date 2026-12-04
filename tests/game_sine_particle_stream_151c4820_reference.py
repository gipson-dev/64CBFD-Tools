"""Independent binary32 stream contract with service effects and bounded loops."""
from dataclasses import dataclass
import itertools,struct
from tools.tests.game_animation_timeline_oracle import bits,floating
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.game_view_render_pass_oracle import STACK
ENTRY=0x151C4820;SINE=0x15047D60;POINT=0x151436B4;FLOAT=0x150ADA68;INTEGER=0x150ADA20;FACTORY=0x151C229C;WRAP=0x15144B68
ACTOR=0x30000;MARK=0x70000;TICKS=0x800BE9A4
U=lambda v:v&0xffffffff
F=lambda v:floating(bits(v))
@dataclass(frozen=True)
class Case:
 seed:int=0
 mutation:int=0
 phase:int=0
 alias:int=0
def actor(c):return STACK+c.phase-296+0xF4-40 if c.alias else ACTOR
def params(c):
 i=c.seed
 counter=(0.,-0.,.5,1.,floating(0x3f800001),1.5,2.,2.5,3.75,-2.,floating(0x7fc00000),float('-inf'))[i%12]
 fields=[F(((i+j*3)%17-8)*.125)for j in range(17)];fields[9]=(0.,.25,1.,-.5)[i//3%4];fields[10]=counter
 return dict(fields=tuple(bits(v)for v in fields),ticks=bits((0.,.5,1.,2.)[i//7%4]),identity=(0,127,128,255)[i//5%4],category=(255,128,127,0)[i//11%4])
def fixture(c):
 v=params(c);a=actor(c);m={STACK+i:(i*17+c.seed*13+165)&255 for i in range(-1024,1024)}
 for base,n in ((ACTOR-32,256),(MARK,32)):
  m.update({base+i:(i*29+c.seed*11+90)&255 for i in range(n)})
 for i in range(108):m[a+i]=(165+i*13)&255
 for i,w in enumerate(v['fields']):put(m,a+40+4*i,w)
 m[a+1]=v['identity'];m[a+12]=v['category'];m[a+13]=0;put(m,a+14,60,2);m[a+16]=255;m[a+17]=43
 put(m,TICKS,v['ticks']);put(m,MARK,0);put(m,0x8008A594,ENTRY);return m
def public(m):return{a:v for a,v in m.items()if not STACK-1024<=a<STACK+1024}
def sine(w):return bits(F(floating(w)*.25)+.125)
def wrap(w):return bits(floating(w)*.5)
def floats(c,i):return bits((0.,.125,.5,.875,1.,-.25)[(c.seed+i)%6])
def integers(c,i):return(0,1,0xffffffff,0x80000000,0x7fffffff,55,56,57)[(c.seed+i*3)%8]
def point(args):
 a,b,r=map(floating,args[:3]);return(bits(a+r),bits(b-r),bits(a-b))
def mutate(m,c,stage,ordinal):
 a=actor(c);data=a+40
 if stage=='factory'and ordinal==1:
  if c.mutation==1:
   for i,v in ((0,2.),(1,-3.),(2,.75),(3,-.5),(14,17.),(15,-9.),(16,.25)):put(m,data+4*i,bits(v))
   m[a+1]^=0x55;m[a+12]^=0x80;put(m,TICKS,bits(-2.))
  elif c.mutation==2:put(m,data+40,bits(2.25))
  elif c.mutation==4:
   for i,v in ((11,7.),(12,-8.),(13,9.)):put(m,data+4*i,bits(v))
 elif stage=='wrap'and ordinal==1 and c.mutation==3:
  put(m,data+20,bits(-77.));put(m,data+32,bits(123.))
def reference(initial,c,home=None):
 assert not c.alias,'Stack aliases require literal guest comparison, not portable reference'
 m=dict(initial);a=actor(c);d=a+40;home=STACK+c.phase if home is None else home;point_at=home-296+0xF4;calls=[];observations=[];fi=ii=ordinal=factories=wraps=0
 def get(i):return floating(read(m,d+4*i))
 def store(i,v):put(m,d+4*i,bits(v))
 def call(target,args=()):
  nonlocal ordinal,fi,ii,factories,wraps
  args=tuple(map(U,args));calls.append((target,args));ordinal+=1;put(m,MARK,ordinal)
  if target==SINE:return sine(args[0])
  if target==POINT:
   out=point(args)
   for i,w in enumerate(out):put(m,args[3]+4*i,w)
   return 0
  if target==FLOAT:w=floats(c,fi);fi+=1;return w
  if target==INTEGER:w=integers(c,ii);ii+=1;return w
  if target==FACTORY:
   observations.append((tuple(read(m,args[1]+4*i)for i in range(3)),tuple(read(m,args[0]+4*i)for i in range(3))))
   factories+=1;mutate(m,c,'factory',factories);return 0
  assert target==WRAP;wraps+=1;mutate(m,c,'wrap',wraps);return wrap(args[0])
 store(10,F(get(10)+F(get(9)*floating(read(m,TICKS)))))
 if get(10)>1.:
  inv=F(1./get(10));age=F(get(8)+floating(read(m,TICKS)));age_step=F(age*inv);dx=F(get(6)*floating(read(m,TICKS)));dy=F(get(7)*floating(read(m,TICKS)));x=get(4);y=get(5);sx=F(dx*inv);sy=F(dy*inv);loops=0
  while True:
   qx=floating(call(SINE,(bits(x),)));qy=floating(call(SINE,(bits(y),)));angle0=F(F(qx*get(2))+get(0));angle1=F(F(qy*get(3))+get(1));call(POINT,(bits(angle0),bits(angle1),bits(5.),point_at));r0=floating(call(FLOAT));r1=floating(call(FLOAT));r=call(INTEGER)
   args=(d+44,point_at,0,0,0,0,read(m,d+56),read(m,d+60),bits(F(F(r0*40.)+55.)),bits(F(F(r1*300.)+250.)),read(m,d+64),r%56+200,0,0,0,0,0,0,0,0xffffffff,0,bits(age),255,0xffffffff,0,m[a+12],m[a+1]);assert len(args)==27;call(FACTORY,args)
   x=F(x+sx);y=F(y+sy);age=F(age-age_step);store(10,F(get(10)-1.));loops+=1;assert loops<16
   if not get(10)>1.:break
  store(4,floating(call(WRAP,(bits(x),))));store(5,floating(call(WRAP,(bits(y),))));store(8,age)
 return m,calls,observations
def cases():
 for seed,mutation in itertools.product(range(96),range(5)):yield Case(seed=seed,mutation=mutation)
