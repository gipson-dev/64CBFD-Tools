"""Connect the exact root and next-call argument delay to the authentic caller."""
from tools.tests.game_white_view_overlay_15172f70_match_model import *
from dataclasses import replace
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOW=0x15019B28;NEXT=0x15181EE0
class Caller(Oracle):
    def __init__(self,root,c,window=None):
        window=struct.unpack('>4I',(O/'original-caller-window-v11.bin').read_bytes())if window is None else window
        FactoryOracle.__init__(self,window,fixture(c),c,entry=WINDOW,s={},arguments=(0x12345678,),connected={})
        self.code.update(zip(range(ENTRY,ENTRY+len(root)*4,4),root));self.r[2]=c.output;self.before=self.r[:];self.before_f=self.f[:];self.fcsr=self.initial_fcsr=c.fcsr
        self.code=WindowCode(self.code,self);self.code.ends=()
    def record_call(self,t):
        assert t in(ENTRY,NEXT),hex(t);a=tuple(self.arguments(1));self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==ENTRY:assert a==(self.case.output,),('actual root argument delay',a)
        else:assert a==(self.expected_end,),('actual forwarding delay',a,self.expected_end)
    def hook(self,t):assert t==NEXT;raise WindowBoundary
def execute(root,c,window=None):
    initial=fixture(c);want,end,trace=reference(initial,c);m=Caller(root,c,window);m.expected_end=end
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Next provider boundary did not fire')
    assert m.calls==[(ENTRY,(c.output,)),(NEXT,(end,))]and m.r[2]==m.r[4]==end
    assert m.memory==want and [e for e in m.trace]==trace
    assert m.r[29]==m.before[29]and m.r[16:24]==m.before[16:24]and m.r[28]==m.before[28]and m.r[30]==m.before[30]and m.f[20:]==m.before_f[20:]and m.fcsr==c.fcsr
    assert m.r[31]==WINDOW+16
    return m
def main():
    dest=O/'callers-v12.json';assert not dest.exists()and json.loads((O/'caller-owner-v11.json').read_bytes())['passed']
    truth=struct.unpack('>219I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v7-owner.o',FN),SYMBOLS));fitted=tuple(bound_blob(*payload(O/'selected-v10-generated.o',FN),SYMBOLS));assert truth==raw==fitted
    values=[Case().values,(bits(-0.5),bits(1023.),bits(2147483648.),bits(4294967040.)),(0x7F800000,0x7FC12345,0xBF800000,0xFF800000),(bits(0.25),bits(1.5),bits(1024.),bits(292.))]
    rows=[Case(alpha=a,values=v,phase=p,fcsr=f,seed=i)for i,(a,v,p,f)in enumerate(itertools.product((0,1,127,255),values,(0,8),(0,0xA5A50003)))]
    for c in rows:
        machines=[execute(words,c)for words in(truth,raw,fitted)];assert state(machines[0])==state(machines[1])==state(machines[2])
    controls=[];good=struct.unpack('>4I',(O/'original-caller-window-v11.bin').read_bytes())
    for i,name in((1,'root-input-delay'),(3,'returned-pointer-forward-delay')):
        bad=list(good);bad[i]=0x00002025;rejected=False
        try:execute(truth,Case(),tuple(bad))
        except(AssertionError,KeyError):rejected=True
        assert rejected,name;controls.append(dict(name=name,index=i,actual_delay_mutated=True))
    row=dict(passed=True,authentic_window_words=4,entry=hex(WINDOW),root_call_ROM='0x46FD8',next_provider=hex(NEXT),cases=len(rows),original_raw_fitted_runs=3*len(rows),five_argument_or_helpers_not_invented=True,root_API='Gfx *(Gfx *)',returned_pointer_consumed_in_authentic_next_JAL_delay=True,both_stack_phases_and_all_caller_frame_bytes_preserved=True,all_GP_FP_RAM_traces_and_bounded_FCSR_states_literal_equal=True,effective_actual_delay_controls=controls,complete_original_parent175_words_and_canonical_pinned=True,next_provider_not_executed=True,full_parent_entry_or_hardware_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
