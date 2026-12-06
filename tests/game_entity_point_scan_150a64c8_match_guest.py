"""Replay all 130 original scanner words; qualify exact private-cell differences."""
from tools.tests.game_entity_point_scan_150a64c8_match_protocol import *
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read
from dataclasses import dataclass,replace
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
H=lambda n:((n&65535)^32768)-32768
BASE=0x210000;OUT=0x220000;COUNT=0x800dbef0;ENTITIES=0x800dbef4;PRIMARY=0x800d37e0;SECONDARY=0x800d3830
CODE=provider_code()

@dataclass(frozen=True)
class Case:
    x:int=0
    z:int=0
    upper:int=100
    count:int=5
    pattern:int=0
    flags:int=0
    alias:int=0
    phase:int=0
    seed:int=1

def args(c):
    home=STACK+c.phase;pointer=(OUT,home+40,home+460,COUNT,PRIMARY,SECONDARY,BASE+16)[c.alias]
    return tuple(map(U,(c.x,c.z,pointer,c.upper)))

def fixture(c):
    home=STACK+c.phase;m={home+i:(i*17+c.seed*13+165)&255 for i in range(-128,640)}
    for at,n in((BASE,160*6),(OUT,32),(COUNT,8),(PRIMARY,80),(SECONDARY,80)):
        for i in range(n):m[at+i]=0xa5
    put(m,COUNT,c.count);put(m,ENTITIES,BASE)
    for i in range(6):
        p=BASE+i*160
        # Independently selected strict boundaries, horizontal/vertical
        # bypasses, signed centers, unsigned radii/heights and skip bytes.
        centers=((0,0,0),(10,-10000,-10),(-32768,32767,32767),(1,100,1),(-1,-10001,-1),(32767,-32768,-32768))
        x,y,z=centers[(i+c.pattern)%6]
        for off,v in((16,x),(18,y),(20,z),(80,(1,10,65535,0,2,32768)[(i+c.pattern)%6]),(82,(1,0,65535,2,100,32768)[(i+c.pattern)%6])):put(m,p+off,v,2)
        m[p+0x4f]=c.flags if i==0 else (0,0x40,0x60,0x20,0x80,0xff)[(i+c.pattern)%6]
        m[p+0x6e]=0 if i==0 or c.pattern%2==0 else (0,1,128,255,0,0)[i]
    return m

def reference(initial,c):
    m=dict(initial);x,z,pointer,upper=args(c);home=STACK+c.phase
    for off,v in((-24,x),(-20,z),(-16,-10000),(-12,upper)):put(m,home+off,U(v))
    put(m,pointer,0);count=read(m,COUNT);primary=secondary=0
    if count:
        assert 0<count<=6
        base=read(m,ENTITIES)
        for i in range(count):
            p=base+160*i;flags=m[p+0x4f];mask=flags&0x60
            if m[p+0x6e]or mask==0x20:continue
            cx,cy,cz=(H(read(m,p+off,2))for off in(16,18,20));radius=read(m,p+80,2);height=read(m,p+82,2)
            if not(cx-radius<S(x)<cx+radius and cz-radius<S(z)<cz+radius):continue
            if not(flags&0x40)and not(cy-height<S(upper)and -10000<cy+height):continue
            if mask:
                put(m,SECONDARY+2*secondary,i,2);secondary+=1
            else:
                put(m,PRIMARY+2*primary,i,2);primary+=1
        put(m,pointer,secondary)
    return m,primary,count

class Machine(FactoryOracle):
    def __init__(self,words,c,cut=None):
        self.c=c;self.fcsr=(c.seed&3)|((c.seed&31)<<2)
        super().__init__(words,fixture(c),c,entry=ENTRY,s={},connected=CODE,arguments=args(c))
        self.cut=cut;self.f=[U(0x80000000+i*0x1020347+c.seed)for i in range(32)];self.before_f=self.f[:];self.saved_f=self.f[20:].copy()
        self.hi,self.lo=0x87654321,0x12345678;self.provider_trace=[]
    def execute(self,w):
        op,rs,rt,fs,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,w&63
        if op==17:
            assert rs in(0,4),hex(w)
            if rs==0:self.r[rt]=U(self.f[fs])
            else:self.f[fs]=U(self.r[rt])
            self.r[0]=0
        elif op==0 and fn==24:
            product=S(self.r[rs])*S(self.r[rt]);self.lo=U(product);self.hi=U(product>>32);self.r[0]=0
        else:return super().execute(w)
    def get(self,p,n):
        v=super().get(p,n)
        if self.own_instruction and self.current_pc in CODE:self.provider_trace.append(('R',p,n,v))
        return v
    def put(self,p,v,n):
        super().put(p,v,n)
        if self.recording and self.own_instruction and self.current_pc in CODE:self.provider_trace.append(('W',p,n,v&((1<<(8*n))-1)))
    def record_call(self,t):
        assert t==HELPER;arguments=tuple(map(U,self.arguments(8)));self.calls.append((t,arguments));self.events.append(('CALL',t,arguments))
    def hook(self,t):raise AssertionError(('Unexpected opaque helper',hex(t)))
    def verify(self):
        want,result,count=reference(fixture(self.c),self.c);home=STACK+self.c.phase
        private={home+off+i for off in(-8,-4,12)for i in range(4)}
        assert{p:v for p,v in self.memory.items()if p not in private}=={p:v for p,v in want.items()if p not in private},('memory',self.c)
        assert self.r[2]==result and self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:],('return',self.c)
        assert self.calls==[(HELPER,(args(self.c)[0],args(self.c)[1],args(self.c)[2],0,args(self.c)[0],args(self.c)[1],U(-10000),args(self.c)[3]))]
        assert self.f[:9]==([*self.before[16:24],self.before[30]]if count else self.before_f[:9])and self.f[9:]==self.before_f[9:]
        assert self.fcsr==(self.c.seed&3)|((self.c.seed&31)<<2)
        assert(self.hi,self.lo)==((0,U(160*count))if count else(0x87654321,0x12345678))
        return self

def corpus():
    seed=0
    for x,z in((0,0),(1,-1),(10,-10),(-32768,32767),(32768,-32769),(-32769,32768),(-2147483648,2147483647),(2147483647,-2147483648)):
        for upper in(-2147483648,-10001,-10000,-9999,0,100,101,32767,2147483647):
            for count in(0,1,5,6):
                for alias in range(7):
                    seed+=1;yield Case(x,z,upper,count,seed%6,(0,0x40,0x60,0x20)[seed%4],alias,8*(seed%2),seed)
    for flag in range(256):
        seed+=1;yield Case(flags=flag,count=1,seed=seed)

def streams():
    original=struct.unpack('>14I',(O/'original-target.bin').read_bytes())
    raw,refs=payload(O/'selected-owner-v6.o',FN);raw=tuple(bound_blob(raw,refs,{'func_150A6568':HELPER}))
    normal,refs=payload(O/'selected-v6-generated.o',FN);normal=tuple(bound_blob(normal,refs,{'func_150A6568':HELPER}));assert normal==original
    return original,raw,normal

def main():
    assert not(O/'guest-progress-v7.json').exists();original,raw,normal=streams();n=0;private_bytes=set();scratch=set();coverage=set()
    for c in corpus():
        a,b,d=[Machine(w,c).run().verify()for w in(original,raw,normal)]
        assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.trace,a.calls)==(d.memory,d.r,d.f,d.hi,d.lo,d.fcsr,d.trace,d.calls)
        assert(a.provider_trace,a.calls,a.f,a.hi,a.lo,a.fcsr)==(b.provider_trace,b.calls,b.f,b.hi,b.lo,b.fcsr)
        diff={i for i in range(32)if a.r[i]!=b.r[i]};assert diff<={8,15};scratch|=diff
        private_bytes|={p-(STACK+c.phase)for p in a.memory if a.memory[p]!=b.memory[p]}
        coverage|=a.visits&CODE.keys();n+=1
        if n%1000==0:print(json.dumps(dict(guest_cases=n)),flush=True)
    assert private_bytes<={i+j for i in(-8,-4,12)for j in range(4)}and scratch=={8,15}
    # Literal normalized code also preserves complete dispatched fault states;
    # no such raw-source prefix claim is made for reordered private stores.
    faults=0
    from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
    for c in(Case(count=0),Case(count=5),Case(alias=3,count=6),Case(flags=0x40,count=1)):
        full=Machine(original,c).run()
        for cut in range(full.all_accesses+1):
            machines=[]
            for w in(original,normal):
                m=Machine(w,c,cut)
                try:m.run()
                except AccessBoundary:pass
                else:assert cut==full.all_accesses
                machines.append(m)
            a,b=machines;assert(a.memory,a.r,a.f,a.hi,a.lo,a.fcsr,a.trace,a.calls,a.current_pc)==(b.memory,b.r,b.f,b.hi,b.lo,b.fcsr,b.trace,b.calls,b.current_pc);faults+=1
    bad=list(original);bad[6]=0xafa4001c
    try:Machine(bad,Case()).run().verify()
    except AssertionError:pass
    else:raise AssertionError('Ineffective upper-bound guest control')
    row=dict(passed=True,cases=n,executions=3*n+2*faults,all_130_original_helper_words_connected=True,helper_executed_words=len(coverage),raw_public_return_memory_except_exact_12_private_bytes_equal=True,observed_private_byte_offsets=sorted(private_bytes),observed_raw_scratch_return_GPRs=sorted(scratch),ordered_provider_accesses_and_eight_args_equal=True,normalized_complete_state_trace_identity=True,normalized_fault_cut_pairs=faults,raw_fault_prefix_identity_claimed=False,arbitrary_escaped_stack_alias_claimed=False,guest_only_public_aliases=['count global','primary list','secondary list','entity coordinates'],source_installed=False,matching_credit=0)
    (O/'guest-progress-v7.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
