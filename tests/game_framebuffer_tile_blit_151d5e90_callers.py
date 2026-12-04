"""Both complete original callers; independent callee model and bounded services."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_framebuffer_tile_blit_151d5e90_match as p
from tools.tests import game_framebuffer_tile_blit_151d5e90_guest as g
LEGACY=0x150198fc;PARENT=0x151d6778;OUT=0x60000;ALLOC=0x10003c40;QUERY=0x1517efac;MARK=0x70000
COUNTS={0x151d6778:1,0x1501a490:6,0x1501a680:1,0x1517efac:1,0x1517e28c:2,0x15172f70:1,0x15181ee0:1,0x1517f564:1,0x1508fd38:1,0x151674f8:4,0x15096934:1,0x151d61b0:1,0x151d6418:4,ALLOC:4,g.ENTRY:4}
SYMS=g.SYMS|dict(D_800BE574=0x800be574,D_800BE575=0x800be575,D_800BE9F0=0x800be9f0,D_800BEAC0=0x800beac0,D_800BEAC1=0x800beac1,D_800BE570=0x800be570,D_800BE9C0=0x800be9c0,D_800BE9C4=0x800be9c4,D_800BE628=0x800be628,D_8002AAE8=0x8002aae8,D_8002AAEC=0x8002aaec,D_80082F90=0x80082f90,D_80082FA0=0x80082fa0,D_80082FA4=0x80082fa4)
@dataclass(frozen=True)
class Case(g.Case):
 caller:int=LEGACY
 stage:int=0
 active:int=1
 shared:int=0
 query:int=0
 viewport:int=0
 blocked:int=0
 mode:int=0
 alpha:int=255
 capture:int=0
 allocation:int=1
 view:int=0
 mutation:int=0
@lru_cache(maxsize=2)
def words(entry):
 fn='func_150198FC' if entry==LEGACY else 'func_151D6778';meta=next(v for v in json.loads((p.O/'original-callers.json').read_bytes()) if v['function']==fn);blob=(p.O/('original-caller-'+fn+'.bin')).read_bytes();assert p.hashlib.sha256(blob).hexdigest()==meta['SHA256'];return struct.unpack('>%dI'%meta['words'],blob)
def fixture(c):
 m={g.STACK+i:(i*17+165)&255 for i in range(-512,256)};m.update({OUT+i:(i*29+91)&255 for i in range(-32,8192)});m.update({MARK+i:0 for i in range(32)})
 values=[('D_800BE620',c.width,4),('D_800BE624',c.height,4),('D_800BE574',c.alpha,1),('D_800BE575',c.shared,1),('D_800BE9F0',c.mode,4),('D_800BEAC0',c.active if c.caller==LEGACY else c.blocked,1),('D_800BEAC1',c.blocked,1),('D_800BE570',0x80300000 if c.capture else 0,4),('D_800BE9C0',c.view,1),('D_800BE9C4',0x80400000,4),('D_800BE628',0x90000,4),('D_80082F90',c.stage,1),('D_80082FA0',c.viewport,4),('D_80082FA4',0x12345678,4)]
 for name,value,n in values:g.put(m,SYMS[name],value,n)
 for i in range(2):g.put(m,SYMS['D_8002AAE8']+4*i,0x80700000+i*0x100000)
 return m
def clobber(machine,value):
 for reg in (1,2,3,*range(4,16),24,25):machine.r[reg]=0xa5000000+reg
 machine.f[:20]=[0xa6000000+i for i in range(20)];machine.hi,machine.lo=0x87654321,0x12345678;machine.r[2]=g.U(value)
def service(machine,target,args):
 c=machine.case;home=machine.r[29];tag=0xfe000000|(target&0xffff)
 for i in range(4):g.put(machine.memory,g.U(home+4*i),0xbeef0000+i)
 g.put(machine.memory,MARK,tag)
 if c.mutation and target in (ALLOC,0x1501a490,0x1501a680):
  g.put(machine.memory,SYMS['D_800BE620'],1 if target==0x1501a490 else 129);g.put(machine.memory,SYMS['D_800BE624'],1 if target==ALLOC else 17)
 if target==ALLOC:return 0x80500000 if c.allocation else 0
 if target==QUERY:return c.query
 if target==0x151d61b0:return 0xdeadbeef
 cursor=args[0];n=2 if target in (0x151d6418,0x151d6778) else 1
 for i in range(n):g.put(machine.memory,g.U(cursor+8*i),tag+i);g.put(machine.memory,g.U(cursor+8*i+4),0x13579bdf)
 return g.U(cursor+8*n)
class Machine(g.Machine):
 def __init__(self,c,target,caller=None):
  self.model=target is None;self.target_sites=[];self.target_args=[]
  code={} if target is None else dict(zip(range(g.ENTRY,g.ENTRY+4*len(target),4),target))
  super().__init__(words(c.caller) if caller is None else caller,c,SYMS,c.caller,initial=fixture(c),args=(OUT,),connected=code)
 def record_call(self,target):
  assert target in COUNTS,('Unexpected original caller service',hex(target));args=tuple(g.U(v) for v in self.arguments(COUNTS[target]));self.calls.append((target,args));self.events.append(('CALL',target,args))
  if target==g.ENTRY:self.target_args.append(args);self.target_sites.append(self.r[31]-8)
 def hook(self,target):
  args=self.calls[-1][1]
  if target==g.ENTRY:
   assert self.model;m,value,_=g.reference(self.memory,args,self.r,SYMS,self.r[29]);self.memory.clear();self.memory.update(m)
  else:value=service(self,target,args)
  clobber(self,value)
def observable(m):return m.memory,m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.calls,m.target_args,m.target_sites
def verify(c,target,caller=None):
 model=Machine(c,None).run();actual=Machine(c,target,caller).run();assert observable(actual)==observable(model),('Complete original caller against independent callee',c,hex(actual.r[2]),hex(model.r[2]),[hex(a) for a in model.memory if actual.memory.get(a)!=model.memory[a]][:12],actual.calls,model.calls);return actual
def cases():
 for stage,active,shared,query,viewport,blocked,phase in itertools.product((0,1,2,4,5),(0,1),(0,1),(0,1),(0,2),(0,1),(0,8)):yield Case(stage=stage,active=active,shared=shared,query=query,viewport=viewport,blocked=blocked,phase=phase)
 for mode,alpha,blocked,capture,allocation,view,phase in itertools.product((0,6,50,51),(0,1,128,255),(0,1),(0,1),(0,1),(0,1),(0,8)):yield Case(caller=PARENT,mode=mode,alpha=alpha,blocked=blocked,capture=capture,allocation=allocation,view=view,phase=phase)
 for caller,width,height,mutation in itertools.product((LEGACY,PARENT),(0,1,129),(0,1,17),(0,1)):yield Case(caller=caller,width=width,height=height,mutation=mutation)
def main():
 programs=g.streams(SYMS);count=entries=0;visited={LEGACY:set(),PARENT:set()};sites=set();services=set()
 for c in cases():
  runs=[verify(c,w) for w in programs];assert all(g.terminal(m)==g.terminal(runs[0]) for m in runs)
  limit=c.caller+4*len(words(c.caller));visited[c.caller].update(at for at in runs[0].visits if c.caller<=at<limit);sites.update(runs[0].target_sites);entries+=sum(len(m.target_args) for m in runs);services.update(t for t,_ in runs[0].calls if t!=g.ENTRY);count+=1
  if count%256==0:print(json.dumps(dict(caller_cases=count)),flush=True)
 assert visited[LEGACY]==set(range(LEGACY,LEGACY+700,4));assert visited[PARENT]==set(range(PARENT,PARENT+500,4));assert sites=={0x15019aa8,0x15019af8,0x151d6910};assert services==set(COUNTS)-{g.ENTRY}
 controls=[]
 for caller in (LEGACY,PARENT):
  c=Case(caller=caller,width=1,height=1);bad=programs[0][:];i=max(i for i,w in enumerate(bad) if w==0x00801025);bad[i]=0x24820008
  try:verify(c,bad)
  except AssertionError:controls.append(dict(name='target_return_cursor',caller=hex(caller),index=i))
  else:raise AssertionError('Wrong returned cursor survived full caller')
 for site in sorted(sites):
  caller=LEGACY if site<PARENT else PARENT;bad=list(words(caller));i=(site-caller)//4+1;old=bad[i];bad[i]=0x24051234
  try:verify(Case(caller=caller,width=1,height=1),programs[0],bad)
  except AssertionError:controls.append(dict(name='original_delay_texture',site=hex(site),original_word=hex(old)))
  else:raise AssertionError('Wrong texture argument survived authentic caller')
 out=dict(function=p.FN,full_original_callers={'func_150198FC':dict(slot_words=175,executable_words=175,all_reached=True),'func_151D6778':dict(slot_words=126,executable_words=125,alignment_words=1,all_reached=True)},cases=count,executions=count*4,reference_caller_executions=count*4,target_entries=entries,actual_target_call_sites=[hex(s) for s in sorted(sites)],four_word_Gfx_return_interface_qualified=True,returned_cursor_consumed_by_both_original_callers=True,full_parent_nested_frame_and_argument_home_RAM_checked=True,bounded_services=[hex(t) for t in sorted(services)],bounded_effects_and_full_caller_saved_clobbers_checked=True,independent_callee_model_poisoned_caller_saved_registers=True,hardware_graphics_and_full_native_parents_not_claimed=True,controls=controls,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
