"""Run the complete original 34-word allocator wrapper with its actual copy extent."""
from tools.tests.game_particle_request_1518ca80_match_guest import *
ALLOC=0x15167a68;COPY=0x10023a10
class Connected(Machine):
    def __init__(self,words,c):
        provider=struct.unpack('>34I',(O/'func_15167D84-original-v3.bin').read_bytes())
        super().__init__(words,c,connected=dict(zip(range(FACTORY,FACTORY+136,4),provider)))
        self.service_calls=[];self.copy_packets=[]
    def record_call(self,target):
        if target==FACTORY:return super().record_call(target)
        assert target in (ALLOC,COPY),hex(target);args=tuple(map(U,self.arguments(6 if target==ALLOC else 3)))
        self.service_calls.append((target,args));self.events.append(('CALL',target,args))
        if target==COPY:self.copy_packets.append(data(self.memory,args[0],args[2]))
    def hook(self,target):
        if target==ALLOC:
            assert self.service_calls[-1]==(ALLOC,(5,1,80,0,255,1))
            effect(self.memory,self.c,self.root_home);self.clobber(OUTPUT if self.c.outcome else 0)
        else:
            assert target==COPY and self.service_calls[-1]==(COPY,(self.packet_address,OUTPUT+16,56))
            for i,value in enumerate(self.copy_packets[-1]):self.put(OUTPUT+16+i,value,1)
            self.clobber(0x8899abcd) # The wrapper must return its saved allocation.
def main():
    dest=O/'connected-v26.json';assert not dest.exists();programs=streams();cases=0;seen=set()
    for seed in range(96):
        c=Case(seed,(0,1,2,0x12340001)[seed%4],seed%3!=0,seed%4,(seed&1)*8,seed%7==0)
        initial=Connected(programs[0],c).initial;expected=reference(initial,c);models=[]
        for words in programs:
            model=Connected(words,c).run();model.verify(expected)
            wanted=[(ALLOC,(5,1,80,0,255,1))]
            if c.outcome:wanted.append((COPY,(model.packet_address,OUTPUT+16,56)))
            assert model.service_calls==wanted
            assert model.copy_packets==expected[2] if c.outcome else not model.copy_packets
            models.append(model)
        assert state(models[0])==state(models[2])
        assert models[0].service_calls==models[2].service_calls and models[0].copy_packets==models[2].copy_packets
        seen|=models[0].visits;cases+=1
    missing=[i for i in range(34) if FACTORY+4*i not in seen]
    # Only the nonzero alternate argument's kind-0x42 arm is excluded here.
    provider=struct.unpack('>34I',(O/'func_15167D84-original-v3.bin').read_bytes())
    result=dict(passed=True,cases=cases,executions=cases*3,complete_original_provider_words=34,
        original_provider_unvisited_indices=missing,unvisited_provider_words=[f'{provider[i]:08X}' for i in missing],
        coverage_from_original_program_only=True,all_root_words_visited=all(ENTRY+4*i in seen for i in range(138)),
        actual_allocator_six_arguments_copy56_and_marker_offset48_qualified=True,
        null_allocation_skips_copy_and_marker=True,wrapper_returns_saved_full_allocation_not_copy_result=True,
        root_forwards_full_nullable_provider_pointer_result=True,
        allocation_and_bcopy_are_explicit_bounded_services=True,
        packet_is_actual_56_byte_object_with_three_unspecified_padding_bytes=True,
        source_installed=False,matching_credit=0)
    assert result['all_root_words_visited']
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
