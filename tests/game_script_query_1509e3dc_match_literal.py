"""Literal padded retail: complete states, fired access cuts and private frame aliases."""
from tools.tests.game_script_query_1509e3dc_match_model import *
def main():
    dest=O/'literal-v37.json';assert not dest.exists()and json.loads((O/'objects-v22.json').read_bytes())['passed'];a,b=original_words(),normal_words();assert a==b
    text,functions,_=parse_object(O/'selected-v22-generated.o');start=functions[FN]['value'];assert struct.pack('>151I',*b)+text[start+604:start+612]==(O/'original-slot-v11.bin').read_bytes()
    corpus=[Case(k,p,1,out,255,8*(p&1),p%4)for k,p,out in ((-1,0,1),(0,3,1),(1,6,1),(5,2,1),(16,4,1),(18,2,0),(18,5,1),(19,7,0),(19,3,1),(20,1,1),(21,5,1))];cuts=0
    for c in corpus:
        pair=[Machine(w,c)for w in(a,b)]
        for m in pair:m.run();assert preserved(m)
        assert full_state(pair[0])==full_state(pair[1])
        for cut in range(pair[0].all_accesses):
            ms=[Machine(w,c)for w in(a,b)]
            for m in ms:
                m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Access cut did not fire',c,cut))
            assert full_state(ms[0])==full_state(ms[1]),(c,cut);cuts+=1
    aliases=0
    for offset in(0,4,8,12,16,20,24,28,32,36,40,48):
        c=Case(6,2,1,1,255,0,3);argp=STACK-24+offset;pair=[Machine(w,c,argp=argp)for w in(a,b)]
        for m in pair:m.run();assert preserved(m)
        assert full_state(pair[0])==full_state(pair[1]),offset;aliases+=1
    wrong=list(b);assert wrong[1]==0xafbf0014;wrong[1]=0xafb00014;bad=Machine(tuple(wrong),corpus[1])
    try:bad.run()
    except AssertionError:rejected=True
    else:rejected=full_state(bad)!=full_state(Machine(a,corpus[1]).run())
    assert rejected
    row=dict(passed=True,whole153_word_slot_byte_exact=True,body_words=151,alignment_words=2,complete_machine_runs=len(corpus),fired_access_prefix_cuts=cuts,literal_private_frame_aliases=aliases,all_RAM_GPR_FPR_HI_LO_and_ordered_accesses_equal=True,effective_saved_RA_control=1,source_C_private_alias_and_fault_semantics_not_claimed=True,FCSR_and_hardware_not_claimed=True,source_installed=False,matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
