"""Complete original lifetime dispatcher with the real single-slot pulse callback."""
from tools.tests.game_actor_pulse_callback_151332dc_match_guest import *
import tools.tests.game_actor_pulse_callback_151332dc_match_guest as g
PARENT=0x151321d0;PRIMARY=0x19010100;SECONDARY=0x19010200;REMOVE=0x19010300;PREDICATE=0x1514672c;RELEASE=0x1516972c
TABLES=((0x80089988,1,ENTRY),(0x800898b0,25,PRIMARY),(0x80089914,26,SECONDARY),(0x8008997c,3,REMOVE))
class BoundaryCode(ProviderCode):
    def __getitem__(self,pc):
        if self.owner.active is not None and pc==self.owner.active['return_pc']:self.owner.root_return()
        return super().__getitem__(pc)
class Parent(Machine):
    def __init__(self,child,c,route=0,result=1,predicate=1,timer=20,secondary=0,words=None):
        super().__init__(child,c);self.active=None;self.entries=[];self.root_records=[];self.result=result;self.predicate=predicate;self.route=route;self.entry=PARENT
        self.code.update(zip(range(PARENT,PARENT+476,4),PROGRAMS['func_151321D0'] if words is None else words))
        for at,count,target in TABLES:
            for i in range(count):put(self.memory,at+4*i,ENTRY if at==0x80089988 else target if i==1 else 0)
        flags=read(self.memory,ACTOR+0x60)&~(0x10|0x80|0x2000|0x80000|0x200000)
        if route==0:flags|=0x10
        if route in (3,4):flags|=0x80
        if route==4:flags|=0x2000
        if route==5:flags|=0x80000
        put(self.memory,ACTOR+0x60,flags);put(self.memory,ACTOR+0x64,timer,2);put(self.memory,ACTOR+0x82,100,2);put(self.memory,ACTOR+0x84,2,2)
        self.memory[ACTOR+0x70]=255;self.memory[ACTOR+0x71]=1 if route==1 else 0;self.memory[ACTOR+0x72]=1 if route==2 or secondary else 0;self.memory[ACTOR+0x76]=1;self.memory[ACTOR+0x77]=0
        self.code=BoundaryCode(self.code,self)
    def record_call(self,t):
        if t==ENTRY:
            assert self.active is None;a=tuple(map(U,self.arguments(1)));assert a==(ACTOR,),a
            self.calls.append((t,a));self.events.append(('CALL',t,a));self.entries.append(a);self.trig_ordinal=0
            self.active=dict(return_pc=self.r[31],wanted=reference(self.memory,self.c),calls=len(self.calls),observations=len(self.observations),copies=len(self.copies),g=self.r[:],f=self.f[:]);return
        if self.active is not None:return Machine.record_call(self,t)
        assert t in (PRIMARY,SECONDARY,REMOVE,PREDICATE,RELEASE),hex(t);a=tuple(map(U,self.arguments(1)));self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append((t,a,snapshot(self.memory)))
    def hook(self,t):
        if self.active is not None:return Machine.hook(self,t)
        assert t in (PRIMARY,SECONDARY,REMOVE,PREDICATE,RELEASE)
        value=self.result if t in (PRIMARY,SECONDARY) else self.predicate if t==PREDICATE else 0xdeadbeef
        for r in (1,2,3,*range(4,16),24,25):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+r for r in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True;self.r[2]=U(value)
    def root_return(self):
        a=self.active;m,calls,observations,copies,result=a['wanted']
        assert public(self.memory,self.c)==public(m,self.c)
        assert self.calls[a['calls']:]==calls and self.observations[a['observations']:]==observations and self.copies[a['copies']:]==copies
        assert self.r[2]==result==1
        assert self.r[16:24]==a['g'][16:24] and self.r[26:]==a['g'][26:] and self.f[20:]==a['f'][20:]
        self.root_records.append((calls,observations,copies,result))
        for r in (1,3,*range(4,16),24,25,31):self.r[r]=0xa5000000+r
        self.f[:20]=[0xa5000000+r for r in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True;self.active=None
def canonical(m):
    home=STACK+m.c.phase;floor=home-40
    return ({p:v for p,v in m.memory.items() if p>=floor or not home-512<=p<floor},m.calls,m.observations,m.copies,m.root_records,m.r,m.f,m.hi,m.lo,m.condition)
def main():
    dest=O/'caller-v19.json';assert not dest.exists();programs=streams();rows=[]
    for i,(pulse,phase,real,mutation,secondary) in enumerate(itertools.product((8,16,24),(0,127,128,255),(0,1),(0,7),(0,1))):
        if i%3:continue
        c=Case(rotation=64,pulse=pulse,initial_phase=phase,heading=i&255,real=real,mutation=mutation,after_flags=(8,16,24)[i%3],seed=i,phase=8*(i%2));rows.append((c,0,1,i%2,20,secondary))
    for route,result,predicate,timer in itertools.product(range(1,6),(0,1),(0,1),(-1,20)):
        rows.append((Case(initial_phase=128,real=1,seed=route),route,result,predicate,timer,1 if route&1 else 0))
    rows.append((Case(pulse=0),0,1,1,20,0))
    coverage=set();entries=runs=0
    for c,route,result,predicate,timer,secondary in rows:
        models=[Parent(child,c,route,result,predicate,timer,secondary).run() for child in programs]
        assert all(m.active is None for m in models)
        assert state(models[0])==state(models[2]) and canonical(models[0])==canonical(models[1])
        for m in models:runs+=1;entries+=len(m.entries)
        coverage|={p for p in models[0].visits if PARENT<=p<PARENT+476}
    bad_args=list(PROGRAMS['func_151321D0']);assert bad_args[24]==0;bad_args[24]=0x26040004
    mutated=list(programs[2]);sites=[i for i,w in enumerate(mutated) if w==0x24020001];assert len(sites)==3
    for i in sites:mutated[i]=0x00001025
    controls=[]
    for label,child,words in (('wrong-actor-in-JALR-delay',programs[2],bad_args),('zero-return',mutated,None)):
        try:Parent(child,Case(initial_phase=128),words=words).run()
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective parent control',label))
    missing=[i for i in range(119) if PARENT+4*i not in coverage];assert entries==3*sum(row[1]==0 and bool(row[0].pulse&24) for row in rows) and len(coverage)>100
    assert missing==[27,28],missing
    q=dict(passed=True,unvisited_parent_words_are_proved_root_zero_return_branch=True,cases=len(rows),executions=runs,connected_root_entries=entries,parent_words=119,parent_words_visited=len(coverage),missing_parent_indices=missing,
        actual_single_entry_table_and_actual_JALR_boundary=True,every_child_checked_against_independent_reference=True,actual_child_trig_and_copy_connected=True,root_V0_one_preserved_for_parent=True,
        other_volatile_GP_FP_HILO_and_RA_outputs_poisoned=True,original_normalized_full_states_equal=True,raw_parent_live_frame_public_bytes_calls_and_registers_equal=True,
        other_parent_callbacks_predicate_and_removal_are_typed_opaque=True,finite_other_table_mock_entries_are_explicit_extensions=True,effective_controls=controls,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
