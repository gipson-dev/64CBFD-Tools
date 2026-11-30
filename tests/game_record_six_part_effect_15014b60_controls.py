"""Effective flag, width, sampling, loop, size, ownership and return controls."""
from tools.experiments import game_record_six_part_effect_15014b60_packet as target_packet
import json
from tools.tests import game_record_six_part_effect_15014b60_reference as g
def main():
 target_packet.prepare()
 words=g.streams()[1];controls=[]
 fixtures=[('missing-flag',0x35cf0004,lambda w:w&~4,g.Case()),('unsigned-coordinate',0x86790000,lambda w:(w&0x03ffffff)|(37<<26),g.Case(dims=(-32768,-17,31))),('wrong-sample-mask',0x314bffff,lambda w:(w&~65535)|32767,g.Case(counts=(65535,65535,65535),randoms=(1,1,1))),('wrong-angle-scale',0x3c0143b4,lambda w:w-1,g.Case()),('five-children',0x2a010006,lambda w:w-1,g.Case()),('wrong-child-slot',0xae220020,lambda w:w-4,g.Case()),('wrong-factory-class',0x2406002e,lambda w:w+1,g.Case()),('wrong-copy-size',0x24060048,lambda w:w-4,g.Case()),('missing-cleanup',0xc000000|((g.DELETE>>2)&0x3ffffff),lambda w:0,g.Case(outcome=0)),('wrong-return',0x24020001,lambda w:w-1,g.Case())]
 for label,match,change,c in fixtures:
  index=words.index(match);altered=words[:];assert change(match)!=match;altered[index]=change(match);m=g.Oracle(altered,c);failure=g.finish(m);model=g.Semantics(c);model.run()
  assert failure is not None or(g.public(m.memory),m.calls,m.observed,m.children,m.r[2])!=(g.public(model.m),model.calls,model.observed,model.children,1),('ineffective',label,index)
  controls.append(label)
 q=dict(effective_instruction_controls=controls,count=len(controls),all_ownership_and_padding_comparisons_effective=True,source_installed=target_packet.installed(),matching_credit=0)
 (g.O/'replay-guest-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
