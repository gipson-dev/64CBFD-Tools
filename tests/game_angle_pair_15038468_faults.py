"""Instruction-sized own-access cuts and explicit sparse/alignment model faults.

Raw fault PCs and scratch FPR state are deliberately not equated. Normalized
instructions are retail-identical. No portable C or hardware exception claim.
"""
from dataclasses import replace
from pathlib import Path
from tools.experiments import game_angle_pair_15038468_packet as target_packet
import json,sys
O=target_packet.OUT
from tools.experiments.game_angle_pair_15038468_programs import streams, COEFFICIENT
from tools.tests.game_angle_pair_15038468_reference import Case, Oracle, AccessBoundary, SparseFault, STACK, FIRST, SECOND, state, bits, pointers
def common(m):
    return(m.memory,m.r,m.f[20:],m.fcsr,m.condition,m.hi,m.lo,m.calls,m.call_observations,m.trace,m.fp_events)
def complete(m):return(common(m),m.f,m.current_pc,m.delay_of,m.all_accesses)
def run_fault(words,c,cut=None,remove=(),arguments=None):
    m=Oracle(words,c,arguments=arguments)
    for p in remove:m.memory.pop(p,None)
    m.cut=cut
    try:m.run();raise AssertionError('Expected modeled own-access fault')
    except (AccessBoundary,SparseFault)as e:return m,type(e).__name__,e.args
def main():
    target_packet.prepare()
    original,raw,normalized=streams();fixtures=[]
    for mode,phase in [(m,p)for m in(0,1,2,3,4,0xffffffff)for p in(0,8)]:
        fixtures.append(Case(mode=mode,phase=phase,alias=mode%6,effects=mode%4,fcsr=mode%4))
    for alias in range(10):fixtures.append(Case(mode=0 if alias&1 else 4,alias=alias,effects=4 if alias>=6 else 3,fcsr=alias%4))
    fixtures.extend([Case(first=bits(17.),second=bits(181.),returns=(bits(17.),bits(181.))),Case(first=bits(181.),second=bits(181.),returns=(bits(181.),bits(181.))),Case(effects=11,phase=8,fcsr=3)])
    groups=0;different_raw_PC=0;different_raw_scratch=0;paired=0
    for c in fixtures:
        full=Oracle(original,c).run();assert full.all_accesses==len(full.trace)
        paired+=sum(e[2]==8 for e in full.trace)
        for cut in range(full.all_accesses):
            results=[run_fault(w,c,cut=cut)for w in(original,raw,normalized)]
            a,b,z=[v[0]for v in results]
            assert all(v[1]=='AccessBoundary'for v in results)
            assert common(a)==common(b),(c,cut,'raw own-access-prefix state')
            assert complete(a)==complete(z),(c,cut,'normalized literal fault state')
            assert a.all_accesses==b.all_accesses==z.all_accesses==cut
            different_raw_PC+=int((a.current_pc,a.delay_of)!=(b.current_pc,b.delay_of));different_raw_scratch+=int(a.f[:20]!=b.f[:20]);groups+=1
    sparse=[]
    specifications=[
        ('coefficient-read',Case(mode=4),[COEFFICIENT],None),
        ('first-read-invalid-mode',Case(mode=4),[FIRST],None),
        ('first-store-valid-mode',Case(mode=0),[FIRST],None),
        ('second-read-invalid-mode',Case(mode=4),[SECOND],None),
        ('second-store-valid-mode',Case(mode=0),[SECOND],None),
        ('incoming-third-component',Case(mode=0),[STACK+16],None),
        ('incoming-mode',Case(mode=0),[STACK+20],None),
        ('paired-save-atomic-eight-bytes',Case(mode=0),[STACK-24+4],None),
        ('misaligned-first-output',Case(mode=4),[],(FIRST+2,SECOND,bits(3.),bits(4.),bits(5.),4)),
        ('misaligned-second-output',Case(mode=4),[],(FIRST,SECOND+2,bits(3.),bits(4.),bits(5.),4)),
    ]
    for label,c,remove,arguments in specifications:
        results=[run_fault(w,c,remove=remove,arguments=arguments)for w in(original,raw,normalized)]
        a,b,z=[v[0]for v in results]
        assert all(v[1]=='SparseFault'and v[2]==results[0][2]for v in results),(label,results)
        assert common(a)==common(b),(label,'raw sparse state')
        assert complete(a)==complete(z),(label,'normalized sparse state')
        sparse.append(dict(control=label,operation=results[0][2],raw_instruction_PC_equal=(a.current_pc,a.delay_of)==(b.current_pc,b.delay_of)))
    q=dict(access_fault_groups=groups,executions=groups*3+len(sparse)*3,fixture_paths=len(fixtures),all_own_access_cuts=True,paired_eight_byte_accesses_observed=paired,raw_PC_differences=different_raw_PC,raw_scratch_FPR_differences=different_raw_scratch,raw_complete_memory_all_GPRs_preserved_FPRs_modeled_FCSR_CC_HI_LO_calls_and_access_prefix_equal=True,normalized_literal_complete_fault_states_equal=True,sparse_cases=sparse,raw_EPC_scratch_FPR_or_hardware_MMU_trap_parity_claimed=False,portable_C_fault_semantics_claimed=False,source_installed=target_packet.installed(),matching_credit=0)
    (O/'faults.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
