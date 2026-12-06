"""Private semantic check with both complete actual lookup routines connected.

This is a guest sample qualification, not a scheduling certificate or matching
credit. It deliberately reports raw instruction-access order differences.
"""
from pathlib import Path
from dataclasses import dataclass,replace
from collections import Counter
import json,struct,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_vertex_uv_oscillator_1511d7bc_match as p
from tools.tests import game_vertex_uv_oscillator_1511d7bc_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda v:v&0xffffffff
H=lambda v:((v&65535)^32768)-32768
EFFECT,SOURCE,BANK0,BANK1,UVNEW,UVOLD,STATE,MARK=0x200000,0x210000,0x220000,0x230000,0x240000,0x250000,0x260000,0x270000
TICKS,PAGE=(p.SYMBOLS[n]for n in('D_800BE9E4','D_800BE9C0'))
ALLOCATE,SINE,COSINE,MATERIAL=(p.SYMBOLS[n]for n in('allocate_memory','func_15048A40','func_150489B0','func_1511A494'))
WAVE=0x8009a220
REGIONS=((EFFECT,160),(STATE,12),(SOURCE,256),(BANK0,256),(BANK1,256),(UVNEW,64),(UVOLD,64),(MARK,16),(TICKS,4),(PAGE,1),(WAVE,260))
PUBLIC_BYTES=sum(n for _,n in REGIONS)
@dataclass(frozen=True)
class Case:
    seed:int=0;phase:int=0;rm:int=0;cached:int=0;count:int=3;page:int=0;alias:int=0;mutation:int=0;packed:int=0x81abc123;phase_word:int=0;ticks:int=3;null_uv:int=0
def home(c):return STACK+c.phase
def csr(c):return c.rm|((c.seed&31)<<2)|((c.seed&8)<<20)
def public(m):return bytes(m[a+i]for a,n in REGIONS for i in range(n))
def fixture(c):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for a,n in REGIONS:m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for base in(SOURCE,BANK0,BANK1):
        for i in range(16):
            for k,off in enumerate((0,2,4,6,8,10)):put(m,base+16*i+off,((c.seed+1)*901+i*37+k*17003)&65535,2)
    a,b=BANK0,BANK1
    if c.alias==1:a=SOURCE
    elif c.alias==2:b=SOURCE+16
    elif c.alias==3:b=a
    elif c.alias==5:a=BANK1+16
    uv=SOURCE+8 if c.alias==4 and c.count==1 else UVOLD
    for off,val in((0x20,a),(0x24,b),(0x28,SOURCE),(0x38,p.ENTRY),(0x3c,c.packed),(0x7c,STATE if c.cached else 0),(0x80,c.phase_word)):put(m,EFFECT+off,val)
    put(m,EFFECT+0x16,c.count,2);m[EFFECT+0x6e]=0;m[EFFECT+0x6f]=0x40
    put(m,STATE,uv);put(m,STATE+4,0x10002000+c.seed);put(m,STATE+8,0x80007fff^c.seed)
    put(m,TICKS,c.ticks);m[PAGE]=c.page
    table=(p.O/'original-quarter-wave-v3.bin').read_bytes();assert len(table)==260;m.update({WAVE+i:v for i,v in enumerate(table)})
    for i in range(4):put(m,MARK+4*i,0)
    return m
def uv_result(m,c):return 0 if c.null_uv else SOURCE+8 if c.alias==4 and read(m,EFFECT+0x16,2)==1 else UVNEW
def effects(m,c,t,a,number,status):
    put(m,MARK,U(read(m,MARK)+1));put(m,MARK+4,U(t^sum(a)))
    if t==ALLOCATE:
        if number==1:
            if c.mutation&1:put(m,EFFECT+0x16,1 if c.alias==4 else(c.count+2)%9,2)
            if c.mutation&4:put(m,EFFECT+0x3c,c.packed^0x82ff1234)
            if c.mutation&64:status=(status&~3)|((status+1)&3)
            return STATE,status
        assert number==2
        if c.mutation&2:put(m,EFFECT+0x28,BANK1)
        if c.mutation&8:put(m,EFFECT+0x80,c.phase_word^0x80000000)
        if c.mutation&16:put(m,TICKS,c.ticks^0x80000001)
        if c.mutation&32:m[PAGE]^=1
        return uv_result(m,c),status
    assert t==MATERIAL and a==(EFFECT,STATE+4,STATE+8)
    put(m,a[1],read(m,a[1])+0x10200000+c.seed);put(m,a[2],read(m,a[2])^read(m,EFFECT+0x80))
    if c.mutation&128:put(m,EFFECT+0x80,read(m,EFFECT+0x80)^0x80000000);m[PAGE]^=1
    put(m,MARK+8,read(m,a[1]));put(m,MARK+12,read(m,a[2]));return 0xa5000002,status
def cosine(m,angle):
    angle&=255;at=WAVE+4*angle if angle<=64 else 0x8009a420-4*angle if angle<=128 else 0x8009a020+4*angle if angle<=192 else 0x8009a620-4*angle
    return read(m,at)^(0x80000000 if 65<=angle<=192 else 0)
def observe(m,t,a,status):return(t,tuple(a),public(m),status)
def reference(initial,c,wrong=None):
    m=dict(initial);status=csr(c);calls=[];obs=[];alloc=0
    def call(t,a):
        nonlocal status,alloc
        a=tuple(map(U,a));calls.append((t,a));obs.append(observe(m,t,a,status))
        if t==SINE:
            arg=(a[0]-64)&255;calls.append((COSINE,(arg,)));obs.append(observe(m,COSINE,(arg,),status));return cosine(m,arg)
        if t==COSINE:return cosine(m,a[0])
        if t==ALLOCATE:alloc+=1
        result,status=effects(m,c,t,a,alloc,status);return result
    state=read(m,EFFECT+0x7c)
    if state==0:
        state=call(ALLOCATE,(8 if wrong=='state-size'else 12,1,0,0));put(m,EFFECT+0x7c,state);put(m,state+4,0);put(m,state+8,1 if wrong=='state-init'else 0)
        coordinates=call(ALLOCATE,(U(read(m,EFFECT+0x16,2)*4),1,0,0));put(m,state,coordinates);i=0
        while i<read(m,EFFECT+0x16,2):
            stride=8 if wrong=='UV-stride'else 16
            source=read(m,EFFECT+0x28);put(m,coordinates+4*i,read(m,source+i*stride+8,2)-(0x2000 if wrong=='UV-bias'else 0),2)
            source=read(m,EFFECT+0x28);put(m,coordinates+4*i+2,read(m,source+i*stride+10,2),2);i+=1
    else:coordinates=read(m,state)
    packed=read(m,EFFECT+0x3c);ampS=packed&4095;ampT=(packed>>12)&4095;rate=packed>>24
    if wrong=='signed-rate'and rate>=128:rate-=256
    old=read(m,EFFECT+0x80);angle=((old+(rate*read(m,TICKS)if wrong=='advance-angle-first'else 0))>>4)&255
    sine=call(SINE,(angle,));cos=call(COSINE,(angle,));put(m,EFFECT+0x80,U(old+rate*read(m,TICKS)))
    count=read(m,EFFECT+0x16,2)
    if count:
        a,status=fp.calc(32,ampS,0,status);b,status=fp.calc(32,ampT,0,status)
        a,status=fp.calc(2,a,cos,status);b,status=fp.calc(2,b,sine,status)
        a,status=fp.calc(36,a,0,status);b,status=fp.calc(36,b,0,status);a,b=H(a),H(b)
        for i in range(count):
            bank=read(m,EFFECT+0x20+4*(m[PAGE]^int(wrong=='page')));put(m,bank+16*i+8,read(m,coordinates+4*i,2)+a,2)
            bank=read(m,EFFECT+0x20+4*(m[PAGE]^int(wrong=='page')));put(m,bank+16*i+10,read(m,coordinates+4*i+2,2)+b,2)
    call(MATERIAL,(EFFECT,state+4,state+8));return m,calls,obs,status
class Machine(FactoryOracle):
    def __init__(self,words,c,entry=None,memory=None,arguments=None,connected=None):
        code={}
        for lookup_entry,name in((SINE,'sine-lookup-func_15048A40'),(COSINE,'cosine-lookup-func_150489B0')):
            values=struct.unpack('>'+str(len((p.O/('original-'+name+'.bin')).read_bytes())//4)+'I',(p.O/('original-'+name+'.bin')).read_bytes());code.update({lookup_entry+4*i:w for i,w in enumerate(values)})
        if connected is not None:code.update(connected)
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=p.ENTRY if entry is None else entry,s=p.SYMBOLS,arguments=(EFFECT,)if arguments is None else arguments,connected=code)
        self.c=c;self.initial=dict(self.memory);self.fcsr=csr(c);self.condition=bool(self.fcsr&0x800000);self.before_f=self.f[:];self.observations=[];self.entry_states=[];self.allocations=0
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
        if op!=17:return super().execute(w)
        prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
        try:
            if fmt==4:self.f[fs]=U(self.r[ft])
            elif fmt==0:self.r[ft]=U(self.f[fs])
            elif fmt==16 and fn in(6,7):self.f[fd]=self.f[fs]^(0x80000000 if fn==7 else 0)
            else:
                operation=32 if fmt==20 and fn==32 else 36 if fmt==16 and fn==13 else fn if fmt==16 and fn in(0,1,2)else None
                assert operation is not None,('Unknown FP instruction',hex(w));self.trace.append(('FP',fmt,fn,self.f[fs],self.f[ft],self.fcsr));v,self.fcsr=fp.calc(operation,self.f[fs],self.f[ft],self.fcsr);self.f[fd]=U(v)
            self.r[0]=0
        finally:self.own_instruction=prior
    def record_call(self,t):
        assert t in(ALLOCATE,SINE,COSINE,MATERIAL),hex(t)
        arity=4 if t==ALLOCATE else 3 if t==MATERIAL else 1;a=tuple(map(U,self.arguments(arity)))
        if t==ALLOCATE:self.allocations+=1
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.observations.append(observe(self.memory,t,a,self.fcsr));self.entry_states.append((t,tuple(self.r),tuple(self.f),self.hi,self.lo,self.fcsr,dict(self.memory)))
    def hook(self,t):
        assert t in(ALLOCATE,MATERIAL);v,self.fcsr=effects(self.memory,self.c,t,self.calls[-1][1],self.allocations,self.fcsr)
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for r in(1,2,3,*range(4,16),24,25):
            if t==MATERIAL and self.c.seed&1 and r in(2,3,8,9):continue
            self.r[r]=U(0xa5000000+r+self.c.seed*256)
        self.f[:20]=[U(0xa5000000+i+self.c.seed*256)for i in range(20)];self.r[2]=v;self.hi,self.lo=0xa5000010,0xa5000011;self.condition=bool(self.fcsr&0x800000)
    def verify(self):
        m,calls,obs,status=reference(self.initial,self.c);assert self.calls==calls and self.observations==obs,(self.c,'calls/public ingress');assert public(self.memory)==public(m)and self.fcsr==status,(self.c,'state/FP')
        assert self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:];return self
def corpus():
    for angle in range(256):
        for rm in range(4):yield Case(seed=angle,phase=8*(angle%2),rm=rm,cached=angle//64%2,count=(0,1,3,8)[angle%4],page=angle//32%2,packed=((angle&255)<<24)|(((angle*97)&4095)<<12)|((angle*313)&4095),phase_word=U(0xabcde000+angle*16+15),ticks=(0,1,0xffffffff,0x7fffffff)[angle%4])
    for i in range(160):
        alias=i%6;count=1 if alias==4 else(0,1,2,3,8)[i%5];yield Case(seed=300+i,phase=(i%2)*8,rm=i%4,cached=0,count=count,page=i%2,alias=alias,mutation=i,phase_word=U(0x80000000+i*2701),ticks=0x80000001,packed=0xffabc123)
    for rm in range(4):yield Case(seed=700+rm,rm=rm,count=0,null_uv=1)
def streams():
    original=struct.unpack('>138I',(p.O/'original-target.bin').read_bytes());b,r=p.payload(p.O/'selected-owner-v38.o',p.FN);raw=tuple(p.bound_blob(b,r,p.SYMBOLS));b,r=p.payload(p.O/'selected-v46-generated.o',p.FN);normal=tuple(p.bound_blob(b,r,p.SYMBOLS));assert normal==original;return original,raw,normal
def main():
    programs=streams();cases=list(corpus());info=json.loads((p.O/'provider-demands-v31.json').read_bytes());demand=set(info['material_helper_conservative_inputs']);coverage=set();math=set();trace_differences=0;dead=set()
    for i,c in enumerate(cases):
        a,b,n=[Machine(words,c).run().verify()for words in programs]
        def whole(q):return q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.calls,q.observations,q.trace,q.entry_states
        assert whole(a)==whole(n),(c,'literal padded complete state')
        assert(a.memory,a.f,a.hi,a.lo,a.fcsr,a.condition,a.calls,a.observations)==(b.memory,b.f,b.hi,b.lo,b.fcsr,b.condition,b.calls,b.observations),(c,'raw complete RAM and FP state')
        assert [v for v in a.trace if v[0]=='FP']==[v for v in b.trace if v[0]=='FP'],(c,'raw FP operation order')
        assert len(a.entry_states)==len(b.entry_states)
        for x,y in zip(a.entry_states,b.entry_states):
            assert x[0]==y[0]and x[2:]==y[2:],(c,'helper memory/FP ingress')
            reads=range(32)if x[0]==ALLOCATE else demand if x[0]==MATERIAL else(4,29,31)
            assert all(x[1][r]==y[1][r]for r in reads),(c,'actual complete helper GPR demand',x[0])
        coverage|={(pc-p.ENTRY)//4 for pc in a.visits if p.ENTRY<=pc<p.ENTRY+552};math|={pc for pc in a.visits if SINE<=pc<SINE+48 or COSINE<=pc<COSINE+144};trace_differences+=a.trace!=b.trace;dead|={r for r in range(32)if a.r[r]!=b.r[r]}
        if(i+1)%256==0:print(json.dumps(dict(cases_checked=i+1,total=len(cases))),flush=True)
    assert len(coverage)==138 and len(math)==48
    c=Case(seed=7,rm=2,count=3,page=1,packed=0xffabc123,phase_word=0x1001,ticks=7);base=reference(fixture(c),c);controls=[]
    for name in('state-size','state-init','UV-stride','UV-bias','signed-rate','advance-angle-first','page'):
        assert reference(fixture(c),c,name)!=base,name;controls.append(name)
    row=dict(function=p.FN,cases=len(cases),executions=3*len(cases),target_words_covered=138,actual_complete_lookup_words_covered=48,actual_lookup_angles=256,rounding_modes=4,guest_stack_phases=2,public_bytes=PUBLIC_BYTES,all_return_RAM_FPR_HILO_and_modeled_FCSR_equal=True,actual_helper_full_private_RAM_and_FP_equal=True,actual_helper_GPR_demands_audited=True,raw_access_order_different_cases=trace_differences,raw_access_order_or_fault_register_parity_claimed=False,raw_observed_return_GPR_differences=sorted(dead),actual_padded_complete_GPR_states_and_access_traces_literal_equal=True,effective_reference_controls=controls,source_installed=False,matching_credit=0)
    (p.O/'guest-qualification-v47.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
