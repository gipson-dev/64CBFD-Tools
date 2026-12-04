"""Mutate the original twelfth argument and its before-record consumer."""
import json
from unittest.mock import patch
from tools.experiments import game_sequence_time_bracket_15023de0_match as p
from tools.tests import game_sequence_time_bracket_15023de0_semantics as g
from tools.tests import game_sequence_time_bracket_15023de0_callers as c
def main():
 original=c.body();target=g.bound_blob(*p.payload(p.O/'original-target.o',p.FN),g.SYMS)
 case=c.Case(time=30,global_time=30);baseline=c.Machine(case,target).run();model=c.Machine(case,None).run();assert c.observable(baseline)==c.observable(model)
 assert any(t==c.DRAW for t,args in baseline.calls)
 specs=[('twelfth-argument-stack-home',0xafac002c,0xafac0028),('wrong-output-consumer',0x8fb8007c,0x8fb80084)]
 controls=[]
 for label,old,new in specs:
  assert original.count(old)==1,(label,original.count(old));index=original.index(old);words=original[:];words[index]=new
  with patch.object(c,'body',lambda:words):
   try:changed=c.Machine(case,target).run();assert c.observable(changed)==c.observable(model)
   except AssertionError:controls.append(dict(label=label,original_caller_index=index,old=hex(old),new=hex(new)))
   else:raise AssertionError(('Ineffective original caller control',label))
 report=dict(function=p.FN,effective_controls=controls,baseline_original_caller_passed=True,source_or_object_bytes_not_modified=True,source_installed=False,matching_credit=0)
 (p.O/'caller-controls.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
