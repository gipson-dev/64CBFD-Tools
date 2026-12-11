"""Connect the complete original sprite updater to original and private child."""
from tools.tests.game_radial_sprite_update_151b9964_match_model import *
from dataclasses import replace

PARENT, TABLE, COMPLETION, RETIRE = 0x15167E0C,0x8008C9C8,0x8008CA20,0x1516972C
TEXTURE, RETIRED, OTHER = 0x50000,0x70010,0x31000

def initial(c,index,remaining,speed):
    m=fixture(c)
    put(m,RECORD+16,TEXTURE)
    put(m,RECORD+28,0,2);put(m,RECORD+30,speed,2)
    put(m,RECORD+56,remaining,2)
    m[RECORD+47]=index&255;m[RECORD+58]=0;m[RECORD+72]=255
    put(m,RECORD+68,0,2)
    for i in range(32):m[TEXTURE+i]=(i*7+5)&255
    m[TEXTURE+4]=2
    for i in range(22):put(m,TABLE+4*i,ENTRY if i==0 else 0)
    put(m,RETIRED,0)
    for i in range(80):m[OTHER+i]=m[RECORD+i]
    return m

class Caller(Machine):
    def __init__(self,parent,child,c,memory,wrong_pointer=False):
        self.wrong_pointer=wrong_pointer
        connected=dict(zip(range(ENTRY,ENTRY+len(child)*4,4),child))
        super().__init__(parent,c,memory=memory,entry=PARENT,arguments=(RECORD,),connected=connected)
    def record_call(self,t):
        if t in (ENTRY,RETIRE):
            a=tuple(map(U,self.arguments(1)));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(snapshot(self.memory))
            if t==ENTRY and self.wrong_pointer:self.r[4]=OTHER
            return
        return super().record_call(t)
    def hook(self,t):
        if t==RETIRE:
            put(self.memory,RETIRED,self.calls[-1][1][0]);self.memory[RECORD]=0xfe
            for i in range(4):self.put(self.r[29]+i*4,0xb6000000+i,4)
            for i in (1,2,3,*range(4,16),24,25):self.r[i]=0xa6000000+i
            self.f[:20]=[0xa6000000+i for i in range(20)]
            self.hi,self.lo=0xa6000010,0xa6000011;return
        return super().hook(t)

def state(m):return(public(m.memory),m.calls,m.observations)
def run(parent,child,c,memory,wrong_pointer=False):
    machine=Caller(parent,child,c,memory,wrong_pointer);machine.run()
    assert machine.r[16:24]==machine.before_r[16:24]and machine.r[28:]==machine.before_r[28:]and machine.f[20:]==machine.before_f[20:]
    return machine

def main():
    dest=O/'callers-v79.json';assert not dest.exists()
    pin=json.loads((O/'linked-interface-v13.json').read_bytes());assert pin['passed']
    parent=struct.unpack('>195I',(O/'original-parent-v13.bin').read_bytes())
    original=struct.unpack('>163I',(O/'original-target.bin').read_bytes());candidate=words(72);normal=tuple(bound_blob(*payload(O/'selected-v77-generated.o',FN),SYMBOLS));assert normal==original
    seen=set();count=0;callback=0;retired=0
    for mode,index,remaining,speed,mutation in itertools.product((0,1,2),(0,-1,1),(1,400),(0,256),(0,7,63)):
        c=Case(mode=mode,ticks=1+(count&1),mutation=mutation,phase=(count&1)*8,seed=count)
        memory=initial(c,index,remaining,speed)
        expected=run(parent,original,c,memory);actual=run(parent,candidate,c,memory);normalized=run(parent,normal,c,memory)
        assert normalized.memory==expected.memory and normalized.r==expected.r and normalized.f==expected.f and normalized.trace==expected.trace and normalized.all_accesses==expected.all_accesses
        assert state(expected)==state(actual),(c,index,remaining,speed,'connected child disagreement')
        seen.update(pc for pc in expected.visits if PARENT<=pc<PARENT+780)
        callback+=sum(t==ENTRY for t,_ in expected.calls);retired+=sum(t==RETIRE for t,_ in expected.calls);count+=1
    c=Case();memory=initial(c,0,400,0);expected=run(parent,original,c,memory);bad_table=dict(memory);put(bad_table,TABLE,0)
    wrong=[run(parent,candidate,c,bad_table),run(parent,candidate,c,memory,True)]
    assert all(state(m)!=state(expected)for m in wrong)
    row=dict(passed=True,cases=count,executions=count*3,complete_original_parent_words=195,
             parent_reached_words=len(seen),connected_callback_calls=callback,retirement_calls=retired,
             full_public_bytes_calls_and_provider_observations_equal=True,
             normalized_connected_full_CPU_memory_trace_identity=True,actual_typed_native_two_TU_registry_receipt="native-v74.json",saved_GPR_FPR_SP_preserved=True,
             callback_index0_and_disabled_and_null_entries_tested=True,
             remaining_and_frame_motion_and_animation_and_provider_mutations=True,
             effective_wrong_registration_and_forwarded_record_controls=2,
             parent_uses_original_ROM_body_not_a_stub=True,
             source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
