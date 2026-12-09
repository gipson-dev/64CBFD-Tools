"""Independent spatial-list reference and original/private guest execution."""
from tools.experiments.game_spatial_target_1507ffd8_match import *
from dataclasses import dataclass,replace,asdict
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode,AccessBoundary
import math
ENTRY=0x1507ffd8;AREA=0x150a3194;ANGLE=0x15037698
BASE=0x800cc2d0;HEADS=0x800dce50;GROUPS=0x80086c50;RANGE=0x8009bd04;NODES=0x81100000;MARK=0x811f0000;OUT_TOKEN=0xfeed007c
U=lambda x:x&0xffffffff
S=lambda x:((x&0xffffffff)^0x80000000)-0x80000000

def floating(v):return struct.unpack('>f',struct.pack('>I',U(v)))[0]
def bits(v):
    try:return struct.unpack('>I',struct.pack('>f',v))[0]
    except OverflowError:return 0xff800000 if v<0 else 0x7f800000
def sub(a,b):return bits(floating(a)-floating(b))
def add(a,b):return bits(floating(a)+floating(b))
def mul(a,b):return bits(floating(a)*floating(b))
def trunc(v):
    f=floating(v)
    return U(math.trunc(f)) if math.isfinite(f) and -2147483648<=f<2147483648 else 0x80000000

def quotient(v,d):return U((-1 if S(v)<0 else 1)*(abs(S(v))//d))
@dataclass(frozen=True)
class Case:
    seed:int=0;gate:int=1;accept:int=0;scenario:int=1;mutation:int=0;phase:int=0;stack_actor:int=0

def actor(c):return STACK+c.phase+64 if c.stack_actor else BASE+(c.seed%7)*0x32c

def addresses(c):
    return tuple(sorted({p+i for p,n in((actor(c)-16,0x34c),(NODES-16,0x620),(HEADS-16,0x360),(GROUPS-16,44),(RANGE-4,12),(MARK,16)) for i in range(n)}))
def public(m,c):return bytes(m[p] for p in addresses(c))
def fixture(c):
    m={STACK+c.phase+i:(i*17+c.seed*13+165)&255 for i in range(-4096,1536)}
    m.update({p:(p*29+c.seed*11+90)&255 for p in addresses(c)})
    for i,v in enumerate((21,22,23)):put(m,GROUPS+4*i,v)
    put(m,RANGE,0x49742400)
    for i in range(208):put(m,HEADS+4*i,0)
    for i in range(6):
        put(m,NODES+i*256+8,0)
        for off in(0x98,0x9c,0xa0):put(m,NODES+i*256+off,0)
    for i,v in enumerate((1.25,-2.5,3.75)):put(m,actor(c)+0x14+4*i,bits(v))
    if c.scenario:
        for group,index in((21,0),(22,2),(23,3)):put(m,HEADS+group*4,NODES+index*256)
        put(m,NODES+8,NODES+256);put(m,NODES+3*256+8,NODES+4*256)
        for i in range(6):
            for j,v in enumerate((1.25+((2000 if i==0 else 10+i)), -2.5,3.75)):put(m,NODES+i*256+0x98+4*j,bits(v))
    if c.scenario==2:
        for i,v in enumerate((bits(1000.0),0x4479ffff,bits(2000.0),bits(0.0),bits(1.0),bits(2.0))):put(m,NODES+i*256+0x98,add(read(m,actor(c)+0x14),v))
    if c.scenario==3:
        for i,v in enumerate((0x7fc12345,0x7f800000,0xff800000,bits(4.0),bits(1.0),0x7fc54321)):put(m,NODES+i*256+0x98,v)
    if c.scenario==4:put(m,RANGE,(0,0x80000000,0xbf800000,0x7f800000,0x7fc12345)[c.seed%5])
    if c.scenario==5:
        for off in(0x14,0x18,0x1c):put(m,actor(c)+off,(0x7fc12345,0x7f800000,0xcf000000)[c.seed%3])
    return m

def result(c,t,n):
    if t==AREA:return 0x81234500 if (c.gate==1 and n==1) or(c.gate==2 and n==2) else 0
    assert t==ANGLE
    return (1,0x100,0x80000000)[c.seed%3] if c.accept and n==c.accept else 0

def effect(m,c,t,n,args):
    put(m,MARK,U(read(m,MARK)+1))
    if t==AREA and c.mutation&1:
        for i,v in enumerate((7.5,-9.25,5.5)):put(m,actor(c)+0x14+4*i,bits(v+n))
        for i,v in enumerate((23,21,22)):put(m,GROUPS+4*i,v)
    if t==ANGLE and c.mutation&2:
        put(m,RANGE,0);put(m,GROUPS,22);put(m,GROUPS+4,23);put(m,GROUPS+8,21)
        put(m,HEADS+23*4,NODES+5*256)
        put(m,actor(c)+0x18,add(read(m,actor(c)+0x18),bits(1.0)))
        if n==1:put(m,args[-1]+8,NODES+4*256)
    if c.mutation&4:put(m,STACK+c.phase+4,U(0x12340000+n))

def reference(initial,c):
    m=dict(initial);calls=[];obs=[];counts={};a=actor(c)
    def call(t,args,node=None):
        counts[t]=counts.get(t,0)+1;n=counts[t];calls.append((t,tuple(map(U,args))));obs.append(public(m,c));v=result(c,t,n)
        effect(m,c,t,n,tuple(args)+(node,) if node is not None else args);return v
    args=(4,5,*[trunc(read(m,a+off)) for off in(0x14,0x18,0x1c)])
    ok=call(AREA,args)
    if not ok:ok=call(AREA,(4,11,*[trunc(read(m,a+off)) for off in(0x14,0x18,0x1c)]))
    if not ok:return m,calls,obs,0
    groups=tuple(read(m,GROUPS+4*i) for i in range(3));limit=read(m,RANGE)
    for group in groups:
        assert 0<=group<208
        node=read(m,HEADS+4*group);iterations=0
        while node:
            iterations+=1;assert iterations<24,('Unexpected reference cycle',c)
            x,y,z=(read(m,node+off) for off in(0x98,0x9c,0xa0))
            dx,dy,dz=(sub(v,read(m,a+off)) for v,off in zip((x,y,z),(0x14,0x18,0x1c)))
            distance=add(add(mul(dx,dx),mul(dy,dy)),mul(dz,dz))
            if floating(distance)<floating(limit):
                args=(quotient(U(a-BASE),0x32c),0,0,x,y,z,OUT_TOKEN,bits(90.0),0,0)
                if call(ANGLE,args,node):return m,calls,obs,1
            node=read(m,node+8)
    return m,calls,obs,0

class Machine(FactoryOracle):
    def __init__(self,words,c,raw=False,entry=ENTRY,connected=None,arguments=None):
        self.c=c;self.raw=raw;self.root_home=STACK+c.phase;self.output=self.root_home-(12 if raw else 52)
        super().__init__(words,fixture(c),c,entry=entry,s=SYMBOLS,connected=connected,arguments=(actor(c),) if arguments is None else arguments)
        self.initial=dict(self.memory);self.observations=[];self.counts={};self.code=TrackedCode(self.code,self)
        for reg in(*range(1,29),30):self.r[reg]=U(0x91827364+c.seed*0x10203+reg*0x1020304)
        self.r[4]=actor(c);self.r[0]=0;self.f[:]=[U(0xabc12345+i*0x1234567+c.seed) for i in range(32)];self.before=self.r[:];self.before_f=self.f[:];self.saved_f=self.f[20:]
    def execute(self,w):
        # Exact MIPS trunc.w.s invalid-conversion word, used only in guest-only cases.
        if w>>26==17 and w>>21&31==16 and w&63==13:
            self.f[w>>6&31]=trunc(self.f[w>>11&31]);self.r[0]=0;return
        super().execute(w)
    def record_call(self,t):
        assert t in(AREA,ANGLE),hex(t);args=list(self.arguments(5 if t==AREA else 10))
        if t==ANGLE:assert args[6]==self.output,(hex(args[6]),hex(self.output));args[6]=OUT_TOKEN
        self.calls.append((t,tuple(map(U,args))));self.observations.append(public(self.memory,self.c));self.events.append(('CALL',t,tuple(args)))
    def clobber(self,v):
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=U(0xa5000000+reg+self.c.seed*0x10000+len(self.calls))
        self.f[:20]=[0xa5000000+i for i in range(20)];self.r[2]=U(v);self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def hook(self,t):
        self.counts[t]=self.counts.get(t,0)+1;n=self.counts[t];args=self.calls[-1][1];v=result(self.c,t,n)
        node=self.r[16] if t==ANGLE else None
        effect(self.memory,self.c,t,n,tuple(args)+(node,) if node is not None else args)
        if t==ANGLE:
            for i,vv in enumerate(args[3:6]):self.put(self.output+4*i,vv,4)
        self.clobber(v)
    def verify(self,expected):
        m,calls,obs,v=expected
        assert public(self.memory,self.c)==public(m,self.c),('Public RAM',self.c)
        assert self.calls==calls,('Provider arguments',self.c,self.calls,calls)
        assert self.observations==obs,('Provider observations',self.c)
        assert self.r[2]==v and self.r[16:24]==self.before[16:24] and self.r[28:31]==self.before[28:31]
        assert self.f[20:]==self.before_f[20:]

def corpus():
    for seed in range(180):yield Case(seed,seed%3,(seed//3)%5,seed%5,seed%8,(seed&1)*8,seed%11==0)
    for gate in(0,1,2):
        for accept in(0,1,2,3,4):
            for mutation in(0,1,2,3):yield Case(3,gate,accept,2,mutation,0,0)
    for seed in range(9):yield Case(seed,seed%3,0,5,0,0,0)

def streams():return [tuple(bound_blob(*payload(O/n,FN),SYMBOLS)) for n in('original-v3.o','candidate-v7-owner.o','normalized-v15.o')]
def state(m):return(m.memory,m.r,m.f,m.calls,m.observations,m.events,m.trace,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)

def main():
    dest=O/'guest-v17.json';assert not dest.exists();programs=streams();seen=[set(),set(),set()];cases=calls=0
    for c in corpus():
        first=Machine(programs[0],c);expected=reference(first.initial,c)
        models=[]
        for j,w in enumerate(programs):
            m=first if j==0 else Machine(w,c,raw=j==1);m.run();m.verify(expected);seen[j]|=m.visits;models.append(m)
        assert state(models[0])==state(models[2])
        cases+=1;calls+=len(expected[1])
    missing=[[i for i in range(len(w)) if ENTRY+4*i not in cov] for w,cov in zip(programs,seen)]
    assert missing==[[94,98,99,100,114],[93,97,98,99,113],[94,98,99,100,114]],missing
    cuts=0
    for c in(Case(3,1,0,1,3),Case(7,2,2,2,2,8,1),Case(9,0,0,0,0)):
        limit=Machine(programs[0],c).run().all_accesses
        for cut in range(limit+1):
            pair=[];ends=[]
            for w in(programs[0],programs[2]):
                m=Machine(w,c);m.cut=cut
                try:m.run();ends.append('return')
                except AccessBoundary:ends.append('cut')
                pair.append(m)
            assert ends[0]==ends[1] and state(pair[0])==state(pair[1]);cuts+=1
    controls=[]
    for label,index,new in(('missing-f24-save',11,0),('missing-f24-restore',124,0),('output-end-role-collision',62,0x27b400a4)):
        bad=list(programs[2]);bad[index]=new;c=Case(3,1,1,1,0)
        try:m=Machine(tuple(bad),c);m.run();m.verify(reference(m.initial,c))
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective allocation control',label))
    report=dict(passed=True,cases=cases,executions=cases*3,reference_provider_calls=calls,program_words=list(map(len,programs)),unvisited_indices=missing,
        every_reachable_word_visited=True,unvisited_fixed_divisor_guard_and_duplicate_prefetch_sites_explicit=True,
        original_normalized_complete_state_and_access_cut_pairs=cuts,effective_allocation_controls=controls,
        public_RAM_calls_and_observations_equal=True,threshold_and_group_snapshot_lifetimes_and_next_reload_covered=True,
        full_width_pointer_gates_and_boolean_result_and_saved_GP_FP_checked=True,all_external_FP20_through31_seeded_and_preserved=True,
        guest_only_invalid_float_conversion_and_stack_actor_cases=True,providers_explicit_contracts_not_transitive_gameplay=True,raw_precise_fault_equivalence_not_claimed=True,
        native_fullcaller_and_image_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+chr(10));print(json.dumps(report),flush=True)
if __name__=='__main__':main()
