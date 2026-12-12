"""Execute the three real caller legs, including their likely-branch annuls."""
from tools.tests.game_sequence_completion_1501e81c_match_model import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
LEGS=(('func_1501D348',0x1501DA28,0x4AED8,6,0x1501DA40,(0x1501DA44,),21,0),('func_1501DE18',0x1501DED8,0x4B388,3,0x1501DEE4,(),20,1),('func_1501E2F8',0x1501E364,0x4B814,9,0x1501E388,(0x1501E3DC,0x1501E3D4),17,0))
class Caller(Oracle):
    def record_call(self,target):
        if target==ENTRY:self.root_arguments=tuple(self.arguments(2));self.root_entry=self.r[:];self.calls.append((target,self.root_arguments))
        else:super().record_call(target)
def execute(ws,c,leg,skip=0):
    name,entry,romoff,length,continuation,skips,group_reg,mode=leg;c=replace(c,mode=mode);memory=fixture(c)
    rom=(R/'conker/conker.us.bin').read_bytes();window=struct.unpack_from('>%dI'%length,rom,romoff)
    code=dict(zip(range(ENTRY,ENTRY+4*len(ws),4),ws));ends=(continuation,*skips)
    for p in ends:code[p]=0
    m=Caller(window,memory,c,entry=entry,connected=code,arguments=(0,));m.r[group_reg]=c.group
    if name=='func_1501D348':m.r[17]=0x800C363A+c.group;m.memory[m.r[17]]=skip
    if name=='func_1501E2F8':
        m.r[16]=GROUP_STATE+c.group;m.r[19]=0x800C3C8C;m.memory[m.r[19]]=1 if skip==2 else 0;m.r[24],m.r[8]=(1,2)if skip==1 else(2,1);put(m.memory,STACK+c.phase+0x34,m.r[31])
    before=m.r[:];before_f=m.f[:];m.initial=dict(m.memory);m.code=WindowCode(m.code,m);m.code.ends=ends;m.root_arguments=None
    try:m.run()
    except WindowBoundary:pass
    else:raise AssertionError('No original caller continuation')
    if skip:
        assert m.root_arguments is None and not m.calls and public(m.memory)==public(m.initial)
        assert m.r[31]==before[31]
    else:
        expected,events=reference(m.initial,c);assert public(m.memory)==public(expected)and m.observations==events
        assert m.root_arguments==(mode,c.group)and m.r[31]==continuation
        if name=='func_1501E2F8':assert m.root_entry[11]==before[11],'Annulled T3 assignment executed'
    assert all(m.r[i]==before[i]for i in (*range(16,24),28,29,30))and m.f[20:]==before_f[20:]
    return m
def main():
    dest=O/'callers-v17.json';assert not dest.exists();programs=roots();count=skips=0
    for leg,group,active,phase_value,scene,mutation,post,phase in itertools.product(LEGS,range(2),(0,1,255),(0,1,255),(0,37),(0,7),(0,3),(0,8)):
        c=Case(seed=count+1,group=group,active=active,phase_value=phase_value,scene_value=scene,mutation=mutation,post_kind=post,phase=phase)
        a,b,f=[execute(ws,c,leg)for ws in programs];assert a.memory==b.memory==f.memory
        assert(a.r,a.f,a.calls,a.observations,a.trace)==(f.r,f.f,f.calls,f.observations,f.trace);count+=1
    for leg,which in((LEGS[0],1),(LEGS[2],1),(LEGS[2],2)):
        for group,phase in itertools.product(range(2),(0,8)):
            c=Case(seed=77,group=group,phase=phase)
            for ws in programs:execute(ws,c,leg,skip=which)
            skips+=1
    row=dict(passed=True,caller_cases=count,executions=3*count,actual_call_legs=[dict(parent=x[0],VA=hex(x[1]),words=x[3],group_saved_register=x[6],mode=x[7])for x in LEGS],likely_branch_skip_cases=skips,skip_executions=3*skips,mode_zero_delay_annul_and_mode_one_immediate_checked=True,all_three_real_group_registers_and_void_return_verified=True,all_complete_parent_images_ROM_verified=True,complete_parent_execution_not_claimed=True,complete_child_and_saved_ABI_state_checked=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
