from tools.experiments import game_actor_movement_reset_150235dc_packet as target_packet
"""Independent actor reset contract, original lookup/reset children and cuts."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_actor_movement_reset_150235dc_compile as m
from tools.tests import game_axis_quad_vertices_150db2d8_guest as q
O=m.O;R=m.R;ENTRY=0x150235DC;POOL=0x800CC2D0;STRIDE=0x32C;GATE=0x800C35AA;INDEX=0x800C3E78;SENTINEL=0x80096A1C;CONTEXT=0x800D154C;ROWS=0x800D2460;MOD=0x30000;ALT=0x31000;OTHER=0x40000;STACK=q.STACK
LOOKUP,WATER,FINAL=0x15083E90,0x1508F060,0x1507F640;COUNTS={LOOKUP:1,WATER:0,FINAL:0};bits,floating,put,read,u32=q.bits,q.floating,q.put,q.read,q.u32
@dataclass(frozen=True)
class Case:
 gate:int=0
 success:int=1
 index:int=0
 pattern:int=0
 flag:int=0
 mutation:int=0
 alias:int=0
 rm:int=0
 phase:int=0
 seed:int=0
 connected:int=0
 private:int=0
def actor(c):return POOL+c.index*STRIDE
def modifier(c):return (MOD,actor(c)+0x18,POOL+0x25C)[c.alias]
def values(c):
 # sentinel, water height, current Y, restored Y, signed height threshold.
 return ((bits(-1.),bits(100.),bits(20.),bits(12.25),60),(bits(100.),bits(100.),bits(20.),bits(-5.),-20),(bits(-1.),bits(100.),bits(100.),bits(0.),50),(bits(-1.),bits(100.),bits(101.),bits(4.),50),(bits(-1.),bits(100.),bits(20.),bits(12.25),50),(bits(-1.),bits(100.),bits(20.),bits(12.25),49),(bits(-1.),0x7FC00000,bits(20.),bits(6.25),32767),(bits(-1.),bits(100.),0x7FC00000,bits(-6.25),-32768))[c.pattern]
@lru_cache(maxsize=1)
def rom():return(R/'conker/conker.us.bin').read_bytes()
def fixture(c):
 mem={}
 for p,n in ((POOL,26*STRIDE),(MOD,0x1AC),(ALT,0x1AC),(OTHER,STRIDE),(GATE,1),(INDEX,1),(SENTINEL,4),(CONTEXT,4),(ROWS,0x64),(STACK+c.phase-2048,2560)):
  for i in range(n):mem.setdefault(p+i,(i*29+c.seed*11+90)&255)
 for i in range(26):put(mem,POOL+i*STRIDE,0);mem[POOL+i*STRIDE+0x3B]=2
 a=actor(c);sentinel,water,y,base,height=values(c);put(mem,a,1 if c.success else 0);mem[a+0x3B]=1;mem[GATE]=c.gate;mem[INDEX]=0xFE;put(mem,SENTINEL,sentinel);put(mem,CONTEXT,OTHER)
 for off,v,n in ((0x118,water,4),(0x18,y,4),(0x180,base,4),(0x1A6,height,2),(0x31C,modifier(c),4),(0x25C,0xA55AFFFF,4)):put(mem,a+off,v,n)
 mem[modifier(c)+0x20]=c.flag;return mem
def public(mem,c):return{a:v for a,v in mem.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
FIELDS=((0x3C,4),(0x54,4),(0xCC,2),(0xD0,1),(0x118,4),(0x18,4),(0x1A6,2),(0xAD,1),(0x20,4),(0x24,4),(0xB2,2),(0x180,4),(0x1CC,4),(0x28,4),(0x81,1),(0x83,1),(0x89,1),(0x8A,1),(0x104,1),(0x31C,4),(0x287,1),(0x276,1),(0x282,2),(0x278,2),(0x286,1),(0x285,1),(0x284,1))
def snapshot(mem,c):
 a=actor(c);return tuple(read(mem,a+off,n)for off,n in FIELDS)+(read(mem,CONTEXT),mem[INDEX],read(mem,POOL+0x25C))
def effect(mem,c,t):
 a=actor(c)
 if t==WATER:
  for off in (13,29,45,61,77,93):mem[ROWS+off]=0
  put(mem,ROWS+0x60,0)
 if not c.mutation:return
 if t==LOOKUP:mem[GATE]=255
 elif t==WATER:put(mem,a+0x18,bits(99.25));put(mem,a+0x180,bits(-3.5))
 elif t==FINAL:
  put(mem,CONTEXT,OTHER);put(mem,a+0x31C,ALT);mem[a+0x83]=99;mem[a+0x287]=255;put(mem,a+0x18,bits(-123.))
def reference(initial,c):
 mem=dict(initial);a=actor(c);calls=[];obs=[];ops=[];csr=c.rm
 def call(t,*args):
  nonlocal csr
  calls.append((t,tuple(map(u32,args))));obs.append(snapshot(mem,c));effect(mem,c,t)
  if c.mutation and t==WATER:csr=(c.rm+1)&3
  return a if t==LOOKUP and c.success else 0 if t==LOOKUP else 0xABCD1234
 def calc(x,y,fn):
  nonlocal csr
  ops.append((fn,x,y,csr));v,flags=q.arithmetic(x,y,fn,csr&3);csr=(csr&~0x3F000)|flags;return v
 def cmp(x,y,fn):
  ops.append((fn,x,y,csr));return floating(x)==floating(y)if fn==50 else floating(x)<floating(y)
 put(mem,POOL+0x25C,read(mem,POOL+0x25C)&~0x200)
 if not mem[GATE]and call(LOOKUP,1):
  mem[INDEX]=c.index;mod=read(mem,a+0x31C);put(mem,a+0x3C,0)
  if mod:put(mem,mod,0)
  put(mem,a+0x54,0);put(mem,a+0xCC,0,2);mem[a+0xD0]=0
  water=read(mem,a+0x118)
  if not cmp(read(mem,SENTINEL),water,50)and cmp(read(mem,a+0x18),water,60):
   threshold=calc(water,bits(50.),1);signed=q.half(read(mem,a+0x1A6,2));ops.append((32,u32(signed),0,csr));csr&=~0x3F000;height=bits(float(signed));mem[a+0xAD]=1;put(mem,a+0x20,0);put(mem,a+0x24,0)
   if cmp(threshold,height,60)or mem[read(mem,a+0x31C)+0x20]&1:put(mem,a+0xB2,0,2);call(WATER)
  else:
   base=read(mem,a+0x180);mem[a+0xAD]=0;put(mem,a+0xB2,0,2);put(mem,a+0x20,bits(-4.));put(mem,a+0x18,base);put(mem,a+0x1CC,base);put(mem,a+0x24,bits(5.))
  delta=calc(read(mem,a+0x18),read(mem,a+0x180),1)
  for off in (0x81,0x83,0x89,0x8A,0x104):mem[a+off]=0
  put(mem,a+0x28,delta);put(mem,CONTEXT,a);call(FINAL);mem[read(mem,a+0x31C)+0x23]=0
  mem[a+0x287]=0
  for off,n in ((0x276,1),(0x282,2),(0x278,2),(0x286,1),(0x285,1),(0x284,1)):put(mem,a+off,0,n)
 return public(mem,c),calls,obs,ops,csr
class Machine(q.Machine):
 def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
  code=dict(connected or{})
  for bit,where,at,n in ((1,LOOKUP,0xB1340,72),(2,WATER,0xBC510,17)):
   if c.connected&bit:code.update(zip(range(where,where+4*n,4),struct.unpack_from('>'+str(n)+'I',rom(),at)))
  self.c=c;self.home=STACK+c.phase
  q.FactoryOracle.__init__(self,words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(OTHER,)if arguments is None else arguments,s={},connected=code)
  self.initial=dict(self.memory);self.fcsr=c.rm;self.before_f=self.f[:];self.fp_operations=[];self.observations=[]
 def execute(self,w):
  if w>>26==17 and w>>21&31==20 and w&63==32:
   raw=self.f[w>>11&31];self.fp_operations.append((32,raw,0,self.fcsr));v=(raw^0x80000000)-0x80000000;assert -32768<=v<=32767;self.f[w>>6&31]=bits(float(v));self.fcsr&=~0x3F000
  elif w>>26==17 and w>>21&31==16 and w&63 in (50,60):
   x,y=self.f[w>>11&31],self.f[w>>16&31];fn=w&63;self.fp_operations.append((fn,x,y,self.fcsr));self.condition=floating(x)==floating(y)if fn==50 else floating(x)<floating(y)
  else:super().execute(w)
 def record_call(self,t):
  assert t in COUNTS,hex(t);args=tuple(map(u32,self.arguments(COUNTS[t])));self.calls.append((t,args));self.events.append(('CALL',t,args));self.observations.append(snapshot(self.memory,self.c))
 def hook(self,t):
  effect(self.memory,self.c,t)
  if self.c.mutation and t==WATER:self.fcsr=(self.c.rm+1)&3
  if self.c.private and t==LOOKUP:self.put(self.home,OTHER+16,4)
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=actor(self.c)if t==LOOKUP and self.c.success else 0 if t==LOOKUP else 0xABCD1234
def observable(x):return public(x.memory,x.c),x.calls,x.observations,x.fp_operations,x.fcsr
def check(words,c):
 x=Machine(words,c).run();want=reference(x.initial,c);assert observable(x)==want,dict(case=str(c),parts=[a==b for a,b in zip(observable(x),want)],calls=x.calls,want_calls=want[1],FP=x.fp_operations,want_FP=want[3]);assert all(x.r[i]==x.before[i]for i in (*range(16,24),28,29,30,31))and x.f[20:]==x.before_f[20:];return x
def streams():
 result=[list(struct.unpack('>108I',(O/'original-function.bin').read_bytes()))]
 for f in ('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):result.append(m.bound_blob(*m.payload(O/f,m.FN),m.symbol_table))
 assert result[0]==result[2]==result[3]and sum(a!=b for a,b in zip(result[0],result[1]))==4;return result
def cases():
 rows=[]
 for i,(gate,success,index,pattern,flag,mutation)in enumerate(itertools.product((0,255),(0,1),(0,25),range(8),(0,1),(0,1))):rows.append(Case(gate=gate,success=success,index=index,pattern=pattern,flag=flag,mutation=mutation,alias=i%3,rm=i%4,phase=(i%2)*8,private=i//2%2))
 rows.extend(Case(index=i,pattern=p,connected=3,rm=i%4)for i,p in itertools.product(range(26),(0,4)))
 rows.extend(Case(success=0,connected=3,rm=rm)for rm in range(4))
 return rows
def main():
 target_packet.prepare()
 programs=streams();rows=cases();seen=set()
 for c in rows:
  xs=[check(w,c)for w in programs];assert q.state(xs[0])==q.state(xs[2])==q.state(xs[3]);assert xs[0].trace==xs[1].trace;seen.update(xs[0].visits)
 prefixes=0
 for c in (Case(gate=1),Case(success=0),Case(),Case(pattern=1,mutation=1),Case(alias=1,pattern=4),Case(index=25,connected=3)):
  full=Machine(programs[0],c).run()
  for cut in range(full.all_accesses):
   xs=[]
   for w in (programs[0],programs[2],programs[3]):
    x=Machine(w,c);x.cut=cut
    try:x.run();raise AssertionError('missing cut')
    except q.AccessBoundary:xs.append(x)
   assert q.state(xs[0])==q.state(xs[1])==q.state(xs[2]);prefixes+=1
 controls=[]
 for label,i,w,c in [('wrong-first-mask',6,0x2401FEFF,Case()),('wrong-lookup-id',14,0x24040002,Case()),('wrong-water-bias',48,0x3C014244,Case()),('wrong-context',90,0xAC20154C,Case()),('wrong-modifier-byte',95,0xA1C00022,Case()),('wrong-final-byte',101,0xA0620283,Case(mutation=1))]:
  bad=programs[0][:];assert bad[i]!=w;bad[i]=w
  try:check(bad,c);raise RuntimeError('ineffective '+label)
  except AssertionError as e:assert not any(s in str(e).lower()for s in ('opcode','unmapped','unknown')),str(e)
  controls.append(label)
 missing=sorted(set(range(ENTRY,ENTRY+432,4))-seen);receipt=dict(cases_per_stream=len(rows),executions=len(rows)*4,streams=4,executed_words=108-len(missing),unreachable_words=[hex(x)for x in missing],fault_prefix_triples=prefixes,raw_public_memory_calls_FP_and_access_traces_equal=True,normalized_complete_physical_states_equal=True,raw_scratch_live_out_and_private_register_parity_not_claimed=True,connected_lookup_words=72,connected_water_reset_words=17,connected_cases=56,final379word_provider_opaque_and_unrecovered=True,comparison_exception_flags_and_hardware_not_claimed=True,modeled_arithmetic_rounding_modes=4,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt),flush=True);return receipt
if __name__=='__main__':main()
