"""Literal leaf parity and independent sequential-byte semantics, including aliases."""
from dataclasses import dataclass
from pathlib import Path
from tools.experiments import game_vertex_color_collector_15012c84_packet as target_packet
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_vertex_color_collector_15012c84_programs import *
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
from tools.tests.test_game_character_effect_pair import WindowCode,WindowBoundary
PTR=SYMBOLS['D_800BE510'];COUNTER=SYMBOLS['D_800BE528'];INPUT=0x30000;DEST=0x50000
class MemoryBoundary(Exception):pass
@dataclass(frozen=True)
class Case:
    count:int=5;cursor:int=0;seed:int=0;mode:str='normal';shift:int=0;phase:int=0;input:int=INPUT
def fixture(c):
    m={STACK+c.phase+i:(i*17+165)&255 for i in range(-512,256)}
    n=min(c.count,80);base=DEST
    if c.mode=='input':base=c.input-3*c.cursor+c.shift
    elif c.mode=='counter':base=COUNTER-c.shift
    elif c.mode=='pointer':base=PTR
    if c.mode=='counter':m.update({base+i:(i*13+90)&255 for i in range(-4,196612)})
    elif c.mode=='pointer':m.update({0x810be510+i:0xa5 for i in range(64)})
    else:
        for j in range(n+4):
            for k in range(3):m[base+3*((c.cursor+j)&65535)+k]=(j*11+k+90)&255
    for i in range(max(64,16*n)):m[c.input+i]=(i*29+c.seed*7+90)&255
    m.update({PTR+i:0xa5 for i in range(16)});put(m,PTR,base);put(m,COUNTER,c.cursor,2)
    if c.mode=='pointer':m[c.input+12]=0x81;m[c.input+13]=0x5a;m[c.input+14]=0xc3
    return m
def public(m):return{p:v for p,v in m.items()if not STACK-1024<=p<STACK+512}
def reference(initial,c):
    m=dict(initial);writes=[]
    def get(p,n):
        if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('R',p,n))
        return read(m,p,n)
    def store(p,v,n):
        if p%n or any(p+i not in m for i in range(n)):raise MemoryBoundary(('W',p,n))
        put(m,p,v,n);writes.append((p,n,v&((1<<(8*n))-1)))
    try:
        for j in range(c.count):
            for channel in range(3):
                cursor=get(COUNTER,2);base=get(PTR,4);value=get(c.input+16*j+12+channel,1);store((base+3*cursor+channel)&0xffffffff,value,1)
            store(COUNTER,get(COUNTER,2)+1,2)
        return public(m),writes,None
    except MemoryBoundary as e:return public(m),writes,e.args
class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,connected=None):
        self.c=c
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,arguments=(c.input,c.count),connected=connected)
        self.initial=dict(self.memory);self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def get(self,p,n):
        if p%n or any(p+i not in self.memory for i in range(n)):raise MemoryBoundary(('R',p,n))
        return super().get(p,n)
    def put(self,p,v,n):
        if self.recording and(p%n or any(p+i not in self.memory for i in range(n))):raise MemoryBoundary(('W',p,n))
        super().put(p,v,n)
    def record_call(self,t):
        assert t==ENTRY;self.calls.append((t,tuple(self.arguments(2))));self.events.append(('CALL',t,self.calls[-1][1]))
    def hook(self,t):raise AssertionError(('unexpected helper',hex(t)))
def run(m):
    try:m.run();return None
    except MemoryBoundary as e:return e.args
def state(m):return(m.memory,m.r,m.f,m.hi,m.lo,m.trace,m.calls)
def check(words,c):
    m=Oracle(words,c);failure=run(m);expected,writes,wanted=reference(m.initial,c)
    actual_writes=[(p,n,v)for kind,p,n,v in m.trace if kind=='W']
    assert(public(m.memory),actual_writes,failure)==(expected,writes,wanted),c
    if failure is None:assert all(m.r[i]==m.initial_gpr[i]for i in(*range(16,24),26,27,28,29,30,31))and m.f[20:]==m.initial_fpr[20:]
    return m
def cases():
    for j,(count,cursor,phase)in enumerate(itertools.product(range(21),(0,1,255,32767,65534,65535),(0,8))):yield Case(count=count,cursor=cursor,phase=phase,seed=j%251)
    for count,shift in itertools.product((1,2,3,4,5,7,8,9),(0,1,12,13,14,16,28)):
        yield Case(count=count,mode='input',shift=shift,seed=count+shift)
    for shift,count in itertools.product((-2,-1,0,1,2),(1,2,4,5)):yield Case(count=count,mode='counter',shift=shift,seed=count+shift)
    yield Case(count=1,mode='pointer')
    for n in(0x80000000,0xffffffff,0x10000000,65539):yield Case(count=n,seed=n&255)
    yield Case(count=0,input=0)
def main():
    target_packet.prepare()
    ws=streams();seen=set();count=0;boundary=0
    for c in cases():
        a,b=[check(w,c)for w in ws];assert state(a)==state(b),c;seen|=set(a.visits)&set(range(ENTRY,ENTRY+596,4));count+=1
        boundary+=int(reference(a.initial,c)[2]is not None)
    assert len(seen)==149
    cuts=0
    for c in [Case(count=0),Case(count=1),Case(count=4,cursor=65535),Case(count=5,mode='input',shift=13)]:
        end=check(ws[0],c)
        for cut in range(end.all_accesses):
            models=[]
            for w in ws:
                m=Oracle(w,c);m.cut=cut
                try:m.run();raise AssertionError('missed access cut')
                except AccessBoundary:models.append(m)
            assert state(models[0])==state(models[1]);cuts+=1
    controls=[]
    for name,index,value,c in [('red-offset',14,ws[0][14]^1,Case(count=1)),('signed-cursor',12,(ws[0][12]&0x03ffffff)|(33<<26),Case(count=1,cursor=65535)),('cached-base',22,(24<<21)|(13<<11)|37,Case(count=1,mode='pointer'))]:
        w=list(ws[0]);w[index]=value
        try:check(w,c)
        except(AssertionError,MemoryBoundary):controls.append(name)
        else:raise AssertionError(('ineffective control',name))
    q=dict(cases=count,executions=count*2,reachable_body_words=149,literal_complete_state_and_all_accesses_equal=True,independent_sequential_RGB_model=True,guest_counter_pointer_and_source_aliases=True,huge_count_fault_prefix_cases=boundary,huge_complete_iterations_claimed=False,access_cut_pairs=cuts,effective_controls=controls,source_installed=False,matching_credit=0)
    (O/'guest.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
