"""Complete215-word scene caller connected at all three display-pass sites."""
from dataclasses import dataclass
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_view_actor_display_pass_151135c4_match as p
from tools.tests import game_view_actor_display_pass_151135c4_guest as g
SCENE=0x150195a0;OVERLAY=0x150198fc;OUT=0x60000;STATE=0x30000;OTHER=0x40000;MARK=0x70000
from tools.tests.game_view_render_pass_oracle import SIGNATURES
COUNTS=g.COUNTS|SIGNATURES
SYMS=g.SYMS|dict(D_800BEAC0=0x800beac0,D_800BE575=0x800be575,D_800BEAC1=0x800beac1,D_800DBFF0=0x800dbff0,D_80084480=0x80084480,D_800D18A0=0x800d18a0,D_80082FA0=0x80082fa0,D_80082FA4=0x80082fa4,D_80082F90=0x80082f90,D_800BE628=0x800be628,D_800BE9C4=0x800be9c4)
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
 for name,value,n in [('D_800BE575',c.shared,1),('D_800BEAC1',c.blocked,1),('D_800DBFF0',STATE,4),('D_80084480',0x8000 if c.gate==2 else 0,2),('D_800D18A0',(1<<view) if c.gate==4 else 0,2),('D_80082FA0',c.viewport,4),('D_80082FA4',0x12345678,4),('D_80082F90',c.stage,1),('D_800BE628',0x90000,4),('D_800BE9C4',0x80400000,4),('D_800BEAC0',0,1)]:g.put(m,SYMS[name],value,n)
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
 for view,viewport,shared,pattern,count,page,phase in itertools.product((0,1),(-1,0,2),(0,2),(0,1),(0,2),(0,1),(0,8)):yield Case(scene_view=view,viewport=viewport,shared=shared,pattern=pattern,count=count,page=page,phase=phase)
 for view,gate,phase in itertools.product((0,1,0x10000,0xffff0001),range(1,5),(0,8)):yield Case(scene_view=view,gate=gate,phase=phase)
 for view,pattern,count,mutation,page,phase,real in itertools.product((0,1),(0,1),(0,1,3),(1,2,4,8,16,32,64,127),(0,1),(0,8),(0,1)):yield Case(scene_view=view,viewport=2,pattern=pattern,count=count,mutation=mutation,page=page,phase=phase,real_setup=real)
 for view,pattern,outer in itertools.product((0,1),(0,1),(1,4,5)):yield Case(scene_view=view,pattern=pattern,outer_mutation=outer)

def main():
 programs=g.streams(SYMS);count=entries=0;visited=set();sites=set();services=set()
 for c in cases():
  runs=[verify(c,words_) for words_ in programs];assert all(observable(m)==observable(runs[0]) for m in runs)
  visited.update(at for at in runs[0].visits if SCENE<=at<SCENE+860);sites.update(runs[0].target_sites);entries+=sum(len(m.target_args) for m in runs);services.update(t for t,_ in runs[0].calls if t!=g.ENTRY);count+=1
  if count%256==0:print(json.dumps(dict(caller_cases=count)),flush=True)
 assert visited==set(range(SCENE,SCENE+860,4)),sorted(set(range(SCENE,SCENE+860,4))-visited);assert sites=={0x150196f4,0x1501980c,0x15019848};assert services==set(COUNTS)-{g.ENTRY},services
 controls=[];bad=programs[0][:];indices=[i for i,w in enumerate(bad) if w==0x02401025];assert len(indices)==1;index=indices[0];bad[index]=0x26420008
 try:verify(Case(),bad)
 except AssertionError:controls.append(dict(name='target_return_cursor',index=index))
 else:raise AssertionError('Wrong target return survived original caller')
 for site in sorted(sites):
  bad=list(words(SCENE));index=(site-SCENE)//4+1;old=bad[index];bad[index]=0x24840008;c=Case(pattern=1 if site==0x1501980c else 0)
  try:verify(c,programs[0],bad)
  except AssertionError:controls.append(dict(name='authentic_delay_cursor',site=hex(site),original_word=hex(old)))
  else:raise AssertionError('Wrong authentic caller cursor survived')
 out=dict(function=p.FN,full_original_callers={'func_150195A0':dict(slot_words=215,all_reached=True)},all215_original_caller_instructions_reached=True,cases=count,executions=count*4,reference_executions=count*4,target_entries=entries,actual_target_call_sites=[hex(s) for s in sorted(sites)],three_word_Gfx_mode_signed_view_interface_qualified=True,returned_cursor_consumed_at_all_three_sites=True,full_nested_frames_and_helper_home_RAM_checked=True,bounded_services=[hex(t) for t in sorted(services)],helper_effects_and_poisoned_caller_saved_registers_checked=True,controls=controls,full_native_callers_and_real_rendering_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
