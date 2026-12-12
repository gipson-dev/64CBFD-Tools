"""Authentic evaluator cache gate with the real segment root and coordinate child."""
from tools.tests.game_segment_cache_15020878_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
START=0x1501F820;END=0x1501F890;FRAMEOUT=0x130000
ROM=(R/'conker/conker.us.bin').read_bytes()
class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:self.root_calls.append(tuple(self.arguments(3)));self.calls.append((t,tuple(self.arguments(3))))
        else:super().record_call(t)
def execute(words,c,hit):
    initial=fixture(c);home=STACK+c.phase;runtime=RECORDS+2048*c.group+64*c.index
    initial[runtime+60]=(c.frame&255)if hit else((c.frame+1)&255)
    for offset,value in((0x84,c.frame),(0x98,FRAMEOUT),(0x88,c.index),(0x94,c.group),(0x8C,F(c.seed/8))):put(initial,home+offset,value)
    put(initial,FRAMEOUT,0x12345678)
    actual_hit=c.frame==initial[runtime+60]
    if actual_hit:expected=dict(initial);wanted=[]
    else:
        expected,children=reference(initial,c);wanted=[(ENTRY,(c.index,c.frame,c.group)),*children]
    put(expected,FRAMEOUT,c.frame)
    window=struct.unpack_from('>28I',ROM,START-0x15000000+0x2D4B0)
    assert window[20]==0x0D40821E and window[21]==0xE7AC008C and window[14]==0x5219000D
    m=Caller(words,initial,c);m.entry=START;m.root_calls=[]
    for i,w in enumerate(window):m.code[START+4*i]=w
    m.code[END]=0;m.code=WindowCode(m.code,m);m.code.ends=(END,)
    m.r[8]=4*c.group;m.r[16]=c.frame;m.f[12]=F(c.seed/8)
    m.before_window=m.r[:];m.before_window_f=m.f[:]
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('No authentic caller continuation')
    assert public(m.memory)==public(expected),(c,hit,'public')
    assert m.calls==wanted and m.root_calls==([]if actual_hit else[(c.index,c.frame,c.group)]),(c,hit,m.calls,wanted)
    assert all(m.r[i]==m.before_window[i]for i in(*range(16,24),28,29,30))and m.f[20:]==m.before_window_f[20:] and m.f[12]==m.before_window_f[12]
    return m
def main():
    dest=O/'callers-v28.json';assert not dest.exists();truth,raw=roots();fitted=tuple(bound_blob(*payload(O/'selected-v25-generated.o',FN),SYMBOLS));assert fitted==truth
    parent=(O/'original-parent-func_1501F72C.bin').read_bytes();assert len(parent)==344*4 and parent==ROM[0x4CBDC:0x4CBDC+len(parent)] and struct.unpack_from('>I',parent)[0]==0x27BDFF78
    choices=list(itertools.product((0,1),(False,True),(0,1,2,5),(0,1),(0,29),(0,8),(0,1)))
    count=0
    for j,(group,hit,keycount,flags,index,phase,frame)in enumerate(choices):
        if j%3:continue
        c=Case(j,keycount,j%4,flags,group,index,phase,frame)
        a,b,f=[execute(w,c,hit)for w in(truth,raw,fitted)]
        assert public(a.memory)==public(b.memory)==public(f.memory)
        assert(a.memory,a.r,a.f,a.trace,a.calls,a.hi,a.lo)==(f.memory,f.r,f.f,f.trace,f.calls,f.hi,f.lo);count+=1
    for frame in(255,256,65534):
        c=Case(count,2,0,1,1,29,8,frame)
        for hit in(False,True):
            a,b,f=[execute(w,c,hit)for w in(truth,raw,fitted)];assert public(a.memory)==public(b.memory)==public(f.memory);count+=1
    row=dict(passed=True,cases=count,runs=3*count,authentic_window=dict(parent='func_1501F72C',start=hex(START),end=hex(END),words=28,JAL='0x1501F870',full_parent_words=344,full_parent_frame=136),three_integer_GPR_arguments_unsigned_cached_byte_and_real_delay_store=True,cache_hits_and_misses_and_full_width_frame_distinct=True,complete_parent_ROM_verified=True,real_root_and_real_child_connected=True,raw_public_model_and_saved_window_ABI_equal=True,original_fitted_complete_states_equal=True,full_parent_execution_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
