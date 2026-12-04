"""All four authentic caller windows, connected callee, and consumed cursor."""
from dataclasses import dataclass,replace
from functools import lru_cache
import itertools,json,struct
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
from tools.tests import game_view_coefficient_commands_1515d6d0_guest as g
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.experiments.game_actor_state_tick_integration import same_functions
CURSOR=0x72000;VIEW=0x73000;SLOTS=0x71000
# start, call site, end, subsequent bounded service and its argument count.
WINDOWS=((0x15018acc,0x15018adc,0x15018af8,0x150195a0,2),(0x15018b7c,0x15018b88,0x15018ba4,0x15019cc8,2),(0x15019560,0x15019570,0x1501958c,0x1510b9d0,2),(0x15019660,0x15019664,0x15019678,0x1510b958,1))
@dataclass(frozen=True)
class Case(g.Case):
 window:int=0
 gate:int=0
def fixture(c):
 m=g.fixture(c,g.SYMS,g.OUTPUT)
 for base in (CURSOR,VIEW,SLOTS):m.update({base+i:0xa5 for i in range(32)})
 g.put(m,CURSOR,g.OUTPUT);g.put(m,VIEW,0x76543210);m[SLOTS+c.pattern%4]=c.view&255
 return m
@lru_cache(maxsize=4)
def original_window(index):
 start,site,end,_,_=WINDOWS[index];row=next(r for r in json.loads((p.O/'read-only-census.json').read_bytes())['incoming_control_edges'] if int(r['source'],0)==site)
 caller=next(r for r in json.loads((p.O/'original-callers.json').read_bytes()) if r['function']==row['function'])
 data=(p.O/('original-caller-'+row['function']+'.bin')).read_bytes();assert p.hashlib.sha256(data).hexdigest()==caller['SHA256'];offset=start-int(caller['entry'],0)
 return struct.unpack('>%dI'%((end-start)//4),data[offset:offset+end-start])
def clobber(m,value):
 for reg in (1,2,3,*range(4,16),24,25):m.r[reg]=0xa5000000+reg
 m.f[:20]=[0xa6000000+i for i in range(20)];m.hi,m.lo=0x87654321,0x12345678;m.r[2]=g.U(value)
class Machine(FactoryOracle):
 def __init__(self,c,target,window=None):
  start,site,end,outer,n=WINDOWS[c.window];self.s=dict(g.SYMS);self.model=target is None;self.target_args=[];self.site=site;self.outer=outer;self.outer_count=n
  connected={} if target is None else dict(zip(range(g.ENTRY,g.ENTRY+4*len(target),4),target))
  super().__init__(original_window(c.window) if window is None else window,fixture(c),c,entry=start,s=self.s,connected=connected,arguments=())
  self.r[2]=g.OUTPUT
  if c.window<2:self.r[16]=c.pattern%4;self.r[17]=CURSOR;self.r[18]=VIEW;self.r[20]=SLOTS
  else:self.r[16]=g.OUTPUT;self.r[17]=g.U(c.view)
  self.r[8]=c.gate;self.initial=dict(self.memory);self.before=self.r[:];self.initial_fprs=self.f[:]
  self.code=WindowCode(self.code,self);self.code.ends=(end,)
 def record_call(self,target):
  assert target in (g.ENTRY,g.HELPER,self.outer),('Unbounded caller-window service',hex(target))
  n=2 if target==g.ENTRY else 1 if target==g.HELPER else self.outer_count
  args=tuple(g.U(v) for v in self.arguments(n));self.calls.append((target,args));self.events.append(('CALL',target,args))
  if target==g.ENTRY:self.target_args.append(args)
 def hook(self,target):
  args=self.calls[-1][1]
  if target==g.ENTRY:
   assert self.model;c=replace(self.case,view=args[1]);memory,value,nested=g.reference(self.memory,c,self.s,args[0],self.r[31]);self.memory.clear();self.memory.update(memory);self.calls.extend(nested)
  elif target==g.HELPER:value=g.service(self.memory,self.case,self.s,args[0],self.r[29])
  else:
   for i in range(4):g.put(self.memory,self.r[29]+4*i,0xbeef2000+i)
   if self.outer_count==1:value=0xdeadbeef
   else:
    g.put(self.memory,args[0],0xfe000000|(target&65535));g.put(self.memory,args[0]+4,args[1]);value=args[0]+8
  clobber(self,value)
def observable(m):return m.memory,m.r[2],m.r[16:24],m.r[28:],m.f[20:],m.calls,m.target_args
def run(m):
 try:m.run()
 except WindowBoundary:return m
 raise AssertionError('Caller window did not reach its authentic boundary')
def verify(c,target,window=None):
 model=run(Machine(c,None));actual=run(Machine(c,target,window))
 assert observable(actual)==observable(model),('Authentic caller window/reference',c,actual.calls,model.calls,[hex(a) for a in model.memory if model.memory[a]!=actual.memory.get(a)][:12])
 positive=not(c.window==2 and c.gate)
 assert len(actual.target_args)==int(positive)
 if positive:
  assert actual.target_args==[(g.OUTPUT,g.U(c.view))]
  assert actual.calls[-1][0]==WINDOWS[c.window][3]
  if c.window<2:assert g.read(actual.memory,CURSOR)==g.OUTPUT+120
  elif c.window==2:assert actual.r[2]==g.OUTPUT+120
  else:assert actual.r[16]==g.OUTPUT+112
 assert actual.r[29]==g.STACK+c.phase and actual.f[20:]==actual.initial_fprs[20:]
 return actual
def cases():
 for window in range(4):
  views=(0,1,127,255) if window<2 else (-32768,-1,0,1,32767)
  for view,page,pattern,phase,mutation in itertools.product(views,(0,1,255),range(8),(0,8),(0,1)):
   yield Case(window=window,view=view,page=page,pattern=pattern,phase=phase,mutation=mutation)
 for view,page,phase in itertools.product((-1,0,1),(0,255),(0,8)):yield Case(window=2,view=view,page=page,phase=phase,gate=1)
def main():
 count=entries=0;visited=set();sites=set()
 for c in cases():
  runs=[verify(c,w) for w in g.streams(c)];assert all(observable(m)==observable(runs[0]) for m in runs)
  visited.update(at for at in runs[0].visits if g.ENTRY<=at<g.ENTRY+580)
  if runs[0].target_args:sites.add(WINDOWS[c.window][1]);entries+=4
  count+=1
  if count%512==0:print(json.dumps(dict(caller_window_cases=count)),flush=True)
 assert sites=={r[1] for r in WINDOWS} and visited==set(range(g.ENTRY,g.ENTRY+580,4))
 controls=[]
 for index,(start,site,end,_,_) in enumerate(WINDOWS):
  c=Case(window=index);bad=list(original_window(index));at=(site-start)//4+1;bad[at]=0x24050007
  try:verify(c,g.streams(c)[0],bad)
  except AssertionError:controls.append(dict(kind='authentic-delay-view',site=hex(site)))
  else:raise AssertionError('Wrong view survived authentic call window')
  bad=list(g.streams(c)[0]);assert bad[138]==0x00c01025;bad[138]=0x24c20008
  try:verify(c,bad)
  except AssertionError:controls.append(dict(kind='callee-return-cursor',site=hex(site)))
  else:raise AssertionError('Wrong cursor survived authentic caller consumption')
 deps=json.loads((p.O/'header-dependency-audit.json').read_bytes());row=next(r for r in deps['consumers'] if r['caller_owner'])
 before=p.R/row['before_object'];after=p.R/row['after_object'];assert before.read_bytes()==after.read_bytes()==(p.B/row['object']).read_bytes()
 for item in row['raw_objects']:assert item['functions_fixed']==16 and {r['section'] for r in item['changed_sections']} <= {'.mdebug'} and not any(item['symbol_changes'].values())
 report=dict(function=p.FN,cases=count,executions=count*4,target_entries=entries,original_call_sites=[hex(s) for s in sorted(sites)],all145_callee_instructions_reached=True,all_four_return_cursors_consumed=True,full_window_nested_frame_RAM_and_helper_packets_checked=True,all16_raw_and_padded_caller_functions_bindings_and_pools_fixed=True,two_word_pointer_signed_view_ABI=True,original_full_caller_bytes_pinned=True,original_windows_executed=True,full_parent_functions_not_reexecuted=True,bounded_services=[hex(g.HELPER),*[hex(r[3]) for r in WINDOWS]],effective_controls=len(controls),controls=controls,hardware_full_FP_helper_and_rendering_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
