from tools.experiments import game_triple_transform_constructor_151669a0_packet as target_packet
"""Independent three-transform contract, bounded providers and literal state cuts."""
from dataclasses import dataclass,replace
from collections import Counter
import itertools,json,math,struct
from tools.experiments import game_triple_transform_constructor_151669a0_compile as m
from tools.tests import game_axis_quad_vertices_150db2d8_guest as q
O=m.O;R=m.R;ENTRY=0x151669A0;STACK=q.STACK;NODE=0x80000;ORIGIN=0x800DD470
ALLOC,RNG,SCALED,UNIT,PUBLISH=(m.symbol_table[n]for n in ('func_15167A68','func_150ADA20','func_15043D90','func_15043E68','func_1517E05C'))
COUNTS={ALLOC:6,RNG:0,SCALED:10,UNIT:7,PUBLISH:3}
put,read,u32=q.put,q.read,q.u32
signed=lambda n:((n&0xFFFFFFFF)^0x80000000)-0x80000000
bits=q.fp.bits;floating=q.fp.floating
@dataclass(frozen=True)
class Case:
 x:int=17
 y:int=0xFFFFFFA5
 z:int=255
 scale:int=0x3F000000
 selector:int=0x123400FF
 category:int=0x89ABCDEF
 success:int=1
 pattern:int=0
 mutation:int=0
 private:int=0
 alias:int=0
 phase:int=0
 seed:int=0
 rm:int=0
def args(c):return tuple(map(u32,(c.x,c.y,c.z,c.scale,c.selector,c.category)))
def node(c,home=None):return (STACK+c.phase if home is None else home)+0x20 if c.alias else NODE
def public(mem,c):return{a:b for a,b in mem.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
def resource(mem,c,home=None):return bytes(mem[node(c,home)+i]for i in range(0xE0))
def fixture(c):
 mem={}
 for p,n in ((STACK+c.phase-2048,2560),(NODE-16,0x100),(ORIGIN-4,20)):
  for i in range(n):mem.setdefault(p+i,(i*29+c.seed*11+90)&255)
 assert NODE not in range(STACK+c.phase-2048,STACK+c.phase+512)
 return mem
def cvt(word,rm=0):
 value=signed(word);nearest=bits(float(value));rounded=floating(nearest)
 if rounded!=value:
  if rm==1 and abs(rounded)>abs(value):nearest=nearest-1
  elif rm==2 and rounded<value:nearest=nearest-1 if nearest&0x80000000 else nearest+1
  elif rm==3 and rounded>value:nearest=nearest+1 if nearest&0x80000000 else nearest-1
  return nearest,0x1004
 return nearest,0
def compare(a,b):
 snan=lambda x:(x&0x7F800000)==0x7F800000 and x&0x7FFFFF and not x&0x400000
 return floating(a)==floating(b),0x10040 if snan(a)or snan(b)else 0
def random(c,number):
 patterns=((0,0,0,0),(127,63,63,63),(0xFFFFFFFF,0x80000000,0x7FFFFFFF,0xDEADBEEF),(c.seed,c.seed*3+1,c.seed*5+2,c.seed*7+3))
 return u32(patterns[c.pattern][number-1])
def effect(mem,c,target,a,number,home):
 out=node(c,home)
 if c.private==1:
  for i in range(3):put(mem,home+4*i,u32((number+1)*(i+3)*0x12345))
 elif c.private==2:put(mem,home+16,0x11223344);put(mem,home+20,0x55667788)
 if target==ALLOC:return out if c.success else 0
 if target==RNG:
  if c.mutation:put(mem,out+0xD8,0x40000000);mem[out+0xD0]^=0xA5
  return random(c,number)
 if target in (SCALED,UNIT):
  h=2166136261
  for v in (list(COUNTS).index(target),*a[1:]):h=u32((h^v)*16777619)
  for i in range(16):put(mem,a[0]+4*i,h^u32(i*0x1020304))
  if c.mutation:put(mem,out+0xD8,0xBF800000)
  return 0xABCD1234
 if target==PUBLISH:
  for i,v in enumerate(a):put(mem,ORIGIN+4*i,v)
  return 0xABCD1234
 raise AssertionError(hex(target))
def reference(initial,c,home=None,arguments=None,initial_fcsr=None):
 home=STACK+c.phase if home is None else home;mem=dict(initial);a=args(c)if arguments is None else arguments
 for i,v in enumerate(a[:3]):put(mem,home+4*i,v)
 scale=a[3];calls=[];observations=[];ops=[];numbers=Counter();csr=c.rm if initial_fcsr is None else initial_fcsr
 def call(t,*v):
  v=tuple(map(u32,v));calls.append((t,v));observations.append(resource(mem,c,home));numbers[t]+=1
  return effect(mem,c,t,v,numbers[t],home)
 def convert(v):
  nonlocal csr
  result,flags=cvt(v,csr&3);ops.append(('cvt',u32(v),result,csr));csr=(csr&~0x3F000)|flags;return result
 out=call(ALLOC,13,a[5],0xE0,1,a[4]&255,1)
 if out:
  mem[out+0xD0]=10
  for i in range(3):put(mem,out+0xD2+2*i,read(mem,home+4*i)&65535,2)
  put(mem,out+0xD8,scale);angle=call(RNG)&127
  xyz=[convert(read(mem,home+4*i))for i in range(3)]
  for i in range(3):
   equal,flags=compare(scale,0x3F800000);ops.append(('eq',scale,0x3F800000,csr));csr=(csr&~0x3F000)|flags
   degrees=convert(angle)
   if equal:call(UNIT,out+0x10+64*i,0,degrees,0,*xyz)
   else:call(SCALED,out+0x10+64*i,0,degrees,0,scale,scale,scale,*xyz)
   angle+=((call(RNG)&63)+90)
  call(PUBLISH,*(read(mem,home+4*i)for i in range(3)))
 return public(mem,c),resource(mem,c,home),calls,observations,ops,csr
class Machine(q.FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
  self.c=c;self.home=STACK+c.phase
  super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=args(c)if arguments is None else arguments,s={},connected=connected)
  self.initial=dict(self.memory);self.fcsr=c.rm;self.fp_operations=[];self.observations=[];self.numbers=Counter();self.before_f=self.f[:]
 def execute(self,w):
  if w>>26==17 and w>>21&31==20 and w&63==32:
   fs,fd=w>>11&31,w>>6&31;value=self.f[fs];result,flags=cvt(value,self.fcsr&3);self.fp_operations.append(('cvt',value,result,self.fcsr));self.f[fd]=result;self.fcsr=(self.fcsr&~0x3F000)|flags
  elif w>>26==17 and w>>21&31==16 and w&63==50:
   a,b=self.f[w>>11&31],self.f[w>>16&31];equal,flags=compare(a,b);self.fp_operations.append(('eq',a,b,self.fcsr));self.condition=equal;self.fcsr=(self.fcsr&~0x3F000)|flags
  else:super().execute(w)
 def record_call(self,t):
  assert t in COUNTS,hex(t)
  a=tuple(map(u32,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(resource(self.memory,self.c,self.home));self.numbers[t]+=1
 def hook(self,t):
  value=effect(self.memory,self.c,t,self.calls[-1][1],self.numbers[t],self.home)
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(value)
def observable(x):return public(x.memory,x.c),resource(x.memory,x.c,x.home),x.calls,x.observations,x.fp_operations,x.fcsr
def check(words,c):
 x=Machine(words,c).run();want=reference(x.initial,c)
 assert observable(x)==want,dict(case=str(c),parts=[a==b for a,b in zip(observable(x),want)],calls=x.calls,want_calls=want[2],fp=x.fp_operations,want_fp=want[4])
 assert all(x.r[i]==x.before[i]for i in (*range(16,24),28,29,30,31))and x.f[20:]==x.before_f[20:]
 return x
def streams():
 rows=[list(struct.unpack('>108I',(O/'original-function.bin').read_bytes()))]
 for name in ('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):rows.append(m.bound_blob(*m.payload(O/name,m.FN),m.symbol_table))
 assert all(row==rows[0]for row in rows);return rows
def cases():
 scales=(0,0x80000000,0x3F800000,0x3F000000,0xBF800000,0x7F7FFFFF,0x7F800000,0xFF800000,0x7FC12345,0x7FA00001)
 rows=[Case(success=success,scale=scale,pattern=pattern,mutation=mutation,private=private,phase=8*(i%2),rm=i%4)for i,(success,scale,pattern,mutation,private)in enumerate(itertools.product((0,1),scales,range(4),(0,1),range(3)))]
 rows.extend(Case(selector=0xABCD0000|v,scale=(0x3F800000,0x3E99999A)[v%2],seed=v,pattern=3)for v in range(256))
 rows.extend(Case(x=x,y=u32(-signed(x)),z=u32(x+17),rm=rm,scale=scale,seed=x&127)for x,rm,scale in itertools.product((0,0x7FFFFFFF,0x80000000,0xFFFFFFFE,16777217,0xFEFFFFFF),range(4),(0x3F800000,0x3F000000)))
 rows.extend(Case(alias=1,private=p,mutation=mut,scale=scale,phase=8)for p,mut,scale in itertools.product(range(3),(0,1),(0x3F800000,0x3F000000)))
 rows.extend(Case(seed=i,pattern=3,scale=0x3F800000)for i in range(128))
 return rows
def main():
 target_packet.prepare()
 for value,expected in [(16777217,(0x4B800000,0x4B800000,0x4B800001,0x4B800000)),(0xFEFFFFFF,(0xCB800000,0xCB800000,0xCB800000,0xCB800001)),(0x7FFFFFFF,(0x4F000000,0x4EFFFFFF,0x4F000000,0x4EFFFFFF))]:
  for rm,result in enumerate(expected):assert cvt(value,rm)==(result,0x1004)
 for rm in range(4):assert cvt(0x80000000,rm)==(0xCF000000,0)
 programs=streams();rows=cases();seen=set()
 for c in rows:
  xs=[check(w,c)for w in programs];assert all(q.state(x)==q.state(xs[0])for x in xs[1:]);seen.update(xs[0].visits)
 prefixes=0
 for c in (Case(success=0),Case(),Case(scale=0x3F800000),Case(private=1,mutation=1),Case(alias=1,private=2,phase=8)):
  full=Machine(programs[0],c).run()
  for cut in range(full.all_accesses):
   xs=[]
   for w in programs:
    x=Machine(w,c);x.cut=cut
    try:x.run();raise AssertionError('missing cut')
    except q.AccessBoundary:xs.append(x)
   assert all(q.state(x)==q.state(xs[0])for x in xs[1:]);prefixes+=1
 controls=[]
 for label,old,new,c in [('wrong-kind',0x2404000D,0x2404000C,Case()),('wrong-size',0x240600E0,0x240600D0,Case()),('wrong-countdown',0x2418000A,0x24180009,Case()),('wrong-coordinate-offset',0xA45900D2,0xA45900D4,Case()),('wrong-initial-angle-mask',0x3050007F,0x3050003F,Case(pattern=1)),('wrong-loop-step',0x2610005A,0x26100059,Case(pattern=1))]:
  bad=programs[0][:];assert bad.count(old)==1;bad[bad.index(old)]=new
  try:check(bad,c);raise RuntimeError('ineffective '+label)
  except AssertionError as e:assert not any(v in str(e).lower()for v in ('unmapped','opcode','unknown'))
  controls.append(label)
 missing=set(range(ENTRY,ENTRY+432,4))-seen
 assert missing=={0x15166AC0}
 # The scaled arm unconditionally branches from AB8 to AEC (ABC is its
 # delay slot). The unit-scale likely branch targets AC4 after its A84 delay.
 # Both possible incoming edges skip the duplicate MTC1 at AC0.
 assert programs[0][(0x15166AB8-ENTRY)//4]==0x1000000C
 assert programs[0][(0x15166A80-ENTRY)//4]==0x45030010
 report=dict(cases_per_stream=len(rows),executions=len(rows)*4,streams=4,executed_words=108-len(missing),unexecuted_words=[hex(a)for a in sorted(missing)],fault_prefix_quads=prefixes,all_streams_literal_register_FPR_memory_and_access_states_equal=True,independent_memory_calls_and_conversion_contract=True,all256_selector_bytes=True,all_four_integer_conversion_rounding_modes=True,nonfinite_scale_branch_payloads=True,exception_disabled_FP_model_not_hardware=True,provider_mutations_and_incoming_homes=True,aliased_resource_bytes_explicitly_observed=True,opaque_matrix_and_RNG_providers=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 report['single_unreachable_duplicate_MTC1_has_no_incoming_CFG_edge']=True
 (O/'replay-guest.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True);return report
if __name__=='__main__':main()
