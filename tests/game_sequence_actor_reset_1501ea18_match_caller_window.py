"""Execute the sole retail call/delay leg with the complete connected reset."""
from tools.tests.game_sequence_actor_reset_1501ea18_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
WINDOW,CONTINUE=0x1501E8F8,0x1501E900
class Caller(Oracle):
    def record_call(self,target):
        if target==ENTRY:self.calls.append((target,tuple(self.arguments(1))))
        else:super().record_call(target)
def execute(ws,c):
    memory=fixture(c);code=dict(zip(range(ENTRY,ENTRY+4*len(ws),4),ws));code[CONTINUE]=0
    window=struct.unpack('>2I',(O/'original-caller-window-v14.bin').read_bytes()[:8]);m=Caller(window,memory,c,entry=WINDOW,connected=code,arguments=(0,));m.r[16]=c.group;before=m.r[:];before_f=m.f[:];m.initial=dict(m.memory);m.code=WindowCode(m.code,m);m.code.ends=(CONTINUE,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Retail caller continuation not reached')
    expected,calls,packets=reference(m.initial,c);assert public(m.memory)==public(expected)and m.calls==[(ENTRY,(c.group,))]+calls and m.packets==packets
    assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30))and m.f[20:]==before_f[20:]and m.r[31]==CONTINUE
    return m
def main():
    dest=O/'callers-v20.json';assert not dest.exists();programs=roots();count=0
    for group,mode,pattern,phase in itertools.product(range(2),range(8),range(6),(0,8)):
        c=Case(seed=count,group=group,parameter_a=0x3F000000,parameter_b=0xBF800000,mode=mode,pattern=pattern,result_seed=count,cursor=19,phase=phase)
        a,b,d=[execute(ws,c)for ws in programs];assert(a.memory,a.r,a.f,a.calls,a.packets,a.trace)==(d.memory,d.r,d.f,d.calls,d.packets,d.trace)==(b.memory,b.r,b.f,b.calls,b.packets,b.trace);count+=1
    row=dict(passed=True,caller_cases=count,executions=3*count,original_call_and_delay_words=2,real_continuation='0x1501E900',next_two_real_words_inspected_not_executed=True,next_call='func_1501E540',actual_group_argument_from_S0_and_void_return_verified=True,parent127_word_ROM_image_verified=True,whole_parent_execution_not_claimed=True,complete_child_and_all_saved_ABI_state_checked=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
