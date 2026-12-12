"""Run the original six-argument caller leg with the connected real child."""
from tools.tests.game_sequence_position_1501fc8c_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOW,END=0x1501F660,0x1501F698
PARENT_SLOT=0x12E000
class Caller(Oracle):
    def record_call(self,target):
        if target==ENTRY:self.calls.append((target,tuple(self.arguments(6))))
        else:super().record_call(target)
def execute(ws,c):
    memory=fixture(c);home=STACK+c.phase;delta=0x44
    put(memory,home+0xF4,c.index);put(memory,home+0x128,c.percentage);put(memory,home+0x2E0,c.group);put(memory,PARENT_SLOT,OUTPUT-delta)
    window=struct.unpack('>14I',(O/'original-caller-window-v14.bin').read_bytes());code=dict(zip(range(ENTRY,ENTRY+4*len(ws),4),ws));code[END]=0
    m=Caller(window,memory,c,entry=WINDOW,connected=code,arguments=(0,0,0,0));m.r[12:14]=[delta,PARENT_SLOT];m.r[14]=OUTPUT-delta;m.initial=dict(m.memory);before=m.r[:];before_f=m.f[:];m.code=WindowCode(m.code,m);m.code.ends=(END,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Original caller continuation not reached')
    expected,calls,time=reference(m.initial,c)
    assert public(m.memory)==public(expected),(c,'caller public bytes')
    assert m.calls[0]==(ENTRY,(c.index,c.percentage,OUTPUT,OUTPUT+4,OUTPUT+8,c.group))
    assert m.logical==calls and len(m.calls)==1+int(c.count>=2)
    assert m.r[12:14]==[delta,PARENT_SLOT]and m.r[29]==home and m.r[31]==home+0x268
    assert read(m.memory,home+0x9C)==delta and read(m.memory,home+0xA0)==PARENT_SLOT
    assert all(m.r[i]==before[i]for i in(*range(16,24),28,30))and m.f[20:]==before_f[20:]
    return m
def main():
    dest=O/'callers-v22.json';assert not dest.exists()and json.loads((O/'parent-v14.json').read_bytes())['passed'];programs=roots();n=0
    for count,flag,mode,group,index,phase in itertools.product((0,1,2,65535),(0,1),range(8),range(2),(0,1,29),(0,8)):
        c=Case(seed=n,group=group,index=index,count=count,flag=flag,frame=index&1,interval=n%3,mode=mode,phase=phase)
        a,b,d=[execute(ws,c)for ws in programs]
        assert(a.memory,a.r,a.f,a.calls,a.trace)==(d.memory,d.r,d.f,d.calls,d.trace)
        n+=1
    row=dict(passed=True,caller_cases=n,executions=3*n,original_caller_words=14,all_six_real_arguments_verified=True,real_delay_stack_store_and_both_continuation_reloads_verified=True,real_RA_private_role_restored=True,root_connected=True,whole_parent_701_words_retained_and_ROM_verified=True,whole_parent_execution_not_claimed=True,raw_public_and_fitted_literal_state_checked=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
