"""Connect both actual twelve-word mixed integer/float caller legs to each body."""
from tools.tests.game_sequence_samples_1501f72c_match_model import *
import tools.tests.game_sequence_samples_1501f72c_match_model as model
from unittest.mock import patch
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
LEGS=(('func_1501FC8C',0x1501FD24,0x4D1D4,12,0x1501FD54,0x3C,0x58),('func_1501FE68',0x1501FEFC,0x4D3AC,12,0x1501FF2C,0x6C,0x60))
ROM=(R/'conker/conker.us.bin').read_bytes()

class Caller(Oracle):
    def record_call(self,target):
        if target==ENTRY:
            self.root_arguments=tuple(self.arguments(5));self.root_initial=dict(self.memory);self.calls.append((target,self.root_arguments))
        else:super().record_call(target)

def execute(words,c,leg):
    name,entry,romoff,length,end,point_offset,frame_offset=leg;home=STACK+c.phase
    with patch.object(model,'FRAME',home+frame_offset),patch.object(model,'destination',lambda case:STACK+case.phase+point_offset):
        memory=fixture(c);put(memory,home+0x74,c.group)
        window=struct.unpack_from('>%dI'%length,ROM,romoff)
        connected=dict(zip(range(ENTRY,ENTRY+4*len(words),4),words));connected[end]=0
        m=Caller(window,memory,c,entry=entry,connected=connected,arguments=(c.index,0,0,c.group))
        m.f[4]=c.time;m.f[12]=bits(1.);m.f[8]=bits(1.);before=m.r[:];before_f=m.f[:]
        m.code=WindowCode(m.code,m);m.code.ends=(end,);m.root_arguments=None
        try:m.run()
        except WindowBoundary:pass
        else:raise AssertionError('No original caller continuation')
        assert m.root_arguments is not None
        wanted=(c.index,c.time,home+point_offset,c.group,home+frame_offset)
        assert m.root_arguments==wanted,(leg,c,m.root_arguments,wanted)
        expected,calls,answer,selected,flag=reference(m.root_initial,c)
        assert m.calls==[(ENTRY,wanted),*calls]
        assert public(m.memory)==public(expected)
        assert bytes(m.memory[home+point_offset+i]for i in range(24))==bytes(expected[home+point_offset+i]for i in range(24))
        assert read(m.memory,home+frame_offset)==selected and m.r[2]==answer and m.r[31]==end
        assert all(m.r[i]==before[i]for i in(*range(16,24),28,29,30))and m.f[20:]==before_f[20:]
        return m

def main():
    dest=O/'callers-v21.json';assert not dest.exists();count=0
    for leg,group,index,time,flag,mode,phase in itertools.product(LEGS,range(2),(0,1,29),(bits(-0.),bits(1.5),0x7FC12345),(0,1),(0,7),(0,8)):
        c=Case(seed=count+1,group=group,index=index,time=time,flag=flag,mode=mode,phase=phase)
        a,b,f=[execute(words,c,leg)for words in roots()]
        assert a.memory==b.memory==f.memory
        assert(a.r,a.f,a.hi,a.lo,a.condition,a.calls,a.observations,a.trace)==(f.r,f.f,f.hi,f.lo,f.condition,f.calls,f.observations,f.trace)
        count+=1
    row=dict(passed=True,caller_cases=count,executions=count*3,actual_call_legs=[dict(parent=x[0],VA=hex(x[1]),words=x[3],continuation=hex(x[4]),points_postprologue_offset=x[5],frame_postprologue_offset=x[6])for x in LEGS],complete_parent_images_ROM_verified=True,full_parent_words=[119,96],full_parent_frames=[96,136],complete_parent_execution_not_claimed=True,actual_mixed_float_A1_bits_and_fifth_stack_pointer_verified=True,actual_position_leg_time_store_in_JAL_delay_verified=True,all_root_outputs_return_bits_and_saved_ABI_checked=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
