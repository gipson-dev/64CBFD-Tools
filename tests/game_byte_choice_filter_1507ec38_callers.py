"""Authentic 11-word five-argument call/return window; full caller is unclaimed."""
import itertools,json,struct
from tools.experiments import game_byte_choice_filter_1507ec38_match as p
from tools.tests import game_byte_choice_filter_1507ec38_guest as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
CALLER=0x1507EFD0;WINDOW=0x1507F390;STOP=0x1507F3BC;CALL=0x1507F3AC
def original_window():
 blob=(p.O/'original-caller-func_1507EFD0.bin').read_bytes();meta=json.loads((p.O/'original-caller-func_1507EFD0.json').read_bytes());assert p.hashlib.sha256(blob).hexdigest()==meta['SHA256'] and len(blob)==289*4
 rom=(p.B/'conker/conker.us.bin').read_bytes() if (p.B/'conker/conker.us.bin').is_file() else (p.R/'conker/conker.us.bin').read_bytes();off=CALLER-0x15000000+0x2d4b0;assert rom[off:off+len(blob)]==blob
 return list(struct.unpack('>11I',blob[WINDOW-CALLER:STOP-CALLER]))
def public(at,c):return g.BASE<=at<g.BASE+g.SIZE or g.STACK+c.phase+0x3C<=at<g.STACK+c.phase+0x90
class Machine(g.Machine):
 def __init__(self,window,c,target=None):
  self.home=g.STACK+c.phase;self.target_trace=[];self.expected_args=(self.home+0x6C,g.U(c.length),self.home+0x44,self.home+0x3C,g.KEYS)
  initial=g.fixture(c)
  for i,v in enumerate(g.INPUTS[c.pattern]):initial[self.home+0x6C+i]=v
  g.put(initial,self.home+0x40,g.U(c.length));g.put(initial,self.home+0x3C,0x11223344);g.put(initial,self.home+0x94,g.KEYS-7)
  connected=dict(zip(range(g.ENTRY,g.ENTRY+544,4),target)) if target is not None else {}
  super().__init__(window,c,initial=initial,entry=WINDOW,arguments_override=(0,0,0,0,0),connected=connected)
  self.code=WindowCode(self.code,self);self.code.ends=(STOP,)
 def get(self,at,width):
  value=super().get(at,width)
  if self.own_instruction and g.ENTRY<=self.current_pc<g.ENTRY+544 and public(at,self.c):self.target_trace.append(('R',at,width,value))
  return value
 def put(self,at,value,width):
  super().put(at,value,width)
  if getattr(self,'own_instruction',False) and g.ENTRY<=getattr(self,'current_pc',0)<g.ENTRY+544 and public(at,self.c):self.target_trace.append(('W',at,width,value&((1<<(8*width))-1)))
 def record_call(self,target):
  assert target==g.ENTRY;args=tuple(self.arguments(5));assert args==self.expected_args,('five original arguments',args,self.expected_args);self.calls.append((target,args))
 def hook(self,target):
  assert target==g.ENTRY;args=self.calls[-1][1]
  expected,value,trace,_=g.reference(self.memory,self.c,home=self.home,addresses_override=(args[0],args[2],args[4],args[3]),public_ranges=((self.home+0x3C,self.home+0x90),))
  self.memory.clear();self.memory.update(expected);self.r[2]=value;self.target_trace=trace
def execute(window,c,target):
 m=Machine(window,c,target)
 try:m.run()
 except WindowBoundary:pass
 assert STOP in m.visits and m.current_pc==STOP-4 and len(m.calls)==1
 assert all(m.r[i]==m.before[i] for i in (*range(16,24),28,29,30)) and m.f==m.before_f and m.r[31]==CALL+8
 return m
def compare(actual,model,c):
 assert actual.r[2]==actual.r[4]==model.r[2]==model.r[4] and actual.r[10]==model.r[10],('caller return/count consumers',c)
 assert actual.calls==model.calls and actual.target_trace==model.target_trace,('target calls/access order',c)
 assert all(actual.memory[at]==v for at,v in model.memory.items() if not actual.home-72<=at<actual.home),('caller public RAM',c)
def corpus():
 for pattern,keys,phase in itertools.product(range(len(g.INPUTS)),range(len(g.KEYSETS)),(0,8)):
  for n in sorted({-1,0,len(g.INPUTS[pattern])}):yield g.Case(pattern,keys,n,phase=phase)
def main():
 window=original_window();programs=g.streams();cases=list(corpus());visited=set();returns=set()
 for c in cases:
  model=execute(window,c,None);runs=[execute(window,c,target) for target in programs]
  for m in runs:compare(m,model,c)
  assert all(g.literal_state(m)==g.literal_state(runs[0]) for m in runs[1:])
  visited.update(runs[0].visits);returns.add(runs[0].r[2])
 controls=[]
 for label,index,replacement in [('fifth_stack_slot',4,(window[4]&~65535)|0x14),('used_return_copy',10,0x00002025)]:
  bad=window[:];bad[index]=replacement;c=g.Case(4,1,5)
  try:compare(execute(bad,c,programs[0]),execute(window,c,None),c)
  except AssertionError:controls.append(label)
  else:raise AssertionError(('Ineffective caller control',label))
 assert {at for at in visited if WINDOW<=at<STOP}==set(range(WINDOW,STOP,4)) and returns=={0,1}
 report=dict(function=p.FN,original_caller='func_1507EFD0',original_full_caller_words=289,executed_caller_window_words=11,window_entry=hex(WINDOW),window_stop=hex(STOP),cases=len(cases),executions=4*len(cases),target_entries=4*len(cases),independent_reference_window_executions=len(cases),all11_window_words_visited=True,fifth_o32_argument_at_SP_plus_16_checked=True,used_return_copied_to_A0_and_count_loaded_to_T2=True,public_RAM_and_target_access_order_equal=True,corruption_controls=controls,full_caller_execution_or_restoration_not_claimed=True,RNG_and_later_selection_services_not_executed=True,original_native_caller_or_hardware_acceptance_not_claimed=True,source_installed=False,matching_credit=0)
 (p.O/'caller-qualification.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
