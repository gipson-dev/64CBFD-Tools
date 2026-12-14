"""Prove the closed opening allocation without changing memory or FP operations."""
from tools.tests.game_crossing_effect_150e5fd0_match_qualify import *
def use_def(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if not w:return set(),set()
    if op==0:
        if fn in (0,2,3):return {rt},{rd}
        if fn in (33,35,36,37,38,42,43):return {rs,rt},{rd}
        if fn==8:return {rs},set()
        raise AssertionError(hex(w))
    if op in (8,9,10,12,13,14,32,33,35,36,37):return {rs},{rt}
    if op==15:return set(),{rt}
    if op in (40,41,43):return {rs,rt},set()
    if op in (49,53,57,61):return {rs},set()
    if op==17:return ({rt},set()) if rs==4 else (set(),{rt}) if rs==0 else (set(),set())
    if op in (1,6,7):return {rs},set()
    if op in (4,5,20,21):return {rs,rt},set()
    if op==3:return set(),{31}
    raise AssertionError(hex(w))
def prove(raw):
    assert normalized(raw)==struct.unpack('>152I',(O/'original-target.bin').read_bytes())
    available=set();mapped=set(CYCLE)
    for i in range(5,24):
        reads,writes=use_def(raw[i]);assert not((reads&mapped)-available),(i,reads,available)
        assert use_def(normalized(raw)[i])==({CYCLE.get(v,v)for v in reads},{CYCLE.get(v,v)for v in writes})
        assert raw[i]>>26 not in(2,3);available|=writes&mapped
    alive=set(mapped)
    for i in range(24,48):
        reads,writes=use_def(raw[i]);assert not(reads&alive),(i,reads,alive);alive-=writes
    assert not alive
def main():
    dest=O/'proof-v14.json';assert not dest.exists();raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));prove(raw);controls=0
    for i in(5,6,10,11,19,20,22,23):
        bad=list(raw);bad[i]^=0x800
        try:prove(tuple(bad))
        except AssertionError:controls+=1
        else:raise AssertionError('Ineffective role control')
    row=dict(passed=True,closed_four_GPR_cycle=CYCLE,region=[5,23],no_unrelated_liveins=True,all_mapped_values_dead_before_first_call=True,all152_words_derived=True,arbitrary_memory_FP_and_ABI_effects_parametric=True,physical_stack_homes_and_order_fixed=True,raw_interrupted_volatile_register_identity_not_claimed=True,effective_controls=controls,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
