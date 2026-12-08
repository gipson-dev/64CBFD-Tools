"""Complete original scene-setup parent, real delay arguments and dead outputs."""
import tools.tests.game_player_storage_setup_15005290_match_guest as g
from tools.tests.game_player_storage_setup_15005290_match_guest import *

PARENT=0x15007B3C;NEXT=0x15016370
SLOT_TABLE=0x800CC2D0;MENU=0x70000;SAVE=0x71000;MODELS=0x72000
GET_MODE=0x1507E114;PREDICATE=0x1509C2A4;COUNT_ACTIVE=0x151E5FAC

class BoundaryCode(TrackedCode):
    def __getitem__(self,pc):
        if self.owner.active is not None and pc==self.owner.active['return_pc']:
            self.owner.root_return()
        return super().__getitem__(pc)

class Parent(Machine):
    def __init__(self,child,c,route=0,words=None):
        super().__init__(child,c);self.base_case=c;self.active=None
        self.root_records=[];self.parent_observations=[];self.route=route
        self.entry=PARENT
        parent=PROGRAMS['func_15007B3C'] if words is None else words
        self.code.update(zip(range(PARENT,PARENT+4*len(parent),4),parent))
        self.code.update(zip(range(NEXT,NEXT+96,4),PROGRAMS['func_15016370']))
        ranges=((0x800B0000,0x1000),(0x800BE000,0x1000),(0x800C3000,0x1000),
            (0x800CC000,0x6000),(0x800D2000,0x1000),(0x800DB000,0x4000),(0x800E0000,0x1000),
            (0x8003E000,0x1000),(0x8008F000,0x1000),(0x80095000,0x1000),
            (MENU,0x100),(SAVE,0x100),(MODELS,0x5000))
        for p,n in ranges:
            for i in range(n):self.memory.setdefault(p+i,0)
        def word(p,v):put(self.memory,p,U(v))
        word(0x800B0DF0,MENU);word(0x800D2E4C,SAVE)
        word(0x800BE9F4,c.key);word(0x800BE9F0,0x12345678)
        self.memory[0x800BE9B4]=c.seed&1
        self.memory[0x800BE9ED]=c.seed&1
        self.memory[0x800BE616]=(c.seed>>1)&1
        self.memory[MENU+0x11]=255 if c.seed&1 else 2
        self.memory[SAVE+0x11]=4 if c.seed&2 else 0
        self.memory[SAVE+0x18]=c.seed&1
        self.memory[0x800DD2C0]=c.mode&255
        self.memory[0x800E0B94]=2 if route else 0
        self.memory[0x800E0BD1]=c.mode&255
        self.memory[0x800E0B99]=(c.seed>>1)&1
        self.memory[0x800DDE38]=c.seed%3
        self.memory[0x800C35EA]=c.seed&1
        self.memory[0x800D18A8]=(c.seed>>2)&1
        self.memory[0x8008FD8C]=c.seed%5
        word(0x800BE3E4,0x89ABCDEF)
        put(self.memory,0x800D2340,0x8001,2)
        table=(O/'interfaces-v5/parent-jump-table45.bin').read_bytes()
        for i,b in enumerate(table):self.memory[0x80095A50+i]=b
        for i in range(25):
            base=SLOT_TABLE+i*0x32C
            word(base,1 if (i+c.seed)%3 else 0)
            self.memory[base+0x127]=255 if (i+c.seed)%4==0 else 0
            word(base+0x31C,MODELS+i*0x300)
        self.code=BoundaryCode(self.code,self)
    def record_call(self,t):
        if t==ENTRY:
            assert self.active is None
            home=self.r[29]
            expected_key=read(self.memory,0x800BE9F0)
            expected_mode=read(self.memory,home+0x30)
            args=tuple(map(U,self.arguments(2)))
            assert args==(expected_key,expected_mode),('real parent argument forwarding',args,expected_key,expected_mode)
            self.calls.append((t,args));self.events.append(('CALL',t,args))
            self.c=replace(self.base_case,key=expected_key,mode=expected_mode)
            self.alloc_ordinal=0;self.final=False
            self.active=dict(return_pc=self.r[31],home=home,
                wanted=reference(self.memory,self.c,home=home),
                call_start=len(self.calls),obs_start=len(self.observations),
                gp=self.r[:],fp=self.f[:],
                parent_live_frame=data(self.memory,home+0x14,0x24))
            return
        if self.active is not None:return Machine.record_call(self,t)
        args=tuple(map(U,self.arguments(4)))
        self.calls.append((t,args));self.events.append(('CALL',t,args))
        self.parent_observations.append((t,args))
    def poison(self,value):
        for r in VOLATILE:self.r[r]=0xADDE0000+r
        self.f[:20]=[0xADDE0000+i for i in range(20)]
        self.hi,self.lo,self.condition=0xADDE0010,0xADDE0011,True
        self.r[2]=U(value)
    def hook(self,t):
        if self.active is not None:
            if t==RESOURCE:
                args=self.calls[-1][1]
                assert args==(self.active['home']-8,3,12,U(self.c.key),8)
                value=resource_effect(self.memory,self.c,args[0],self.syms)
                self.poison(value);return
            return Machine.hook(self,t)
        if t==GET_MODE:
            args=self.calls[-1][1]
            assert args[0]==STACK+self.c.phase-56+0x30
            put(self.memory,args[0],U(self.base_case.mode))
            value=self.base_case.seed%3
        elif t==PREDICATE:value=self.base_case.seed&1
        elif t==COUNT_ACTIVE:value=self.base_case.seed%4
        else:value=0
        self.poison(value)
    def root_return(self):
        a=self.active;m,calls,observations=a['wanted']
        assert public(self.memory,self.c)==public(m,self.c),'child public state'
        assert self.calls[a['call_start']:]==calls,'child provider calls'
        assert self.observations[a['obs_start']:]==observations,'child snapshots'
        assert data(self.memory,a['home']+0x14,0x24)==a['parent_live_frame'],'live parent frame'
        assert self.r[16:24]==a['gp'][16:24]
        assert all(self.r[r]==a['gp'][r] for r in (28,29,30,31))
        assert self.f[20:]==a['fp'][20:]
        self.root_records.append((calls,observations))
        self.active=None;self.c=self.base_case
        # The original following function has no incoming formals; V0 is dead too.
        self.poison(0xE1234567)

def canonical(m):
    return m.memory,m.r,m.f,m.calls,m.observations,m.parent_observations,m.root_records,m.hi,m.lo,m.condition

def main():
    dest=O/'caller-v22.json';assert not dest.exists()
    assert json.loads((O/'guest-v15.json').read_bytes())['passed']
    programs=streams();coverage=set();next_coverage=set();entries=0;rows=[]
    for seed,key in enumerate([*range(71),0x80000000,0xFFFFFFFF,19]):
        c=Case(count=seed%4,limit=seed%4,bound_mode=seed%4,
            aux=U(seed*0x80010001),final_count=0xFFFFFFFF if seed%7==0 else seed%4,
            mutation=seed%64,key=key,mode=U(0x12348000+seed*0x80000001),
            resource_bytes=(0,24,25,0x80000000,0xFFFFFFFF)[seed%5],
            phase=8*(seed&1),seed=seed)
        models=[Parent(p,c,route=seed&1).run() for p in programs]
        assert canonical(models[0])==canonical(models[1])==canonical(models[2])
        assert all(len(m.root_records)==1 and m.active is None for m in models)
        entries+=sum(len(m.root_records) for m in models)
        coverage|={p for m in models for p in m.visits if PARENT<=p<PARENT+426*4}
        next_coverage|={p for m in models for p in m.visits if NEXT<=p<NEXT+24*4}
        rows.append(c)
        if len(rows)%16==0:print(json.dumps(dict(parent_cases=len(rows))),flush=True)
    controls=[]
    for label,index,word in (('wrong-mode-home-in-JAL-delay',234,0x8FA5002C),
                             ('wrong-resource-key-load',232,0x24040001)):
        bad=list(PROGRAMS['func_15007B3C']);assert bad[index]!=word;bad[index]=word
        try:Parent(programs[2],Case(key=29,mode=0x12348001),words=bad).run()
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective caller control',label))
    assert entries==len(rows)*3 and len(coverage)>390
    q=dict(passed=True,cases=len(rows),executions=len(rows)*3,connected_root_entries=entries,
        original_parent_words=426,parent_words_visited=len(coverage),
        missing_parent_indices=[i for i in range(426) if PARENT+4*i not in coverage],
        actual_following_callee_words=24,following_callee_words_visited=len(next_coverage),
        missing_following_indices=[i for i in range(24) if NEXT+4*i not in next_coverage],
        original_45_entry_computed_jump_table_executed=True,
        actual_two_GP_arguments_and_delay_slot_forwarding_checked=True,
        every_child_against_independent_reference=True,
        child_return_all_volatile_GP_FP_HILO_RA_outputs_poisoned=True,
        parent_saved_registers_live_frame_and_complete_states_equal=True,
        other_parent_calls_are_bounded_opaque_GP_boundaries_with_explicit_getter_predicates=True,
        effective_controls=controls,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(q,indent=2)+'\n')
    print(json.dumps(q),flush=True)

if __name__=='__main__':main()
