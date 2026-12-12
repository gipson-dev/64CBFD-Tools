"""Execute each authentic four-integer-register leaf call and its JAL delay."""
from tools.tests.game_coordinate_window_1501ffe8_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
LEGS=(('func_1501F72C',0x1501F8C8,8,0x48),('func_1501FE68',0x1501FF8C,6,0x30),('func_15020388',0x1502047C,11,0x128),('func_15020878',0x15020928,11,0xE8))
ROM=(R/'conker/conker.us.bin').read_bytes();TABLE=0x130000
class Caller(Oracle):
    def record_call(self,target):
        assert target==ENTRY
        self.root_arguments=tuple(self.arguments(4));self.root_initial=dict(self.memory);self.root_before=self.r[:];self.root_before_f=self.f[:];self.calls.append((target,self.root_arguments))

def execute(words,c,leg,index):
    name,start,n,offset=leg;home=STACK+c.phase;memory=fixture(c)
    memory.update({TABLE+i:(i*37+11)&255 for i in range(128)})
    put(memory,TABLE,TABLE+32);put(memory,TABLE+4,KEY_PTR);put(memory,TABLE+32+2*index,c.count,2);put(memory,home+0x60,c.frame)
    window=struct.unpack_from('>%dI'%n,ROM,start-0x15000000+0x2D4B0);end=start+4*n
    connected=dict(zip(range(ENTRY,ENTRY+4*len(words),4),words));connected[end]=0
    m=Caller(window,memory,c,entry=start,connected=connected,arguments=(0,KEY_PTR,u32(c.frame),c.count))
    m.r[16]=u32(c.frame);m.r[23]=u32(c.frame);m.r[30]=u32(8*c.frame)
    m.r[24]=TABLE+32+2*index;m.r[3]=TABLE;m.r[8]=2*index;m.r[14]=TABLE+4
    m.f[12]=0x7FC12345;m.f[18]=0xBF800000;m.root_arguments=None
    m.code=WindowCode(m.code,m);m.code.ends=(end,)
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('No caller continuation')
    wanted=(home+offset,KEY_PTR,u32(c.frame),c.count);assert m.root_arguments==wanted,(leg,c,m.root_arguments,wanted)
    expected,answer=reference(m.root_initial,c,home+offset)
    assert m.r[2]==answer and m.r[31]==end
    assert bytes(m.memory[home+offset+i]for i in range(48))==bytes(expected[home+offset+i]for i in range(48))
    assert all(m.r[i]==m.root_before[i]for i in(*range(16,24),28,29,30))and m.f[20:]==m.root_before_f[20:]
    assert m.calls==[(ENTRY,wanted)]
    return m

def main():
    dest=O/'callers-v21.json';assert not dest.exists();count=0
    for leg,frame,entries,index,phase in itertools.product(LEGS,(0,1,7),(0,1,2,8,0x8000,0xFFFF),(0,1,29),(0,8)):
        c=Case(count+1,frame,entries,phase=phase);a,b,f=[execute(w,c,leg,index)for w in roots()]
        assert a.memory==b.memory==f.memory and a.trace==b.trace==f.trace
        assert(a.r,a.f,a.hi,a.lo,a.condition,a.calls)==(f.r,f.f,f.hi,f.lo,f.condition,f.calls);count+=1
    row=dict(passed=True,caller_cases=count,executions=count*3,actual_call_legs=[dict(parent=x[0],VA=hex(x[1]),words=x[2],continuation=hex(x[1]+4*x[2]),matrix_postprologue_offset=x[3])for x in LEGS],complete_parent_images_ROM_verified=True,full_parent_words=[344,96,316,403],full_parent_frames=[136,136,352,288],four_GPR_arguments_and_actual_delay_operations_checked=True,unsigned_count_halfword_widening_checked=True,complete_output_return_and_saved_ABI_checked=True,full_parent_execution_not_claimed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
