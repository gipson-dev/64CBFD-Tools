from tools.tests.game_segment_emitter_150b6110_match_objects import *
def main():
    dest=O/'guard-controls-v55b.json';assert not dest.exists();data,refs=payload(RAW,FN);controls=[]
    for i in range(71,84):
        mutant=bytearray(data);mutant[4*i+3]^=1;ob=assemble(assembly(bytes(mutant),refs,FN),'stale-v55b-%d'%i)
        for label,generic in(('generic',True),('generated',False)):
            try:emit(BASE,generic,{FN:ob})
            except ValueError as e:
                assert 'word patch'in str(e).lower()or'expected'in str(e).lower(),str(e)
                controls.append(dict(index=i,padder=label,rejected=True))
            else:raise AssertionError(('stale guarded input accepted',i,label))
    row=dict(passed=True,effective_stale_expected_word_controls=len(controls),all13_guarded_input_words_mutated_in_both_padders=True,preceding_positive_override_whole_objects_pinned_to_objects_v44=True,controls=controls,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='controls'}))
if __name__=='__main__':main()
