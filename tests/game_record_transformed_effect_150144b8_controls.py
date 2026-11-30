"""Discriminate flags, signed gates, private pointers, ranges, FP ABI and payload."""
from tools.experiments import game_record_transformed_effect_150144b8_packet as target_packet
import json
from tools.tests import game_record_transformed_effect_150144b8_reference as g
def main():
    target_packet.prepare()
    words=g.streams()[1];controls=[]
    fixtures=[('missing-processed-flag',7,lambda w:w&~4,g.Case()),('unsigned-mode-gate',11,lambda w:(w&0x03ffffff)|(11<<26),g.Case(mode=0xffffffff)),('broken-private-workspace-closure',6,lambda w:w-4,g.Case()),('signed-remainder',56,lambda w:w-1,g.Case()),('wrong-range-byte',49,lambda w:(w&~65535)|127,g.Case(first=0xff00)),('wrong-reciprocal',109,lambda w:w-1,g.Case()),('wrong-atan-input',118,lambda w:(w&~65535)|8,g.Case()),('wrong-late-byte',128,lambda w:(w&~65535)|127,g.Case(second=0xffffffff)),('wrong-factory-class',147,lambda w:w+1,g.Case()),('wrong-return',159,lambda w:w+1,g.Case())]
    for label,index,change,c in fixtures:
        altered=words[:];assert change(altered[index])!=altered[index],label;altered[index]=change(altered[index]);m=g.Oracle(altered,c);failure=g.finish(m);model=g.Semantics(c,raw=True);model.run()
        assert failure is not None or(g.public(m.memory),m.calls,m.observed,m.r[2])!=(g.public(model.m),model.calls,model.observed,1),('ineffective control',label)
        controls.append(label)
    q=dict(effective_instruction_controls=controls,count=len(controls),source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-guest-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
