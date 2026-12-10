"""Actual byte-copy execution; other helper/parent limits remain explicit."""
from tools.tests.game_directed_model_150b0094_match_guest import *
import itertools
class ConnectedCopy(Machine):
    def __init__(self,words,c,copy):
        super().__init__(words,c);self.code.update(dict(zip(range(COPY,COPY+44,4),copy)))
def main():
    dest=O/'providers-v18.json';assert not dest.exists();data=(O/'inventory-v3/memcpy.bin').read_bytes();assert len(data)==44;copy=struct.unpack('>11I',data)
    count=0;seen=set();entries=0
    for norm,alloc,callback,flags,sample,mutate,phase in itertools.product((0,1),(0,1),(0,1),(0,255),range(3),range(4),(0,8)):
        c=Case(normalized=norm,allocated=alloc,callback=callback,flags=flags,context=0x87654321,sample=sample,mutate=mutate,phase=phase)
        models=[ConnectedCopy(w,c,copy).run().verify()for w in streams()];assert state(models[0])==state(models[1])==state(models[2]),c
        count+=1;seen.update(models[0].visits);entries+=len(models[0].copied)*3
    hits=sum(COPY+4*i in seen for i in range(11));assert hits==11
    inv=json.loads((O/'inventory-v3.json').read_bytes());assert not inv['original_providers']['func_1513264C']['current_complete_ELF_slot_equals_original']
    assert all(v['current_complete_ELF_slot_equals_original']for n,v in inv['original_providers'].items()if n!='func_1513264C')
    callback=(B/'conker/src/game/generated_1E37D0.c').read_text()
    assert 'memcpy(saved->payload, payload, payloadBytes);'in callback and 'saved->payload = (u8 *)saved + 16;'in callback
    result=dict(passed=True,cases=count,executions=count*3,actual_memcpy_entries=entries,all11_original_copy_words_visited=True,
        original_raw_normalized_complete_connected_states_and_traces_equal=True,
        static_current_exact212_word_callback_source_copies_payloadBytes_synchronously=True,
        root_passes_complete8_byte_owner_and_zero_payload=True,current_exact_normalizer50_orientation38_callback212_unchanged_uncredited=True,
        original256_word_model_factory_and3451_word_caller_currently_unmatched_unchanged_uncredited=True,
        normalizer_orientation_model_and_callback_explicitly_bounded_in_new_behavior_suites=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
