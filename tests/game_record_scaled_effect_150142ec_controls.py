"""Effective instruction mutations discriminate the gate, widths, ABI and return."""
from tools.experiments import game_record_scaled_effect_150142ec_packet as target_packet
import json
from tools.tests import game_record_scaled_effect_150142ec_reference as g
def main():
    target_packet.prepare()
    words=g.streams()[1];controls=[]
    fixtures=[('missing-processed-flag',7,lambda w:w&~4,g.Case()),('unsigned-mode-gate',10,lambda w:(w&0x03ffffff)|(11<<26),g.Case(mode=0xffffffff)),('ignored-context-gate',18,lambda w:w&~65535,g.Case(mask=4,selection=19)),('wrong-half-mask',30,lambda w:(w&~65535)|0x7fff,g.Case()),('wrong-factor-FPR',78,lambda w:(w&~(31<<16))|(12<<16),g.Case()),('wrong-factory-class',91,lambda w:w+1,g.Case()),('reversed-null-check',104,lambda w:(w&0x03ffffff)|(5<<26),g.Case(outcome=0)),('wrong-return',109,lambda w:w+1,g.Case())]
    for label,index,change,c in fixtures:
        altered=words[:];assert change(altered[index])!=altered[index];altered[index]=change(altered[index]);m=g.Oracle(altered,c);failure=g.finish(m)
        model=g.Semantics(c);model.run()
        assert failure is not None or(g.public(m.memory),m.calls,m.observed,m.r[2])!=(g.public(model.m),model.calls,model.observed,1),('ineffective control',label)
        controls.append(label)
    q=dict(effective_instruction_controls=controls,count=len(controls),source_installed=target_packet.installed(),matching_credit=0)
    (g.O/'replay-guest-controls.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
