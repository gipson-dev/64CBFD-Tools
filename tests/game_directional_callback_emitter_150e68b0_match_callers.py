"""Execute the complete retail dispatcher with each linked target stream."""
from tools.tests.game_directional_callback_emitter_150e68b0_match_guest import *

CALLER,RECORD,JUMP=0x150A25D4,0x50000,0x8009F648

class CallerMachine(Machine):
    def hook(self,t):
        assert self.calls[0][0]==ENTRY and t!=ENTRY
        a=self.calls[-1][1];n=len(self.calls)-2
        helper_effect(self.memory,self.case,t,n,a,self.r[29],self.live)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=0xA5000000+r
        self.f[:20]=[0xA5000000+i for i in range(20)];self.hi,self.lo=0xA5000010,0xA5000011;self.r[2]=OUTPUT if self.case.outcome else 0
        if t==FRNG:self.f[0]=self.case.floats[self.rng];self.rng+=1
        if t==COPY:self.r[2]=a[0]
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(map(U,self.arguments(4)));self.calls.append((t,a));self.events.append(('CALL',t,a));return
        super().record_call(t)

from functools import lru_cache

@lru_cache(maxsize=1)
def jump_bytes():
    elf=(B/'conker/build/conker.us.elf').read_bytes();return elf[elf_slot_offset(elf,JUMP,44):][:44]

def setup(c,selector=0,subtype=3):
    m=fixture(c)
    for i in range(160):m[RECORD-32+i]=(i*31+c.seed*7+90)&255
    m[RECORD+23]=subtype;put(m,RECORD+24,c.index)
    part=jump_bytes()
    for i,b in enumerate(part):m[JUMP+i]=b
    args=(RECORD,ACTOR if c.actor else 0,selector,0xCCCCCCCC,0xA5A5A5A5,0x5A5A5A5A)
    return m,args

def rows():
    for c in corpus():yield c,0,3
    n=2000
    for low,selector in itertools.product(range(256),(0,255,0xABCD00FF)):
        yield Case(index=0xABCD0000|low,threshold=0 if low>=4 else 0x3F800000,mutation=low if low<4 else 0,phase=(n%2)*8,seed=n),selector,3;n+=1
    for selector,subtype in itertools.product((0,1,254,255,256,0xFFFFFF00,0xFFFFFFFF,0xABCD00FF),(0,3,255)):
        yield Case(seed=n,phase=(n%2)*8,mutation=n%256),selector,subtype;n+=1

def expected(c,selector,subtype,initial):
    if subtype!=3 or selector==255:return dict(initial),[],[]
    end,calls,obs=reference(c,initial,home=STACK+c.phase-40-168)
    return end,[(ENTRY,(ACTOR if c.actor else 0,U(selector),RECORD,c.index&255))]+calls,obs

def main():
    dest=O/'callers-v24.json';assert not dest.exists()and json.loads((O/'guest-v21.json').read_bytes())['passed'];ws=variants();caller=struct.unpack('>110I',(O/'func_150A25D4-original.bin').read_bytes());seen=set();roots=set();count=0
    # Read the jump table once per complete run; setup's immutable value is kept
    # independent of the target variants and is qualified against literal ROM.
    for c,selector,subtype in rows():
        initial,args=setup(c,selector,subtype);end,calls,obs=expected(c,selector,subtype,initial);machines=[]
        for w in ws:
            code=dict(zip(range(ENTRY,ENTRY+724,4),w));m=CallerMachine(caller,c,initial=initial,entry=CALLER,args=args,connected=code).run()
            assert m.calls==calls,(c,selector,subtype,'calls',m.calls,calls);assert m.observations==obs,(c,selector,subtype,'observations')
            assert public(m.memory)==public(end),(c,selector,subtype,'shared memory');machines.append(m)
        assert full(machines[0])==full(machines[1])==full(machines[2]),(c,selector,subtype,'private or machine state')
        seen.update(machines[0].visits);roots.update(machines[0].visits);count+=1
    cuts=0
    for c,selector,subtype in((Case(),0,3),(Case(mutation=255,phase=8),0xABCD00FF,3),(Case(),255,3),(Case(),0,255)):
        initial,args=setup(c,selector,subtype);good=CallerMachine(caller,c,initial=initial,entry=CALLER,args=args,connected=dict(zip(range(ENTRY,ENTRY+724,4),ws[0]))).run()
        for at in range(good.all_accesses):
            states=[]
            for w in ws:
                m=CallerMachine(caller,c,initial=initial,entry=CALLER,args=args,connected=dict(zip(range(ENTRY,ENTRY+724,4),w)));m.cut=at
                try:m.run()
                except AccessBoundary:pass
                else:raise AssertionError('Caller access cut did not fire')
                assert m.all_accesses==at;states.append(full(m))
            assert states[0]==states[1]==states[2];cuts+=1
    rootseen=roots&set(range(ENTRY,ENTRY+724,4));callerseen=seen&set(range(CALLER,CALLER+440,4));assert len(rootseen)==181
    result=dict(passed=True,cases=count,executions=count*3,complete_original_caller_words=110,selected_and_skip_path_caller_words_reached=len(callerseen),all181_connected_root_words_reached=True,other_dispatcher_branches_not_semantically_executed=True,original_11_entry_jump_table_used=True,all256_record_low_bytes=True,fullword_selector_only_literal255_skips=True,fourth_argument_from_record_low_byte_at1B=True,first_three_arguments_actor_selector_record_checked=True,caller_ignores_root_V0=True,O32_fourth_register_hole_and_stack_u64_words_seeded=True,complete_three_stream_memory_and_machine_states_equal=True,three_stream_fired_access_cut_sets=cuts,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
