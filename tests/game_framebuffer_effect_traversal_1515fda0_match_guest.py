"""Independent list-walk reference and hostile, ABI-compliant provider model."""
from tools.experiments.game_framebuffer_effect_traversal_1515fda0_match import *
from dataclasses import dataclass,replace
from tools.tests.game_owner_float_payload_oracle import FactoryOracle
from tools.tests.game_view_render_pass_oracle import STACK
from tools.tests.test_game_point_transform_match import put,read

ENTRY=0x1515fda0;HEAD=0x800dcf20;DEPTH=0x800dd190;CURSORS=0x800dd198
PAUSE=0x800c35ea;TABLE=0x8008b0d8;QUERY0=0x15181cc8;QUERY1=0x1517ef00
CALLBACKS=(0x150ce450,0x151cb110,0x150af790)
NODES=tuple(0x31000+32*i for i in range(4));FB=0x51000
U=lambda n:n&0xffffffff
S8=lambda n:((n&255)^128)-128
SYMBOLS={n:int(n.rsplit('_',1)[1],16) for n in ('D_800DCF20','D_800DD190','D_800DD198','D_800C35EA','D_8008B0D8','func_15181CC8','func_1517EF00')}

@dataclass(frozen=True)
class Case:
    flags:int=0
    index:int=0
    pause:int=0
    q0:int=1
    q1:int=0
    pattern:int=1
    depth:int=0
    mutation:int=0
    framebuffer:int=0
    phase:int=0
    seed:int=1

def fb(c):return (FB,NODES[0],DEPTH,HEAD,CURSORS,STACK+c.phase+48)[c.framebuffer]

def fixture(c):
    home=STACK+c.phase
    m={home+i:(i*17+c.seed*13+165)&255 for i in range(-128,256)}
    for at,n in ((HEAD,832),(DEPTH-8,48),(PAUSE-4,12),(TABLE-4,24),(NODES[0],128),(FB,16)):
        m.update({at+i:(i*29+c.seed*7+90)&255 for i in range(n)})
    for i,p in enumerate(NODES):
        put(m,p+8,0);m[p+14]=c.flags if i==0 else (0,8,2,4)[i];m[p+16]=c.index&255 if i==0 else (0,1,2,0)[i]
    heads=((0,0),(NODES[0],0),(NODES[0],NODES[2]),(0,NODES[0]),(NODES[0],NODES[0]))[c.pattern]
    if c.pattern in (2,4):put(m,NODES[0]+8,NODES[1])
    for i,p in enumerate(heads):put(m,HEAD+416*i,p)
    for i in range(6):put(m,CURSORS+4*i,0)
    m[DEPTH]=c.depth&255;m[PAUSE]=c.pause&255
    for i,p in enumerate(CALLBACKS):put(m,TABLE+4*i,p)
    put(m,TABLE+12,0)
    return m

def external(m,c):
    home=STACK+c.phase
    return {p:v for p,v in m.items() if not home-128<=p<home+256}

def effect(m,c,t,args,node,ordinal):
    if ordinal!=1:return
    d=S8(m[DEPTH]);cursor=CURSORS+4*d
    if t in CALLBACKS:
        if c.mutation==1:put(m,node+8,NODES[3])
        elif c.mutation==2:put(m,cursor,0)
        elif c.mutation==3:m[DEPTH]=2;put(m,CURSORS+8,NODES[3])
        elif c.mutation==4:put(m,HEAD+416,NODES[3])
        elif c.mutation==5:m[NODES[1]+16]=2;m[NODES[1]+14]=0;m[PAUSE]=2
    elif t==QUERY0:
        if c.mutation==6:m[node+16]=2
        elif c.mutation==7:m[DEPTH]=2;put(m,CURSORS+8,0);m[node+14]=0;m[PAUSE]=1

def reference(initial,c):
    m=dict(initial);calls=[];counts={};steps=0
    def call(t,args,node):
        calls.append((t,tuple(map(U,args))));counts[t]=counts.get(t,0)+1
        effect(m,c,t,args,node,counts[t])
        return U(c.q0 if t==QUERY0 else c.q1 if t==QUERY1 else 0xface0000|len(calls))
    for group in (0,1):
        node=read(m,HEAD+416*group);m[DEPTH]=(m[DEPTH]+1)&255
        if node:
            cursor=CURSORS+4*S8(m[DEPTH])
            while node:
                steps+=1;assert steps<32,('reference cycle',c)
                put(m,cursor,read(m,node+8));flags=m[node+14]
                if flags&4:
                    m[node+14]=flags&251;cursor=CURSORS+4*S8(m[DEPTH])
                elif S8(m[node+16])!=-1:
                    run=not(flags&2 and m[PAUSE]==1)
                    if flags&8:
                        if not call(QUERY0,(0,),node):run=False
                        elif call(QUERY1,(0,),node):run=False
                    if run:
                        index=S8(m[node+16]);assert 0<=index<3,(index,c)
                        call(read(m,TABLE+4*index),(node,fb(c)),node)
                    cursor=CURSORS+4*S8(m[DEPTH])
                node=read(m,cursor)
        m[DEPTH]=(m[DEPTH]-1)&255
    return m,calls

class Machine(FactoryOracle):
    def __init__(self,words,c,cut=None,entry=ENTRY,memory=None,connected=None,arguments=None):
        self.c=c;self.fcsr=0x1020|(c.seed&3);self.counts={}
        super().__init__(words,fixture(c)if memory is None else memory,c,entry=entry,s={},connected=connected,arguments=(fb(c),)if arguments is None else arguments)
        self.cut=cut;self.f=[U(0x80000000+i*0x1020347+c.seed)for i in range(32)];self.saved_f=self.f[20:].copy()
        self.hi,self.lo=0x87654321,0x12345678;self.before_hi_lo=(self.hi,self.lo)
        self.access_log=[];self.call_states=[]
    def get(self,p,n):
        v=super().get(p,n)
        if self.own_instruction:self.access_log.append((self.current_pc,'R',p,n,v))
        return v
    def put(self,p,v,n):
        super().put(p,v,n)
        if self.recording and self.own_instruction:self.access_log.append((self.current_pc,'W',p,n,v&((1<<(8*n))-1)))
    def record_call(self,t):
        assert t in (QUERY0,QUERY1,*CALLBACKS),hex(t)
        a=tuple(map(U,self.arguments(1 if t in (QUERY0,QUERY1)else 2)))
        self.calls.append((t,a));self.events.append(('CALL',t,a));self.counts[t]=self.counts.get(t,0)+1
        self.call_states.append((t,a,external(self.memory,self.c),self.r[:]))
    def hook(self,t):
        c=self.c;a=self.calls[-1][1];effect(self.memory,c,t,a,self.r[16],self.counts[t])
        value=U(c.q0 if t==QUERY0 else c.q1 if t==QUERY1 else 0xface0000|len(self.calls))
        for i in range(4):self.put(self.r[29]+4*i,0xb5000000+i,4)
        for reg in (1,2,3,*range(4,16),24,25):self.r[reg]=0xa5000000+reg
        self.f[:20]=[0xa5000000+i for i in range(20)];self.hi,self.lo=0xa5000010,0xa5000011;self.r[2]=value
    def verify(self):
        want,calls=reference(fixture(self.c),self.c)
        assert external(self.memory,self.c)==external(want,self.c),('reference memory',self.c)
        assert self.calls==calls,('reference calls',self.c,self.calls,calls)
        assert self.r[16:24]==self.before[16:24]and self.r[26:]==self.before[26:],('ABI saved state',self.c)
        assert self.f[20:]==self.saved_f and self.fcsr==0x1020|(self.c.seed&3)
        return self

def streams():
    original=tuple(struct.unpack('>117I',(O/'original-target.bin').read_bytes()))
    d,refs=payload(O/'selected-v23-owner.o',FN);raw=tuple(bound_blob(d,refs,SYMBOLS))
    # S2 already contains the full depth address: this reload has displacement 0.
    assert len(raw)==109 and raw[35]==0x82590000
    return original,raw

def corpus():
    seed=0
    for flags in range(256):
        for index in (-1,0,1,2):
            for pause in (0,1,2,255):
                seed+=1;yield Case(flags,index,pause,(0,1,0xffffffff)[seed%3],(0,1,0xffffffff)[(seed//3)%3],1+(seed%4),(-1,0,1,4)[seed%4],seed=seed,phase=8*(seed%2))
    for index in range(-128,128):
        seed+=1;yield Case(10,index,1,1,0,seed=seed)
    for depth in range(-128,128):
        seed+=1;yield Case(pattern=0,depth=depth,seed=seed)
    for mutation in range(1,8):
        for framebuffer in range(6):
            for pattern in (1,2,3,4):
                seed+=1;yield Case(8,0,0,1,0,pattern,0,mutation,framebuffer,8*(seed%2),seed)

def compare_public_trace(a,b,raw):
    def public_accesses(m):return [item[1:]for item in m.access_log if not STACK+m.c.phase-128<=item[2]<STACK+m.c.phase+256 and not(raw is m and item[0]==ENTRY+35*4)]
    assert public_accesses(a)==public_accesses(b),('public access order',a.c)

def main():
    assert not(O/'guest-progress-v24.json').exists();original,raw=streams();n=0;coverage=set();scratch=set();boundary_count=0
    for c in corpus():
        a,b=[Machine(words,c).run().verify()for words in (original,raw)]
        assert a.memory==b.memory,('full RAM',c)
        assert(a.calls,a.f,a.hi,a.lo,a.fcsr)==(b.calls,b.f,b.hi,b.lo,b.fcsr),('callee state',c)
        compare_public_trace(a,b,b)
        assert len(a.call_states)==len(b.call_states)
        for x,y in zip(a.call_states,b.call_states):
            assert x[:3]==y[:3]
            ar,br=x[3],y[3]
            assert ar[16:18]==br[16:18]and ar[18]==br[20]and ar[19]==0xfffffffb and ar[20]==0xffffffff
            assert br[18]==DEPTH and br[19]==CURSORS and ar[21:24]==br[21:24]and ar[30]==br[30]
            boundary_count+=1
        scratch|={i for i in range(32)if a.r[i]!=b.r[i]};coverage|=a.visits;n+=1
        if n%1000==0:print(json.dumps(dict(guest_cases=n)),flush=True)
    controls=[]
    # Real observable violations: omit next publication, skip gated queries,
    # retain the wrong pause value, or dispatch using the pre-query index.
    variants=[('cursor-publication',42,0),('pause-value',62,0x16a90002^0x00200000),('callback-index-reload',78,0x240b0000)]
    for label,i,w in variants:
        failed=False;bad=list(original);assert bad[i]!=w;bad[i]=w
        for c in (Case(pattern=2),Case(flags=10,pause=1),Case(flags=8,mutation=6)):
            try:Machine(bad,c).run().verify()
            except (AssertionError,RuntimeError,ValueError):failed=True;break
        assert failed,('ineffective negative',label);controls.append(label)
    result=dict(passed=True,cases=n,executions=2*n,original_words_covered=len({pc for pc in coverage if ENTRY<=pc<ENTRY+468}),ABI_call_boundary_pairs=boundary_count,entire_raw_and_original_RAM_identical=True,public_accesses_equal_except_one_verified_redundant_raw_depth_read=True,raw_return_scratch_differences=sorted(scratch),saved_role_relation_checked_at_every_opaque_call=True,all_byte_flags_and_sentinel_values=True,empty_head_all_signed_depth_values=True,opaque_callback_and_query_mutations=list(range(1,8)),effective_controls=controls,original_full_callback_execution_claimed=False,raw_fault_prefix_identity_claimed=False,source_installed=False,matching_credit=0)
    (O/'guest-progress-v24.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
