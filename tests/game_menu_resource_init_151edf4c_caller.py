"""Original eleven-word selector gate and initializer call, bounded at next service."""
from pathlib import Path
import json,struct,sys
from tools.experiments import game_menu_resource_init_151edf4c_match as p
from tools.tests import game_menu_resource_init_151edf4c_models as e
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
PARENT=0x151de8f0;END=0x151de91c;SELECTOR=p.SYMBOLS['D_8008FDA4'];ENDS={END,0x151de944,0x151de97c};rom=(p.R/'conker/conker.us.bin').read_bytes();WINDOW=struct.unpack_from('>11I',rom,PARENT-0x15000000+0x2d4b0)
class Connected(e.Machine):
    def __init__(self,words,c,selector):
        memory=e.fixture(c);memory[SELECTOR]=selector;helpers=dict(zip(range(e.ENTRY,e.ENTRY+568,4),words));helpers.update({a:0 for a in ENDS});super().__init__(WINDOW,c,memory,entry=PARENT,connected=helpers);self.code=WindowCode(self.code,self);self.code.ends=ENDS;self.target_calls=0;self.initial=dict(self.memory)
    def record_call(self,t):
        if t==e.ENTRY:self.target_calls+=1;self.events.append(('INITIALIZER',t,()))
        else:super().record_call(t)
    def run(self):
        try:super().run()
        except WindowBoundary:return self
        raise AssertionError('Caller gate did not reach its original bounded continuation')
def main():
    programs=e.streams();count=0;seen=set()
    for c in e.corpus():
        for selector in(0,1,4,5,255):
            ms=[Connected(w,c,selector).run()for w in programs]
            for q in ms:
                want=e.reference(c,q.initial)if selector==0 else dict(memory=e.public(q.initial),calls=[],observations=[]);assert q.observable()==want and q.target_calls==(selector==0);assert q.r[29]==q.initial_gpr[29]-64 and q.f[20:]==q.initial_fpr[20:]
                for j in(*range(16,24),26,27,28,30):assert q.r[j]==q.initial_gpr[j]
                assert e.read(q.memory,q.r[29]+28)==q.initial_gpr[31]
                assert q.r[31]==(END if selector==0 else q.initial_gpr[31])
            a,b=ms[0],ms[2];assert(a.memory,a.r,a.f,a.hi,a.lo,a.trace,a.calls,a.observations,a.target_calls)==(b.memory,b.r,b.f,b.hi,b.lo,b.trace,b.calls,b.observations,b.target_calls);seen|=a.visits&set(range(PARENT,END,4));count+=1
    assert len(seen)==11
    row=dict(cases=count,executions=count*3,original_selector_gate_window_words=11,all_window_words_reached=True,selectors=[0,1,4,5,255],void_initializer_call_has_no_formal_arguments_or_consumed_result=True,complete_public_memory_calls_owner_snapshots_and_parent_frame_save_equal=True,normalized_every_physical_state_and_access_equal=True,entire_parent_or_following_menu_service_execution_claimed=False,source_installed=False,matching_credit=0);(p.O/'caller-qualification.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
