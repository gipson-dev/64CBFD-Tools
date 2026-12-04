"""Effective changes to storage, arguments, lifetime and control flow must fail."""
import json,struct
from tools.experiments import game_actor_corner_burst_1506e0ec_match as p
from tools.tests.game_actor_corner_burst_1506e0ec_proof import prove,raw_words
from tools.tests.game_actor_corner_burst_1506e0ec_programs import LABEL
def main():
    original=list(struct.unpack('>120I',(p.O/'original-target.bin').read_bytes()));raw=raw_words(LABEL);results=[]
    for name,index,mask in(('frame',0,8),('quad-base',4,4),('saved-register',9,1<<16),('matrix-pointer',43,4),('emitter-preset',101,1),('full-scale',91,4),('captured-height',30,4),('coefficient',29,4),('last-bound',23,4),('burst-target',63,1)):
        bad=list(raw);bad[index]^=mask
        try:prove(original,bad)
        except(AssertionError,IndexError,TypeError)as exc:results.append(dict(control=name,rejected=True,diagnostic=str(exc)[:140]))
        else:raise AssertionError(('Ineffective control',name))
    report=dict(effective_controls=results,source_installed=False,matching_credit=0);(p.O/'symbolic-controls.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
