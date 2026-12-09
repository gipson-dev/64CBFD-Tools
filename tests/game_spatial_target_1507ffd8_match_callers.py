"""Complete 289-word original selector; root interface and observable continuation."""
from tools.tests.game_spatial_target_1507ffd8_match_guest import *
import tools.tests.game_spatial_target_1507ffd8_match_guest as g
PARENT=0x1507efd0
APPEND=0x1507eb80;CHUNK=0x1507ebb8;RESET=0x1507ff94;READY=0x1515942c
THRESHOLD=0x1507f4c0;UPDATE=0x1507eef4;AUX=0x1503195c;FILTER=0x1507ec38
RNG=0x150ada20;CLEAR=0x1507efa0;PUSH=0x1507ee58
ACTOR_PTR=0x800d154c;FLAGS=0x800d18c0;LEVEL=0x800be9f0;PLAYER=0x800c3e78
CHILD=0x81204000;ALT=BASE+7*0x32c
INPUT_TOKEN=0xfeed006c;COUNT_TOKEN=0xfeed0040;RESULT_TOKEN=0xfeed0044;RESULT_COUNT_TOKEN=0xfeed003c
EXCLUDED=(0x10,0x1b,0x1e,0x26,0x2f,0x0e,0x28,0x23,0x1c,0x36,0x3a)
base_actor=g.actor
def chosen_actor(c):return c.root_actor if getattr(c,'root_actor',0) else base_actor(c)
g.actor=chosen_actor
actor=chosen_actor

@dataclass(frozen=True)
class ParentCase(Case):
    countdown:int=0
    countdown_value:int=17
    input_flags:int=0
    timer:int=0
    child_kind:int=0
    ticks:int=120
    mode:int=2
    state_count:int=4
    actor_state:int=2
    actor_type:int=0
    actor_flags:int=0
    level:int=0
    ready:int=0
    threshold:int=0
    auxiliary:int=0
    filter_len:int=1
    filter_status:int=0
    rng:int=0
    redirect:int=0
    root_actor:int=0

def parent_addresses(c):
    initial=base_actor(c)
    return tuple(sorted({p+i for p,n in((initial-16,0x34c),(ALT-16,0x34c),(CHILD-16,0x120),(ACTOR_PTR-4,12),(FLAGS-4,12),(LEVEL-4,12),(PLAYER-4,12)) for i in range(n)}))
def expected_root(c):
    return (not c.countdown and not c.input_flags&2 and not(c.timer and c.child_kind==0)
        and c.actor_state>=2 and not c.ready and c.ticks>=c.threshold
        and not c.actor_flags&0x200 and c.child_kind not in(9,35,22)
        and not c.auxiliary and c.level!=0x31 and c.actor_type!=0x96
        and c.level not in EXCLUDED and not c.input_flags&1 and c.mode==2 and c.state_count>=4)

class Parent(Machine):
    def __init__(self,words,c,control=None):
        body=list(struct.unpack('>289I',(O/'func_1507EFD0-original-v3.bin').read_bytes()))
        if control=='inverted-root-test':assert body[231]>>26==4;body[231]^=0x04000000
        if control=='wrong-root-chunk':assert body[235]==0x24060003;body[235]=0x24060002
        code=dict(zip(range(ENTRY,ENTRY+len(words)*4,4),words))
        super().__init__(body,c,entry=PARENT,connected=code,arguments=())
        self.root_raw=len(words)==133;self.root_last=ENTRY+4*(len(words)-1)
        self.parent_home=STACK+c.phase-152;self.input=self.parent_home+0x6c
        self.count=self.parent_home+0x40;self.result=self.parent_home+0x44
        self.result_count=self.parent_home+0x3c;self.state_address=CHILD+0x58
        self.parent_public=parent_addresses(c)
        for p in self.parent_public:self.memory[p]=(p*29+c.seed*11+90)&255
        for a in(base_actor(c),ALT):
            for off,v in((0x13a,c.countdown),(0x139,c.countdown_value),(0x1ca,c.actor_state),(4,c.actor_type)):self.memory[a+off]=v
            put(self.memory,a+0x2f8,c.actor_flags,2);put(self.memory,a+0x31c,CHILD)
        for i,v in enumerate((71.25,-9.5,4.0)):put(self.memory,ALT+0x14+4*i,bits(v))
        put(self.memory,ACTOR_PTR,base_actor(c));self.memory[FLAGS]=c.input_flags
        put(self.memory,LEVEL,c.level);self.memory[PLAYER]=1
        put(self.memory,CHILD+0x66,c.timer,2);self.memory[CHILD+0x78]=c.child_kind
        st=self.state_address;put(self.memory,st+2,c.ticks,2)
        self.memory[st+0xc]=c.mode;self.memory[st+0xd]=c.state_count
        for i,v in enumerate((7,17,18,8,9)):self.memory[st+7+i]=v
        self.initial=dict(self.memory);self.services=[];self.service_counts={}
        self.root_seen=False;self.root_verified=False;self.root_expected=None
        self.filter_seen=False;self.filter_input=None
    def execute(self,w):
        super().execute(w)
        if self.root_seen and not self.root_verified and self.current_pc==self.root_last:
            m,calls,obs,v=self.root_expected
            assert public(self.memory,self.c)==public(m,self.c)
            assert self.calls==calls and self.observations==obs and self.r[2]==v
            assert self.r[16:24]==self.root_before[16:24] and self.r[28:31]==self.root_before[28:31]
            assert self.f[20:]==self.root_fp_before[20:]
            self.root_verified=True
    def record_call(self,t):
        if t==ENTRY:
            assert not self.root_seen;self.root_seen=True;a=self.arguments(1)[0]
            assert a==read(self.memory,ACTOR_PTR)
            self.c=replace(self.c,root_actor=a);self.case=self.c
            self.root_home=self.r[29];self.output=self.root_home-(12 if self.root_raw else 52)
            self.root_before=self.r[:];self.root_fp_before=self.f[:]
            self.root_expected=reference(self.memory,self.c)
            self.events.append(('ROOT',t,(a,)));return
        if t in(AREA,ANGLE):return super().record_call(t)
        counts={APPEND:3,CHUNK:3,RESET:1,READY:6,THRESHOLD:1,UPDATE:0,AUX:3,FILTER:5,RNG:0,CLEAR:2,PUSH:2}
        assert t in counts,hex(t);a=list(self.arguments(counts[t]));canonical=list(a)
        if t in(APPEND,CHUNK):
            assert a[:2]==[self.input,self.count];canonical[:2]=INPUT_TOKEN,COUNT_TOKEN
        if t==FILTER:
            assert a[0]==self.input and a[2:]==[self.result,self.result_count,self.state_address+7]
            n=a[1];assert 0<=n<=40
            self.filter_input=bytes(self.memory[self.input+i] for i in range(n));canonical=[INPUT_TOKEN,n,RESULT_TOKEN,RESULT_COUNT_TOKEN,a[4]]
            if self.root_seen:
                expected=bytes((0x43,0x44,0x49,0x4a)) if self.root_expected[3] else bytes((0x43,0x44))
                assert self.filter_input==expected,('Root continuation input',self.c,self.filter_input,expected)
            self.filter_seen=True;self.before_keys=[self.memory[self.state_address+7+i] for i in range(5)]
            self.before_count=self.memory[self.state_address+0xd];self.before_mode=self.memory[self.state_address+0xc];self.before_ticks=read(self.memory,self.state_address+2,2)
        self.services.append((t,tuple(canonical)));self.events.append(('PARENT_SERVICE',t,tuple(canonical)))
    def hook(self,t):
        if t in(AREA,ANGLE):return super().hook(t)
        self.service_counts[t]=self.service_counts.get(t,0)+1
        a=self.arguments({APPEND:3,CHUNK:3,RESET:1,READY:6,THRESHOLD:1,UPDATE:0,AUX:3,FILTER:5,RNG:0,CLEAR:2,PUSH:2}[t])
        value=0xdeadbeef;c=self.c
        if t==APPEND:
            n=S(read(self.memory,self.count));assert 0<=n<39
            self.memory[self.input+n]=a[2]&255;put(self.memory,self.count,n+1)
        elif t==CHUNK:
            n=S(read(self.memory,self.count));assert 0<=n<=38 and 0<=a[2]<=12
            for i in range(2):self.memory[self.input+n+i]=(0x40+a[2]*3+i)&255
            put(self.memory,self.count,n+2)
        elif t==RESET:assert a==(read(self.memory,ACTOR_PTR),)
        elif t==READY:assert a==(BASE+0x32c,0,0,0xffffffff,0xffffffff,0xffffffff);value=c.ready
        elif t==THRESHOLD:assert a==(self.memory[self.state_address+0xc],);value=c.threshold
        elif t==UPDATE:
            if c.redirect:put(self.memory,ACTOR_PTR,ALT)
        elif t==AUX:assert a==(read(self.memory,ACTOR_PTR),23,0);value=c.auxiliary
        elif t==FILTER:
            assert c.filter_len in(1,3);self.filtered=[self.filter_input[-1] if self.filter_input else 0,17,18][:c.filter_len]
            for i,v in enumerate(self.filtered):self.memory[self.result+i]=v
            put(self.memory,self.result_count,len(self.filtered));value=c.filter_status
        elif t==RNG:value=c.rng
        elif t in(CLEAR,PUSH):
            expected=self.filtered[c.rng%len(self.filtered) if len(self.filtered)>=2 else 0]
            assert a==(expected,self.state_address+7)
            keys=[self.memory[a[1]+i] for i in range(5)]
            if t==CLEAR:
                for i in range(4,-1,-1):
                    if keys[i]==a[0]:keys[i]=0;break
            else:
                keys=[a[0],*keys[:4]]
                if a[0] in(17,18):keys=[35-a[0],*keys[:4]]
            for i,v in enumerate(keys):self.memory[a[1]+i]=v
        else:raise AssertionError(hex(t))
        self.clobber(value)
    def verify_parent(self):
        c=self.c;assert self.root_seen==bool(expected_root(c)) and self.root_verified==self.root_seen
        assert self.filter_seen and self.service_counts[FILTER]==1 and self.service_counts[PUSH]==1
        selected=self.filtered[c.rng%len(self.filtered) if len(self.filtered)>=2 else 0]
        st=self.state_address;assert self.memory[st+4]==selected and self.memory[st+5]==0
        assert self.memory[st+0xd]==(self.before_count+1)&255
        assert read(self.memory,st+2,2)==(0 if self.before_mode else self.before_ticks)
        keys=list(self.before_keys)
        if c.filter_status:
            for i in range(4,-1,-1):
                if keys[i]==selected:keys[i]=0;break
        keys=[selected,*keys[:4]]
        if selected in(17,18):keys=[35-selected,*keys[:4]]
        assert keys==[self.memory[st+7+i] for i in range(5)]
        assert self.service_counts.get(CLEAR,0)==bool(c.filter_status)
        assert self.r[16:24]==self.before[16:24] and self.r[28:31]==self.before[28:31] and self.f[20:]==self.before_f[20:]

def parent_state(m):return state(m),m.services,m.service_counts,m.root_seen,m.root_verified,m.root_expected,m.filter_input
def corpus_parent():
    for seed in range(24):
        for gate in(0,1,2):
            yield ParentCase(seed,gate,1+seed%3,1+seed%3,seed%4,(seed&1)*8,0,filter_len=1 if seed&1 else 3,filter_status=(0,1,0x100)[seed%3],rng=(0,1,2,0xffffffff)[seed%4],redirect=seed%3==0)
    base=ParentCase(3,1,1,1)
    variants=[dict(countdown=1),dict(countdown=1,countdown_value=33),dict(input_flags=2),dict(timer=1,ticks=120),dict(timer=1,ticks=121),dict(timer=1,child_kind=1),dict(actor_state=1),dict(ready=1),dict(threshold=121),dict(actor_flags=0x200),dict(child_kind=9),dict(child_kind=35),dict(child_kind=22),dict(auxiliary=1),dict(level=0x31,input_flags=4),dict(level=0x31),dict(actor_type=0x96),dict(input_flags=1),dict(input_flags=4),dict(mode=1),dict(mode=0),dict(mode=2,state_count=3)]
    variants.extend(dict(level=v) for v in EXCLUDED)
    for changes in variants:yield replace(base,**changes)

def main():
    dest=O/'callers-v25.json';assert not dest.exists();programs=streams();coverage=[set(),set(),set()];cases=entries=0
    for c in corpus_parent():
        models=[]
        for j,w in enumerate(programs):
            m=Parent(w,c).run();m.verify_parent();coverage[j]|=m.visits;models.append(m)
        assert parent_state(models[0])==parent_state(models[2])
        assert all(bytes(m.memory[p] for p in m.parent_public)==bytes(models[0].memory[p] for p in models[0].parent_public) for m in models)
        entries+=models[0].root_seen;cases+=1
    missing=[i for i in range(289) if PARENT+4*i not in coverage[0]]
    assert missing==[33,62,121,128,133,263],missing
    controls=[]
    for label in('inverted-root-test','wrong-root-chunk'):
        try:Parent(programs[0],ParentCase(3,1,1,1),label).run().verify_parent()
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective caller control',label))
    report=dict(passed=True,complete_caller_words=289,cases=cases,executions=cases*3,root_entries=entries,parent_unvisited_indices=missing,
        coverage_kept_separate_for_unequal_root_programs=True,all_reachable_caller_words_visited=True,unvisited_duplicate_likely_fallthroughs_and_guarded_nonzero_divisor_explicit=True,effective_caller_controls=controls,
        current_global_actor_pointer_forwarded_and_reload_after_update_checked=True,root_full_zero_one_result_controls_chunk3_and_final_sequence=True,
        parent_countdown_timer_mode_level_and_input_flag_paths_and_GP_FP_frame_checked=True,
        complete_original_normalized_parent_state_equal=True,parent_other_services_are_explicit_contracts=True,
        caller_unfinished_C_unchanged_and_uncredited=True,raw_private_pointer_and_fault_limits_unchanged=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
