"""Private whole-leaf and original-helper execution; masked IEEE/SSE only.

Unpassed private frames are related by eight bytes, never public storage.
The math ABI is bounded by finite return hooks; no sin/cos implementation,
hardware MMU, physical fault-address or R4300 unmasked-trap claim is made.
"""
from dataclasses import dataclass, replace
from functools import lru_cache
from pathlib import Path
from tools.experiments import game_actor_texture_rotation_15062e24_packet as target_packet
import itertools,json,struct,sys
R=target_packet.ROOT;O=target_packet.OUT
from tools.experiments.game_actor_texture_rotation_15062e24_programs import ENTRY, HELPER, SYMBOLS, streams
from tools.tests import game_actor_texture_rotation_15062e24_fp32 as fp32
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda n:n&0xffffffff
signed=lambda n:(U(n)^0x80000000)-0x80000000
half=lambda n:((n&65535)^32768)-32768
bits=fp32.bits
ACTORS=SYMBOLS['D_800CC2D0'];SECTIONS=SYMBOLS['D_800C5338']
COORDINATES=SYMBOLS['D_800C6360'];PAGE=SYMBOLS['D_800BE9C0']
ROWS=(0x60000,0x61000);COORDS=(0x62000,0x63000);VERTEX=0x70000
COEFFICIENT=0x8009dea0;SINF=0x15047d60;COSF=0x15047c00
class AccessBoundary(Exception):pass
class SparseFault(Exception):pass
@lru_cache(maxsize=1)
def original_helper_words():return struct.unpack('>250I',(O/'func_15094AB8-original.bin').read_bytes())
@dataclass(frozen=True)
class Case:
    category:int=7;vertexOffset:int=0;vertexCount:int=3;coordinateOffset:int=0
    angle:int=16777217;sectionIndex:int=0;doubleSpan:int=0
    pattern:int=6;effects:int=0;alias:int=0;phase:int=0;seed:int=0;fcsr:int=0
    span0:int=65535;span1:int=1;page:int=0;connected:bool=False
    sine:int=bits(.5);cosine:int=bits(1.)

def args(c):
    return tuple(map(U,(c.category,c.vertexOffset,c.vertexCount,c.coordinateOffset,c.angle,c.sectionIndex,c.doubleSpan)))

def fixture(c):
    h=STACK+c.phase
    m={h+i:(i*17+c.seed*13+165)&255 for i in range(-4096,4096)}
    for p,n in ((ACTORS-16,26*812+32),(SECTIONS-16,256*4+32),
                (COORDINATES-16,256*4+32),(PAGE-4,12),
                (ROWS[0]-16,800),(ROWS[1]-16,800),
                (COORDS[0]-16,1056),(COORDS[1]-16,1056),(VERTEX-16,16416),
                (COEFFICIENT-4,12)):
        m.update({p+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    # This coefficient is pinned separately against the incoming accepted ELF.
    put(m,COEFFICIENT,0x3c8efa35)
    for j in range(256):
        put(m,SECTIONS+j*4,ROWS[0]);put(m,COORDINATES+j*4,COORDS[0])
    if c.pattern==0:put(m,COORDINATES+c.category*4,0)
    m[PAGE]=c.page
    for k,row in enumerate(ROWS):
        for j in range(64):
            put(m,row+j*12+8,(c.span0+j*3+k*7)&65535,2)
            put(m,row+j*12+10,(c.span1+j*5+k*11)&65535,2)
    for k,p in enumerate(COORDS):
        for j in range(256):
            put(m,p+4*j,(j*73+c.seed*101+k*203)&65535,2)
            put(m,p+4*j+2,(65535-j*53-c.seed*91-k*173)&65535,2)
    for j in range(26):
        a=ACTORS+j*812
        active=0 if c.pattern==1 else (0x80000000 if j&1 else 1)
        identity=(c.category+1)&255 if c.pattern==2 else c.category&255
        enabled=0 if c.pattern==3 else (255 if j&1 else 1)
        if c.pattern==5 and j!=0:active=0
        if c.pattern==6 and j!=24:active=0
        if c.pattern==8 and j%2:active=0
        if c.pattern==9:
            if j%5==0:active=0
            elif j%5==1:identity=(c.category+1)&255
            elif j%5==2:enabled=0
        put(m,a,active);m[a+4]=identity;m[a+0x2fa]=enabled
        for page in range(2):
            base=VERTEX+j*64+page*8192
            if c.alias==1:base=ROWS[page]
            elif c.alias==2:base=ACTORS+24*812-8
            elif c.alias==3:base=COORDS[page]
            elif c.alias==4:base=h+8
            if c.pattern==4:base=0
            put(m,a+0x28c+page*4,base)
    return m

def public(memory,c):
    h=STACK+c.phase
    m={p:v for p,v in memory.items() if not h-4096<=p<h+4096}
    if c.alias==4 or c.effects&4:
        m.update({p:memory.get(p,-1) for p in range(h,h+28)})
    return m

def observation(m,c):
    def passive(p,n=4):return read(m,p,n) if all(p+i in m for i in range(n)) else -1
    slot=COORDINATES+c.category*4;row=passive(SECTIONS+c.category*4)
    return (passive(slot),row,m.get(PAGE,-1),tuple(m.get(row+c.sectionIndex*12+8+i,-1) for i in range(4)),
            tuple(passive(ACTORS+j*812) for j in (0,1,23,24)))

def effects(m,c,ordinal,home):
    if c.effects&1:
        k=ordinal&1
        put(m,COORDINATES+c.category*4,COORDS[k]);put(m,SECTIONS+c.category*4,ROWS[k])
        put(m,ROWS[k]+c.sectionIndex*12+8,65535-ordinal,2)
        put(m,ROWS[k]+c.sectionIndex*12+10,ordinal,2)
    if c.effects&2:
        m[PAGE]=ordinal&1
        j=min(24,ordinal+1);a=ACTORS+j*812
        put(m,a,1);m[a+4]=c.category&255;m[a+0x2fa]=255
    if c.effects&4:
        # Deliberately mutate homes, not cached source parameters.
        values=(c.category if ordinal&1 else (c.category+1)&255,ordinal&1,
                ordinal%4,(ordinal+1)%4,0x7fffffff,63,0 if c.doubleSpan else 1)
        for i,v in enumerate(values):put(m,home+4*i,v)

def callback_fcsr(fcsr,c,ordinal):
    if c.effects&8:return (fcsr&~(3|0x3f000|0x800000))|((fcsr+ordinal)&3)|0x1004|(0x800000 if ordinal&1 else 0)
    return fcsr

def opaque_write(m,a,ordinal):
    # Public ordered halfword stores: include source data and all six arguments.
    s=read(m,a[1],2);t=read(m,a[1]+2,2)
    put(m,a[0]+8,(s+sum(a[2:])+ordinal)&65535,2)
    put(m,a[0]+10,(t^a[3]^a[4]^a[5]^ordinal)&65535,2)

def reference(initial,c):
    m=dict(initial);fcsr=c.fcsr;calls=[];observations=[];fp=[]
    h=STACK+c.phase
    for i,v in enumerate(args(c)):put(m,h+4*i,v)
    def calc(fn,a,b=0):
        nonlocal fcsr
        v,flags=fp32.operation(U(a),U(b),fn,fcsr&3)
        fp.append((fn,U(a)) if fn in(4,7,13,32) else (fn,U(a),U(b)))
        if fn!=7:fcsr=fp32.update_fcsr(fcsr,flags,bool(v) if fn==60 else None)
        return v
    slot=COORDINATES+c.category*4
    if read(m,slot):
        for index in range(25):
            actor=ACTORS+index*812
            if not read(m,actor) or m[actor+4]!=read(m,h) or not m[actor+0x2fa]:continue
            row=U(read(m,SECTIONS+c.category*4)+U(c.sectionIndex)*12)
            first=read(m,row+8,2);second=read(m,row+10,2)
            if c.doubleSpan:first*=2;second*=2
            vertex=read(m,actor+0x28c+m[PAGE]*4)
            if not vertex:continue
            angle=calc(32,c.angle)
            a=(U(vertex+read(m,h+4)*16),U(read(m,slot)+read(m,h+12)*4),read(m,h+8),angle,second,first)
            calls.append((HELPER,a));ordinal=sum(t==HELPER for t,_ in calls)
            observations.append((observation(m,c),fcsr))
            effects(m,c,ordinal,h)
            if not c.connected:
                opaque_write(m,a,ordinal);fcsr=callback_fcsr(fcsr,c,ordinal)
                continue
            scaled=calc(2,angle,read(m,COEFFICIENT))
            calls.extend(((SINF,(scaled,)),(COSF,(scaled,))))
            # Common sin/cos hooks leave the environment unchanged.
            if signed(a[2])<=0:continue
            # Centers are exact in this unsigned-span contract. Their repeated
            # conversion in the original unrolled loop changes no sticky flags.
            sCenter=calc(32,(signed(a[4])//2)*32)
            tCenter=calc(32,(signed(a[5])//2)*32)
            for j in range(signed(a[2])):
                coord=a[1]+j*4;out=a[0]+j*16
                s=calc(32,half(read(m,coord,2)));t=calc(32,half(read(m,coord+2,2)))
                x=calc(1,s,sCenter);y=calc(1,t,tCenter)
                outS=calc(13,calc(0,calc(1,calc(2,x,c.cosine),calc(2,y,c.sine)),sCenter))
                put(m,out+8,outS,2)
                # Reload both components after the first public store.
                t=calc(32,half(read(m,coord+2,2)));s=calc(32,half(read(m,coord,2)))
                y=calc(1,t,tCenter);x=calc(1,s,sCenter)
                outT=calc(13,calc(0,calc(0,calc(2,y,c.cosine),calc(2,x,c.sine)),tCenter))
                put(m,out+10,outT,2)
    return dict(memory=m,public=public(m,c),calls=calls,observations=observations,fcsr=fcsr,fp=fp)

class Oracle(FactoryOracle):
    def __init__(self,words,c,memory=None,entry=ENTRY,arguments=None,connected=None,retain_initial=True):
        self.c=c;self.leaf_home=STACK+c.phase
        code={} if connected is None else dict(connected)
        if c.connected:
            helper=original_helper_words()
            code.update(zip(range(HELPER,HELPER+1000,4),helper))
        super().__init__(words,fixture(c) if memory is None else memory,c,entry=entry,arguments=args(c) if arguments is None else arguments,connected=code)
        self.fcsr=c.fcsr;self.condition=bool(c.fcsr&0x800000)
        self.fp=[];self.call_observations=[];self.helper_count=0
        self.f[:20]=[0x3f000000+c.seed*31+i for i in range(20)]
        self.initial=dict(self.memory) if retain_initial else None
        self.initial_gpr=self.r[:];self.initial_fpr=self.f[:]
    def access(self):
        if self.own_instruction:
            if self.all_accesses==self.cut:raise AccessBoundary
            self.all_accesses+=1
    def get(self,p,n):
        if self.own_instruction and(p%n or not all(p+i in self.memory for i in range(n))):raise SparseFault(('R',p,n))
        return super().get(p,n)
    def put(self,p,v,n):
        if getattr(self,'recording',False) and self.own_instruction and(p%n or not all(p+i in self.memory for i in range(n))):raise SparseFault(('W',p,n))
        return super().put(p,v,n)
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if op==17 and ((fmt==20 and fn==32) or (fmt==16 and fn in(0,1,2,4,7,13,60))):
            a,b=self.f[fs],self.f[ft];v,flags=fp32.operation(a,b,fn,self.fcsr&3)
            self.fp.append((fn,a) if fn in(4,7,13,32) else (fn,a,b))
            if fn==60:self.condition=bool(v)
            else:self.f[fd]=v
            if fn!=7:self.fcsr=fp32.update_fcsr(self.fcsr,flags,self.condition if fn==60 else None)
            self.r[0]=0
        else:super().execute(w)
    def record_call(self,t):
        if t==ENTRY:
            a=tuple(map(U,self.arguments(7)));self.leaf_home=self.r[29]
        elif t==HELPER:
            a=tuple(map(U,self.arguments(6)));self.helper_count+=1
            self.call_observations.append((observation(self.memory,self.c),self.fcsr))
        else:
            assert t in(SINF,COSF),hex(t);a=(self.f[12],)
        self.calls.append((t,a));self.events.append(('CALL',t,a))
        if t==HELPER and self.c.connected:effects(self.memory,self.c,self.helper_count,self.leaf_home)
    def hook(self,t):
        if t==HELPER:
            assert not self.c.connected
            effects(self.memory,self.c,self.helper_count,self.leaf_home)
            opaque_write(self.memory,self.calls[-1][1],self.helper_count)
            self.fcsr=callback_fcsr(self.fcsr,self.c,self.helper_count)
        else:assert t in(SINF,COSF)
        self.condition=bool(self.fcsr&0x800000)
        for j in range(4):self.put(self.r[29]+j*4,0xb5000000+j,4)
        for j in(1,2,3,*range(4,16),24,25):self.r[j]=0xa5000000+j+self.helper_count*256
        self.f[:20]=[0x3f000000+j+self.helper_count*31 for j in range(20)]
        if t in(SINF,COSF):self.f[0]=self.c.sine if t==SINF else self.c.cosine
        self.hi=0xa5000010+self.helper_count;self.lo=0xa5000011+self.helper_count

def canonical_trace(m,delta=0):
    h=STACK+m.c.phase
    return [(k,p+delta if h-4096<=p<h else p,n,v) for k,p,n,v in m.trace]

def state(m):return (m.r,m.f,m.fcsr,m.condition,m.hi,m.lo,m.calls,m.call_observations,m.fp)

def check(words,c):
    m=Oracle(words,c).run();want=reference(m.initial,c)
    got=public(m.memory,c)
    assert got==want['public'],(c,'public',[(hex(p),got.get(p),want['public'].get(p)) for p in got.keys()|want['public'].keys() if got.get(p)!=want['public'].get(p)][:12])
    assert m.calls==want['calls'],(c,'calls',m.calls[:6],want['calls'][:6])
    assert m.call_observations==want['observations'],(c,'observations')
    assert m.fcsr==want['fcsr'],(c,'modeled FCSR',hex(m.fcsr),hex(want['fcsr']))
    if not c.connected:assert m.fp==want['fp'],(c,'FP operation inputs')
    assert m.r[29]==STACK+c.phase
    assert all(m.r[i]==m.initial_gpr[i] for i in(*range(16,24),26,27,28,29,30,31)) and m.f[20:]==m.initial_fpr[20:]
    return m

def compare(ms,c):
    assert state(ms[0])==state(ms[1]),(c,'raw final registers, calls and FP')
    assert canonical_trace(ms[0])==canonical_trace(ms[1],8),(c,'raw canonical ordered accesses')
    for event in ms[1].trace:
        k,p,n,v=event;h=STACK+c.phase
        if k=='W' and h-4096<=p<h:
            assert all(ms[1].memory[p+i]==ms[0].memory[p+8+i] for i in range(n)),(c,'raw final accessed frame',hex(p))
    assert state(ms[0])==state(ms[2]) and ms[0].memory==ms[2].memory and ms[0].trace==ms[2].trace,(c,'normalized literal state')

def cases():
    rows=[]
    for i,(rm,pattern,alias,effect) in enumerate(itertools.product(range(4),range(10),range(4),(0,1,2,3,8,11))):
        rows.append(Case(category=(0,1,127,128,255)[i%5],pattern=pattern,alias=alias,effects=effect,
            angle=(0,1,0xffffffff,16777217,0xfeffffff,0x7fffffff,0x80000000)[i%7],
            vertexOffset=i%3,vertexCount=(0,1,2,3,5,0xffffffff)[i%6],coordinateOffset=i%4,
            sectionIndex=i%4,doubleSpan=(0,1,0xffffffff)[i%3],span0=(0,1,65535)[i%3],
            span1=(65535,1,0)[i%3],page=i&1,phase=8*(i&1),seed=i%7,
            fcsr=rm|(0x800000 if i&1 else 0)))
    for i,(rm,alias,effect,pattern) in enumerate(itertools.product(range(4),(0,4),(4,5,15),(5,7))):
        rows.append(Case(fcsr=rm,alias=alias,effects=effect,pattern=pattern,vertexCount=1,phase=8*(i&1)))
    return rows

def connected_cases():
    rows=[]
    for i,(rm,alias,count,effect) in enumerate(itertools.product(range(4),range(4),(0,1,2,3,4,5,0xffffffff),(0,3))):
        rows.append(Case(connected=True,fcsr=rm,alias=alias,vertexCount=count,effects=effect,
            pattern=5 if i%3 else 9,angle=(1,16777217,0xffffffff)[i%3],
            doubleSpan=i&1,sectionIndex=i%4,span0=(0,1,65535)[i%3],span1=(65535,1,0)[i%3],
            sine=(bits(0.),bits(.5),bits(1.))[i%3],cosine=(bits(1.),bits(.5),bits(0.))[i%3],
            coordinateOffset=i%4,phase=8*(i&1),seed=i%7))
    return rows

def main():
    target_packet.prepare()
    fp32.prepare();programs=streams();coverage=set();helper_coverage=set();counts=[]
    for connected,rows in ((False,cases()),(True,connected_cases())):
        count=0
        for c in rows:
            ms=[check(w,c) for w in programs];compare(ms,c)
            coverage|={p for p in ms[0].visits if ENTRY<=p<ENTRY+412}
            helper_coverage|={p for p in ms[0].visits if HELPER<=p<HELPER+1000}
            count+=1
        counts.append(count);print(json.dumps(dict(connected=connected,cases=count)),flush=True)
    assert coverage==set(range(ENTRY,ENTRY+412,4)),sorted(set(range(ENTRY,ENTRY+412,4))-coverage)
    q=dict(leaf_cases=counts[0],connected_original_helper_cases=counts[1],streams=3,executions=sum(counts)*3,
        all103_leaf_words_executed=True,helper_executed_words=len(helper_coverage),helper_slot_words=250,
        helper_unvisited_words=[(p-HELPER)//4 for p in range(HELPER,HELPER+1000,4) if p not in helper_coverage],
        rounding_modes=4,public_alias_classes=5,callbacks_mutate_tables_actors_homes_and_rounding=True,
        complete_public_memory_checked_against_independent_reference=True,
        raw_complete_final_registers_and_canonical_ordered_accesses_equal=True,
        normalized_literal_complete_memory_registers_and_accesses_equal=True,
        original_sin_cos_implementation_executed=False,R4300_hardware_validation_claimed=False,matching_credit=0)
    (O/'guest.json').write_bytes((json.dumps(q,indent=2)+'\n').encode());print(json.dumps(q),flush=True)
if __name__=='__main__':main()
