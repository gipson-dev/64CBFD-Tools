"""Complete 18-word caller and registered callback dispatch boundary."""
from tools.tests.game_ground_contact_15192358_match_guest import *
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
import re
PARENT=0x1519257c;FIRST=0x15192308;UPDATE=0x15131c84;WINDOW=0x15130a10;END=0x15130a50;TABLE=0x80089760
def words_for(name):return struct.unpack('>'+str((O/(name+'-original-v3.bin')).stat().st_size//4)+'I',(O/(name+'-original-v3.bin')).read_bytes())
class Parent(Machine):
    def __init__(self,words,c,answer=1,connect_first=False,raw=False):
        self.answer=answer;self.boundaries=[];self.connect_first=connect_first;code=dict(zip(range(ENTRY,ENTRY+4*len(words),4),words))
        if connect_first:code.update(zip(range(FIRST,FIRST+80,4),words_for('func_15192308')))
        super().__init__(words_for('func_1519257C'),c,entry=PARENT,connected=code,raw=raw)
        self.position-=24;self.velocity-=24
    def record_call(self,t):
        if t in(FIRST,ENTRY):
            assert self.arguments(2)==(effect_address(self.c),0xabcd1234)
            self.boundaries.append((t,self.arguments(2)));return
        if t==UPDATE:
            e=effect_address(self.c);assert self.arguments(6)==(e+0xac,e+0xae,read(self.memory,e+0xa8),e+0xb0,e+0x38,e+0x3c)
            self.boundaries.append((t,self.arguments(6)));return
        super().record_call(t)
    def hook(self,t):
        if t not in(FIRST,UPDATE):return super().hook(t)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=self.answer
        self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
class Dispatch(Machine):
    def __init__(self,words,c,body,index=14,gate=0):
        self.boundaries=[];code=dict(zip(range(ENTRY,ENTRY+4*len(words),4),words));code[END]=0
        super().__init__(body,c,entry=WINDOW,connected=code)
        self.r[2]=U(index);self.r[7]=gate;put(self.memory,TABLE+14*4,ENTRY);self.before=self.r[:]
        self.code=WindowCode(self.code,self);self.code.ends=(END,)
    def record_call(self,t):
        if t==ENTRY:
            assert self.arguments(2)==(effect_address(self.c),STACK+self.c.phase+0x48)
            self.boundaries.append((t,self.arguments(2)));return
        super().record_call(t)
def main():
    dest=O/'callers-v18.json';assert not dest.exists();programs=streams();parents=dispatches=0;seen=set()
    for seed in range(22):
        for answer in(0,1,0x100,0x80000000,0xffffffff):
            c=Case(seed,y=(0xbf800000,0x3f800000)[seed&1],mutation=seed%4,phase=(seed&1)*8)
            expected=reference(fixture(c),c) if answer else(fixture(c),[],[],0)
            models=[]
            for j,w in enumerate(programs):
                m=Parent(w,c,answer,raw=j==1).run();m.verify(expected);models.append(m);seen|={p for p in m.visits if PARENT<=p<PARENT+72}
                assert len(m.boundaries)==(2 if answer else 1)
            assert state(models[0])==state(models[2]);parents+=1
    assert len(seen)==18
    for seed in range(22):
        c=Case(seed,mutation=seed%4,phase=(seed&1)*8);expected=reference(fixture(c),c);models=[]
        for j,w in enumerate(programs):
            m=Parent(w,c,connect_first=True,raw=j==1).run();m.verify(expected);assert [p for p,_ in m.boundaries]==[FIRST,UPDATE,ENTRY];models.append(m)
        assert state(models[0])==state(models[2]);parents+=1
    asm=(B/'conker/asm/15D730.s').read_text();allcode={int(a,16):int(w,16) for a,w in re.findall(r'/\*\s*[0-9A-Fa-f]+\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/',asm)}
    body=tuple(allcode[p] for p in range(WINDOW,END,4));assert len(body)==16
    rodata=(B/'conker/asm/data/22E220.rodata.s').read_text();assert '22E258 80089798 15192358' in rodata
    for seed in range(22):
        for index,gate in((14,0),(-1,0),(14,1)):
            c=Case(seed,y=(0xbf800000,0x3f800000)[seed&1],mutation=seed%4,phase=(seed&1)*8);models=[]
            for j in(0,2):
                m=Dispatch(programs[j],c,body,index,gate)
                try:m.run()
                except WindowBoundary:pass
                else:raise AssertionError('Dispatch boundary not reached')
                if index==14 and gate==0:
                    e=reference(fixture(c),c);assert m.calls==e[1] and m.observations==e[2] and public(m.memory,c)==public(e[0],c)
                    assert m.r[7]==(1 if e[3]==0 else 0) and len(m.boundaries)==1
                else:assert not m.calls and not m.boundaries
                models.append(m)
            assert state(models[0])==state(models[1]);dispatches+=1
    # Effective full-width branch control: treating 0x100 as a byte would skip root.
    assert Parent(programs[0],Case(),0x100).run().calls
    report=dict(passed=True,complete_caller_words=18,parent_cases=parents,parent_executions=parents*3,all_caller_words_visited=True,
        complete_preceding_helper_words=20,preceding_helper_cases=22,full_width_first_result_test_including_0x100=True,
        registered_table='D_80089760',registered_index=14,pointer_ROM='0x22E258',actual_indirect_window_words=16,dispatch_cases=dispatches,
        dispatch_parent='func_151303EC',whole_parent_execution_claimed=False,root_callback_unused_context_home_proved=True,
        first_update_and_five_root_services_are_explicit_contracts=True,raw_precise_fault_equivalence_claimed=False,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
