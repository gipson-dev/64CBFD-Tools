"""Execute the actual GNU-linked code across independent global placements."""
import json
from tools.experiments import game_framebuffer_outline_15040fcc_compile as q
from tools.tests import game_framebuffer_outline_15040fcc_guest as g
def main():
 rows=json.loads((q.O/'linked-rebases.json').read_bytes());executions=0
 for group in range(4):
  original=next(r for r in rows if r['group']==group and r['label']=='original');raw=next(r for r in rows if r['group']==group and r['label']=='raw-real-object');assert original['words']==raw['words'];s=original['places']
  for c in (g.Case(),g.Case(a=2,b=2,scratch=2,selector=1,width=0,column=0xffffff38),g.Case(width=1,column=0xffffffff),g.Case(selector=1,mode=1),g.Case(mode=2),g.Case(mode=3),g.Case(mode=4)):
   models=[g.run_one(row['words'],c,s=s,entry=original['entry']) for row in (original,raw)];assert g.full(models[0])==g.full(models[1]);executions+=2
 return q.report('rebased-guest-screen',dict(function=q.FN,executions=executions,placement_groups=4,actual_linked_raw_and_original_streams=True,legal_buffer_aliases_and_guest_global_overlaps=True,all_full_machine_states_equal=True,source_installed=False,matching_credit=0))
if __name__=='__main__':main()
