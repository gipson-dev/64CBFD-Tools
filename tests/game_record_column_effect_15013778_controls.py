from tools.experiments import game_record_column_effect_15013778_packet as target_packet
import json
from tools.tests import game_record_column_effect_15013778_reference as g
def main():
 target_packet.prepare()
 words=g.streams()[2];controls=[]
 fixtures=[('zero-gate',0x50400072,lambda w:(w&0x03ffffff)|(21<<26),g.Case(height=0)),('unsigned-height',0x86020008,lambda w:(w&0x03ffffff)|(37<<26),g.Case(height=-3)),('wrong-reciprocal',0x3c013f80,lambda w:w-1,g.Case()),('unsigned-coordinate',0x860f0000,lambda w:(w&0x03ffffff)|(37<<26),g.Case(dims=(-32768,0,0))),('wrong-class',0x24060019,lambda w:w+1,g.Case()),('wrong-copy-size',0x24060034,lambda w:w-4,g.Case()),('missing-sound',0xc000000|((g.SOUND>>2)&0x3ffffff),lambda w:0,g.Case(outcome=0)),('wrong-return',0x24020001,lambda w:w-1,g.Case(height=0))]
 for label,match,change,c in fixtures:
  altered=words[:];altered[words.index(match)]=change(match);m=g.Oracle(altered,c);failure=g.finish(m);model=g.Semantics(c);model.run()
  assert failure is not None or(g.public(m.memory),m.calls,m.observed,m.r[2])!=(g.public(model.m),model.calls,model.observed,1),('ineffective',label);controls.append(label)
 q=dict(effective_instruction_controls=controls,count=len(controls),source_installed=target_packet.installed(),matching_credit=0);(g.O/'replay-guest-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
