"""Both complete original scene/overlay callers, connected to the capture pass."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_framebuffer_capture_pass_151d6778_match as p
from tools.tests import game_framebuffer_capture_pass_151d6778_guest as g
SCENE=0x150195a0;OVERLAY=0x150198fc;OUT=0x60000;STATE=0x30000;OTHER=0x40000;MARK=0x70000
COUNTS=g.COUNTS|{g.ENTRY:1,0x1517efac:1,0x1510b7b4:2,0x1515d6d0:2,0x1510b958:1,0x1501a490:6,0x151135c4:3,0x151674f8:4,0x15186794:2,0x1502bad0:3,0x15035fe8:2,0x15018e88:2,0x15018f08:2,0x15188d00:3,0x151d61b0:1,0x1517e28c:2,0x15172f70:1,0x15181ee0:1,0x1517f564:1,0x1508fd38:1,0x15096934:1}
SYMS=g.SYMS|dict(D_800BE575=0x800be575,D_800BEAC1=0x800beac1,D_800DBFF0=0x800dbff0,D_80084480=0x80084480,D_800D18A0=0x800d18a0,D_80082FA0=0x80082fa0,D_80082FA4=0x80082fa4,D_80082F90=0x80082f90,D_800BE628=0x800be628,D_800BE9C4=0x800be9c4)
@dataclass(frozen=True)
class Case(g.Case):
 caller:int=SCENE
 scene_view:int=0
 stage:int=0
 shared:int=2
 query:int=0
 viewport:int=0
 blocked:int=0
 gate:int=0
 pattern:int=0
 outer_mutation:int=0
@lru_cache(maxsize=2)
def words(entry):
 fn='func_150195A0' if entry==SCENE else 'func_150198FC';meta=next(v for v in json.loads((p.O/'original-callers.json').read_bytes()) if v['function']==fn);b=(p.O/('original-caller-'+fn+'.bin')).read_bytes();assert p.hashlib.sha256(b).hexdigest()==meta['SHA256'];return struct.unpack('>%dI'%meta['words'],b)
def fixture(c):
 m=g.fixture(c,SYMS,OUT);m.update({OUT+i:(i*29+91)&255 for i in range(-32,8192)});m.update({MARK+i:0 for i in range(32)})
 view=c.scene_view&65535
 for name,value,n in [('D_800BE575',c.shared,1),('D_800BEAC1',c.blocked,1),('D_800DBFF0',STATE,4),('D_80084480',0x8000 if c.gate==2 else 0,2),('D_800D18A0',(1<<view) if c.gate==4 else 0,2),('D_80082FA0',c.viewport,4),('D_80082FA4',0x12345678,4),('D_80082F90',c.stage,1),('D_800BE628',0x90000,4),('D_800BE9C4',0x80400000,4)]:g.put(m,SYMS[name],value,n)
 if c.gate==1:g.put(m,SYMS['D_800BEAC0'],1,1)
 for base in (STATE,OTHER):
  for i in range(2):g.put(m,base+i*0x9a0+0x5f0,c.pattern^(base==OTHER))
 return m
def clobber(m,value):
 for reg in (1,2,3,*range(4,16),24,25):m.r[reg]=0xa5000000+reg
 m.f[:20]=[0xa6000000+i for i in range(20)];m.hi,m.lo=0x87654321,0x12345678;m.r[2]=g.U(value)
def service(m,target,args):
 c=m.case
 if target in g.COUNTS:return g.service(m.memory,c,SYMS,target,args,m.r[29])
 for i in range(4):g.put(m.memory,m.r[29]+4*i,0xbeef1000+i)
 g.put(m.memory,MARK,0xfe200000|(target&65535))
 if target==0x1517efac:
  if c.outer_mutation&1:g.put(m.memory,SYMS['D_800DBFF0'],OTHER)
  return int(c.query!=0 or c.gate==3)
 if target==0x151135c4 and c.outer_mutation&2:g.put(m.memory,SYMS['D_800BE575'],2,1);g.put(m.memory,SYMS['D_800BE574'],255,1)
 if target==0x15035fe8 and c.outer_mutation&4:
  at=STATE+(c.scene_view&65535)*0x9a0+0x5f0;g.put(m.memory,at,g.read(m.memory,at)^1)
 if target in (0x1510b958,0x151d61b0):return 0xdeadbeef
 cursor=args[0];assert OUT<=cursor<OUT+8192 and cursor&7==0,(hex(target),args)
 g.put(m.memory,cursor,0xfe200000|(target&65535));g.put(m.memory,cursor+4,g.U(sum(args[1:])));return cursor+8
class Machine(g.Machine):
 def __init__(self,c,target,caller=None):
  self.model=target is None;self.target_sites=[];self.target_args=[];code={} if target is None else dict(zip(range(g.ENTRY,g.ENTRY+4*len(target),4),target))
  args=(OUT,c.scene_view) if c.caller==SCENE else (OUT,)
  super().__init__(words(c.caller) if caller is None else caller,c,SYMS,c.caller,initial=fixture(c),args=args,connected=code);self.output=OUT
 def record_call(self,target):
  assert target in COUNTS,('Unbounded original caller helper',hex(target));a=tuple(g.U(v) for v in self.arguments(COUNTS[target]));self.calls.append((target,a));self.events.append(('CALL',target,a))
  if target==g.ENTRY:self.target_sites.append(self.r[31]-8);self.target_args.append(a)
 def hook(self,target):
  args=self.calls[-1][1]
  if target==g.ENTRY:
   assert self.model;m,value,nested=g.reference(self.memory,args,self.r,self.case,SYMS,self.r[29]);self.memory.clear();self.memory.update(m)
   # Connected execution records its nested helper calls as well.
   self.calls.extend(nested)
  else:value=service(self,target,args)
  clobber(self,value)
def observable(m):return m.memory,m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.calls,m.target_sites,m.target_args
def verify(c,target,caller=None):
 model=Machine(c,None).run();actual=Machine(c,target,caller).run();assert observable(actual)==observable(model),('Complete original caller/reference capture pass',c,hex(actual.r[2]),hex(model.r[2]),[hex(a) for a in model.memory if actual.memory.get(a)!=model.memory[a]][:12],actual.calls,model.calls);return actual
def cases():
 for view,viewport,shared,pattern,capture,allocation,alpha,phase in itertools.product((0,1),(-1,0,2),(0,2),(0,1),(0,1),(0,1),(0,255),(0,8)):yield Case(scene_view=view,viewport=viewport,shared=shared,pattern=pattern,capture=capture,allocation=allocation,alpha=alpha,phase=phase)
 for view,gate,phase in itertools.product((0,1,0x10000,0xffff0001),range(1,5),(0,8)):yield Case(scene_view=view,gate=gate,phase=phase)
 for view,pattern,capture,mutation,outer in itertools.product((0,1),(0,1),(0,1),(0,15),(0,1,2,4,7)):yield Case(scene_view=view,viewport=2,pattern=pattern,capture=capture,mutation=mutation,outer_mutation=outer)
 for stage,disabled,shared,query,viewport,blocked,phase in itertools.product((0,1,2,4,5),(0,1),(0,1),(0,1),(0,2),(0,1),(0,8)):yield Case(caller=OVERLAY,stage=stage,disabled=disabled,shared=shared,query=query,viewport=viewport,blocked=blocked,phase=phase)
 for caller,capture,allocation,mutation in itertools.product((SCENE,OVERLAY),(0,1),(0,1),(0,15)):yield Case(caller=caller,shared=2 if caller==SCENE else 1,capture=capture,allocation=allocation,mutation=mutation)
def main():
 programs=g.streams(SYMS);count=entries=0;visited={SCENE:set(),OVERLAY:set()};sites=set();services=set()
 for c in cases():
  runs=[verify(c,w) for w in programs];assert all(g.terminal(m)==g.terminal(runs[0]) for m in runs)
  limit=c.caller+4*len(words(c.caller));visited[c.caller].update(at for at in runs[0].visits if c.caller<=at<limit);sites.update(runs[0].target_sites);entries+=sum(len(m.target_args) for m in runs);services.update(t for t,_ in runs[0].calls if t!=g.ENTRY);count+=1
  if count%256==0:print(json.dumps(dict(caller_cases=count)),flush=True)
 assert visited[SCENE]==set(range(SCENE,SCENE+860,4)),sorted(set(range(SCENE,SCENE+860,4))-visited[SCENE]);assert visited[OVERLAY]==set(range(OVERLAY,OVERLAY+700,4));assert sites=={0x15019714,0x15019920};assert services==set(COUNTS)-{g.ENTRY},services
 controls=[]
 for caller in (SCENE,OVERLAY):
  c=Case(caller=caller,shared=2 if caller==SCENE else 1);bad=programs[0][:];indices=[i for i,w in enumerate(bad) if w==0x02001025];assert indices;index=indices[-1];bad[index]=0x26020008
  try:verify(c,bad)
  except AssertionError:controls.append(dict(name='target_return_cursor',caller=hex(caller),index=index))
  else:raise AssertionError('Wrong target return survived original caller')
 for site in sorted(sites):
  caller=SCENE if site<OVERLAY else OVERLAY;bad=list(words(caller));index=(site-caller)//4+1;old=bad[index];bad[index]=0x24840008
  try:verify(Case(caller=caller,shared=2 if caller==SCENE else 1),programs[0],bad)
  except AssertionError:controls.append(dict(name='authentic_delay_cursor',site=hex(site),original_word=hex(old)))
  else:raise AssertionError('Wrong authentic caller cursor survived')
 out=dict(function=p.FN,full_original_callers={'func_150195A0':dict(slot_words=215,all_reached=True),'func_150198FC':dict(slot_words=175,all_reached=True)},all390_original_caller_instructions_reached=True,cases=count,executions=count*4,reference_executions=count*4,target_entries=entries,actual_target_call_sites=[hex(s) for s in sorted(sites)],one_word_Gfx_pointer_interface_qualified=True,returned_cursor_consumed_by_both_callers=True,full_nested_frames_and_helper_home_RAM_checked=True,bounded_services=[hex(t) for t in sorted(services)],helper_effects_and_poisoned_caller_saved_registers_checked=True,controls=controls,full_native_callers_and_real_rendering_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
