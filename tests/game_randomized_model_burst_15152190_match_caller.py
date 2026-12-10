"""Run the complete actual 177-word caller with the candidate as a provider."""
from tools.tests.game_randomized_model_burst_15152190_match_guest import *
import importlib.util,itertools
def load(name,path):
    spec=importlib.util.spec_from_file_location(name,path);module=importlib.util.module_from_spec(spec);sys.modules[name]=module;spec.loader.exec_module(module);return module
def main():
    dest=O/'caller-v20.json';assert not dest.exists();p=O/'caller-reference-v26'
    from tools.tests import game_actor_emission_pair_150b0348_match_guest as oldguest
    from tools.tests import game_actor_emission_pair_150b0348_match_providers as old
    oldguest.O=p;oldguest.globals_bytes.cache_clear()
    for name in('guest-v9.json','providers-v16.json'):
        assert json.loads((p/name).read_bytes())['passed']
    root=struct.unpack('>177I',(O/'inventory-v3/func_150B0348.bin').read_bytes())
    assert struct.pack('>177I',*root)==(p/'original-target.bin').read_bytes()
    helperbase={old.EMISSION:struct.unpack('>224I',(p/'inventory-v3/func_15153634.bin').read_bytes()),old.COPY:struct.unpack('>11I',(p/'original-memcpy-v16.bin').read_bytes())}
    count=allocs=models=copies=0;seen=set()
    for sample,flags,phase,fail in itertools.product(range(6),(0,255),(0,8),range(3)):
        c=oldguest.Case(flags,0xa5c3e187,sample,0,phase);machines=[]
        for words in streams():
            helpers=dict(helperbase);helpers[ENTRY]=words
            m=old.Connected(root,c,helpers,fail).run().verify_connected();machines.append(m)
        a,b,d=machines
        assert old.fullstate(a)==old.fullstate(d)and a.trace==d.trace
        pub=lambda m:{at:v for at,v in m.memory.items()if not STACK+phase-2048<=at<STACK+phase+256}
        assert pub(a)==pub(b)and a.allocations==b.allocations and a.copies==b.copies
        assert [args[1:]for args in a.models]==[args[1:]for args in b.models]
        assert all(b.r[r]==b.before[r]for r in(*range(16,24),28,29,30))and b.f[20:]==b.before_f[20:]
        seen.update(a.visits);count+=1;allocs+=len(a.allocations)*3;models+=len(a.models)*3;copies+=len(a.copies)*3
    coverage={hex(at):sum(at+4*i in seen for i in range(n))for at,n in((0x150b0348,177),(ENTRY,228),(old.EMISSION,224),(old.COPY,11))}
    assert coverage['0x150b0348']==177 and coverage[hex(old.COPY)]==11
    result=dict(passed=True,cases=count,executions=count*3,complete_actual177_word_caller_connected=True,
      original_normalized_full_connected_state_and_trace_equal=True,raw_public_memory_model_arguments_and_saved_lifetimes_checked=True,
      raw_unwritten_descriptor_residue_and_private_stack_not_asserted_equal=True,coverage=coverage,
      allocator_entries=allocs,model_entries=models,memcpy_entries=copies,
      original224_word_neighbor_provider_and11_word_memcpy_connected=True,
      RNG_sine_heading_allocator_and_model_leaf_contracts_bounded=True,
      fourteen_other_callers_only_inventory_not_full_execution=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
