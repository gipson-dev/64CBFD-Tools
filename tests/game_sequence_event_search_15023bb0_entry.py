"""Actual instruction-prefix executions for the staged entry algebra and ABI home."""
import json,struct
from tools.experiments import game_sequence_event_search_15023bb0_match as p
from tools.tests import game_sequence_event_search_15023bb0_semantics as g
from tools.experiments.game_sequence_event_search_15023bb0_relation import prove
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
def prefix(words,c,root,stop):
    m=g.Machine(words,c);g.put(m.memory,g.root_at(c),root);m.code=WindowCode(m.code,m);m.code.ends=(stop,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missing entry boundary')
    assert stop in m.visits;return m
def main():
    raw,refs=p.payload(p.O/'selected-owner.o',p.FN);truth,tr=p.payload(p.O/'original-target.o',p.FN);edits,report=prove(raw,refs,truth,tr)
    left=g.bound_blob(raw,refs,g.SYMS);right=g.bound_blob(truth,tr,g.SYMS)
    values=[1,3,4,7,0x50000,0x7ffffff0,0x7fffffff,0x80000000,0xffffffe0,0xfffffffc,0xffffffff];seed=0xa51c0de
    for _ in range(245):seed=(seed*1664525+1013904223)&0xffffffff;values.append(seed or 1)
    cases=0
    for root in values:
        for count in (0,4,5,65535):
            c=g.Case(slot=cases&1,index=(0,29)[cases&1],limit=count,tag=g.S(root^0xf1234567),phase=8*(cases&1),previous=cases%7)
            a=prefix(left,c,root,g.ENTRY+28*4);b=prefix(right,c,root,g.ENTRY+27*4)
            assert a.memory==b.memory and a.trace==b.trace and a.f==b.f
            assert a.r[4]==b.r[4]==g.U(root+32) and a.r[5]==b.r[5]==32
            assert a.r[3]==b.r[7]==count and a.r[2]==b.r[2]==root
            assert all(a.r[i]==b.r[i] for i in (0,1,6,*range(9,32)))
            assert g.read(a.memory,g.STACK+c.phase+12)==g.read(b.memory,g.STACK+c.phase+12)==g.output_at(c)
            cases+=1
    bad=right[:];assert bad[5]==0xafa7001c;bad[5]=0xafa8001c
    try:g.verify(bad,g.Case())
    except AssertionError:bad_capture=True
    else:raise AssertionError('Early-role permutation control ineffective')
    report.update(function=p.FN,entry_cases=cases,entry_executions=cases*2,full_word_root_samples_including_wrap_checked=True,u32_ring_identity='((root+32) mod 2^32-root) mod 2^32 = 32',live_cursor_offset_count_root_saved_roles_equal=True,all_prefix_memory_and_accesses_equal=True,early_ABI_capture_corruption_rejected=bad_capture,raw_C_not_byte_exact=True,source_installed=False,matching_credit=0)
    (p.O/'entry-proof.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
