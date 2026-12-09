"""Execute the complete 259-word retail caller and check its full pointer continuation."""
from tools.tests.game_owner_ray_150efec8_match_guest import *
import tools.tests.game_owner_ray_150efec8_match_guest as g
PARENT=0x150eef80;PRIMARY_FACTORY=0x1513d2f0;RANDF=0x150ada68;LOOKUP=0x15083e90;PAIR=0x151a7950;AUX_FACTORY=0x15149130;TRAIL=0x150f0198
PRIMARY=0x81300000;CHILD=0x81301000;CHILD_DATA=0x81302000;AUX=0x81303000;LAST=0x81304000
EXTRA=tuple(p+i for p,n in((PRIMARY-16,0x420),(CHILD-16,0x220),(CHILD_DATA-16,0x220),(AUX-16,0x100),(LAST-16,0x100)) for i in range(n))
base_args=g.args
def chosen_args(c):return c.root_arguments if getattr(c,'root_arguments',()) else base_args(c)
g.args=chosen_args
args=chosen_args
source=Path(g.__file__).read_text();text=ast.get_source_segment(source,next(n for n in ast.parse(source).body if isinstance(n,ast.FunctionDef) and n.name=='reference'))
text=text.replace('def reference(initial,c):','def root_reference(initial,c,root_home):').replace('home=STACK+c.phase;','home=root_home;')
exec(compile(text,'<unchanged-root-reference-at-parent-call-home>','exec'))
@dataclass(frozen=True)
class ParentCase(Case):
    parent_selector:int=0;parent_null:int=0;primary_outcome:int=1;child_outcome:int=1;aux_outcome:int=1;root_arguments:tuple=()
def parent_arguments(c):return (0 if c.parent_null else owner(c),U(0xabcd0000+c.parent_selector),U(0xf00d0080+c.seed*17),U(0x98760000+c.seed))
class Parent(Machine):
    def __init__(self,words,c,control=None):
        body=list(struct.unpack('>259I',(O/'func_150EEF80-original-v3.bin').read_bytes()));code=dict(zip(range(ENTRY,ENTRY+4*len(words),4),words))
        if control=='stored-pointer-offset':assert body[238]==0xae020028;body[238]=0xae020024
        if control=='blue-argument':assert body[232]==0x240600ff;body[232]=0x240600fe
        super().__init__(body,c,raw=False,entry=PARENT,connected=code,arguments=parent_arguments(c));self.program_raw=words!=streams()[0] and words!=streams()[2]
        for p in EXTRA:self.memory[p]=(p*29+c.seed*11+90)&255
        for addr,n in((0x800a1814,4),(0x800a1818,4),(0x800a5480,12)):
            at=elf_slot_offset((B/'conker/build/conker.us.elf').read_bytes(),addr,n);blob=(B/'conker/build/conker.us.elf').read_bytes()[at:at+n]
            for i,b in enumerate(blob):self.memory[addr+i]=b
        self.r[4:8]=parent_arguments(c);self.before=self.r[:];self.initial=dict(self.memory);self.services=[];self.service_counts={};self.root_seen=False;self.root_verified=False;self.root_expected=None
    def execute(self,w):
        if self.root_seen and not self.root_verified and self.current_pc==ENTRY+136*4:
            m,calls,obs,value=self.root_expected
            assert public(self.memory,self.c)==public(m,self.c),('Root public boundary',self.c)
            assert self.calls==calls,('Root provider words',self.c,self.calls,calls)
            assert self.observations==obs,('Root snapshots',self.c)
            assert self.r[2]==value and self.r[16:24]==self.saved_root_gp[16:24] and self.r[28:31]==self.saved_root_gp[28:31] and self.f[20:]==self.saved_root_fp[20:]
            self.root_verified=True
        super().execute(w)
    def record_call(self,t):
        if t==ENTRY:
            assert not self.root_seen;self.root_seen=True;a=self.arguments(8);pa=parent_arguments(self.c)
            expected=(owner(self.c),self.c.parent_selector&255,255,217,160,PRIMARY,pa[2]&255,pa[3]);assert a==expected,(a,expected)
            self.c=replace(self.c,root_arguments=a);self.case=self.c;self.root_home=self.r[29];self.source=self.root_home-248+(0x8c if self.program_raw else 0x98);self.descriptor=self.root_home-248+(0x34 if self.program_raw else 0x40);self.link=self.root_home-248+(0xec if self.program_raw else 0x34)
            reference_initial=dict(self.memory)
            if self.program_raw:
                padding_initial=dict(self.memory)
                for i in (6,7,*range(0x4c,0x58)):self.memory[self.descriptor+i]=padding_initial[self.root_home-248+0x40+i]
                for i in (6,7):self.memory[self.link+i]=padding_initial[self.root_home-248+0x34+i]
                for i in range(0x5a,0x60):self.memory[self.source+i]=padding_initial[self.root_home-248+0x98+i]
            self.saved_root_gp=self.r[:];self.saved_root_fp=self.f[:];self.root_expected=root_reference(reference_initial,self.c,self.root_home);self.events.append(('ROOT',t,a));return
        if t in(SELECT,ALTERNATE,FACTORY) or t==COPY and ENTRY<=self.current_pc<ENTRY+548:return super().record_call(t)
        counts={RANDF:0,LOOKUP:1,PRIMARY_FACTORY:12,PAIR:4,AUX_FACTORY:9,TRAIL:7,COPY:3};assert t in counts,hex(t);a=self.arguments(counts[t]);self.services.append((t,a));self.events.append(('PARENT_SERVICE',t,a))
    def hook(self,t):
        if t in(SELECT,ALTERNATE,FACTORY) or t==COPY and ENTRY<=self.current_pc<ENTRY+548:return super().hook(t)
        self.service_counts[t]=self.service_counts.get(t,0)+1;n=self.service_counts[t];a=self.services[-1][1];value=0xdeadbeef;fvalue=None
        if t==RANDF:fvalue=(0,0x3e800000,0x3f000000,0x3f800000)[(self.c.seed+n)%4]
        elif t==LOOKUP:assert a==(18,);value=0x12345678
        elif t==PRIMARY_FACTORY:
            assert a[1:]==(0x800a4aa0,29,0,0,28,0,0,0,68,parent_arguments(self.c)[2]&255,parent_arguments(self.c)[3])
            value=PRIMARY if self.c.primary_outcome else 0
        elif t==PAIR:
            assert a[1:]==(16,parent_arguments(self.c)[2]&255,parent_arguments(self.c)[3]);value=CHILD+(n-1)*0x80 if self.c.child_outcome else 0
            if value:put(self.memory,value+0x60,CHILD_DATA+(n-1)*0x80)
        elif t==AUX_FACTORY:assert a==(300,0xffffffff,34,0xffffffff,0,32,8,parent_arguments(self.c)[2]&255,parent_arguments(self.c)[3]);value=AUX if self.c.aux_outcome else 0
        elif t==TRAIL:assert a==(70,255,130,0,PRIMARY,parent_arguments(self.c)[2]&255,parent_arguments(self.c)[3]);value=LAST
        else:
            assert t==COPY and a[2] in(8,16,68);blob=bytes(self.memory[a[1]+i] for i in range(a[2]))
            for i,b in enumerate(blob):self.memory[a[0]+i]=b
            value=a[0]
        self.clobber(value)
        if fvalue is not None:self.f[0]=fvalue
    def verify_parent(self):
        reached=not self.c.parent_null and self.c.parent_selector<2 and self.c.primary_outcome
        assert self.root_seen==bool(reached) and self.root_verified==bool(reached)
        answer=PRIMARY if reached else 0;assert self.r[2]==answer
        if reached:
            assert read(self.memory,PRIMARY+0x138)==(output(self.c) if self.c.outcome else 0)
            assert read(self.memory,PRIMARY+0x13c)==LAST
            assert self.service_counts[PAIR]==2
        assert self.r[16:24]==self.before[16:24] and self.r[28:]==self.before[28:] and self.f[20:]==self.before_f[20:]
def parent_state(m):return state(m),m.services,m.service_counts,m.root_seen,m.root_verified,m.root_expected
def main():
    dest=O/'callers-v24.json';assert not dest.exists();programs=streams();cases=[]
    for seed in range(24):
        for root_outcome in(0,1):cases.append(ParentCase(seed,root_outcome,seed%4,(seed&1)*8,seed%3==0,seed&1,0,seed&1,0,1,seed%2,seed%2))
    cases.extend([ParentCase(3,parent_null=1),ParentCase(4,parent_selector=2),ParentCase(5,parent_selector=255),ParentCase(7,primary_outcome=0)])
    seen=set();entries=0
    for c in cases:
        models=[]
        for w in programs:
            m=Parent(w,c).run();m.verify_parent();seen|=m.visits;models.append(m)
        assert parent_state(models[0])==parent_state(models[2])
        if models[0].root_seen:entries+=1
        # Parent-visible effects agree even when source-tail bytes were indeterminate before overwrite.
        assert all(bytes(m.memory[p] for p in EXTRA)==bytes(models[0].memory[p] for p in EXTRA) for m in models)
    assert {PARENT+4*i for i in range(259)}<=seen,len({PARENT+4*i for i in range(259)}-seen)
    controls=[]
    for kind in('stored-pointer-offset','blue-argument'):
        try:Parent(programs[0],ParentCase(3),control=kind).run().verify_parent()
        except AssertionError:controls.append(kind)
        else:raise AssertionError(('Ineffective caller control',kind))
    report=dict(passed=True,complete_original_caller_words=259,all_caller_words_visited=True,cases=len(cases),executions=len(cases)*3,root_entries=entries,
        effective_caller_controls=controls,full_eight_argument_root_interface_and_pointer_store_at_primary_138_checked=True,
        owner_null_selector_limit_primary_allocation_failure_and_root_failure_checked=True,parent_GP_FP_and_frame_preserved=True,
        original_normalized_complete_parent_state_equal=True,parent_other_services_are_explicit_contracts=True,
        caller_C_placeholder_not_changed_or_credited=True,raw_indeterminate_padding_limits_unchanged=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
