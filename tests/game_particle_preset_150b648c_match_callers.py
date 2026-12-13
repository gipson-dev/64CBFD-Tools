"""Execute the authentic event-byte delay, root, branch delay and return epilogue."""
from tools.tests.game_particle_preset_150b648c_match_model import *
WINDOW=0x150252F4;EPILOGUE=0x150265B4;EVENT=0x30000
class Caller(Oracle):
    def __init__(self,root,c,window=None,epilogue=None):
        window=struct.unpack('>4I',(O/'original-caller-window-v12.bin').read_bytes())if window is None else window
        initial=fixture(c);initial.update({EVENT+i:(i*13+c.seed*7)&255 for i in range(32)});initial[EVENT+5]=c.preset&255;initial[EVENT+4]=(c.preset+17)&255
        code=dict(helper_code());code.update(zip(range(ENTRY,ENTRY+len(root)*4,4),root));original_epilogue=struct.unpack('>6I',(O/'original-caller-epilogue-v12.bin').read_bytes());epilogue=original_epilogue if epilogue is None else epilogue;code.update(zip(range(EPILOGUE,EPILOGUE+24,4),epilogue))
        FactoryOracle.__init__(self,window,initial,c,entry=WINDOW,s={},arguments=(0xDEADBEEF,),connected=code);self.r[29]=c.stack+c.phase;self.r[18]=EVENT;self.before=self.r[:];self.before_f=self.f[:];self.snapshots=[];self.expected_saved={}
        self.window_entry_GP=self.r[:]
        for w in original_epilogue:
            if w>>26==35 and w>>21&31==29:
                reg=w>>16&31;value=self.r[31]if reg==31 else U(0xD0000000+reg+c.seed);put(self.memory,self.r[29]+(w&65535),value);self.expected_saved[reg]=value
        assert set(self.expected_saved)=={16,17,18,31},self.expected_saved
        # The inherited run gate checks function-entry ABI state, whereas this
        # window begins after the parent's real prologue and working assignments.
        # Keep both states explicit and seed its actual saved slots accordingly.
        for reg,value in self.expected_saved.items():self.before[reg]=value
        self.before[29]=self.window_entry_GP[29]+344
        self.initial=dict(self.memory)
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(self.arguments(1));assert a==(self.case.preset&255,),('real event-byte delay',a);self.calls.append((t,a));self.events.append(('CALL',t,a))
        else:super().record_call(t)
def execute(root,c,window=None,epilogue=None):
    c=replace(c,preset=c.preset&255);m=Caller(root,c,window,epilogue);want,calls,snapshot,value=reference(m.initial,c);m.run()
    assert m.calls==[(ENTRY,(c.preset,))]+calls and m.snapshots==[snapshot]
    assert m.r[2]==1 and m.r[29]==m.window_entry_GP[29]+344
    assert all(m.r[r]==v for r,v in m.expected_saved.items())and all(m.r[r]==m.before[r]for r in(19,20,21,22,23,28,30))and m.f[20:]==m.before_f[20:]
    assert wire(m.memory,c)==wire(want,c)and all(m.memory[m.window_entry_GP[29]+i]==m.initial[m.window_entry_GP[29]+i]for i in range(4,344))
    return m
def main():
    dest=O/'callers-v16.json';assert not dest.exists()and json.loads((O/'objects-v15b.json').read_bytes())['passed'];truth=struct.unpack('>148I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v11-owner.o',FN),SYMBOLS));fit=tuple(bound_blob(*payload(O/'selected-v15b-generated.o',FN),SYMBOLS));assert truth==raw==fit
    rows=[Case(i,i,8 if i&1 else 0,i%3,i%2)for i in range(256)]
    for c in rows:
        ms=[execute(words,c)for words in(truth,raw,fit)];assert state(ms[0])==state(ms[1])==state(ms[2])
    window=struct.unpack('>4I',(O/'original-caller-window-v12.bin').read_bytes());controls=[]
    for i,w,name in((1,0x92440004,'event-byte-offset-in-real-JAL-delay'),(3,0x00001025,'ignored-result-replaced-in-real-branch-delay')):
        changed=list(window);changed[i]=w
        try:execute(truth,Case(preset=1),tuple(changed))
        except(AssertionError,KeyError):pass
        else:raise AssertionError(('Ineffective caller control',name))
        controls.append(dict(name=name,index=i,real_delay_mutated=True))
    epilogue=list(struct.unpack('>6I',(O/'original-caller-epilogue-v12.bin').read_bytes()));index=next(i for i,w in enumerate(epilogue)if w>>26==35 and w>>16&31==16);epilogue[index]+=4
    try:execute(truth,Case(preset=1),epilogue=tuple(epilogue))
    except(AssertionError,KeyError):pass
    else:raise AssertionError('Ineffective original epilogue saved-slot control')
    controls.append(dict(name='actual-epilogue-saved-slot',index=index,real_epilogue_mutated=True))
    row=dict(passed=True,cases=256,original_raw_fitted_runs=768,all256_authentic_event_byte_values=True,authentic_window_words=4,authentic_original_epilogue_words=6,complete_parent2032_words_ROM_pinned=True,full_parent_execution_not_claimed=True,parent_C_owner_unchanged_and_no_additional_matching_credit=True,actual_four_saved_parent_registers_and344byte_frame_checked=True,all_tracked_GP_FP_RAM_trace_call_states_literal_equal=True,root_result_ignored_and_parent_returns1=True,effective_actual_delay_controls=controls,root_API='void(u8)',source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
