"""Exercise original, complete C and normalized expiration against an independent model."""
from tools.experiments.game_shared_resource_expiration_15084a18_match import *
from dataclasses import dataclass,asdict
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import TrackedCode,AccessBoundary
from tools.tests.test_game_actor_triangle_transform_match import TriangleOracle
from tools.tests.game_animation_timeline_oracle import signed
import inspect,textwrap,time
ENTRY=0x15084A18;PAIR=0x150843AC;SERVICE=0x1510D720;FREE=0x10004074
POOL=SYMBOLS['D_800CC2D0'];END=SYMBOLS['D_800D121C'];RES=SYMBOLS['D_800D19A0'];USES=SYMBOLS['D_800C5C08'];REFS=SYMBOLS['D_800D1F80'];TIMERS=SYMBOLS['D_800D2040'];LISTS=SYMBOLS['D_800C5338'];COUNTS=SYMBOLS['D_800C5628']
ARENA,IDS,LINKS,BIG=0x81100000,0x81200000,0x81300000,0x81400000
assert END==POOL+25*0x32C
U=lambda n:n&0xffffffff
@dataclass(frozen=True)
class Case:
    seed:int=0;mutation:int=0;alias:int=0;phase:int=0;full:int=0;gate:int=0;sweep:int=-1;large:int=0
def identities(c):
    i=(0,1,186,128,64,17,185,100)[c.seed%8];return i,(i+73)%187,(i+1)%187
def resource(i):return ARENA+i*128+0x38
def regions(c):
    out=[(POOL-8,26*0x32C+16),(RES-8,187*4+16),(USES-8,187*4+16),(REFS-8,187+16),(TIMERS-8,187+16),(LISTS-8,187*4+16),(COUNTS-8,187*2+16),(ARENA-8,187*128+16),(IDS-8,26*8+16),(LINKS-8,512+16)]
    if c.large:out.append((BIG-8,c.large*12+16))
    return out
def public_addresses(c):return tuple(sorted({p+j for p,n in regions(c) for j in range(n)}))
def public_bytes(m,c,addresses=None):return bytes(m[p] for p in(public_addresses(c) if addresses is None else addresses))
def fixture(c):
    a,b,alt=identities(c);addresses=public_addresses(c);m={STACK+c.phase+j:(j*17+c.seed*13+165)&255 for j in range(-2048,512)};m.update({p:(p*29+c.seed*11+90)&255 for p in addresses})
    for i in range(187):
        put(m,RES+i*4,resource(i));put(m,USES+i*4,1);put(m,LISTS+i*4,LINKS+(i&1)*256);put(m,COUNTS+i*2,(i+c.seed)%5,2)
        m[REFS+i]=(i*7+c.seed)&255;m[TIMERS+i]=(0,255,2,254,128,3)[(i+c.seed)%6] if c.sweep<0 else(c.sweep+i)&255
    for i in(a,b):m[TIMERS+i]=1;put(m,USES+i*4,0);put(m,LISTS+i*4,LINKS+(i&1)*256);put(m,COUNTS+i*2,(c.seed%4)+1,2)
    if c.gate==1:put(m,RES+a*4,0)
    elif c.gate in(2,3):put(m,USES+a*4,1 if c.gate==2 else 0x80000000)
    elif c.gate>=4:m[TIMERS+a]=(2,255,0,254)[c.gate-4]
    for actor in range(26):
        p=POOL+actor*0x32C;active=actor<25 and not c.large and(c.full or actor in(0,24))
        put(m,p,(1,0x80000000,0xffffffff)[(actor+c.seed)%3] if active else 0)
        count=7 if c.full else(actor+c.seed)%8;m[p+0x2C9]=count if active else 0;put(m,p+0x2C4,IDS+actor*8)
        for j in range(8):m[IDS+actor*8+j]=(a,b,255,a,42,b,a,255)[(j+actor+c.seed)%8]
        for j in range(14):put(m,p+0x28C+j*4,(resource(a),resource(b),0,resource(alt))[(j+actor+c.seed)%4])
    tags=(0,0x0fffffff,0x10000000,0x7fffffff,0x80000000,0xffffffff)
    handles=(0,1,0x7fffffff,0x80000000,0xffffffff,0xfffffffe,0x01020304,0xfedcba98)
    for group in range(2):
        for j in range(8):
            p=LINKS+group*256+j*12;put(m,p,tags[(j+c.seed+group)%len(tags)]);put(m,p+4,handles[(j+c.seed)%8]);put(m,p+8,U(c.seed*0x1020304+j))
    if c.alias==1:
        for actor in(0,24):put(m,POOL+actor*0x32C+0x2C4,REFS)
        for j in range(7):m[REFS+j]=a if j&1 else b
    elif c.alias==2:
        put(m,LISTS+a*4,POOL+0x28C);put(m,COUNTS+a*2,3,2)
    elif c.alias==3:
        for actor in(0,24):put(m,POOL+actor*0x32C+0x2C4,TIMERS)
    if c.large:
        m[TIMERS+a]=1;m[TIMERS+b]=0;put(m,RES+a*4,resource(a));put(m,USES+a*4,0);put(m,COUNTS+a*2,c.large,2);put(m,LISTS+a*4,BIG)
        for j in range(c.large):put(m,BIG+j*12,0x10000000 if j==c.large-1 else 0x0fffffff);put(m,BIG+j*12+4,0xfedcba98);put(m,BIG+j*12+8,j)
    return m
def effect(m,c,target,args,ordinal):
    if not c.mutation:return
    a,b,alt=identities(c)
    if target==PAIR:
        record,slot=args;actor=(record-POOL)//0x32C;assert 0<=actor<25 and slot<7
        m[record+0x2C9]=(1,7,3,0)[(c.seed+ordinal)%4];put(m,record+0x2C4,IDS+((actor+1)%25)*8)
        put(m,record+0x28C+((slot*2+1)%14)*4,resource(alt));put(m,RES+a*4,resource(alt))
        put(m,LISTS+a*4,LINKS+(ordinal&1)*256);put(m,COUNTS+a*2,ordinal%4,2);m[REFS+a]^=47;m[TIMERS+a]=(0,1,255,2)[ordinal%4]
    elif target==SERVICE:
        put(m,COUNTS+a*2,(1,3,0,2)[ordinal%4],2);put(m,LISTS+a*4,LINKS+((ordinal+1)&1)*256)
        for group in range(2):put(m,LINKS+group*256+((ordinal%7)+1)*12,0x80000000 if ordinal&1 else 0)
        m[REFS+a]=ordinal&255
    else:
        assert target==FREE;put(m,RES+a*4,resource(alt));m[TIMERS+a]=(0,1,255,254)[c.seed%4];m[REFS+a]=0xa7
def reference(initial,c,addresses=None):
    m=dict(initial);calls=[];obs=[];addresses=public_addresses(c) if addresses is None else addresses
    def call(t,args):
        args=tuple(map(U,args));calls.append((t,args));obs.append(public_bytes(m,c,addresses));effect(m,c,t,args,len(calls));assert len(calls)<1024
    for identity in range(187):
        timer=m[TIMERS+identity]
        if timer in(0,255):continue
        resource_slot=RES+identity*4
        if timer==1 and read(m,resource_slot)!=0 and read(m,USES+identity*4)==0:
            for actor in range(25):
                record=POOL+actor*0x32C
                if read(m,record)==0:continue
                slot=0
                while slot<m[record+0x2C9]:
                    for word in range(2):
                        p=record+0x28C+slot*8+word*4
                        if read(m,p)==read(m,resource_slot):put(m,p,0)
                    if m[read(m,record+0x2C4)+slot]==identity:call(PAIR,(record,slot))
                    slot+=1;assert slot<=255
            cursor=read(m,LISTS+identity*4);index=0
            while index<read(m,COUNTS+identity*2,2):
                if read(m,cursor)>=0x10000000:call(SERVICE,(read(m,cursor+4),))
                index+=1;cursor+=12;assert index<=65535
            call(FREE,(U(read(m,resource_slot)-0x38),));m[REFS+identity]=0;put(m,resource_slot,0)
        m[TIMERS+identity]=(m[TIMERS+identity]-1)&255
    return m,calls,obs
class Machine(FactoryOracle):
    def __init__(self,words,c):
        self.c=c;super().__init__(words,fixture(c),c,entry=ENTRY,s=SYMBOLS,arguments=());self.addresses=public_addresses(c);self.initial=dict(self.memory);self.calls=[];self.observations=[]
        self.code=TrackedCode(self.code,self)
        for r in(*range(1,29),30):self.r[r]=U(0x91827364+c.seed*0x10203+r*0x1020304)
        self.r[0]=0;self.before=self.r[:];self.before_f=self.f[:]
    def record_call(self,t):
        assert t in(PAIR,SERVICE,FREE),hex(t);a=tuple(map(U,self.arguments(2 if t==PAIR else 1)))
        self.calls.append((t,a));self.observations.append(public_bytes(self.memory,self.c,self.addresses));self.events.append(('CALL',t,a))
    def hook(self,t):
        effect(self.memory,self.c,t,self.calls[-1][1],len(self.calls))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):self.r[r]=U(0xa5000000+r+self.c.seed*0x10000+len(self.calls))
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo,self.condition=0xa5000010,0xa5000011,True
    def verify(self,expected):
        m,calls,obs=expected;assert public_bytes(self.memory,self.c,self.addresses)==public_bytes(m,self.c,self.addresses),('Public RAM',self.c)
        assert self.calls==calls and self.observations==obs,('Provider transcript',self.c,self.calls[:30],calls[:30])
        assert self.f[20:]==self.before_f[20:]
        assert bytes(self.memory[STACK+self.c.phase+j] for j in range(128))==bytes(self.initial[STACK+self.c.phase+j] for j in range(128)),('Caller frame',self.c)
_run=textwrap.dedent(inspect.getsource(TriangleOracle.run)).replace('range(50000)','range(2500000)');_ns=dict(globals());exec(compile(_run,'<unchanged-owned-stepper-with-larger-bounded-budget>','exec'),_ns);Machine.run=_ns['run']
def corpus():
    for seed in range(96):yield Case(seed,seed&1,(seed//2)%4,(seed&1)*8,int(seed%24==0),seed%8)
    for start in(0,96,187):yield Case(1000+start,0,0,0,0,0,start)
    for n in(32768,65535):yield Case(2000+n,0,0,0,0,0,-1,n)
def streams():return [tuple(bound_blob(*payload(O/n,FN),SYMBOLS)) for n in('original-v38.o','candidate-v49-owner.o','normalized-v54.o')]
def fullstate(m):return(m.memory,m.r,m.f,m.calls,m.observations,m.events,m.trace,m.current_pc,m.dispatched_word,m.delay_of,m.all_accesses,m.visits,m.condition,m.hi,m.lo)
def main():
    dest=O/'guest-v55.json';assert not dest.exists();programs=streams();coverage=[set(),set(),set()];cases=0;calls=0;timers=set();last=time.monotonic();counts=set()
    for c in corpus():
        first=Machine(programs[0],c);timers.update(first.initial[TIMERS+i] for i in range(187));expected=reference(first.initial,c,first.addresses);models=[]
        for j,words in enumerate(programs):
            m=first if j==0 else Machine(words,c);m.run();m.verify(expected);models.append(m);coverage[j]|=m.visits
        assert models[0].memory==models[2].memory and models[0].r==models[2].r and models[0].f==models[2].f
        calls+=len(expected[1]);cases+=1;counts.add(c.large)
        if time.monotonic()-last>=10:print(json.dumps(dict(completed_cases=cases,large_count=c.large,provider_calls=calls)),flush=True);last=time.monotonic()
    visited=[len({p for p in s if ENTRY<=p<ENTRY+4*len(words)}) for s,words in zip(coverage,programs)]
    assert visited==[134,135,134] and timers==set(range(256)),(visited,len(timers))
    cuts=0
    for c in(Case(),Case(47,1,2,8)):
        baseline=Machine(programs[0],c).run();limit=baseline.all_accesses
        for cut in sorted({0,1,2,limit-1,limit,*[i*limit//24 for i in range(25)]}):
            models=[];outcomes=[]
            for words in(programs[0],programs[2]):
                m=Machine(words,c);m.cut=cut
                try:m.run();outcomes.append('return')
                except AccessBoundary:outcomes.append('cut')
                models.append(m)
            assert outcomes[0]==outcomes[1] and fullstate(models[0])==fullstate(models[1]);cuts+=1
    report=dict(passed=True,cases=cases,executions=cases*3,root_words_visited=visited,all_256_initial_timer_bytes=True,unsigned_halfword_count_edges=sorted(counts),
        full_public_RAM_and_provider_arguments_and_snapshots_equal=True,mutable_providers_ID_ref_timer_and_entry_aliases=True,all_25_actor_records_and_187_timers=True,
        saved_GP_FP_and_live_caller_frame_preserved=True,void_GP2_not_compared=True,original_normalized_access_cut_pairs=cuts,raw_private_spill_layout_may_differ=True,
        raw_precise_fault_prefix_equivalence_claimed=False,providers_are_explicit_bounded_contracts_not_transitive_gameplay=True,provider_calls_in_reference=calls,
        native_and_universal_transfer_complete_parent_image_and_adoption_still_pending=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
