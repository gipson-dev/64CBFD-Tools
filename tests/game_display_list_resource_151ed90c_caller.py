"""Original 18-word incoming window, both four-word calls and the live resource gate."""
from pathlib import Path
from dataclasses import replace
import json,struct,sys
from tools.experiments import game_display_list_resource_151ed90c_match as p
from tools.tests import game_display_list_resource_151ed90c_models as e
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
PARENT=0x151eb5a0;END=0x151eb5e8;SLOT=0x80090058
rom=(p.R/'conker/conker.us.bin').read_bytes();WINDOW=struct.unpack_from('>18I',rom,PARENT-0x15000000+0x2d4b0)

class Connected(e.Machine):
    def __init__(self,words,c,gate):
        memory=e.fixture(c);memory.update({SLOT+j:0xa5 for j in range(8)});e.put(memory,SLOT,gate);e.put(memory,SLOT+4,0x87654321)
        helpers=dict(zip(range(e.ENTRY,e.ENTRY+588,4),words));super().__init__(WINDOW,c,memory,entry=PARENT,connected=helpers);self.code=WindowCode(self.code,self);self.code.ends={END};self.parent_calls=[];self.leaf_starts=[];self.leaf_results=[];self.r[2]=0x345678;self.initial=dict(self.memory)
    def record_call(self,t):
        if t==e.ENTRY:
            self.allocations=0;self.parent_calls.append(tuple(map(e.U,self.arguments(4))));self.leaf_starts.append(dict(self.memory));self.events.append(('CONSTRUCTOR',t,self.parent_calls[-1]))
        else:super().record_call(t)
    def run(self):
        try:super().run()
        except WindowBoundary:return self
        raise AssertionError('Incoming window did not reach its original boundary')

def main():
    programs=e.streams();seen=set();count=0
    for index,base in enumerate(e.corpus()):
        # Focused allocation/failure and mutation cases; complete finite corpus is separate.
        if index%7:continue
        # The caller makes two independent private-buffer allocations. Reusing
        # destructive source aliases across both constructors is not its contract.
        c=replace(base,connected=True,alias=0)
        for gate in(0,0x76543210):
            ms=[Connected(w,c,gate).run()for w in programs]
            for q in ms:
                wantmem=e.public(q.initial);calls=[];observations=[]
                args=()if gate else((164,23,0,0x3f800000),(162,8,0,0x3f800000));assert q.parent_calls==list(args)
                for i,a in enumerate(args):
                    assert e.public(q.leaf_starts[i])==wantmem
                    leaf=e.reference(c,q.leaf_starts[i],a);wantmem=leaf['memory'];calls+=leaf['calls'];observations+=leaf['observations'];e.put(wantmem,SLOT+4*i,leaf['result'])
                assert q.observable()['memory']==wantmem and q.calls==calls and q.observations==observations
                assert q.r[16]==0x345678 and q.r[29]==q.initial_gpr[29] and q.f[20:]==q.initial_fpr[20:]
                for j in(17,18,19,20,21,22,23,26,27,28,30):assert q.r[j]==q.initial_gpr[j]
                assert q.r[31]==(q.initial_gpr[31]if gate else 0x151eb5e0)
            a,b=ms[0],ms[2];assert(a.memory,a.r,a.f,a.hi,a.lo,a.trace,a.calls,a.observations,a.parent_calls)==(b.memory,b.r,b.f,b.hi,b.lo,b.trace,b.calls,b.observations,b.parent_calls);seen|=a.visits&set(range(PARENT,END,4));count+=1
    assert len(seen)==18
    row=dict(cases=count,executions=count*3,original_incoming_window_words=18,all_window_words_reached=True,constructor_call_words=[[164,23,0,0x3f800000],[162,8,0,0x3f800000]],both_pointer_publications_and_preexisting_gate_qualified=True,original_19_instruction_identity_helper_connected=True,complete_public_memory_calls_owner_snapshots_and_saved_registers_equal=True,normalized_every_physical_state_and_access_equal=True,whole_561_word_parent_or_other_loader_helper_execution_claimed=False,source_installed=False,matching_credit=0);(p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
