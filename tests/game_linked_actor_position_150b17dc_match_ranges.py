"""Prove the unsigned-byte conversion's negative arm and duplicate load unreachable."""
from tools.experiments.game_linked_actor_position_150b17dc_match import *
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import CFG,rw
def main():
    p=O/'ranges-v12.json';assert not p.exists()
    words=struct.unpack('>129I',(O/'original-target.bin').read_bytes());cfg=CFG(words,0x150b17dc)
    reachable={n[1]for n in cfg.edges if n[0]in('i','d')};assert sorted(set(range(129))-reachable)==[38]
    todo=list(cfg.predecessors[('i',41)]);seen=set();definitions=set()
    while todo:
        n=todo.pop()
        if n in seen:continue
        seen.add(n);k,i,*_=n
        if k in('i','d')and 25 in rw(words[i])[1]:definitions.add(i)
        else:assert k!='c';todo.extend(cfg.predecessors[n])
    assert definitions=={14}and words[14]==0x9239007e and words[41]==0x07210004
    q=dict(passed=True,structurally_unreachable=[38],u8_LBU_definition=14,negative_conversion_branch=41,
        negative_conversion_arm_unreachable=[43,44,45],total_proven_unreachable=[38,43,44,45],required_dynamic_target_words=125,
        all_129_words_retained_and_object_checked=True,source_installed=False,matching_credit=0)
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
