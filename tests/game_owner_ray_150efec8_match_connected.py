"""Execute the original selector/RNG, factory and copy loop with a bounded allocator."""
from tools.tests.game_owner_ray_150efec8_match_guest import *
import tools.tests.game_owner_ray_150efec8_match_guest as g
from tools.tests.test_game_random_selector_outputs_match import next_seed,SEEDS
SEED=0x800885b0;RNG=0x150ada20;TABLE=0x800ab34c
elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,TABLE,4);PALETTE=elf[at:at+4]
def actual_result(c):return PALETTE[next_seed(SEEDS[c.seed%len(SEEDS)])&3]
p=TOOLROOT/'tests/game_actor_trail_player_effect_15194810_connected.py';text=p.read_text();tree=ast.parse(text)
node=next(n for n in tree.body if isinstance(n,ast.ClassDef) and n.name=='Connected');method=next(n for n in node.body if isinstance(n,ast.FunctionDef) and n.name=='execute')
s=ast.get_source_segment(text,method).replace('g.RNG','RNG')
exec(compile('class Instructions(Machine):\n'+''.join(' '+line+'\n' for line in s.splitlines()),'<qualified-retained-64-bit-RNG-instructions>','exec'))
class Connected(Instructions):
    def __init__(self,words,c,raw=False):
        code={}
        for name,entry,n in(('func_151D8FE0',SELECT,13),('func_151407D0',FACTORY,53),('memcpy',COPY,11)):
            blob=(O/(name+'-original-v3.bin')).read_bytes();assert len(blob)==n*4;code.update(zip(range(entry,entry+4*n,4),struct.unpack('>'+str(n)+'I',blob)))
        rom=(C/'conker.us.bin').read_bytes();blob=rom[0xdaed0:0xdaf18];assert len(blob)==72;code.update(zip(range(RNG,RNG+72,4),struct.unpack('>18I',blob)))
        super().__init__(words,c,raw=raw,connected=code);put(self.memory,SEED,SEEDS[c.seed%len(SEEDS)],8)
        for i,b in enumerate(PALETTE):self.memory[TABLE+i]=b
        self.initial=dict(self.memory);self.services=[]
    def record_call(self,t):
        if t==RNG:self.services.append((t,()));self.events.append(('SERVICE',t,()));return
        if t==ALLOCATOR:
            a=list(self.arguments(9));assert a[0]==self.descriptor;a[0]=DESC_TOKEN
            c=self.c;expected=(DESC_TOKEN,30,0,0,1,0,108,args(c)[6]&255,args(c)[7]);assert tuple(a)==expected,(a,expected)
            assert self.memory[self.descriptor+1]==3 and read(self.memory,self.descriptor+0x40)==(0xcd2002|0x40400000)
            self.services.append((t,tuple(a)));self.events.append(('SERVICE',t,tuple(a)));return
        if t==COPY and self.arguments(3)[2]==108:
            a=self.arguments(3);assert a==(output(self.c)+0x110,self.source,108)
            canonical=(a[0],SOURCE_TOKEN,108);self.services.append((t,canonical));self.events.append(('SERVICE',t,canonical));return
        super().record_call(t)
    def hook(self,t):
        assert t==ALLOCATOR,hex(t);allocation_effect(self.memory,self.c)
        if self.c.outcome:
            blob=bytes(self.memory[self.descriptor+i] for i in range(88))
            for i,b in enumerate(blob):self.memory[output(self.c)+0x18+i]=b
        self.clobber(output(self.c) if self.c.outcome else 0)
def fullstate(m):return state(m),m.services
def main():
    dest=O/'connected-v22.json';assert not dest.exists();g.callback_result=actual_result;programs=streams();seen=set();cases=0
    for seed in range(len(SEEDS)):
        for outcome in(0,1):
            for alias in(0,1):
                c=Case(seed,outcome,8,(seed&1)*8,alias,0,0);first=Connected(programs[0],c);expected=reference(first.initial,c);models=[]
                for j,w in enumerate(programs):
                    m=first if j==0 else Connected(w,c,raw=j==1);m.run();m.verify(expected);models.append(m);seen|=m.visits
                    assert read(m.memory,SEED,8)==next_seed(SEEDS[seed])
                    assert [t for t,_ in m.services]==[RNG,ALLOCATOR]+([COPY] if outcome else [])
                assert fullstate(models[0])==fullstate(models[2]);cases+=1
    coverage={hex(entry):sum(entry+4*i in seen for i in range(n)) for entry,n in((ENTRY,137),(SELECT,13),(RNG,18),(FACTORY,53),(COPY,11))}
    assert list(coverage.values())==[137,13,18,53,11],coverage
    report=dict(passed=True,cases=cases,executions=cases*3,original_helper_words=95,all_232_root_and_helper_words_visited=True,coverage=coverage,
        original_64_bit_seed_transition_and_selector_table_checked=True,original_53_word_factory_and_11_word_copy_loop_executed=True,
        allocator_typed_arguments_and_private_descriptor_mutation_checked=True,full_final_public_RAM_and_saved_GP_FP_and_pointer_return_equal=True,
        original_normalized_complete_state_equal=True,remaining_allocator_is_explicit_contract_with_original_88_byte_descriptor_copy=True,raw_indeterminate_padding_and_precise_fault_limits_unchanged=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
