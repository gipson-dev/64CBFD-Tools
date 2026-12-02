"""Original no-argument caller windows and effective call/frame controls."""
import json,struct
from tools.experiments import game_record_resource_activation_15113c88_compile as r
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet
from tools.tests import game_record_resource_activation_15113c88_guest as g
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
def main():
 target_packet.prepare()
 images=g.streams();executions=g.callers(images);parent=(r.O/'original-func_15019130.bin').read_bytes();start,end=0x15019334,0x1501933C;body=list(struct.unpack_from('>2I',parent,start-0x15019130));c=g.Case(players=4,count=2,has=1,mutation=3);initial=g.fixture(c);want,calls=g.reference(initial,c);controls=[]
 for label,index,xor in(('wrong-call-target',0,1),('wrong-caller-stack-delay',1,0x27BDFFF8)):
  changed=list(body);changed[index]^=xor;code={g.ENTRY+4*i:w for i,w in enumerate(images[0][1])};code[end]=0;m=g.Oracle(changed,dict(initial),c,entry=start,connected=code);before=m.r[:];m.code=WindowCode(m.code,m);m.code.ends=(end,);caught=False
  try:
   try:m.run()
   except WindowBoundary:pass
   else:raise AssertionError('Missing boundary')
   assert(m.calls,g.public(m.memory))==([(g.ENTRY,())]+calls,g.public(want))and all(m.r[j]==before[j]for j in(*range(16,24),28,29,30))
  except(AssertionError,KeyError,ValueError):caught=True
  assert caught,('Ineffective caller control',label);controls.append(label)
 q=dict(function=r.FN,original_caller_words=185,original_window_words=2,original_caller_window_executions=executions,executions=executions,correct_void_no_argument_ABI=True,all_public_bytes_calls_and_saved_registers_equal=True,effective_caller_controls=controls,complete_surrounding_caller_not_executed_by_window_test=True,source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-connected-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
