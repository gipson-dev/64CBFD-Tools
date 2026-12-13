"""Authentic six-argument caller setup, actual return branch and output copies."""
from tools.tests.game_actor_focus_query_15021db8_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
import inspect
ROM=(R/'conker/conker.us.bin').read_bytes()
START=0x15038670;END=0x150386E0;N=(END-START)//4
ns={};s=inspect.getsource(reference).replace('def reference(initial,c):','def window_reference(initial,c,args):').replace('arguments(c)','args');exec(compile(s,'<same-independent-reference-with-authentic-arguments>','exec'),globals(),ns);window_reference=ns['window_reference']
class Caller(Oracle):
    def record_call(self,t):
        assert t==ENTRY;args=tuple(map(U,self.arguments(6)));assert args==self.expected_args,(args,self.expected_args);self.calls.append((t,args));self.events.append(('CALL',t,args))
def execute(words,c,flag):
    c=replace(c,group=0,alias=0);initial=fixture(c);home=STACK+c.phase
    for off in range(-1024,1024):initial.setdefault(STACK+off,(off*17+c.seed*13+0xA5)&255)
    put(initial,home+0x270,OUTPUT+16);initial[0x800C3FFA]=flag
    m=Caller(words,initial,c);m.entry=START;m.r[16]=c.actor_index;m.r[2]=ACTORS+812*c.actor_index;m.r[31]=0x00315000
    expected_args=(home+0x1F8,home+0x1F4,home+0x1F0,OUTPUT+16,c.actor_index,0);m.expected_args=expected_args
    before=dict(m.memory)
    for off in(0x1F8,0x1F4,0x1F0):put(before,home+off,0)
    if not flag:before[ACTORS+812*c.actor_index+0x2CA]=0
    for off,v in((0xC8,0x00315000),(0x10,c.actor_index),(0x14,0),(0x78,ACTORS+812*c.actor_index),(0x274,c.actor_index)):put(before,home+off,v)
    expected,result,writes=window_reference(before,c,expected_args)
    # These are the two actual writes in the leaf's natural eight-byte frame.
    put(expected,home-4,c.actor_index);put(expected,home,home+0x1F8);put(expected,home+0x108,result)
    if result:
        put(expected,home+0xD8,read(expected,home+0x1F8));put(expected,home+0xDC,read(expected,home+0x1F4))
    window=struct.unpack_from('>%dI'%N,ROM,START-0x15000000+0x2D4B0);assert window.count(0x0D40876E)==1
    m.code.update(zip(range(START,END,4),window));m.code[END]=0;m.code=WindowCode(m.code,m);m.code.ends=(END,)
    m.before_window=m.r[:];m.before_window_f=m.f[:]
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missing caller boundary')
    assert m.memory==expected,(c,flag,'complete window memory',[(hex(p),m.memory.get(p),expected.get(p))for p in set(m.memory)|set(expected)if m.memory.get(p)!=expected.get(p)][:8])
    assert m.r[2]==result and read(m.memory,home+0x108)==result and m.calls==[(ENTRY,expected_args)]
    assert all(m.r[i]==m.before_window[i]for i in(*range(16,24),28,29,30))and m.f[20:]==m.before_window_f[20:]and m.r[31]==0x00315000
    return m
def main():
    dest=O/'callers-v19.json';assert not dest.exists()and json.loads((O/'objects-v17.json').read_bytes())['passed']
    prep=json.loads((O/'preparation-v3.json').read_bytes());pin=prep['complete_parent_images']['func_15038620'];data=(O/'original-parent-func_15038620.bin').read_bytes();offset=int(pin['ROM'],0)
    assert len(data)==4*1293 and data==ROM[offset:offset+len(data)]and hashlib.sha256(data).hexdigest()==pin['SHA256']
    jal=0x0D40876E;sites=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',ROM))if w==jal];assert sites==['0x65b64']
    truth,raw=roots();fitted=tuple(bound_blob(*payload(O/'selected-v17-generated.o',FN),SYMBOLS));assert truth==fitted
    rows=[Case(enabled=0),Case(count=0),Case(count=1,selected=0,kind=1),Case(count=1,selected=0,identity=0),Case(count=1,selected=0),Case(count=2,selected=1,primary=0,reference=-128,height=-32768),Case(count=2,selected=1,primary=254,reference=127,height=32767),Case(count=2,selected=1,fallback=0,reference=0),Case(count=2,selected=1,fallback=254,reference=-128,height=-32768)]
    checked=0
    for j,c in enumerate(rows):
        for phase,flag in itertools.product((0,8),(0,1)):
            c=replace(c,seed=j,phase=phase,actor_index=j%26)
            a,b,f=[execute(w,c,flag)for w in(truth,raw,fitted)]
            assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.trace,a.calls)==(f.memory,f.r,f.f,f.hi,f.lo,f.fcsr,f.trace,f.calls)
            checked+=1
    row=dict(passed=True,cases=checked,runs=3*checked,caller='func_15038620',complete_parent_words=1293,complete_parent_ROM_verified=True,authentic_window_start=hex(START),authentic_window_words=N,authentic_end=hex(END),six_full_word_O32_arguments_checked=True,actual_group_zero_stack_argument_and_actor_index_delay_store=True,return_value_branch_store_and_direct_output_copies_checked=True,entire_window_memory_and_saved_ABI_equal=True,original_fitted_complete_states_equal=True,nonzero_parent_RA_temporary_is_explicit_entry_precondition=True,full_parent_execution_or_parent_return_ABI_not_claimed=True,one_aligned_direct_caller_no_pointer_literals=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
