"""Connect both complete small retail wrappers, including their guest zero view."""
from tools.tests.game_oscillation_envelope_1512d748_match_guest import *
from dataclasses import replace
def main():
    dest=O/'caller-v61.json';assert not dest.exists()and json.loads((O/'guest-v60.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];elf=(B/'conker/build/conker.us.elf').read_bytes()
    original=struct.unpack('>142I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(RAW,FN),SYMBOLS));padded=tuple(bound_blob(*payload(O/'selected-v57-generic.o',FN),SYMBOLS));records=[];total=0
    for entry,count,kind in((0x15073078,11,0),(0x1507a878,12,1)):
        off=entry-0x15000000+0x2d4b0;blob=rom[off:off+4*count];at=elf_slot_offset(elf,entry,len(blob));assert elf[at:at+len(blob)]==blob
        words=struct.unpack('>%dI'%count,blob);call=[i for i,w in enumerate(words)if w==0x0c000000|((ENTRY>>2)&0x3ffffff)];assert len(call)==1
        after=words[call[0]+2:];assert len(after)==4 and after[0]>>16==0x8fbf and after[1]>>16==0x27bd and after[2:]==(0x03e00008,0),'Wrapper uses a result or changed return ABI'
        p=O/('caller-v61-%x.bin'%entry);assert not p.exists();p.write_bytes(blob)
        coverage=set();invocations=0
        indices=list(range(256))+([0xffffffff,0x7fffffff,0x80000000]if kind==0 else[])
        for index in indices:
            for gate in(0,1,255):
                c=Case(index,(5,7,9,11,30,20,10,40,7,3),slot=index%4,gate=gate,mode=1 if not kind else index&255,seed=index&255)
                initial=fixture(c);initial.update({i:initial[VIEW+i]for i in range(0x9a0)})
                put(initial,0x800d1580,index);initial[0x800d1890]=index&255;initial[0x800d1891]=c.mode
                class Caller(Machine):
                    def __init__(self,root):super().__init__(words,c,initial,entry=entry,args=(0x12345678,),connected=dict(zip(range(ENTRY,ENTRY+568,4),root)))
                    def record_call(self,t):
                        assert t==ENTRY;args=tuple(self.arguments(3));assert args==(0,U(c.index),U(c.mode)),args
                        self.calls.append((t,args));self.events.append(('CALL',t,args))
                models=[Caller(root).run()for root in(original,raw,padded)]
                expected=reference(c,initial);public=lambda m:{a:v for a,v in m.items()if not STACK-256<=a<STACK+256}
                for m in models:assert public(m.memory)==public(expected)and len(m.calls)==1
                assert models[0].memory==models[1].memory and full(models[0])==full(models[2])
                coverage.update(models[0].visits);invocations+=1;total+=1
        assert set(range(entry,entry+4*count,4))<=coverage
        records.append(dict(entry=hex(entry),words=count,all_original_words_visited=True,cases=invocations,original_SHA256=hashlib.sha256(blob).hexdigest(),literal_words=[hex(w)for w in words],return_ignored=True))
    result=dict(passed=True,cases=total,executions=total*3,complete_original_wrappers=records,all256_byte_presets_and_byte_modes=True,first_wrapper_full32bit_index=True,actual_argument_zero_preserved=True,guest_zero_view_addresses_backed_for_historical_wrapper_contract=True,null_view_not_claimed_defined_native_ISO_C=True,original_raw_padded_public_and_private_memory_equal=True,original_padded_complete_states_equal=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='complete_original_wrappers'}),flush=True)
if __name__=='__main__':main()
