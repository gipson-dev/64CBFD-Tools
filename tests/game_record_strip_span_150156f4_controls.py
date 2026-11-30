"""Effective target width, threshold, endpoint, ABS and return mutations."""
from tools.experiments import game_record_strip_span_150156f4_packet as target_packet
import json
from tools.tests import game_record_strip_span_150156f4_reference as g
def main():
 target_packet.prepare()
 words=g.streams()[1];controls=[]
 fixtures=[('signed-gate',0x2dc10006,lambda w:(w&0x03ffffff)|(10<<26),g.Case(mode=11,index=0xffffffff)),('threshold',0x2dc10006,lambda w:w+1,g.Case(mode=11,index=6)),('unsigned-coordinate',0x86190000,lambda w:(w&0x03ffffff)|(37<<26),g.Case(dims=(-32768,0,0))),('wrong-selector',0xa3b90034,lambda w:w+1,g.Case()),('reverse-upper',0x4608303c,lambda w:0x4606403c,g.Case()),('missing-abs',0x46000005,lambda w:0,g.Case(endpoint=(0,g.bits(-100),0))),('wrong-flag',0xa3a00054,lambda w:w+1,g.Case()),('wrong-return',0x24020001,lambda w:w-1,g.Case(mode=11,index=0))]
 for label,match,change,c in fixtures:
  altered=words[:];altered[words.index(match)]=change(match);m=g.Oracle(altered,c);failure=g.finish(m);model=g.Semantics(c);model.run()
  assert failure is not None or(g.public(m.memory),m.calls,m.observed,m.r[2])!=(g.public(model.m),model.calls,model.observed,1),('ineffective',label);controls.append(label)
 q=dict(effective_instruction_controls=controls,count=len(controls),source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-guest-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
