"""Original 10-word group-controller loop with connected root and real helper."""
from tools.tests.game_path_lengths_15020388_match_model import *
from dataclasses import replace
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
START=0x1501D9D4;END=0x1501D9FC;LIMIT=0x130000
ROM=(R/'conker/conker.us.bin').read_bytes()
class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:
            self.root_calls.append(tuple(self.arguments(2)));self.calls.append((t,tuple(self.arguments(2))))
        else:super().record_call(t)
def execute(words,c,limit):
    initial=fixture(c);initial[LIMIT]=limit
    for i in range(limit):
        put(initial,COUNTS+64*c.group+2*i,c.count,2)
        put(initial,RECORDS+512*c.group+64*i+4,ITEMS+64*i)
        put(initial,0x800C3868+120*c.group+4*i,KEYS)
    expected=dict(initial);wanted=[]
    for i in range(limit):
        expected,child_calls=reference(expected,replace(c,index=i));wanted.append((ENTRY,(i,c.group)));wanted.extend(child_calls)
    window=struct.unpack_from('>10I',ROM,START-0x15000000+0x2D4B0)
    assert window[3]==0x0D4080E2 and window[4]==0x02A02825
    m=Caller(words,initial,c);m.entry=START;m.root_calls=[]
    for i,w in enumerate(window):m.code[START+4*i]=w
    m.code[END]=0;m.code=WindowCode(m.code,m);m.code.ends=(END,)
    m.r[16]=0;m.r[17]=LIMIT;m.r[21]=c.group;m.r[29]=STACK+c.phase
    m.before_window=m.r[:];m.before_window_f=m.f[:]
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('No caller continuation')
    assert public(m.memory)==public(expected),(c,limit,'public')
    assert m.calls==wanted and m.root_calls==[(i,c.group)for i in range(limit)],(c,limit,m.calls,wanted)
    assert m.r[16]==limit and all(m.r[i]==m.before_window[i]for i in(17,18,19,20,21,22,23,28,29,30))and m.f[20:]==m.before_window_f[20:]
    return m
def main():
    dest=O/'callers-v34.json';assert not dest.exists();truth,raw=roots();fit=tuple(bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS));assert truth==fit
    parent=(O/'original-parent-func_1501D348.bin').read_bytes();assert len(parent)==473*4 and parent==ROM[0x4A7F8:0x4A7F8+len(parent)] and struct.unpack_from('>I',parent)[0]==0x27BDFF88
    count=0
    for group,limit,keycount,flags,phase in itertools.product((0,1),(0,1,3),(1,2,3),(0,1,2),(0,8)):
        c=Case(count,keycount,count%4,flags,group,0,phase);a,b,f=[execute(w,c,limit)for w in(truth,raw,fit)]
        assert public(a.memory)==public(b.memory)==public(f.memory)
        assert(a.memory,a.r,a.f,a.trace,a.calls,a.hi,a.lo)==(f.memory,f.r,f.f,f.trace,f.calls,f.hi,f.lo);count+=1
    row=dict(passed=True,cases=count,runs=3*count,authentic_window=dict(parent='func_1501D348',start=hex(START),end=hex(END),words=10,JAL=hex(0x1501D9E0),full_parent_words=473,full_parent_frame=120),two_integer_GPR_arguments_actual_JAL_delay_and_unsigned_group_count_reload=True,complete_parent_ROM_verified=True,real_root_and_real_child_connected=True,raw_public_model_and_saved_window_ABI_equal=True,original_fitted_complete_states_equal=True,full_parent_execution_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
