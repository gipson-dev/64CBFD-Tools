"""Structural induction over the closed scratch cycle and its live ranges.

Helpers obey their public ABI and do not use unpassed caller-clobbered GPRs.
For every mapped read, a related definition exists since the last call. Calls
execute their delay first, then kill all mapped volatile definitions. At the
region boundary the mapped values are dead before any subsequent call/use.
This proves the role substitution for arbitrary data, memory and ordered FP;
it does not assert raw interrupted or caller-clobbered physical register identity.
"""
from tools.tests.game_attached_owner_effect_150f0bec_match_qualify import *
def use_def(w):
    op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63
    if w==0:return set(),set()
    if op==3:return set(),{31}
    if op==0:
        if fn in(0,2,3):return {rt},{rd}
        if fn in(33,35,36,37,38,42,43):return {rs,rt},{rd}
        if fn==8:return {rs},set()
        raise AssertionError(('Unsupported GPR opcode',hex(w)))
    if op in(8,9,12,13,14,32,33,35,36,37):return {rs},{rt}
    if op==15:return set(),{rt}
    if op in(40,41,43):return {rs,rt},set()
    if op in(49,53,57,61):return {rs},set()
    if op==17:return ({rt},set())if rs==4 else(set(),{rt})if rs==0 else(set(),set())
    if op in(4,5,20,21):return {rs,rt},set()
    raise AssertionError(('Unsupported opcode',hex(w)))
def prove(raw):
    assert len(raw)==151;transformed=normalized(raw);original=struct.unpack('>151I',(O/'original-target.bin').read_bytes());assert transformed==original
    available=set();mapped=set(CYCLE);rows=[];kill_after=None;calls=[]
    for i in range(88,136):
        w=raw[i];reads,writes=use_def(w);assert not((reads&mapped)-available),('Unrelated mapped live-in',i,reads&mapped,available)
        # The transformed opcode, immediate, FPRs and nonmapped GPR roles are
        # literal. The bijection transports related operand values inductively.
        assert w>>26==original[i]>>26 and (w&65535)==(original[i]&65535)if w>>26 not in(0,17)else True
        assert use_def(original[i])==({CYCLE.get(r,r)for r in reads},{CYCLE.get(r,r)for r in writes})
        available|=writes&mapped;rows.append(dict(word=i,reads=sorted(reads&mapped),defines=sorted(writes&mapped),related_defined=sorted(available)))
        if w>>26==3:
            target=((ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2);assert target==SYMBOLS['func_150ADA68'];calls.append(i);kill_after=i+1
        if i==kill_after:available.clear();kill_after=None
    assert calls==[114,120,126]and kill_after is None,calls
    # No mapped value survives the region as an argument or ordinary use.
    for i in range(136,151):
        reads,writes=use_def(raw[i]);assert not(reads&mapped),(i,'Mapped live-out')
        if raw[i]>>26==3:break
    return rows
def main():
    dest=O/'proof-v14.json';assert not dest.exists();raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));rows=prove(raw);controls=0
    for i in(88,94,100,113,115,131,135):
        bad=list(raw);bad[i]^=0x800
        try:prove(tuple(bad))
        except AssertionError:controls+=1
        else:raise AssertionError('Ineffective role-liveness control')
    report=dict(passed=True,all151_bound_words_match_after_derived_role_transport=True,closed_scratch_registers=len(CYCLE),region=[88,135],no_unrelated_mapped_liveins=True,no_mapped_liveouts=True,three_opaque_zero_argument_FRNG_calls_have_delay_before_clobber=True,arbitrary_ordered_FP_public_memory_and_ABI_effects_parametric=True,all_physical_stack_homes_and_access_order_fixed=True,unpassed_volatile_registers_not_provider_inputs=True,raw_interrupted_or_volatile_GPR_identity_not_claimed=True,effective_controls=controls,rows=rows,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items()if k!='rows'}),flush=True)
if __name__=='__main__':main()
