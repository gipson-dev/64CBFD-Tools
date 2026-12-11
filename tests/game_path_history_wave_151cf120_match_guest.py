from tools.tests.game_path_history_wave_151cf120_match_model import *
def main():
    from tools.tests.game_path_history_wave_151cf120_match_normalization import derive
    from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
    dest=O/'guest-v35.json';assert not dest.exists()
    assert json.loads((O/'normalization-v34.json').read_bytes())['passed']
    original=original_words();raw=raw_words(26);normal=tuple(bound_blob((O/'derived-v34.bin').read_bytes(),{int(k):v for k,v in json.loads((O/'derived-v34-relocations.json').read_bytes()).items()},SYMBOLS));assert normal==original
    seen=set();count=0
    for c in corpus():
        values=[]
        for body in(original,raw,normal):
            m=Machine(body,c);m.run();assert preserved(m)and m.r[2]==1;values.append(m)
        assert public_state(values[0])==public_state(values[1]),c
        assert full_state(values[0])==full_state(values[2]),c
        seen.update(values[0].visits);count+=1
    assert len(seen)==152
    cuts=0
    for c in(Case(15,0,0,4),Case(27,63,0,16),Case(29,63,0,18)):
        good=reference(c)
        for cut in range(good.all_accesses):
            pair=[]
            for body in(original,normal):
                m=Machine(body,c);m.cut=cut
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError(('Access cut did not fire',c,cut))
                pair.append(m)
            assert full_state(pair[0])==full_state(pair[1]),(c,cut);cuts+=1
    c=Case(15,0,0,4);good=reference(c);wrong=list(original);assert wrong[1]==0xafb00048;wrong[1]=(wrong[1]&0xffff0000)|0x14
    bad=Machine(tuple(wrong),c)
    try:bad.run()
    except AssertionError as error:assert error.args==(('saved register',16),),error.args
    else:raise AssertionError('Saved-S0 control did not fire')
    assert public_state(bad)==public_state(good)and not preserved(bad)and full_state(bad)!=full_state(good)
    payload_bytes,refs=payload(O/'candidate-v26-owner.o',FN);changed=bytearray(payload_bytes);changed[0]^=1
    try:derive(bytes(changed),refs)
    except AssertionError:pass
    else:raise AssertionError('Bad raw-word fingerprint accepted')
    changed_refs=dict(refs);changed_refs[102*4]=[('R_MIPS_HI16','D_800AB018')]
    try:derive(payload_bytes,changed_refs)
    except AssertionError:pass
    else:raise AssertionError('Bad named binding accepted')
    row=dict(passed=True,cases=count,executions=count*3,reached_original_words=152,raw_public_bytes_returns_calls_provider_effects_equal=True,normalized_full_CPU_memory_private_stack_and_trace_equal=True,all_saved_GPR_FPR_and_SP_preserved=True,fired_complete_access_prefix_cuts=cuts,effective_publicly_invisible_saved_S0_control=1,effective_raw_word_and_binding_controls=2,actual_creator_capacity25_covered=True,both_stack_phases=True,all_public_regions_pairwise_disjoint_and_outside_stack=True,FCSR_hardware_and_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
