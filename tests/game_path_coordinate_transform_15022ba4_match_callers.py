"""Authentic group argument/delay and following live-count branch, not full parent."""
from tools.tests.game_path_coordinate_transform_15022ba4_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
START=0x1501D9CC;FALL=0x1501D9E0;TAKEN=0x1501D9FC
class ReachedCode(WindowCode):
    reached=None
    def __getitem__(self,pc):
        if pc in self.ends:self.reached=pc
        return super().__getitem__(pc)
class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:
            args=tuple(map(U,self.arguments(1)));assert args==(self.case.group,);self.calls.append((t,args));self.events.append(('CALL',t,args))
        else:super().record_call(t)
def execute(words,c,rom):
    initial=fixture(c)
    for delta in range(512,528):initial[STACK+delta]=(delta*17+c.seed*13+0xA5)&255
    want,calls,writes=reference(initial,c);m=Caller(words,c);m.memory=dict(initial);m.entry=START;m.r[16]=0;m.r[17]=0x800C363A+c.group;m.r[21]=c.group
    before=m.r[:];before_f=m.f[:];window=struct.unpack_from('>5I',rom,START-0x15000000+0x2D4B0);assert window==(0x0D408AE9,0x02A02025,0x922C0000,0x19800008,0x02002025)
    m.code.update(zip(range(START,FALL,4),window));m.code[FALL]=m.code[TAKEN]=0;m.code=ReachedCode(m.code,m);m.code.ends=(FALL,TAKEN)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Missing authentic caller boundary')
    assert public(m.memory)==public(want)and m.calls==[(ENTRY,(c.group,)),*calls],c
    assert m.r[12]==want[0x800C363A+c.group]and m.r[4]==0 and m.r[31]==START+8,c
    assert m.code.reached==(TAKEN if not m.r[12]else FALL),(c,m.code.reached)
    assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30))and m.f[20:]==before_f[20:]
    # The callee may use its ABI argument home, but the rest of this live
    # parent's frame is retained. Private callee spills need not match raw C.
    home=STACK+c.phase;assert all(m.memory[p]==initial[p]for p in range(home+16,home+512))
    return m
def main():
    dest=O/'callers-v37.json';assert not dest.exists()and json.loads((O/'objects-v31.json').read_bytes())['passed'];rom=(R/'conker/conker.us.bin').read_bytes();prep=json.loads((O/'preparation-v3.json').read_bytes());pin=prep['complete_parent_images']['func_1501D348'];data=(O/'original-parent-func_1501D348.bin').read_bytes();at=int(pin['ROM'],0);assert len(data)==4*473 and data==rom[at:at+len(data)]and hashlib.sha256(data).hexdigest()==pin['SHA256']
    sites=[hex(4*i)for i,(w,)in enumerate(struct.iter_unpack('>I',rom))if w==0x0D408AE9];assert sites==['0x4ae7c']
    truth=struct.unpack('>432I',(O/'original-target.bin').read_bytes());raw=bound_blob(*payload(O/'candidate-final-v23-owner.o',FN),dict(SYMBOLS,**{'.rodata':0x800969E0}));fitted=tuple(bound_blob(*payload(O/'selected-v31-generated.o',FN),SYMBOLS));assert truth==fitted
    rows=[Case(count=0),Case(kind=1),Case(kind=6,mode=0,lookup=0),Case(kind=6,mode=1,origin=0),Case(kind=6,mode=255),Case(kind=6,mutation=1),Case(kind=7,origin=0),Case(kind=7,mutation=3),Case(kind=7,mutation=4),Case(kind=7,mutation=5),Case(kind=7,preferred=7),Case(kind=7,alias=1)]
    checked=0
    for j,c in enumerate(rows):
        for g,phase in itertools.product((0,1),(0,8)):
            c=replace(c,seed=j,group=g,phase=phase);a,b,f=[execute(words,c,rom)for words in(truth,raw,fitted)]
            assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.trace,a.calls,a.current_pc)==(f.memory,f.r,f.f,f.hi,f.lo,f.fcsr,f.trace,f.calls,f.current_pc);checked+=1
    row=dict(passed=True,cases=checked,runs=3*checked,caller='func_1501D348',complete_parent_words=473,complete_parent_ROM_verified=True,authentic_window_start=hex(START),authentic_window_words=5,branch_boundaries=[hex(FALL),hex(TAKEN)],one_full_word_group_argument_from_saved_S5_delay_checked=True,actual_post_call_unsigned_count_branch_and_delay_checked=True,all_public_bytes_calls_parent_frame_and_saved_ABI_equal=True,original_fitted_complete_literal_states_equal=True,parent_does_not_read_V0_before_next_child_call=True,original_void_API_supported=True,full_parent_execution_or_parent_return_ABI_not_claimed=True,one_aligned_direct_caller_no_pointer_literals=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
