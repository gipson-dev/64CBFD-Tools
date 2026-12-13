"""Three authentic argument/JAL/delay windows with independent prefix contracts."""
from tools.tests.game_orientation_matrix_150440a0_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
from tools.tests.game_orientation_matrix_150440a0_match_literal import LiteralCase

WINDOWS=(('func_15036310',0x15036450,0x1503648C,120),('func_1503CB98',0x1503CE58,0x1503CE7C,376),('func_150E4E04',0x150E5018,0x150E5058,360))

class Reached(WindowCode):
    reached=None
    def __getitem__(self,pc):
        if pc in self.ends:self.reached=pc
        return super().__getitem__(pc)

class Caller(Oracle):
    def record_call(self,t):
        if t==ENTRY:
            args=tuple(self.arguments(10));assert args==self.expected_arguments,('Authentic prefix supplied wrong arguments',self.window,args,self.expected_arguments)
            self.root_arguments=args;self.root_memory=dict(self.memory);self.root_registers=self.r[:];self.root_floats=self.f[:];self.calls.append((t,args));self.events.append(('CALL',t,args))
        else:super().record_call(t)

def prepare(words,original,window,rom):
    kind,start,call,frame=window;home=STACK+original.phase;eye,target,up=original.values[:3],original.values[3:6],original.values[6:9]
    if kind=='func_15036310':
        direction=tuple(sub(a,b)for a,b in zip(eye,target));targets=tuple(sub(a,b)for a,b in zip(eye,direction));root=LiteralCase((*eye,*targets,up[0],up[1],sub(up[2],0)),original.seed,original.phase,OUTPUT)
    elif kind=='func_1503CB98':root=LiteralCase(original.values,original.seed,original.phase,OUTPUT)
    else:root=LiteralCase((0,0,0,*target,0,bits(1.),0),original.seed,original.phase,home+0xD0)
    initial=fixture(root)
    try:reference(initial,root)
    except AssertionError:return None
    m=Caller(words,root,initial);m.entry=start;m.window=kind;m.expected_arguments=(matrix_address(root),*root.values);m.condition=True
    # Do not let the root constructor's convenient argument seeding substitute
    # for the actual caller stores or MFC1 instructions being exercised.
    for at in range(0,40,4):put(m.memory,home+at,0xD7A00000+at)
    m.r[4]=matrix_address(root)
    if kind=='func_15036310':
        for reg,value in((8,eye[0]),(10,up[2]),(4,0),(12,up[1]),(16,direction[0]),(0,direction[1]),(18,direction[2])):m.f[reg]=value
        for at,value in((0x60,eye[1]),(0x64,eye[2]),(0x1C,up[0]),(0x74,matrix_address(root))):put(m.memory,home+at,value)
        m.r[5:8]=[0xD0123405,0xD0123406,0xD0123407]
        writes=((0x20,root.values[7]),(0x6C,root.values[7]),(0x24,root.values[8]),(0x10,root.values[3]),(0x70,root.values[8]),(0x14,root.values[4]),(0x18,root.values[5]))
    elif kind=='func_1503CB98':
        for reg,value in((20,eye[0]),(24,eye[1]),(22,eye[2]),(0,target[0]),(12,target[1]),(2,target[2])):m.f[reg]=value
        for at,value in((0x168,up[0]),(0x16C,up[1]),(0x170,up[2])):put(m.memory,home+at,value)
        m.r[5]=0xD0123405;m.r[6]=eye[1];m.r[7]=eye[2];m.r[21]=matrix_address(root)
        writes=tuple((0x10+4*i,v)for i,v in enumerate((*target,*up)))
    else:
        for reg,value in((16,target[0]),(2,target[1]),(18,target[2])):m.f[reg]=value
        m.r[4:8]=[0xD0123404,0xD0123405,0xD0123406,0xD0123407]
        writes=((0x10,target[0]),(0x14,target[1]),(0x18,target[2]),(0x11C,target[1]),(0x120,target[0]),(0x118,target[2]),(0x1C,0),(0x24,0),(0x20,bits(1.)))
    prefix=dict(m.memory)
    for at,value in writes:put(prefix,home+at,value)
    at=start-0x15000000+0x2D4B0;window_words=struct.unpack_from('>%dI'%((call+8-start)//4),rom,at);assert window_words[-2]==0x0D411028
    m.code.update(zip(range(start,call+8,4),window_words));m.code[call+8]=0;m.code=Reached(m.code,m);m.code.ends=(call+8,);before=m.r[:]
    return m,root,prefix,before,window_words

def execute(words,c,window,rom,bad=False):
    prepared=prepare(words,c,window,rom)
    if prepared is None:return None
    m,root,prefix,before,window_words=prepared;kind,start,call,frame=window
    if bad:
        old=m.code[call+4];m.code[call+4]=old+4
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('Authentic caller return boundary not reached')
    assert m.code.reached==call+8 and m.r[31]==call+8
    assert m.root_memory==prefix,('Caller prefix memory contract',kind)
    want,calls,observations=reference(prefix,root);assert wire(m.memory,root)==wire(want,root)
    assert m.calls==[(ENTRY,m.expected_arguments),*calls]and m.observations==observations
    assert all(m.r[i]==before[i]for i in(2,*range(16,24),28,29,30))and m.f[1]==m.before_f[1]and m.f[20:]==m.root_floats[20:]
    home=STACK+c.phase;output=matrix_address(root)
    assert all(m.memory[a]==v for a,v in prefix.items()if home+40<=a<home+frame and not output<=a<output+64),('Protected parent frame',kind)
    return m,len(window_words)

def main():
    dest=O/'callers-v13.json';assert not dest.exists();prep=json.loads((O/'preparation-v3.json').read_bytes());rom=(R/'conker/conker.us.bin').read_bytes()
    for name,pin in prep['complete_parent_images'].items():
        p=O/('original-parent-'+name+'.bin');at=int(pin['ROM'],0);assert sha(p)==pin['SHA256']and p.read_bytes()==rom[at:at+4*pin['words']]
    truth=struct.unpack('>135I',(O/'original-target.bin').read_bytes());raw=tuple(bound_blob(*payload(O/'candidate-v7-owner.o',FN),SYMBOLS));fit=tuple(bound_blob(*payload(O/'selected-v10-generic.o',FN),SYMBOLS));assert truth==raw==fit
    indices=(0,1,127,128,511,512,1023,1024,1535,2047,2560,3071,3072,3073,3090,3161,3255,3327,*range(3328,3335));rows=cases();counts={};controls=[];runs=0
    for window in WINDOWS:
        tested=0;count=None
        for index in indices:
            for phase in(0,8):
                c=replace(rows[index],phase=phase)
                for words in(truth,raw,fit):
                    out=execute(words,c,window,rom)
                    if out is not None:runs+=1;count=out[1]
                if out is not None:tested+=1
        assert tested;counts[window[0]]=dict(cases=tested,authentic_words=count,JAL=hex(window[2]),return_PC=hex(window[2]+8),parent_frame=window[3])
        try:execute(raw,rows[0],window,rom,bad=True)
        except AssertionError:controls.append(window[0])
        else:raise AssertionError(('Ineffective authentic delay argument-store control',window[0]))
    row=dict(passed=True,actual_JAL_ROM=prep['actual_aligned_direct_JAL_ROM'],complete_original_parents=prep['complete_parent_images'],windows=counts,cases=sum(r['cases']for r in counts.values()),original_raw_fitted_runs=runs,typed_matrix_plus_nine_float_arguments_verified=True,independent_actual_prefix_memory_and_input_math_contracts=True,all_matrix_bytes_canaries_sqrt_arguments_snapshots_parent_frame_saved_ABI_and_return_PC_equal=True,parent_argument_homes_SP0_through39_permitted_callee_spills=True,incidental_GPR2_FPR1_preserved=True,third_caller_fixed_origin_up_and_true_FP_branch_path_explicit=True,third_caller_private_matrix_suffix_cache_stores_modeled=True,effective_delay_argument_controls=controls,earlier_A0_or_GP6_GP7_selection_is_bounded_entry_state_not_full_parent_execution=True,source_installed=False,new_matching_credit=0);dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps({k:v for k,v in row.items()if k!='complete_original_parents'}),flush=True)

if __name__=='__main__':main()
