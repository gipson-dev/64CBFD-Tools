"""Independent registration/state-machine reference and complete original/raw guest leaves."""
from pathlib import Path
from dataclasses import dataclass,replace
import json,struct,sys
from tools.experiments import game_record_mode_registry_1511f990_match as p
from tools.tests import game_record_mode_registry_1511f990_fp as fp
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
H10=lambda v:((v&1023)^512)-512
TARGET,PEERS,WORLD=0x200000,0x210000,0x220000
COUNT,TABLE,WORLD_PTR=(p.SYMBOLS[n]for n in('D_800DBFC0','D_800DBFC8','D_800CC5EC'))
@dataclass(frozen=True)
class Case:
    seed:int=0;phase:int=0;rm:int=0;flags:int=2;action:int=0;key:int=1;scene:int=1;count:int=0;present:int=-1;matches:int=15;peer_flags:int=0x07050300;height:int=0x1ff;duplicate:int=0;alias:int=0
def home(c):return STACK+c.phase
def record(c):return TARGET if not c.alias else COUNT-0x70
def regions(c):return((TARGET,160),(PEERS,640),(WORLD,320),(COUNT,4),(TABLE,32),(WORLD_PTR,4))+(((record(c),160),)if c.alias else())
def csr(c):return c.rm|((c.seed&31)<<2)|((c.seed&8)<<20)
def public(m,c):return bytes(m[a+i]for a,n in regions(c)for i in range(n))
def fixture(c):
    m={home(c)+i:(i*17+c.seed*13+165)&255 for i in range(-2048,512)}
    for a,n in regions(c):m.update({a+i:(i*29+c.seed*11+90)&255 for i in range(n)})
    r=record(c);put(m,r+0x3c,((c.key&255)<<16)|(c.height&1023)|((c.seed&255)<<24));m[r+0x73]=c.flags;put(m,WORLD_PTR,WORLD);m[WORLD+0x11b]=c.scene&255
    for j in range(4):m[PEERS+160*j+0x73]=(c.peer_flags>>(8*j))&255
    put(m,COUNT,c.count)
    for j in range(4):
        pointer=r if c.present==j or c.duplicate==1 and j==3 else PEERS+160*(j if c.duplicate!=2 else j%2)
        put(m,TABLE+8*j,pointer);put(m,TABLE+8*j+4,c.key if c.matches>>j&1 else c.key^1)
    return m
def reference(initial,c,wrong=None):
    m=dict(initial);r=record(c);status=csr(c);flags=m[r+0x73];mode=flags&3;shared=flags&4;packed=read(m,r+0x3c);key=((packed>>16&255)^128)-128;count=S(read(m,COUNT));index=0
    put(m,home(c)+4,c.action)
    while index<count and read(m,TABLE+8*index)!=r:index+=1
    fresh=index==count
    if fresh:
        if index>=4:return m,status
        put(m,TABLE+8*index,r);put(m,TABLE+8*index+4,key);put(m,COUNT,U(count+1))
    if key>=0:
        if fresh:
            if key==m[read(m,WORLD_PTR)+0x11b]:
                if c.action==0:
                    if mode not in(0,1):mode=1
                elif c.action==1:mode=3
                elif c.action==2:mode=2
                elif c.action==3:
                    if mode in(0,1):
                        if not shared:mode=3
                    elif shared:mode=1
                if c.action in(0,3):
                    v,status=fp.calc(32,U(H10(read(m,r+0x3c))),0,status);put(m,r+4,v)
            elif c.action in(0,2,3):mode=3 if c.action==3 and not shared else 0
        elif mode in(1,2):
            count=S(read(m,COUNT));other=0
            while other<count:
                if other!=index and S(read(m,TABLE+8*other+4))==key:
                    pointer=read(m,TABLE+8*other)
                    if shared or not(m[pointer+0x73]&4):
                        pointer=read(m,TABLE+8*other);peer_flags=m[pointer+0x73];oldmode=peer_flags&3
                        skip=oldmode==3 and mode==2 or oldmode==0 and mode==1
                        if wrong=='endpoint-gates':skip=False
                        if not skip:
                            m[pointer+0x73]&=~3;pointer=read(m,TABLE+8*other);m[pointer+0x73]|=mode;count=S(read(m,COUNT))
                other+=1
    m[r+0x73]&=~3;m[r+0x73]|=mode
    if wrong=='height-width'and fresh and key>=0 and key==m[read(m,WORLD_PTR)+0x11b]and c.action in(0,3):put(m,r+4,fp.bits(float(read(m,r+0x3c)&1023)))
    return m,status
class Machine(FactoryOracle):
    def __init__(self,words,c):
        super().__init__(words,fixture(c),c,entry=p.ENTRY,s=p.SYMBOLS,arguments=(record(c),U(c.action)));self.c=c;self.initial=dict(self.memory);self.fcsr=csr(c);self.condition=bool(self.fcsr&0x800000);self.before_f=self.f[:]
    def execute(self,w):
        fmt,ft,fs,fd,fn=(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
        if w>>26!=17:return super().execute(w)
        prior=self.own_instruction;self.own_instruction=True;self.dispatched_word=w
        try:
            if fmt==4:self.f[fs]=U(self.r[ft])
            elif fmt==0:self.r[ft]=U(self.f[fs])
            else:
                assert fmt==20 and fn==32,('Unknown leaf FP opcode',hex(w));self.trace.append(('FP',fmt,fn,self.f[fs],self.fcsr));v,self.fcsr=fp.calc(32,self.f[fs],0,self.fcsr);self.f[fd]=U(v)
            self.r[0]=0
        finally:self.own_instruction=prior
    def record_call(self,t):raise AssertionError(('Unexpected non-leaf target',hex(t)))
    def verify(self):
        m,status=reference(self.initial,self.c);assert public(self.memory,self.c)==public(m,self.c)and self.fcsr==status,(self.c,'public/FP')
        assert all(self.memory[home(self.c)+4+i]==m[home(self.c)+4+i]for i in range(4)),(self.c,'caller argument home')
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:]and self.f[20:]==self.before_f[20:]and not self.calls
        return self
def corpus():
    for flags in range(256):
        for action in(0,1,2,3,-1,4):
            count=flags%5;present=flags//5%(count+1)-1
            yield Case(seed=flags*6+(action&255),phase=8*(flags%2),rm=flags%4,flags=flags,action=action,key=(-128,-1,0,1,127)[flags%5],scene=(0,1,127)[(flags//5)%3],count=count,present=present,matches=(flags*7)&15,peer_flags=U(flags*0x01030711),height=flags*37,duplicate=flags//17%3)
    for mode in(1,2):
        for shared in(0,4):
            for count in(2,3,4):
                for index in range(count):
                    for pf in range(8):yield Case(seed=2000+pf,flags=mode|shared,count=count,present=index,peer_flags=pf*0x01010101,duplicate=pf%3)
    for i in range(1024):yield Case(seed=3000+i,rm=i%4,flags=i%8,action=0 if i%2 else 3,key=1,scene=1,height=i)
    for count in(-1,0,1,2,3,4):
        for action in(0,1,2,3):yield Case(seed=5000+action,alias=1,count=count,flags=count&255,action=action,present=0 if count>0 else -1)
    yield Case(seed=6000,count=-1,flags=1)
def streams():
    original=struct.unpack('>162I',(p.O/'original-target.bin').read_bytes());out=[original]
    for label in('candidate-v55-cached-count-compound-flags',):
        row=json.loads((p.O/(label+'-report.json')).read_bytes());b,r=p.payload(p.R/row['raw_object'],p.FN);out.append(tuple(p.bound_blob(b,r,p.SYMBOLS)))
    return tuple(out)
def main():
    programs=streams();cases=list(corpus());coverage=set();dead=set();trace_different=0
    for i,c in enumerate(cases):
        qs=[Machine(w,c).run().verify()for w in programs];a=qs[0]
        for b in qs[1:]:
            assert(a.f,a.hi,a.lo,a.fcsr,a.condition)==(b.f,b.hi,b.lo,b.fcsr,b.condition),(c,'all FP/HI/LO');assert[v for v in a.trace if v[0]=='FP']==[v for v in b.trace if v[0]=='FP'],(c,'ordered conversions');dead|={r for r in range(32)if a.r[r]!=b.r[r]}
        coverage|={(pc-p.ENTRY)//4 for pc in a.visits if p.ENTRY<=pc<p.ENTRY+648};trace_different+=any(a.trace!=b.trace for b in qs[1:])
        if(i+1)%500==0:print(json.dumps(dict(cases_checked=i+1,total=len(cases))),flush=True)
    assert coverage==set(range(162)),('Incomplete original-word coverage',sorted(set(range(162))-coverage))
    controls=[]
    for wrong in('endpoint-gates','height-width'):
        assert any(reference(fixture(c),c,wrong)!=reference(fixture(c),c)for c in cases),wrong;controls.append(wrong)
    row=dict(function=p.FN,cases=len(cases),executions=len(cases)*len(programs),original_words_covered=sorted(coverage),original_coverage=len(coverage),all_public_bytes_and_argument_home_equal=True,all_FPR_HILO_and_modeled_FCSR_equal=True,ordered_FP_conversions_equal=True,saved_register_lifetimes_preserved=True,raw_return_GPR_differences=sorted(dead),raw_access_trace_different_cases=trace_different,raw_all_memory_fault_and_volatile_return_identity_not_claimed=True,guest_alias_overlap_cases=sum(c.alias!=0 for c in cases),native_C_valid_object_alias_scope_not_claimed_for_guest_overlap_cases=True,effective_reference_controls=controls,source_installed=False,matching_credit=0)
    (p.O/'guest-progress-v57.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
