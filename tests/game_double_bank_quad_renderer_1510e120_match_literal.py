"""Check complete literal guest states, fired access cuts and frame aliases."""
from tools.tests.game_double_bank_quad_renderer_1510e120_match_model import *
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
def full_state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.condition,m.calls,m.boundary_wires,m.after_wires,m.trace,m.all_accesses,m.events)
def main():
    dest=O/'literal-v28.json';assert not dest.exists();a,b=original_words(),normal_words();assert a==b and struct.pack('>154I',*b)==(O/'original-target.bin').read_bytes()
    rows=[Case(active=0),Case(kind=0),Case(kind=0,texture_hit=1,color_hit=1,pattern=1),Case(kind=0,mutation=15,pattern=5,view=0xFFFF),Case(kind=1),Case(kind=1,texture_hit=1,color_hit=1,pattern=3),Case(kind=1,mutation=15,pattern=4,view=0xFFFF),Case(kind=2,pattern=2),Case(kind=255,pattern=3,texture_hit=1)]
    cuts=0
    for c in rows:
        pair=[Machine(w,c).run()for w in(a,b)];assert all(preserved(m)for m in pair)and full_state(pair[0])==full_state(pair[1])
        for cut in range(pair[0].all_accesses):
            ms=[Machine(w,c)for w in(a,b)]
            for m in ms:
                m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Cut did not fire',c,cut))
            assert full_state(ms[0])==full_state(ms[1]),(c,cut);cuts+=1
    aliases=0
    for off in(-8,-4,0,4,8,12,16,20,24,32,48,64):
        c=Case(kind=0,pattern=2,phase=8);out=STACK+c.phase+off;pair=[Machine(w,c,arguments=(out,RECORD,c.view)).run()for w in(a,b)]
        assert all(preserved(m)for m in pair)and full_state(pair[0])==full_state(pair[1]),off;aliases+=1
    bad=list(b);assert bad[5]==0xAFBF001C;bad[5]=0xAFB0001C;m=Machine(tuple(bad),rows[1])
    try:m.run()
    except AssertionError:rejected=True
    else:rejected=full_state(m)!=full_state(Machine(a,rows[1]).run())
    assert rejected
    row=dict(passed=True,whole154_word_slot_exact=True,body_words=154,alignment_words=0,complete_machine_runs=len(rows),fired_access_prefix_cuts=cuts,literal_private_frame_aliases=aliases,all_RAM_GPR_FPR_HI_LO_and_ordered_accesses_equal=True,effective_saved_RA_control=1,private_alias_fault_and_malformed_kind_checks_are_literal_guest_only=True,source_C_private_alias_fault_malformed_kind_semantics_not_claimed=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
