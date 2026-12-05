"""Effective semantic/private controls for the functional-memory proof."""
from pathlib import Path
import json,sys
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
from tools.tests import game_matrix_position_query_15037698_proof as proof
from tools.tests.game_matrix_position_query_15037698_programs import streams
def main():
    original,raw,_=streams();controls=[]
    find=lambda predicate:next(i for i,w in enumerate(raw)if predicate(w))
    store=find(lambda w:w>>26==57 and w>>21&31==2 and w&65535==44)
    home=find(lambda w:w>>26==43 and w>>21&31==29 and w>>16&31==4 and w&65535==104)
    orientation=find(lambda w:w>>26==57 and w>>21&31==29 and w&65535==0x48)
    mode=find(lambda w:w>>26==35 and w>>21&31==29 and w&65535==0x8c)
    branch=find(lambda w:w>>26==17 and w>>21&31==8)
    restore=find(lambda w:w>>26==35 and w>>16&31==31)
    for name,index,value in [('matrix-flag-address',store,raw[store]^4),('lost-actor-home',home,0),('lost-orientation-image',orientation,0),('wrong-mode-home',mode,raw[mode]^4),('upper-branch-reversed',branch,raw[branch]^(1<<16)),('wrong-return-save',restore,raw[restore]^4)]:
        changed=list(raw);changed[index]=value
        try:proof.prove(original,changed)
        except AssertionError as e:controls.append(dict(control=name,index=index,rejected=True,diagnostic=str(e)[:350]))
        else:raise AssertionError(('Ineffective structural control',name))
    out=dict(effective_controls=len(controls),controls=controls,source_installed=False,matching_credit=0)
    (O/'closed-proof-controls.json').write_text(json.dumps(out,indent=2)+'\n');print(json.dumps(dict(effective_controls=len(controls),all_rejected=True)),flush=True)

if __name__=='__main__':main()
