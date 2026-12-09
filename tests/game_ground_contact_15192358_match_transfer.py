"""Closed frame-role bijection and two independent load windows, all 137 words."""
from tools.tests.game_ground_contact_15192358_match_selection import *

def prove(a,b):
    assert len(a)==len(b)==137
    related,_,sites=transfer(a,{})
    assert related==b
    # No instruction uses SP except these classified address/frame operations.
    assert {i for i,_,_,_ in sites}=={i for i,w in enumerate(related) if i not in(0,136) and (w>>21&31)==29}
    assert [(i,w&65535) for i,w in enumerate(a) if w>>26==9 and w>>21&31==29 and w>>16&31!=29]==[(24,0x88),(68,0x7c),(127,0x88),(128,0x7c)]
    # Both local records keep their sizes, order, and 12-byte separation.
    assert map_offset(0x88,12)-map_offset(0x7c,12)==12
    assert 0x97-152==map_offset(0x97)-144==-1
    assert 0x9c-152==map_offset(0x9c,4)-144==4
    # Saved registers have the same physical roles and relative frame offsets.
    assert [a[i] for i in(1,3,4,132,133,134)]==[b[i] for i in(1,3,4,132,133,134)]
    for first in(52,84):
        block=a[first:first+5]
        assert sum(w>>26==15 for w in block)==2
        # Every LWC1 constant load is based on AT except the first-sample stack load.
        assert all((w>>21&31) in(1,29) for w in block if w>>26 in(35,49))
    return True

def main():
    dest=O/'transfer-v15.json';assert not dest.exists()
    raw=payload(RAW,FN);truth=payload(ORIGINAL,FN);layouts=[]
    for delta in(0,0x7ff0,0x8000,0xfff0,0x10004):layouts.append({n:(v+delta)&0xffffffff for n,v in SYMBOLS.items()})
    names=sorted({n for _,rows in raw[1].items() for _,n in rows if n.startswith('D_800A81')})
    for n in names:
        s=dict(SYMBOLS);s[n]=(s[n]+0x8004)&0xffffffff;layouts.append(s)
    controls=0
    for j,s in enumerate(layouts):
        a=tuple(bound_blob(*raw,s));b=tuple(bound_blob(*truth,s));assert prove(a,b)
        if j==0:
            for i in range(137):
                bad=list(a);bad[i]^=1
                try:prove(tuple(bad),b)
                except AssertionError:controls+=1
                else:raise AssertionError(('Ineffective stream control',i))
    report=dict(passed=True,complete_stream_words=137,stack_roles=len(STACK),all_stack_uses_classified=True,
        load_windows=2,symbol_layouts=len(layouts),individual_symbol_carry_names=names,effective_single_word_controls=controls,
        raw_precise_fault_equivalence_claimed=False,private_stack_pointer_alpha_renaming_requires_provider_record_contract=True,
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
