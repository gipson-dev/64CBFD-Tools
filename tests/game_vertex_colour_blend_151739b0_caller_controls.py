"""Actual wrapper instructions must retain five-word argument preparation."""
import json
from tools.experiments import game_vertex_colour_blend_151739b0_match as p
from tools.tests import game_vertex_colour_blend_151739b0_callers as c
from tools.tests import game_vertex_colour_blend_151739b0_guest as q
def main():
 target=q.streams()[1];out=[]
 cases=[('global_mode',c.Case(caller=0,weight=256,selector=255),5,0x24050001),('actor_mode',c.Case(caller=1,weight=256,selector=255),19,0x24050000),('lookup_byte_width',c.Case(caller=1,lookup_raw=0x12340001),5,0x00c02025)]
 for label,case,index,word in cases:
  entry,body=c.body(case);bad=body[:];bad[index]=word
  try:c.Machine(case,target,caller=bad).run()
  except AssertionError:out.append(dict(label=label,index=index,rejected=True))
  else:raise AssertionError(('Ineffective caller control',label))
 (p.O/'caller-controls.json').write_bytes((json.dumps(dict(function=p.FN,controls=out,source_installed=False,matching_credit=0),indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
