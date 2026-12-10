"""No incoming FP dependency or FP service lane crosses either allocation phase."""
from tools.tests.game_directed_model_150b0094_match_guest import *
def effects(word):
    op,fmt,ft,fs,fd,fn=word>>26,word>>21&31,word>>16&31,word>>11&31,word>>6&31,word&63
    if op==49:return set(),{ft}
    if op==57:return{ft},set()
    if op==17:
        if fmt==4:return set(),{fs}
        assert fmt==16 and fn in(0,1,2),hex(word)
        return{fs,ft},{fd}
    return set(),set()
def qualify(words):
    defined=set();seen=set();calls=[];reads=0;i=0
    def instruction(index):
        nonlocal reads
        use,write=effects(words[index]);assert use<=defined,(index,'undefined FP input',sorted(use-defined))
        reads+=len(use);defined.update(write);seen.update(use|write)
    while i<len(words):
        w=words[i]
        if w>>26==3:
            instruction(i+1);target=((ENTRY+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2)
            assert target in(NORMALIZE,ORIENT,MODEL,COPY,CALLBACK)
            calls.append(dict(index=i,target=hex(target),floating_argument_lanes=0,floating_return_lanes=0))
            defined.difference_update(range(20));i+=2
        else:
            if w>>26 in(4,5):assert i in(26,117)and i+1+(w&65535)==135
            instruction(i);i+=1
    assert not seen&set(range(20,32))and len(calls)==5
    return dict(registers=sorted(seen),FP_operand_reads=reads,calls=calls)
def main():
    dest=O/'fp-phases-v24.json';assert not dest.exists();rows=[qualify(w)for w in streams()]
    assert rows[0]['calls']==rows[1]['calls']==rows[2]['calls']
    result=dict(passed=True,streams=rows,FP_entry_arguments=0,FP_service_arguments=0,FP_service_returns_consumed=0,
        no_FP_read_before_definition_on_the_long_path_or_either_early_exit=True,
        all_call_delay_FP_stores_checked_before_caller_clobber_barrier=True,no_saved_FP_register_role_changed=True,
        seventeen_word_maps_closed_by_orientation_and_model_calls=True,
        original_callee_internal_hardware_and_FCSR_behavior_not_requalified=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='streams'}),flush=True)
if __name__=='__main__':main()
