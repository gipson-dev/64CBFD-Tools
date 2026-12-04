"""Actual caller input and capture-stage controls must fail qualification."""
import json
from tools.experiments import game_framebuffer_softening_151d61b0_match as p
from tools.tests import game_framebuffer_softening_151d61b0_semantics as g
from tools.tests import game_framebuffer_softening_151d61b0_callers as c
def main():
 target=g.bound_blob(*p.payload(p.O/'selected-owner.o',p.FN),g.SYMS);original=c.body();out=[]
 for label,at,word in [('framebuffer_argument',(0x15019ae4-c.CALLER)//4,0x8c84e9c8),('stage_increment',(0x15019adc-c.CALLER)//4,0xa0202f90)]:
  bad=original[:];bad[at]=word
  try:c.Machine(c.Case(),target,caller=bad).run()
  except AssertionError:out.append(dict(label=label,index=at,rejected=True))
  else:raise AssertionError(('Ineffective caller control',label))
 (p.O/'caller-controls.json').write_bytes((json.dumps(dict(function=p.FN,controls=out,source_installed=False,matching_credit=0),indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
