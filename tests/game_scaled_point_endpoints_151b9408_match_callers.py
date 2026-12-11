"""Connect the complete original parent and the complete original point helper."""
from tools.tests.game_scaled_point_endpoints_151b9408_match_model import *
PARENT,TABLE,RETIRE,DUMMY,OTHER_ROOT=0x151603fc,0x8008b0f0,0x1516972c,0x15160600,0x31000

def initial(c,index,age,flags,ticks):
    m=fixture(c);m[ROOT+0xe]=flags;m[ROOT+0xf]=index&255;put(m,ROOT+0x10,age,2);put(m,CLOCK,ticks)
    for i in range(24):put(m,TABLE+4*i,ENTRY if i==7 else DUMMY if i==0 else 0)
    for i in range(64):m[OTHER_ROOT+i]=m[ROOT+i]
    put(m,OTHER_ROOT+0x14,RENDER_B);put(m,OTHER_ROOT+0x18,STATE_B);put(m,OTHER_ROOT+0x1c,SEG_B);put(m,OTHER_ROOT+0x20,bits(1.75))
    return m

class Caller(Machine):
    def __init__(self,parent,child,c,memory,wrong_pointer=False,other_return=1):
        self.wrong_pointer=wrong_pointer;self.other_return=other_return
        connected=dict(zip(range(ENTRY,ENTRY+600,4),child))
        super().__init__(parent,c,memory=memory,entry=PARENT,arguments=(ROOT,),connected=connected)
    def record_call(self,target):
        if target in(ENTRY,RETIRE,DUMMY):
            args=(U(self.r[4]),);self.calls.append((target,args));self.events.append(('CALL',target,args));self.observations.append((wire(self.memory),(0,)*16))
            if target==ENTRY and self.wrong_pointer:self.r[4]=OTHER_ROOT
            return
        return super().record_call(target)
    def hook(self,target):
        if target not in(RETIRE,DUMMY):return super().hook(target)
        assert self.calls[-1][1]==(ROOT,)
        if target==RETIRE:put(self.memory,MARK,read(self.memory,MARK)+1);self.memory[ROOT]=0xfe
        else:self.memory[RENDER_A+0x2f]=0x71
        for i in range(4):self.put(self.r[29]+i*4,0xb6000000+i,4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=0xa6000000+i
        self.f[:20]=[0xa6000000+i for i in range(20)];self.hi,self.lo=0xa6000010,0xa6000011;self.r[2]=self.other_return if target==DUMMY else 0xdeadbeef

def run(parent,child,c,memory,wrong=False,other_return=1):
    m=Caller(parent,child,c,memory,wrong,other_return);m.run();assert preserved(m);return m

def main():
    dest=O/'callers-v28.json';assert not dest.exists()
    for n in('linked-interface-v16','guest-v24'):assert json.loads((O/(n+'.json')).read_bytes())['passed'],n
    parent=struct.unpack('>41I',(O/'original-parent-v16.bin').read_bytes());original=original_words();raw=words()
    normal=tuple(bound_blob((O/'derived-v11.bin').read_bytes(),{int(k):v for k,v in json.loads((O/'derived-v11-relocations.json').read_bytes()).items()},SYMBOLS));assert normal==original
    count=0;seen=set();callbacks=retirements=others=0
    for flags,index,age,ticks,mutation,other_return in itertools.product((0,1,0x81),(-1,7,0),(-1,1,300),(0,1,32768),(0,63),(0,1)):
        if index!=0 and other_return==0:continue
        c=Case(count%17,mutation,(count&1)*8,count%10);memory=initial(c,index,age,flags,ticks)
        expected=run(parent,original,c,memory,other_return=other_return);actual=run(parent,raw,c,memory,other_return=other_return);normalized=run(parent,normal,c,memory,other_return=other_return)
        assert public_state(expected)==public_state(actual),(flags,index,age,ticks,mutation)
        assert full_state(expected)==full_state(normalized)
        seen.update(pc for pc in expected.visits if PARENT<=pc<PARENT+164)
        callbacks+=sum(t==ENTRY for t,_ in expected.calls);retirements+=sum(t==RETIRE for t,_ in expected.calls);others+=sum(t==DUMMY for t,_ in expected.calls);count+=1
    missing=sorted((pc-PARENT)//4 for pc in set(range(PARENT,PARENT+164,4))-seen);assert not missing,missing
    c=Case(1,0,8,2);memory=initial(c,7,300,0,1);expected=run(parent,original,c,memory)
    bad_table=dict(memory);put(bad_table,TABLE+7*4,DUMMY)
    for wrong in(run(parent,raw,c,bad_table),run(parent,raw,c,memory,True)):assert public_state(wrong)!=public_state(expected)
    point=struct.unpack('>40I',(O/'original-point-v16.bin').read_bytes());connected=dict(zip(range(POINT,POINT+160,4),point));deep_count=0;point_seen=set()
    for seed,mutation,phase in itertools.product(range(8),(0,1,2,4,8,16,32,63),(0,8)):
        c=Case(seed,mutation,phase,seed%10);machines=[]
        for body in(original,raw,normal):
            m=Machine(body,c,connected=connected);m.run();assert preserved(m)and m.r[2]==1;machines.append(m)
        assert public_state(machines[0])==public_state(machines[1])
        assert full_state(machines[0])==full_state(machines[2])
        point_seen.update(pc for pc in machines[0].visits if POINT<=pc<POINT+160);deep_count+=1
    assert len(point_seen)==40,len(point_seen)
    row=dict(passed=True,complete_original_parent_words=41,parent_reached_words=len(seen),connected_parent_cases=count,parent_executions=count*3,connected_root_invocations=callbacks,retirement_calls=retirements,other_callback_observer_calls=others,other_callback_and_retire_are_bounded_observers=True,other_callback_success_and_failure_return_values=[1,0],effective_wrong_registration_and_forwarded_record_controls=2,complete_original_point_provider_words=40,point_provider_reached_words=len(point_seen),connected_actual_point_cases=deep_count,point_executions=deep_count*3,actual_point_has_no_opaque_second_stage_mutations=True,raw_public_bytes_calls_observations_equal=True,normalized_complete_CPU_memory_private_stack_and_trace_equal=True,SDK_native_parent_and_full_image_gates_separate=True,FCSR_hardware_rotation_deep_execution_and_gameplay_not_claimed=True,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
