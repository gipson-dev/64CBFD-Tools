from tools.experiments import game_triple_transform_emitter_15166b50_packet as target_packet
"""Independent countdown/packet contract, opaque providers and exact guest cuts."""
from dataclasses import dataclass,replace
from collections import Counter
import itertools,json,struct
from tools.experiments import game_triple_transform_emitter_15166b50_compile as m
from tools.tests import game_axis_quad_vertices_150db2d8_guest as q
O=m.O;R=m.R;ENTRY=0x15166B50;STACK=q.STACK;NODE=0x80000;CHILD=0xA0000;MARK=0xB1000
MATRIX,POINT,RNG,EMIT,FREE=(m.symbol_table[n]for n in('guMtxL2F','func_150A7960','func_150ADA20','func_15167D84','func_1516972C'))
GLOBAL=m.symbol_table['D_8008CA4C'];COUNTS={MATRIX:2,POINT:7,RNG:0,EMIT:6,FREE:1}
put,read,u32=q.put,q.read,q.u32;bits,floating=q.fp.bits,q.fp.floating
UNKNOWN=(0x1C,0x1D,0x1E,0x30,0x31,0x32,0x33,0x36,0x37)
@dataclass(frozen=True)
class Case:
 countdown:int=6
 scale:int=0x3E800000
 selector:int=255
 category:int=128
 pattern:int=0
 failures:int=0
 mutation:int=0
 alias:int=0
 phase:int=0
 seed:int=0
 rm:int=0
def node(c):return GLOBAL-(0xD0 if c.alias==1 else 0xD8)if c.alias else NODE
def data(mem,p,n):return bytes(mem[p+i]for i in range(n))
def public(mem,c):return{a:b for a,b in mem.items()if not STACK+c.phase-2048<=a<STACK+c.phase+512}
def fixture(c):
 mem={}
 for p,n in((STACK+c.phase-2048,2560),(node(c)-16,0x100),(GLOBAL,4),(CHILD,0x180),(MARK,16)):
  for i in range(n):mem.setdefault(p+i,(i*29+c.seed*11+90)&255)
 out=node(c);mem[out+0xD0]=c.countdown;mem[out+0xC]=c.selector;mem[out+1]=c.category
 put(mem,out+0xD8,c.scale);put(mem,GLOBAL,0xB0000)
 # Alias cases intentionally let the public global overwrite the input bytes.
 return mem
def vector(c,number):
 patterns=((bits(17.75),bits(-91.5),bits(255.25)),(bits(-32768.75),bits(32767.75),bits(65536.5)),(0x7F800000,0x7FC12345,0xCF000000),(0x4F000000,0xCF000001,0x80000000))
 values=patterns[c.pattern]
 return tuple(u32(v+(number-1)*0x1000)if c.pattern==0 else v for v in values)
def random(c,number):return(0,127,0xFFFFFFFF,0x80000000)[(number+c.seed)%4]
def effect(mem,c,target,a,number,home):
 frame=home-256;out=node(c)
 if target==MATRIX:
  # Contract provider, not an implementation of fixed-point matrix conversion.
  h=2166136261
  for b in data(mem,a[1],64):h=u32((h^b)*16777619)
  for i in range(16):put(mem,a[0]+4*i,bits(float((h+i*7)%513-256)/16))
 elif target==POINT:
  for p,v in zip(a[4:],vector(c,number)):put(mem,p,v)
 elif target==RNG:
  if c.mutation:
   for i in range(3):put(mem,frame+0xBC-4*i,bits(float(100*number+i)+.75))
  return random(c,number)
 elif target==EMIT:
  packet=a[0];child=CHILD+(number-1)*0x80
  if not c.failures>>(number-1)&1:
   for i,b in enumerate(data(mem,packet,56)):mem[child+0x10+i]=b
   mem[child+0x48]=255
  if c.mutation:
   put(mem,packet+4,0x12345678+number);mem[packet+0x2C]=number
   for i in UNKNOWN:mem[packet+i]=(number*17+i)&255
   mem[out+0xC]=(mem[out+0xC]+1)&255;mem[out+1]^=0x81;put(mem,out+0xD8,bits(7.0));put(mem,out+8,0xDEADBEEF)
  return 0 if c.failures>>(number-1)&1 else child
 elif target==FREE:put(mem,MARK,a[0]);put(mem,out+8,0xDEADBEEF);return 0xCAFEBABE
 else:raise AssertionError(hex(target))
 return 0xABCDEF12
def reference(initial,c,home=None,initial_fcsr=None):
 home=STACK+c.phase if home is None else home;frame=home-256;mem=dict(initial);out=node(c);packet=frame+0x70
 calls=[];observations=[];ops=[];numbers=Counter();csr=c.rm if initial_fcsr is None else initial_fcsr
 def calc(fn,a,b=0):
  nonlocal csr
  ops.append((fn,a,b,csr));v,flags=q.trunc(a)if fn==13 else q.arithmetic(a,b,fn,csr&3);csr=(csr&~0x3F000)|flags;return v
 def call(t,*args):
  a=tuple(map(u32,args));calls.append((t,a));numbers[t]+=1
  if t==MATRIX:observations.append(('matrix',data(mem,a[1],64)))
  if t==POINT:observations.append(('transform',data(mem,a[0],64)))
  if t==EMIT:observations.append(('packet',data(mem,a[0],56)))
  return effect(mem,c,t,a,numbers[t],home)
 count=(mem[out+0xD0]-1)&255;mem[out+0xD0]=count
 if count==5:
  put(mem,packet,read(mem,GLOBAL));put(mem,packet+4,0);put(mem,packet+8,4)
  for off in(0xC,0x16,0x18,0x1A,0x20,0x22):put(mem,packet+off,0,2)
  mem[packet+0x1F]=5
  width=calc(13,calc(2,read(mem,out+0xD8),bits(4000.0)));put(mem,packet+0x24,width&65535,2)
  height=calc(13,calc(2,read(mem,out+0xD8),bits(4000.0)));put(mem,packet+0x26,height&65535,2)
  put(mem,packet+0x28,512,2);mem[packet+0x2A]=mem[packet+0x2B]=0
  for i in range(0x2C,0x30):mem[packet+i]=255
  put(mem,packet+0x34,0,2)
  for number in range(1,4):
   call(MATRIX,frame+0xC0,out+0x10+64*(number-1))
   call(POINT,frame+0xC0,bits(-400.),bits(10.),0,frame+0xBC,frame+0xB8,frame+0xB4)
   rng=call(RNG);xyz=[calc(13,read(mem,frame+0xBC-4*i))for i in range(3)]
   put(mem,packet+0xE,(rng&127)+85,2)
   for i,v in enumerate(xyz):put(mem,packet+0x10+2*i,v&65535,2)
   call(EMIT,packet,0,0,0xFFFFFFFF,mem[out+0xC],mem[out+1])
 elif count==0:call(FREE,out)
 return public(mem,c),calls,observations,ops,csr
class Machine(q.FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None):
  self.c=c;self.home=STACK+c.phase
  super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(node(c),)if arguments is None else arguments,s={},connected=connected)
  self.initial=dict(self.memory);self.fcsr=c.rm;self.fp_operations=[];self.observations=[];self.numbers=Counter();self.before_f=self.f[:]
 def execute(self,w):
  if w>>26==17 and w>>21&31==16 and w&63 in(2,13):
   fs,ft,fd,fn=w>>11&31,w>>16&31,w>>6&31,w&63;a=self.f[fs];b=self.f[ft]if fn!=13 else 0
   self.fp_operations.append((fn,a,b,self.fcsr));value,flags=q.trunc(a)if fn==13 else q.arithmetic(a,b,fn,self.fcsr&3);self.f[fd]=value;self.fcsr=(self.fcsr&~0x3F000)|flags
  else:super().execute(w)
 def record_call(self,t):
  assert t in COUNTS,hex(t);a=tuple(map(u32,self.arguments(COUNTS[t])));self.calls.append((t,a));self.events.append(('CALL',t,a));self.numbers[t]+=1
  if t==MATRIX:self.observations.append(('matrix',data(self.memory,a[1],64)))
  if t==POINT:self.observations.append(('transform',data(self.memory,a[0],64)))
  if t==EMIT:self.observations.append(('packet',data(self.memory,a[0],56)))
 def hook(self,t):
  value=effect(self.memory,self.c,t,self.calls[-1][1],self.numbers[t],self.home)
  for i in range(4):self.put(self.r[29]+4*i,0xB5000000+i,4)
  for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xA5000000+i
  self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=u32(value)
def observable(x):return public(x.memory,x.c),x.calls,x.observations,x.fp_operations,x.fcsr
def check(words,c):
 x=Machine(words,c).run();want=reference(x.initial,c)
 assert observable(x)==want,dict(case=str(c),parts=[a==b for a,b in zip(observable(x),want)],calls=x.calls,want_calls=want[1],fp=x.fp_operations,want_fp=want[3])
 assert all(x.r[i]==x.before[i]for i in(*range(16,24),28,29,30,31))and x.f[20:]==x.before_f[20:];return x
def streams():
 rows=[list(struct.unpack('>134I',(O/'original-function.bin').read_bytes()))]
 for name in('qualified-owner.o','replay-proposed-generic.o','replay-proposed-generated.o'):rows.append(m.bound_blob(*m.payload(O/name,m.FN),m.symbol_table))
 from tools.experiments import game_triple_transform_emitter_15166b50_normalization as n
 assert n.derive(rows[1])==rows[0]==rows[2]==rows[3];return rows
def cases():
 rows=[Case(countdown=v,seed=v,phase=8*(v%2))for v in range(256)]
 scales=(0,0x80000000,bits(.25),bits(-2.75),bits(1000000.),0x7F7FFFFF,0x7F800000,0xFF800000,0x7FC12345,0x7FA00001)
 rows.extend(Case(scale=s,pattern=p,failures=f,mutation=mut,phase=8*(i%2),rm=i%4,seed=i%31)for i,(s,p,f,mut)in enumerate(itertools.product(scales,range(4),range(8),(0,1))))
 rows.extend(Case(selector=v,category=255-v,seed=v,mutation=v%2)for v in range(256))
 rows.extend(Case(alias=a,mutation=mut,seed=s,phase=8)for a,mut,s in itertools.product((1,2),(0,1),range(3)))
 return rows
def main():
 target_packet.prepare()
 programs=streams();rows=cases();seen=set()
 for c in rows:
  xs=[check(w,c)for w in programs];assert all(q.state(x)==q.state(xs[0])for x in xs[1:]);seen.update(xs[0].visits)
 prefixes=0;raw_differences=[]
 for c in(Case(),Case(countdown=1),Case(countdown=0),Case(mutation=1,failures=5,phase=8),Case(alias=2)):
  full=Machine(programs[0],c).run()
  for cut in range(full.all_accesses):
   xs=[]
   for w in programs:
    x=Machine(w,c);x.cut=cut
    try:x.run();raise RuntimeError('missing access cut')
    except q.AccessBoundary:xs.append(x)
   assert q.state(xs[0])==q.state(xs[2])==q.state(xs[3])
   if q.state(xs[1])!=q.state(xs[0]):
    a,b=xs[:2];assert(a.memory,a.trace,a.calls,a.fp_operations,a.fcsr,a.hi,a.lo)==(b.memory,b.trace,b.calls,b.fp_operations,b.fcsr,b.hi,b.lo)
    dg=[i for i,(v,w)in enumerate(zip(a.r,b.r))if v!=w];df=[i for i,(v,w)in enumerate(zip(a.f,b.f))if v!=w]
    assert set(dg)<={1,25}and set(df)<={0};assert ENTRY+22*4<=a.current_pc<ENTRY+37*4 and ENTRY+22*4<=b.current_pc<ENTRY+37*4
    raw_differences.append(dict(cut=cut,original_PC=hex(a.current_pc),raw_PC=hex(b.current_pc),GPR=dg,FPR=df))
   prefixes+=1
 controls=[]
 for label,old,new,c in [('wrong-threshold',0x24010005,0x24010004,Case()),('wrong-countdown-byte',0xA20F00D0,0xA20F00D1,Case()),('wrong-axis',0x3C01C3C8,0x3C01C3C7,Case()),('wrong-RNG-mask',0x3048007F,0x3048003F,Case()),('wrong-loop-limit',0x241E00C0,0x241E0080,Case()),('wrong-mode-byte',0x9218000C,0x9218000D,Case())]:
  bad=programs[0][:];assert bad.count(old)==1;bad[bad.index(old)]=new
  try:check(bad,c);raise RuntimeError('ineffective '+label)
  except AssertionError as e:assert not any(v in str(e).lower()for v in('unmapped','opcode','unknown'))
  controls.append(label)
 assert seen==set(range(ENTRY,ENTRY+536,4))
 report=dict(cases_per_stream=len(rows),executions=4*len(rows),streams=4,executed_words=134,fault_prefix_quads=prefixes,normalized_literal_full_fault_states_equal=True,raw_complete_states_equal=True,raw_fault_schedule_differences=raw_differences,raw_fault_memory_trace_equal=True,all256_countdown_and_selector_bytes=True,all8_allocation_outcomes=True,packet_bytes=56,uninitialized_copied_bytes=list(UNKNOWN),provider_mutations_persist=True,nonfinite_conversion_guest_only=True,all_four_rounding_modes=True,exception_disabled_FP_model_not_hardware=True,opaque_matrix_and_point_providers=True,effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-guest.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='raw_fault_schedule_differences'}),flush=True);return report
if __name__=='__main__':main()
