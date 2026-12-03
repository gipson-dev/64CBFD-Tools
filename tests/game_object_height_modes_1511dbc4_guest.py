"""Independent height-mode model and literal original/raw/padded execution."""
import itertools, json, struct
from dataclasses import dataclass, replace
from tools.experiments import game_object_height_modes_1511dbc4_match as p
from tools.tests import game_object_height_modes_1511dbc4_fp32 as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put, read
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary

ENTRY,ALLOCATE,COS=0x1511DBC4,0x10003C40,0x15047C00
OBJ,STATE,OTHER,MARK=0x30000,0x50000,0x60000,0x70000
U=lambda x:x&0xffffffff
SYMS={n:r[1] for _,n,r,_ in symbol_rows((p.B/'conker/build/conker.us.elf').read_bytes()) if n}
INIT,SCALE,TICKS=(SYMS[n] for n in ('D_800A3210','D_800A3214','D_800BE9E4'))
VALUES=(0,0x80000000,0x3f800000,0xbf800000,0x42b30000,0x42b40000,0x42b50000,0x7f7fffff,
        0xff7fffff,0x7f800000,0xff800000,0x7fc12345,0x7f812345,1,0x80000001,0x4b800001)
TIMES=(0,1,-1,3,16777217,0x7fffffff,0x80000000,0xfeffffff)
class Mismatch(AssertionError):pass
class Unmapped(AssertionError):pass
@dataclass(frozen=True)
class Case:
 mode:int=0;fresh:int=0;alias:int=0;value:int=0;rm:int=0;mutation:int=0;phase:int=0;seed:int=0;failure:int=0
 @property
 def ticks(self):return U(TIMES[(self.value+self.alias+self.mode)%len(TIMES)])

def cases():
 for i,args in enumerate(itertools.product(range(4),range(2),range(4),range(16),range(4),range(2))):
  yield Case(*args,phase=(i%2)*8,seed=i%7)

def pointer(c):return (STATE,OBJ+8,OBJ+0x70,TICKS)[c.alias]
def data(m,a,n):return bytes(m[a+i] for i in range(n))
def public(m):return {a:b for a,b in m.items() if not STACK-2048<=a<STACK+2304}
def fixture(c):
 m={STACK+i:(i*17+c.seed*13+0xa5)&255 for i in range(-2048,2304)}
 for base,size in ((OBJ,0xa0),(STATE,32),(OTHER,32),(MARK,32),(TICKS,32)):
  m.update({base+i:(i*29+c.seed*11+0x5a)&255 for i in range(size)})
 for i in range(4):put(m,pointer(c)+4*i,VALUES[(c.value+3*i)%16])
 put(m,INIT,VALUES[(c.value+5)%16]);put(m,SCALE,VALUES[(c.value+2)%16]);put(m,TICKS,c.ticks)
 put(m,OBJ+8,VALUES[c.value]);m[OBJ+0x73]=(0xa0|(c.seed<<2)|c.mode)&255
 put(m,OBJ+0x7c,0 if c.fresh else pointer(c));return m

def provider(memory,c,target,state,env):
 put(memory,MARK,0x13579bdf^target)
 if c.mutation:
  memory[OBJ+0x73]=((memory[OBJ+0x73]^0xa4)&0xfc)|((c.mode+1)&3)
  put(memory,OBJ+8,VALUES[(c.value+7)%16]);put(memory,OBJ+0x7c,OTHER)
  put(memory,TICKS,U(c.ticks^0x80000001));put(memory,INIT,VALUES[(c.value+3)%16])
  if target==COS:put(memory,state,VALUES[(c.value+11)%16])
 env.after(c)
 if target==ALLOCATE:return 0 if c.failure else state
 value=VALUES[(c.value+9)%16]
 if getattr(c,'quiet_cos',False) and value&0x7f800000==0x7f800000 and value&0x7fffff:value|=0x400000
 return value

def reference(initial,c):
 m=dict(initial);env=fp.Env(c.rm);calls=[];observations=[];state=read(m,OBJ+0x7c)
 def service(t,args,s):
  calls.append((t,args));observations.append((env.rm,env.flags));return provider(m,c,t,s,env)
 if not state:
  state=service(ALLOCATE,(16,1,0,0),pointer(c));put(m,OBJ+0x7c,state)
  assert state,'Failure belongs to literal fault tests'
  for off in (0,4,8):put(m,state+off,0)
  put(m,state+12,read(m,INIT))
 mode=m[OBJ+0x73]&3
 if mode==0:put(m,OBJ+8,0)
 elif mode==3:
  put(m,OBJ+8,fp.bits(90.));angle=env.op(read(m,state),read(m,SCALE),2)
  result=service(COS,(angle,),state)
  delta=env.op(result,fp.bits(.5),2);put(m,OBJ+8,env.op(read(m,OBJ+8),delta,0))
  increment=env.op(fp.bits(3.),env.op(read(m,TICKS),0,32),2)
  put(m,state,env.op(read(m,state),increment,0))
 elif mode==2:
  if env.op(0,read(m,OBJ+8),50):put(m,state+4,0);put(m,state+8,0)
  put(m,state+8,env.op(read(m,state+8),read(m,state+12),0))
  put(m,state+4,env.op(read(m,state+4),read(m,state+8),0))
  put(m,OBJ+8,env.op(read(m,OBJ+8),read(m,state+4),0))
  if env.op(fp.bits(90.),read(m,OBJ+8),62):mode=3;put(m,OBJ+8,fp.bits(90.))
 else:
  step=env.op(read(m,TICKS),0,32);height=read(m,OBJ+8)
  if env.op(step,height,60):put(m,OBJ+8,env.op(height,step,1))
  else:put(m,OBJ+8,0);mode=0
 m[OBJ+0x73]&=0xfc;m[OBJ+0x73]|=mode
 return m,calls,observations,env

class Machine(FactoryOracle):
 def __init__(self,words,c,memory=None,entry=ENTRY,connected=None):
  self.c=c;self.env=fp.Env(c.rm);self.fp_observations=[]
  super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,s=SYMS,
                   arguments=(OBJ,),connected=connected)
  self.initial=dict(self.memory);self.initial_regs=self.r[:];self.initial_fprs=self.f[:]
 def get(self,a,n):
  if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('read',hex(a),n))
  return super().get(a,n)
 def put(self,a,v,n):
  if hasattr(self,'memory') and any(a+i not in self.memory for i in range(n)):raise Unmapped(('write',hex(a),n))
  return super().put(a,v,n)
 def execute(self,w):
  op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
  if op==17 and ((fmt==16 and fn in (0,1,2,50,60,62)) or fmt==20 and fn==32):
   a=self.f[fs];b=0 if fmt==20 else self.f[ft]
   result=self.env.op(a,b,fn)
   if fn in (50,60,62):self.condition=bool(result)
   else:self.f[fd]=result
   self.r[0]=0
  else:super().execute(w)
 def record_call(self,target):
  if target==ALLOCATE:args=tuple(U(v) for v in self.arguments(4))
  elif target==COS:args=(self.f[12],)
  else:raise AssertionError(('Unexpected call',hex(target)))
  self.calls.append((target,args));self.events.append(('CALL',target,args));self.fp_observations.append((self.env.rm,self.env.flags))
 def hook(self,target):
  value=provider(self.memory,self.c,target,pointer(self.c),self.env)
  for i in range(4):self.put(self.r[29]+i*4,0xb5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
  self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0x87654321,0x12345678,True
  if target==ALLOCATE:self.r[2]=value
  else:self.f[0]=value

def streams():return [bound_blob(*p.payload(p.O/name,p.FN),SYMS) for name in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
def state(m):return (m.r,m.f,m.memory,m.trace,m.calls,m.hi,m.lo,m.condition,m.env.rm,m.env.flags,m.env.log,m.fp_observations,m.current_pc,m.delay_of,getattr(m,'dispatched_word',None))
def verify(words,c):
 m=Machine(words,c,entry=ENTRY).run();expected,calls,observations,env=reference(m.initial,c)
 if m.calls!=calls or m.fp_observations!=observations:raise Mismatch(('calls/FP service boundary',c,m.calls,calls,m.fp_observations,observations))
 if public(m.memory)!=public(expected):
  diff=[hex(a) for a in public(expected) if m.memory.get(a)!=expected[a]][:20];raise Mismatch(('public bytes',c,diff))
 if (m.env.rm,m.env.flags,m.env.log)!=(env.rm,env.flags,env.log):raise Mismatch(('ordered FP',c,m.env.log,env.log,m.env.flags,env.flags))
 assert m.r[16:24]==m.initial_regs[16:24] and m.r[28:]==m.initial_regs[28:] and m.f[20:]==m.initial_fprs[20:]
 return m

def main():
 fp.main();programs=streams();assert all(w==programs[0] for w in programs)
 assert struct.pack('>117I',*programs[0])==(p.O/'original-target.bin').read_bytes()
 seen=set();count=0
 corpus=list(cases())
 for c in corpus:
  first=verify(programs[0],c);seen.update(first.visits)
  for words in programs[1:]:assert state(verify(words,c))==state(first)
  count+=1
  if count%1024==0:print(json.dumps(dict(guest_cases_completed=count)),flush=True)
 controls=[]
 for label,old,new in [('allocation_size',0x24040010,0x24040011),('allocation_flag',0x24050001,0x24050002),
                       ('idle_height_store',0xe6000008,0xe600000c),('initial_step',0xe444000c,0xe4440008),
                       ('cosine_amplitude',0x3c013f00,0x3c013f80),('phase_increment',0x3c014040,0x3c014080),
                       ('flag_clear',0x3329fffc,0x3329fffd),('clamp_mode',0x24020003,0x24020002)]:
  wrong=programs[0][:];index=wrong.index(old);wrong[index]=new
  for c in corpus:
   try:verify(wrong,c)
   except Mismatch:controls.append(dict(label=label,word_index=index,case=vars(c)));break
  else:raise AssertionError(('Ineffective semantic mutation',label))
 cuts=0
 for c in (Case(),Case(mode=3,fresh=1,value=15,mutation=1,rm=3),Case(mode=2,alias=2,value=5),Case(mode=1,value=2)):
  full=Machine(programs[0],c).run()
  for cut in range(full.all_accesses):
   runs=[]
   for words in programs:
    m=Machine(words,c);m.cut=cut
    try:m.run()
    except AccessBoundary:pass
    else:raise AssertionError(('Unfired cut',c,cut))
    runs.append(m)
   assert all(state(m)==state(runs[0]) for m in runs);cuts+=1
 failures=0
 for mode in range(4):
  runs=[]
  for words in programs:
   m=Machine(words,Case(mode=mode,fresh=1,failure=1))
   try:m.run()
   except Unmapped as e:assert e.args[0]==('write','0x0',4)
   else:raise AssertionError('Null allocation did not fault')
   assert read(m.memory,OBJ+0x7c)==0 and not any(a in m.memory for a in range(16));runs.append(m)
  assert all(state(m)==state(runs[0]) for m in runs);failures+=1
 report=dict(function=p.FN,cases=count,executions=count*4,streams=4,visited_target_words=len(seen&set(range(ENTRY,ENTRY+468,4))),
             unvisited_target_words=[hex(a) for a in range(ENTRY,ENTRY+468,4) if a not in seen],literal_all117_words_equal=True,
             state_pointer_aliases=['disjoint','object+8','object+0x70','signed-tick global'],all_public_memory_and_saved_state_equal=True,
             ordered_FP_results_and_masked_SSE_status=True,rounding_modes=4,helper_memory_and_FP_environment_mutations=True,
             literal_fault_prefix_quadruples=cuts,null_allocation_fault_quadruples=failures,effective_semantic_controls=controls,
             helper_bodies_are_bounded_services=True,R4300_hardware_FP_acceptance=False,source_installed=False,matching_credit=0)
 (p.O/'guest-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)

if __name__=='__main__':main()
