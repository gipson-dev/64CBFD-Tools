from tools.experiments import game_actor_timed_motion_150e0be0_packet as target_packet
"""Independent timer/motion model, opaque mutations, physical aliases and cuts."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_actor_timed_motion_150e0be0_compile as m
from tools.tests import game_axis_quad_vertices_150db2d8_guest as q
O=m.O;R=m.R;ENTRY=0x150E0BE0;ACTOR=0x30000;POOL=0x800CC2D0;HEADING=POOL+0x76;TICK=0x800BE9A0;CONTEXT=0x800D154C;COMMAND=0x800D1580;OTHER=0x70000;STACK=q.STACK
EMIT,TURN,MOVE,DAMP,FINAL,COLLIDE,FALLBACK=0x1506E8D8,0x150599C8,0x15056B08,0x150585F0,0x15059140,0x150535F4,0x1502178C
COUNTS={EMIT:0,TURN:3,MOVE:1,DAMP:2,FINAL:1,COLLIDE:1,FALLBACK:3};bits,floating,put,read,u32=q.bits,q.floating,q.put,q.read,q.u32
@dataclass(frozen=True)
class Case:
 triggered:int=1
 timer:int=4
 tick:int=1
 variant:int=0
 mode:int=0
 stunned:int=0
 heading:int=0x1234
 desired:int=0x5678
 facing:int=0xBFFF
 pool_heading:int=0xFEDC
 collision:int=0
 mutation:int=0
 alias:int=0
 rm:int=0
 phase:int=0
 seed:int=0
 pattern:int=0
 connected:int=0
def actor(c):return POOL if c.alias else ACTOR
def positions(c):
 return ((bits(12.25),bits(-3.5),bits(-7.),bits(10.125)),(0,0x80000000,0x80000000,0),(0x7F7FFFFF,0xFF7FFFFF,bits(1.),0x00000001),(0x7F800000,0x7F800000,0x7FC12345,bits(2.)))[c.pattern]
def fixture(c):
 mem={}
 for p,n in ((ACTOR,0x32C),(POOL,0x32C),(OTHER,0x32C),(TICK,1),(CONTEXT,4),(COMMAND,4),(STACK+c.phase-2048,2560)):
  for i in range(n):mem.setdefault(p+i,(i*29+c.seed*11+90)&255)
 a=actor(c);mem[TICK]=c.tick;put(mem,HEADING,c.pool_heading,2);put(mem,CONTEXT,OTHER);put(mem,COMMAND,0x12345678)
 for off,v,n in ((0x87,c.triggered,1),(0x83,c.timer,1),(0x251,c.variant,1),(0x232,c.mode,1),(0x104,c.stunned,1),(0x76,c.heading,2),(0x78,c.desired,2),(0x7A,c.facing,2)):put(mem,a+off,v,n)
 for off,v in zip((0x14,0x2C,0x1C,0x34),positions(c)):put(mem,a+off,v)
 return mem
def public(mem,c):return{a:v for a,v in mem.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
def snapshot(mem,c):
 a=actor(c);return tuple(read(mem,a+off,n)for off,n in ((0x80,1),(0x83,1),(0x87,1),(0xB0,1),(0x76,2),(0x78,2),(0x7A,2),(0x104,1),(0x218,4),(0x232,1),(0x251,1),(0x40,4),(0xBC,4),(0x148,4)))+(read(mem,CONTEXT),read(mem,COMMAND))
def effect(mem,c,t):
 if not c.mutation:return
 a=actor(c)
 if t==EMIT:put(mem,CONTEXT,OTHER);mem[a+0x83]=255;mem[a+0x232]=4;put(mem,a+0x76,0xABCD,2)
 elif t==TURN:mem[a+0x104]=0 if c.stunned else 1;put(mem,a+0x7A,0xC000,2);put(mem,a+0x78,0x1357,2)
 elif t in (MOVE,DAMP):put(mem,a+0x7A,0x4000,2);put(mem,a+0x14,bits(-12.5))
 elif t==FINAL:
  for off,v in ((0x14,1.125),(0x2C,-4.25),(0x1C,9.5),(0x34,3.25)):put(mem,a+off,bits(v))
 elif t==COLLIDE:put(mem,a+0x14,bits(999.));put(mem,a+0xBC,bits(-2.))
def result(c,t):return c.collision if t==COLLIDE else (0xA50F0000|t&65535)
def reference(initial,c):
 mem=dict(initial);a=actor(c);calls=[];obs=[];ops=[];csr=c.rm
 def call(t,*args):
  calls.append((t,tuple(map(u32,args))));obs.append(snapshot(mem,c));effect(mem,c,t);return result(c,t)
 def calc(x,y,fn):
  nonlocal csr
  ops.append((fn,x,y,csr));v,flags=q.arithmetic(x,y,fn,csr&3);csr=(csr&~0x3F000)|flags;return v
 mem[a+0xB0]=15;mem[a+0x80]=10
 if mem[a+0x87]:
  if mem[a+0x83]<100:mem[a+0x83]=(mem[a+0x83]+mem[TICK])&255
  if mem[a+0x83]>=5 and mem[a+0x251]!=3:
   heading=read(mem,HEADING,2);put(mem,a+0x218,0);mem[a+0x232]=4;put(mem,a+0x78,heading,2)
   if mem[a+0x251]==2:mem[a+0x232]=2
 else:
  if mem[a+0x83]>=61:
   put(mem,COMMAND,0xFF020133);put(mem,CONTEXT,POOL);call(EMIT);put(mem,CONTEXT,a)
  mem[a+0x83]=0
 if mem[a+0x232]==4:
  if not mem[a+0x83]:put(mem,a+0x78,read(mem,a+0x76,2),2)
  call(TURN,a,3,read(mem,a+0x78,2))
 mem[a+0x87]=0
 if not mem[a+0x104]:call(MOVE,a)
 else:call(DAMP,a,bits(.05))
 signed=q.half(read(mem,a+0x7A,2)+0x4000);ops.append((32,u32(signed),0,csr));csr&=~0x3F000
 put(mem,a+0x40,calc(bits(float(signed)),0x3BB40000,2));call(FINAL,a)
 dx=calc(read(mem,a+0x14),read(mem,a+0x2C),1);dz=calc(read(mem,a+0x1C),read(mem,a+0x34),1);put(mem,a+0xBC,dx);put(mem,a+0x148,dz)
 if not call(COLLIDE,a):call(FALLBACK,a,0,-1)
 return public(mem,c),calls,obs,ops,csr
class Machine(q.Machine):
 def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
  super().__init__(words,c,fixture(c)if memory is None else memory,entry=entry,arguments=(actor(c),)if arguments is None else arguments,connected=connected);self.observations=[]
 def execute(self,w):
  if w>>26==17 and w>>21&31==20 and w&63==32:
   raw=self.f[w>>11&31];self.fp_operations.append((32,raw,0,self.fcsr));value=((raw^0x80000000)-0x80000000);assert -32768<=value<=32767;self.f[w>>6&31]=bits(float(value));self.fcsr&=~0x3F000
  else:super().execute(w)
 def record_call(self,t):
  assert t in COUNTS,hex(t);args=tuple(map(u32,self.arguments(COUNTS[t])));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(snapshot(self.memory,self.c))
 def hook(self,t):
  effect(self.memory,self.c,t)
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(result(self.c,t))
def observable(x):return public(x.memory,x.c),x.calls,x.observations,x.fp_operations,x.fcsr
def check(words,c):
 x=Machine(words,c).run();want=reference(x.initial,c);assert observable(x)==want,dict(case=str(c),parts=[a==b for a,b in zip(observable(x),want)],calls=x.calls,want_calls=want[1],FP=x.fp_operations,want_FP=want[3]);assert all(x.r[i]==x.before[i]for i in (*range(16,24),28,29,30,31))and x.f[20:]==x.before_f[20:];return x
def streams():
 result=[list(struct.unpack('>106I',(O/'original-function.bin').read_bytes()))]
 for f in ('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):result.append(m.bound_blob(*m.payload(O/f,m.FN),m.symbol_table))
 assert all(w==result[0]for w in result);return result
def cases():
 rows=[]
 for i,(triggered,timer,tick,variant)in enumerate(itertools.product((0,1,255),(0,1,4,5,60,61,99,100,127,128,254,255),(0,1,4,255),(0,2,3,255))):
  rows.append(Case(triggered=triggered,timer=timer,tick=tick,variant=variant,mode=(0,4,255)[i%3],stunned=(0,1,255)[i//3%3],collision=(0,1,0xFFFFFFFF)[i//9%3],facing=(0,0x3FFF,0x4000,0xBFFF,0xC000,0xFFFF)[i%6],mutation=i%2,alias=i//2%2,phase=(i%2)*8,rm=i%4))
 rows.extend(Case(pattern=p,rm=rm,stunned=1,mode=4)for p,rm in itertools.product(range(4),range(4)))
 rows.extend(Case(triggered=0,timer=61,mode=4,mutation=1,alias=a,rm=rm)for a,rm in itertools.product((0,1),range(4)))
 return rows
def main():
 target_packet.prepare()
 programs=streams();rows=cases();seen=set()
 for c in rows:
  xs=[check(w,c)for w in programs];assert all(q.state(x)==q.state(xs[0])for x in xs[1:]);seen.update(xs[0].visits)
 prefixes=0
 for c in (Case(),Case(triggered=0,timer=61,mutation=1),Case(mode=4,timer=0,tick=0),Case(variant=2,stunned=1),Case(alias=1,variant=3,mode=4)):
  full=Machine(programs[0],c).run()
  for cut in range(full.all_accesses):
   xs=[]
   for words in programs:
    x=Machine(words,c);x.cut=cut
    try:x.run();raise AssertionError('missing cut')
    except q.AccessBoundary:xs.append(x)
   assert all(q.state(x)==q.state(xs[0])for x in xs[1:]);prefixes+=1
 controls=[]
 for label,i,w,c in [('timer-limit',12,0x28410063,Case(timer=99)),('timer-wrap',18,0x310201FF,Case(timer=1,tick=255)),('emitter-threshold',39,0x2981003E,Case(triggered=0,timer=61)),('signed-angle',79,0x000B6402,Case(facing=0x4000)),('delta-output',93,0xE60400C0,Case()),('fallback-sentinel',100,0x24060000,Case())]:
  bad=programs[0][:];assert bad[i]!=w;bad[i]=w
  try:check(bad,c);raise RuntimeError('ineffective '+label)
  except AssertionError as e:assert not any(s in str(e).lower()for s in ('opcode','unmapped','unknown')),str(e)
  controls.append(label)
 missing=sorted(set(range(ENTRY,ENTRY+424,4))-seen)
 receipt=dict(cases_per_stream=len(rows),streams=4,executions=len(rows)*4,executed_words=106-len(missing),unreachable_words=[hex(x)for x in missing],fault_prefix_quads=prefixes,full_physical_states_and_traces_equal=True,independent_memory_calls_observations_FP_FCSR_equal=True,all_four_rounding_modes=True,physical_pool_heading_alias=True,opaque_seven_providers=True,unrecovered_MOVE_and_FALLBACK_not_qualified=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True);return receipt
if __name__=='__main__':main()
