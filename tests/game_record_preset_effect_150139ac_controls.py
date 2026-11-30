from tools.experiments import game_record_preset_effect_150139ac_packet as target_packet
import json
from tools.tests import game_record_preset_effect_150139ac_reference as g
def main():
 target_packet.prepare()
 w=g.streams()[0];labels=[]
 for label,old,new,c in [('flag',0x35cf0004,0x35cf0000,g.Case(flag=0)),('mode',0x30580003,0x30580001,g.Case(mode=2)),('default-area',0x3c013f80,0x3c013f00,g.Case(mode=3)),('preset-field',0xc46a0004,0xc46a0000,g.Case()),('sound-flag',0x906f0033,0x906f0034,g.Case(spatial=0,sound=1)),('copy-size',0x24060070,0x2406006c,g.Case()),('factory-class',0x24060006,0x24060007,g.Case()),('return',0x24020001,0x24020000,g.Case())]:
  x=w[:];x[w.index(old)]=new;m=g.Oracle(x,c);failure=g.finish(m);model=g.Semantics(c);model.run();assert failure is not None or(g.public(m.memory),m.calls,m.observed,m.r[2])!=(g.public(model.m),model.calls,model.observed,1),label;labels.append(label)
 q=dict(count=len(labels),effective_instruction_controls=labels,source_installed=target_packet.installed(),matching_credit=0);(g.O/'replay-guest-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
