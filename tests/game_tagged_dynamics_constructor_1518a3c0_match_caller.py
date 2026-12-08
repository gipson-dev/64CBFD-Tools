"""All three complete original parents with the actual constructor/providers."""
from tools.tests.game_tagged_dynamics_constructor_1518a3c0_match_guest import *
import tools.tests.game_tagged_dynamics_constructor_1518a3c0_match_guest as g
from collections import Counter
from unittest.mock import patch
from tools.tests.game_animation_timeline_oracle import bits
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
PARENTS=(0x150b82d0,0x150ba55c,0x15150f90);REAL=0x150ada68;DIRECTION=0x15143794;TRANSFORM=0x1515c244
INPUT=0x90000;EFFECT=0xa0000;ACTOR=0xa1000;PARAMS=0xa2000;IMAGE=(B/'conker/build/conker.us.elf').read_bytes()
@dataclass(frozen=True)
class Leaf(Case):
    position:int=0;rotation:int=0;velocity:int=0;acceleration:int=0
class BoundaryCode(ProviderCode):
    def __getitem__(self,pc):
        if self.owner.active is not None and pc==self.owner.active['return_pc']:self.owner.root_return()
        return super().__getitem__(pc)
class Parent(Machine):
    def __init__(self,entry,words,child,c,route,poison):
        self.parent_entry=entry;self.parent_case=c;self.c=c;self.active=None;self.root_records=[];self.entries=[];self.provider_returns=set();self.packet=None;self.copies=[];self.counts=Counter();self.parent_ordinal=0;self.poison=poison
        m=fixture(c);m.update({STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-4096,1024)})
        for address,n in((INPUT,64),(EFFECT,128),(ACTOR,512),(PARAMS,68)):m.update({address+i:0 for i in range(n)})
        for i,f in enumerate((1.25,-2.5,3.75)):put(m,INPUT+4*i,bits(f))
        put(m,INPUT+16,bits(2.5));put(m,INPUT+20,bits(.75));put(m,EFFECT+40,ACTOR);m[EFFECT+44]=90;put(m,EFFECT+48,bits(-4. if route<3 else 2.25));m[EFFECT+12]=c.mode&255;m[EFFECT+1]=c.parameter&255;put(m,EFFECT+14,15,2)
        put(m,ACTOR,0 if route==0 else 1);m[ACTOR+59]=91 if route==1 else 90;put(m,ACTOR+468,0 if route==2 else ACTOR+256)
        for off,f in((240,.75),(332,3.25),(336,4.75)):put(m,ACTOR+off,bits(f))
        put(m,ACTOR+118,0x8040,2);put(m,0x800be9a4,bits(.5))
        put(m,PARAMS,0 if route==0 else 2);put(m,PARAMS+4,0)
        for off in(8,12,16,20,24,36,40,44,48,52,56):put(m,PARAMS+off,bits(.25))
        for off in(28,30,32,34,64):put(m,PARAMS+off,0,2)
        put(m,PARAMS+62,60,2);m[PARAMS+60]=7
        argv=(INPUT,0,INPUT+16,INPUT+20,0xff,1)if entry==PARENTS[0]else(EFFECT,)if entry==PARENTS[1]else(PARAMS,c.alternate,c.mode,c.parameter)
        connected=dict(zip(range(ENTRY,ENTRY+4*len(child),4),child))
        for name,start in(('func_151580B0',FACTORY),('memcpy',COPY)):connected.update(zip(range(start,start+4*len(PROGRAMS[name]),4),PROGRAMS[name]))
        FactoryOracle.__init__(self,words,m,c,entry=entry,s=SYMBOLS,arguments=argv,connected=connected);self.before=self.r[:];self.before_f=self.f[:];self.code=BoundaryCode(self.code,self)
    def get(self,p,n):
        if any(p+i not in self.memory for i in range(n)):
            at=elf_slot_offset(IMAGE,p,n);self.memory.update({p+i:v for i,v in enumerate(IMAGE[at:at+n])})
        return super().get(p,n)
    def record_call(self,t):
        if t==ENTRY:
            assert self.active is None;argv=tuple(map(U,self.arguments(13)));self.calls.append((t,argv));self.events.append(('CALL',t,argv));self.entries.append(argv)
            c=self.parent_case;self.c=Leaf(alloc=c.alloc,alternate=argv[9],kind=argv[7],duration=argv[8],mode=argv[11],parameter=argv[12],extra=argv[10],count=c.count,mutation=0,count_mutation=c.count_mutation,real=0,seed=c.seed,phase=self.r[29]-STACK,draw=c.draw,scale=argv[2],first=argv[5],second=argv[6],position=argv[0],rotation=argv[1],velocity=argv[3],acceleration=argv[4])
            assert all(not self.r[29]-176<=p<self.r[29]+52 for p in(argv[0],argv[1],argv[3],argv[4]))
            self.counts=Counter();self.packet=None;self.copies=[];self.active=dict(return_pc=self.r[31],case=self.c,wanted=reference(self.memory,self.c),call=len(self.calls),g=self.r[:],f=self.f[:]);return
        if self.active is not None:return Machine.record_call(self,t)
        arity={RNG:0,REAL:0,DIRECTION:4,TRANSFORM:4};assert t in arity,hex(t);a=tuple(map(U,self.arguments(arity[t])));self.calls.append((t,a));self.events.append(('CALL',t,a))
    def hook(self,t):
        if self.active is not None:return Machine.hook(self,t)
        a=self.calls[-1][1];self.parent_ordinal+=1;value=0
        if t==RNG:value=self.parent_case.seed%2
        elif t==REAL:value=bits(.25)
        elif t==DIRECTION:
            for i in range(3):self.put(a[3]+4*i,bits((i+1)*.25),4)
        else:
            assert t==TRANSFORM
            for i in range(3):self.put(a[1]+4*i,bits((i+1)*.25),4)
            self.put(a[2],bits(2.5),4);self.put(a[3],bits(3.75),4)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=U(self.poison+r*0x10001)
        self.f[:20]=[U(self.poison+r*0x10001)for r in range(20)];self.hi,self.lo,self.condition=self.poison,U(~self.poison),True
        if t==REAL:self.f[0]=value
        else:self.r[2]=value
    def root_return(self):
        a=self.active;wanted,calls,value,packet,copies=a['wanted'];assert public(self.memory,self.c)==public(wanted,self.c)
        assert self.calls[a['call']:]==calls and self.packet==packet and self.copies==copies and self.r[2]==value
        assert self.r[16:24]==a['g'][16:24]and self.r[26:]==a['g'][26:]and self.f[20:]==a['f'][20:]
        self.root_records.append((packet,copies,value))
        for r in(1,2,3,*range(4,16),24,25,31):self.r[r]=U(self.poison+r*0x10001)
        self.f[:20]=[U(self.poison+r*0x10001)for r in range(20)];self.hi,self.lo,self.condition=self.poison,U(~self.poison),True;self.c=self.parent_case;self.active=None
def canonical(m):
    frame={PARENTS[0]:224,PARENTS[1]:264,PARENTS[2]:200}[m.parent_entry];floor=STACK+m.parent_case.phase-frame
    return({a:v for a,v in m.memory.items()if a>=floor or not STACK+m.parent_case.phase-4096<=a<floor},m.calls,m.root_records,m.r,m.f,m.hi,m.lo,m.condition)
def main():
    p=O/'caller-v26.json';assert not p.exists();programs=streams();old=g.pointers
    def ptrs(c):return(c.position,c.rotation,c.velocity,c.acceleration)if isinstance(c,Leaf)else old(c)
    rows=[(entry,Case(alloc=alloc,phase=phase,mode=mode,alternate=mode,seed=mode,real=0),3,0xffffffff if phase else 0)for entry,alloc,phase,mode in itertools.product(PARENTS,(0,1),(0,8),(0,255))]
    rows.extend((PARENTS[1],Case(real=0),route,0xffffffff)for route in(0,1,2));rows.append((PARENTS[2],Case(real=0),0,0xffffffff));seen={e:set()for e in PARENTS};runs=entries=0
    with patch.object(g,'pointers',ptrs):
        for serial,(entry,c,route,poison)in enumerate(rows):
            n={PARENTS[0]:188,PARENTS[1]:229,PARENTS[2]:155}[entry];words=PROGRAMS['func_'+format(entry,'08X')];models=[]
            for child in programs:
                m=Parent(entry,words,child,c,route,poison).run();assert m.active is None;models.append(m);runs+=1;entries+=len(m.entries);seen[entry]|={a for a in m.visits if entry<=a<entry+4*n}
            assert (models[0].memory,models[0].r,models[0].f,models[0].calls,models[0].trace)==(models[2].memory,models[2].r,models[2].f,models[2].calls,models[2].trace)
            assert canonical(models[0])==canonical(models[1])
            print(json.dumps(dict(caller_cases=serial+1,total=len(rows),root_entries=entries)),flush=True)
    coverage={hex(e):dict(words={PARENTS[0]:188,PARENTS[1]:229,PARENTS[2]:155}[e],visited=len(seen[e]),missing_indices=[i for i in range({PARENTS[0]:188,PARENTS[1]:229,PARENTS[2]:155}[e])if e+4*i not in seen[e]])for e in PARENTS}
    assert all(len(seen[e])>100 for e in PARENTS)
    q=dict(passed=True,cases=len(rows),executions=runs,connected_root_entries=entries,parent_coverage=coverage,complete_original_parent_streams_executed=True,all_three_original_call_boundaries_connected=True,
           every_child_checked_against_independent_semantic_reference=True,all124_child_record_bytes_and_all_nested_copies_checked=True,full_original_normalized_parent_states_equal=True,raw_parent_live_bytes_calls_return_and_records_equal=True,
           all_volatile_GP_FP_HILO_and_RA_root_outputs_poisoned=True,child_input_records_disjoint_from_owned_frame_and_parameter_homes=True,parent_RNG_float_direction_and_bounds_are_typed_opaque=True,
           larger_unrecovered_parent_receives_no_matching_credit=True,source_installed=False,matching_credit=0)
    p.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
