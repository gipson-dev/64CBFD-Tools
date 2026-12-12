"""Run all complete original/raw/fitted bodies and retain exact binary state checks."""
from tools.tests.game_sequence_samples_1501f72c_match_model import *
from concurrent.futures import ProcessPoolExecutor
import multiprocessing,time,traceback

def checked(c):
    try:
        a,b,f=[run(words,c)for words in roots()]
        assert a.memory==b.memory==f.memory,(c,'complete RAM')
        assert(a.r,a.f,a.hi,a.lo,a.condition,a.calls,a.trace)==(f.r,f.f,f.hi,f.lo,f.condition,f.calls,f.trace),(c,'literal fitted state')
        return dict(passed=True,events=len(a.calls),native_ordinary=native_ordinary(c),binary_uninitialized_return=c.flag!=0,zero_count=c.count==0)
    except Exception as error:
        return dict(passed=False,case=repr(c),error=str(error)[:1200],traceback=traceback.format_exc()[-1800:])

def main():
    dest=O/'guest-v19.json';assert not dest.exists()
    for name in('objects-v16','owner-sdk-v17','proof-v14','normalization-v15'):
        assert json.loads((O/(name+'.json')).read_bytes())['passed'],name
    started=time.monotonic();corpus=list(cases());totals=dict(cases=0,events=0,native_ordinary_cases=0,linear_binary_only_cases=0,zero_count_binary_only_cases=0)
    with ProcessPoolExecutor(max_workers=4,mp_context=multiprocessing.get_context('fork'))as pool:
        for result in pool.map(checked,corpus,chunksize=8):
            if not result['passed']:
                (O/'guest-failure-v19.json').write_text(json.dumps(result,indent=2)+'\n')
                raise AssertionError(result)
            totals['cases']+=1;totals['events']+=result['events'];totals['native_ordinary_cases']+=result['native_ordinary']
            totals['linear_binary_only_cases']+=result['binary_uninitialized_return'];totals['zero_count_binary_only_cases']+=result['zero_count']
            if totals['cases']%128==0:print(json.dumps(dict(stage='guest',**totals)),flush=True)
    row=dict(passed=True,**totals,executions=3*len(corpus),wire_bytes=WIRE_BYTES,raw_words=343,retail_words=344,frame=136,full_public_model_and_complete_original_raw_fitted_RAM_equal=True,original_fitted_all_GPR_FPR_HILO_condition_calls_trace_equal=True,all_saved_ABI_equal=True,public_float_words_compared_bit_exactly=True,no_float_or_pointer_masks=True,provider_mutation_modes=8,output_alias_modes=5,stack_phases=[0,8],full_word_unsigned_count_probes=[0,0x7FFF,0x8000,0xFFFF],native_ordinary_domain_excludes_linear_undefined_return_zero_count_wide_sparse_tables_and_guest_only_aliases=True,elapsed_seconds=time.monotonic()-started,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
