"""Complete guest leaf, independent state machine and ordered masked FP backend."""
from pathlib import Path
from dataclasses import dataclass
import json,struct,sys
sys.path[:0]=[str(Path(__file__).resolve().parent),str(Path.cwd())]
from tools.experiments import game_staged_coordinate_transition_1511f4d0_match as p
from tools.tests import game_staged_coordinate_transition_1511f4d0_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
H=lambda v:((v&65535)^32768)-32768
EFFECT=0x200000
TICKS=p.SYMBOLS['D_800BE9E4']
REGIONS=((EFFECT,640),(TICKS,4));PUBLIC_BYTES=644

@dataclass(frozen=True)
class Case:
    seed:int=0;phase:int=0;rm:int=0;flags:int=2;origin:int=0x80007fff;first:int=8;second:int=3;ticks:int=1;size:int=39;scale:int=0x3f800000;x:int=32767;y:int=-32768

def home(c):return STACK+c.phase
def csr(c):return c.rm|((c.seed&31)<<2)|((c.seed&8)<<20)
def public(m):return bytes(m[a+i]for a,n in REGIONS for i in range(n))
def fixture(c):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for a,n in REGIONS:m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    for off,v,n in((0x10,c.x,2),(0x12,c.y,2),(0x30,c.scale,4),(0x3c,c.size,4),(0x7c,c.origin,4),(0x84,(c.second<<16)|c.first,4),(0x38,p.ENTRY,4)):put(m,EFFECT+off,v,n)
    m[EFFECT+0x73]=c.flags;put(m,TICKS,c.ticks);return m
def quotient(v):return U((abs(S(v))//13)*(-1 if S(v)<0 else 1))

def reference(initial,c,wrong=None,status=None):
    m=dict(initial);status=csr(c)if status is None else status;mode=m[EFFECT+0x73]&3
    if m[EFFECT+0x73]&4:mode={1:3,2:0}.get(mode,mode)
    size,status=fp.calc(32,read(m,EFFECT+0x3c),0,status)
    span,status=fp.calc(2,size,read(m,EFFECT+0x30),status)
    span,status=fp.calc(36,span,0,status)
    packed=read(m,EFFECT+0x84);first=packed&65535;second=packed>>16;origin=read(m,EFFECT+0x7c)
    if origin==0:
        origin=(read(m,EFFECT+0x12,2)<<16)|read(m,EFFECT+0x10,2);put(m,EFFECT+0x7c,origin)
        first=second=13 if mode==3 else 0
    x,y=H(origin),H(read(m,EFFECT+0x7c)>>16)
    if mode==2:
        first=min(S(U(first+read(m,TICKS))),13)
        if first>=(8 if wrong=='open-threshold'else 9):
            next=S(U(second+read(m,TICKS)));second=min(next,13)
            if next>=13:mode=3
    elif mode==1:
        second=max(S(U(second-read(m,TICKS))),0)
        if second<(5 if wrong=='close-threshold'else 4):
            next=S(U(first-read(m,TICKS)));first=max(next,0)
            if next<=0:mode=0
    q=quotient(U(first*span));put(m,EFFECT+0x12,y+S(q),2)
    q=quotient(U((span+(0 if wrong=='inclusive-span'else 1))*first));put(m,EFFECT+0xb2,y-S(q),2)
    q=quotient(U(second*span));put(m,EFFECT+(0x154 if wrong=='coordinate-field'else 0x150),x-S(q),2)
    m[EFFECT+0x73]&=~3;put(m,EFFECT+0x1f0,x+S(q),2)
    put(m,EFFECT+0x84,(U(first)&65535)|((U(second)&65535)<<16));m[EFFECT+0x73]|=mode
    return m,status

class Machine(FactoryOracle):
    def __init__(self,words,c,entry=None,memory=None,arguments=None,connected=None):
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=p.ENTRY if entry is None else entry,s=p.SYMBOLS,arguments=(EFFECT,)if arguments is None else arguments,connected=connected)
        self.c=c;self.initial=dict(self.memory);self.fcsr=csr(c);self.condition=bool(self.fcsr&0x800000);self.before_f=self.f[:]
    def execute(self,w):
        op,fmt,ft,fs,fd,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
        if op!=17:return super().execute(w)
        prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
        try:
            if fmt==4:self.f[fs]=U(self.r[ft])
            elif fmt==0:self.r[ft]=U(self.f[fs])
            elif fmt==16 and fn==6:self.f[fd]=self.f[fs]
            else:
                operation=32 if fmt==20 and fn==32 else 36 if fmt==16 and fn==13 else fn if fmt==16 and fn in(0,1,2)else None
                assert operation is not None,('Unknown FP instruction',hex(w));self.trace.append(('FP',fmt,fn,self.f[fs],self.f[ft],self.fcsr));v,self.fcsr=fp.calc(operation,self.f[fs],self.f[ft],self.fcsr);self.f[fd]=U(v)
            self.r[0]=0
        finally:self.own_instruction=prior
    def record_call(self,t):raise AssertionError(('Unexpected call in complete leaf',hex(t)))
    def verify(self):
        m,status=reference(self.initial,self.c);assert public(self.memory)==public(m)and self.fcsr==status,(self.c,'state/FP')
        assert self.r[16:24]==self.before[16:24]and self.r[28:]==self.before[28:]and self.f[20:]==self.before_f[20:];assert not self.calls;return self

def corpus():
    values=(0,1,3,4,8,9,12,13,14,32767,32768,65535)
    for flags in range(256):
        for rm in range(4):
            i=flags*4+rm
            yield Case(seed=i,phase=8*(flags%2),rm=rm,flags=flags,origin=(0,0x80007fff,0xffff0001,1)[flags%4],first=values[(flags+rm)%12],second=values[(flags*5+rm)%12],ticks=(0,1,3,13,0xffffffff,0x80000000,0x7fffffff)[i%7],size=(0,39,-39,0x7fffffff,-0x80000000)[i%5],scale=(0,0x3f800000,0xbf000000,0x3eaaaaab,0x40800000)[i%5],x=(i*2701)&65535,y=(i*7919)&65535)
    for mode in(1,2):
        for i,first in enumerate(values):
            for j,second in enumerate(values):
                yield Case(seed=2000+i*12+j,phase=8*(j%2),flags=mode,first=first,second=second,ticks=(1,3,13)[(i+j)%3],origin=0x7fff8000,size=71,scale=0x3f000000)
    for flags in range(8):
        for rm in range(4):
            for zero in(0,1):yield Case(seed=2500+flags,rm=rm,flags=flags,origin=0,x=0 if zero else 32767,y=0 if zero else -32768)
    # Guest bit-pattern checks use the ordered masked backend; no hardware NaN/trap claim.
    for i,scale in enumerate((1,0x80000001,0x7f800000,0xff800000,0x7fc01234,0x7f801234,0x7f7fffff,0xff7fffff)):
        for rm in range(4):yield Case(seed=3000+i,rm=rm,flags=2,size=0x7fffffff,scale=scale)

def streams():
    original=struct.unpack('>166I',(p.O/'original-target.bin').read_bytes());b,r=p.payload(p.O/'selected-owner-v17.o',p.FN);raw=tuple(p.bound_blob(b,r,p.SYMBOLS));b,r=p.payload(p.O/'selected-v18-generated.o',p.FN);normal=tuple(p.bound_blob(b,r,p.SYMBOLS));assert normal==original;return original,raw,normal

def main():
    programs=streams();cases=list(corpus());coverage=set();dead=set();trace_differences=0
    for i,c in enumerate(cases):
        a,b,n=[Machine(words,c).run().verify()for words in programs]
        def whole(q):return q.memory,q.r,q.f,q.hi,q.lo,q.fcsr,q.condition,q.calls,q.trace
        assert whole(a)==whole(n),(c,'complete padded state')
        assert(public(a.memory),a.f,a.hi,a.lo,a.fcsr,a.condition)==(public(b.memory),b.f,b.hi,b.lo,b.fcsr,b.condition),(c,'raw public/FP/HILO state')
        assert[v for v in a.trace if v[0]=='FP']==[v for v in b.trace if v[0]=='FP'],(c,'ordered FP')
        coverage|={(pc-p.ENTRY)//4 for pc in a.visits if p.ENTRY<=pc<p.ENTRY+664};trace_differences+=a.trace!=b.trace;dead|={r for r in range(32)if a.r[r]!=b.r[r]}
        if(i+1)%400==0:print(json.dumps(dict(cases_checked=i+1,total=len(cases))),flush=True)
    formal=json.loads((p.O/'closed-progress-proof-v14.json').read_bytes());missing=set(formal['original_covered_words'])-coverage
    assert not missing,('Concrete coverage misses symbolic reachable words',sorted(missing))
    controls=[]
    for name in('open-threshold','close-threshold','inclusive-span','coordinate-field'):
        assert any(reference(fixture(c),c,name)!=reference(fixture(c),c)for c in cases),name;controls.append(name)
    row=dict(function=p.FN,cases=len(cases),executions=3*len(cases),covered_original_words=sorted(coverage),target_reachable_words_covered=len(coverage),symbolic_reachable_word_coverage_complete=True,rounding_modes=4,guest_stack_phases=2,all_flags=256,public_bytes=PUBLIC_BYTES,all_public_FP_and_HILO_equal=True,raw_private_frame_identity_claimed=False,raw_access_order_different_cases=trace_differences,raw_return_GPR_differences=sorted(dead),padded_all_RAM_GPR_FP_and_access_traces_equal=True,effective_reference_controls=controls,source_installed=False,matching_credit=0)
    (p.O/'guest-qualification-v16.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
