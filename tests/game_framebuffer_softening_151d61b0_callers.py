"""Complete original175-word overlay/capture caller with bounded graphics services."""
from dataclasses import dataclass,replace
import itertools,json,struct
from tools.experiments import game_framebuffer_softening_151d61b0_match as p
from tools.tests import game_framebuffer_softening_151d61b0_semantics as g
CALLER=0x150198fc;COMMAND=0xa0000
COUNTS={0x151d6778:1,0x1501a490:6,0x151d5e90:4,0x1501a680:1,0x1517efac:1,0x1517e28c:2,0x15172f70:1,0x15181ee0:1,0x1517f564:1,0x1508fd38:1,0x151674f8:4,0x15096934:1,g.ENTRY:1}
@dataclass(frozen=True)
class Case(g.Case):
 stage:int=1;active:int=1;shared:int=0;query:int=0;viewport:int=0
def fixture(c):
 m={i:(i*13+0x5a)&255 for i in range(0x800be570,0x800beb00)};m.update(g.fixture(c))
 m.update({COMMAND+i:0xa5 for i in range(-32,2048)});m.update({0x80082f80+i:0 for i in range(80)});m.update({0x8002aae0+i:0 for i in range(32)})
 for at,v,n in [(0x800be575,c.shared,1),(0x800beac0,c.active,1),(0x800beac1,0,1),(0x80082f90,c.stage,1),(0x80082fa0,c.viewport,4),(0x800be628,0x90000,4),(0x800be9c4,g.DATA,4),(0x800be9c0,0,1),(0x800be9f0,3,4),(0x8002aaec,0xb0000,4)]:g.put(m,at,v,n)
 return m
def body():
 meta=json.loads((p.O/'original-callers.json').read_bytes());assert len(meta)==1 and meta[0]['words']==175
 b=(p.O/'original-caller-func_150198FC.bin').read_bytes();assert p.hashlib.sha256(b).hexdigest()==meta[0]['SHA256'];return list(struct.unpack('>175I',b))
class Machine(g.Machine):
 def __init__(self,c,target,caller=None):
  self.target_args=[];self.target_sites=[];self.model=target is None
  code=dict(zip(range(g.ENTRY,g.ENTRY+4*len(target),4),target)) if target is not None else {}
  super().__init__(body() if caller is None else caller,c,initial=fixture(c),entry=CALLER,connected=code,args=(COMMAND,))
  self.caller_home=g.STACK+c.phase;self.target_home=self.caller_home-40
 def record_call(self,target):
  assert target in COUNTS,('Unexpected caller service',hex(target))
  args=tuple(map(g.U,self.arguments(COUNTS[target])))
  if target==g.ENTRY:
   assert args==(g.DATA,) and self.c.active and 1<=self.c.stage<5
   assert self.memory[0x80082f90]==self.c.stage+1,'Capture stage increment must precede target call'
   assert self.r[31]-8==0x15019ae0
   self.target_args.append(args);self.target_sites.append(self.r[31]-8)
  self.calls.append((target,args));self.events.append(('CALL',target,args))
 def hook(self,target):
  args=self.calls[-1][1]
  if target==g.ENTRY:
   assert self.model
   c=replace(self.c,phase=self.c.phase-40)
   expected,width,_,_=g.reference(self.memory,c,self.r)
   self.memory.clear();self.memory.update(expected);value=0xdeadbeef
  elif target==0x1517efac:value=self.c.query
  else:value=args[0]+16
  if target!=g.ENTRY:
   for i in range(4):self.put(self.r[29]+4*i,0xa5000000+i,4)
  for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa6000000+reg
  self.f[:20]=[0xa7000000+i for i in range(20)];self.hi,self.lo=0x87654321,0x12345678;self.r[2]=g.U(value)
def observable(m):
 lo=m.target_home-16;hi=m.target_home
 return ({a:v for a,v in m.memory.items() if not lo<=a<hi},m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.calls,m.target_args,m.target_sites)
def literal(m):return m.memory,m.r,m.f,m.hi,m.lo,m.calls,m.target_args,m.target_sites
def corpus():
 for i,(width,height,stage,active,shared,query,viewport,phase,pattern) in enumerate(itertools.product((3,6),(0,2),range(6),(0,1),(0,1),(0,1),(0,2),(0,8),(3,6))):
  yield Case(width=width,height=height,stage=stage,active=active,shared=shared,query=query,viewport=viewport,phase=phase,pattern=pattern,seed=i%7)
def main():
 programs=[g.bound_blob(*p.payload(p.O/n,p.FN),g.SYMS) for n in ('original-target.o','selected-owner.o','selected-generated.o','selected-generic.o')]
 cases=list(corpus());entries=0;sites=set();visited=set();services=set()
 for i,c in enumerate(cases):
  model=Machine(c,None).run();runs=[Machine(c,w).run() for w in programs]
  assert all(observable(m)==observable(model) for m in runs),('Original caller/reference target',c)
  assert literal(runs[0])==literal(runs[2])==literal(runs[3])
  expected=int(bool(c.active and 1<=c.stage<5));assert all(len(m.target_args)==expected for m in runs)
  entries+=sum(len(m.target_args) for m in runs);sites.update(runs[0].target_sites);services.update(t for t,_ in runs[0].calls if t!=g.ENTRY);visited.update(at for at in runs[0].visits if CALLER<=at<CALLER+700)
  if (i+1)%384==0:print(json.dumps(dict(caller_cases_completed=i+1)),flush=True)
 assert sites=={0x15019ae0} and len(services)==len(COUNTS)-1
 out=dict(function=p.FN,full_original_caller=dict(function='func_150198FC',words=175),cases=len(cases),connected_caller_executions=4*len(cases),reference_callee_caller_executions=len(cases),target_entries=entries,actual_call_sites_exercised=[hex(v) for v in sorted(sites)],all_one_word_arguments_and_prior_stage_increment_checked=True,width_return_poisoned_in_reference_and_unused=True,all_memory_except16byte_callee_private_frame_equal=True,complete_literal_guarded_caller_states_equal=True,bounded_graphics_services=[hex(t) for t in sorted(services)],original_caller_words_visited=len(visited),capture_stages0_through5_and_disabled_gate_exercised=True,shared_overlay_viewport_and_post_overlay_gates_exercised=True,graphics_service_rendering_or_full_native_caller_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
