from tools.experiments import game_linked_effect_constructor_151cd4c0_packet as target_packet
"""Structural expression proof of both constructor paths, not a fault/FP-mode proof.

Signed source halves convert to single precision before the three exactly
representable scale multipliers. Arithmetic expressions must agree in operand
order. Arbitrary initial private bytes remain attached to their absolute
addresses. Providers may mutate public data and the passed request, but cannot
inspect or mutate an unpassed private frame or the unpassed payload.
"""
import hashlib,json,sys
from tools.tests import game_linked_effect_constructor_151cd4c0_guest as g
S=g.STACK;V=lambda n:('value',n)
def plus(v,n):
    if isinstance(v,int):return g.u32(v+n)
    if not n:return v
    if v[0]=='plus':return plus(v[1],g.u32(v[2]+n))
    return('plus',v,g.u32(n))
def byte(v,i):
    if isinstance(v,int):return v>>(24-8*i)&255
    if v[0]=='concat':return v[1][i]
    if v[0]=='zero_extend':return v[1]if i==3 else 0
    return('extract',v,i)
def concat(bs):
    bs=tuple(bs)
    if all(isinstance(x,int)for x in bs):return int.from_bytes(bytes(bs),'big')
    if len(bs)==4 and all(isinstance(x,tuple)and x[0]=='extract'for x in bs):
        v=bs[0][1]
        if bs==tuple(('extract',v,i)for i in range(4)):return v
    return('concat',bs)
class Machine:
    def __init__(self,words,success):
        self.words=words;self.success=success;self.mem={};self.epoch='initial';self.visited=set();self.calls=[]
        self.r=[V('gpr'+str(i))for i in range(32)];self.r[0]=0;self.r[29]=S
        self.ra=V('return_address');self.r[31]=self.ra;self.f=[V('fpr'+str(i))for i in range(32)]
        self.initial_r=self.r[:];self.initial_f=self.f[:];self.object=V('created_object')
        self.a=[V('argument'+str(i))for i in range(5)];self.r[4:8]=self.a[:4];self.store(S+16,self.a[4],4)
    def private(self,p):return isinstance(p,int)and S-0x500<=p<S+0x100
    def getbyte(self,p):return self.mem.get(p,('initial_private'if self.private(p)else self.epoch,p))
    def buffer(self,p,n):return tuple(self.getbyte(plus(p,i))for i in range(n))
    def load(self,p,n,signed=False):
        bs=self.buffer(p,n)
        if n==1:return bs[0]if isinstance(bs[0],int)else('zero_extend',bs[0])
        if n==2:
            if all(isinstance(x,int)for x in bs):return g.u32(g.signed16(int.from_bytes(bytes(bs),'big')))
            return('signed16',bs)
        assert n==4
        return concat(bs)
    def store(self,p,v,n):
        for i in range(n):self.mem[plus(p,i)]=byte(v,4-n+i)
    def execute(self,i):
        self.visited.add(i);w=self.words[i];op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31
        imm=w&65535;off=imm if imm<32768 else imm-65536
        if w==0:pass
        elif op==0:
            fn=w&63;a,b=self.r[rs],self.r[rt]
            if fn==37:
                assert a==0 or b==0 or isinstance(a,int)and isinstance(b,int),(i,a,b)
                self.r[rd]=b if a==0 else a if b==0 else a|b
            elif fn==33:self.r[rd]=g.u32(a+b)if isinstance(a,int)and isinstance(b,int)else('addu',a,b)
            else:raise AssertionError((i,hex(w)))
        elif op==15:self.r[rt]=imm<<16
        elif op==9:self.r[rt]=plus(self.r[rs],off)
        elif op in(33,35,36,49):
            value=self.load(plus(self.r[rs],off),{33:2,35:4,36:1,49:4}[op],op==33)
            if op==49:self.f[rt]=value
            else:self.r[rt]=value
        elif op in(40,41,43,57):self.store(plus(self.r[rs],off),self.f[rt]if op==57 else self.r[rt],{40:1,41:2,43:4,57:4}[op])
        elif op==17:
            fd=w>>6&31;fn=w&63
            if rs==4:self.f[rd]=self.r[rt]
            elif rs==20 and fn==32:self.f[fd]=('cvt.s.w',self.f[rd])
            elif rs==16 and fn==2:self.f[fd]=('mul.s',self.f[rd],self.f[rt])
            else:raise AssertionError((i,hex(w)))
        else:raise AssertionError((i,hex(w)))
        self.r[0]=0
    def arguments(self,n):return tuple(self.r[4:8]+[self.load(self.r[29]+16+4*i,4)for i in range(n-4)])[:n]
    def call(self,t):
        if t==g.FACTORY:
            a=self.arguments(11);desc=self.buffer(a[0],28);self.calls.append((t,a,desc))
            assert isinstance(a[0],int)
            for i in range(28):self.mem[a[0]+i]=('factory_mutation',a[0]+i)
            self.epoch='after_factory';self.mem={p:v for p,v in self.mem.items()if self.private(p)}
            value=self.object if self.success else 0
        else:
            assert t==g.COPY
            a=self.arguments(3);assert a[2]==80
            bs=self.buffer(a[1],80);self.calls.append((t,a,bs))
            for i,b in enumerate(bs):self.mem[plus(a[0],i)]=b
            value=V('copy_return')
        for i in range(4):self.store(self.r[29]+4*i,V('provider_home'+str(i)),4)
        for i in(1,2,3,*range(4,16),24,25):self.r[i]=V('provider_gpr'+str(i))
        for i in range(20):self.f[i]=V('provider_fpr'+str(i))
        self.r[2]=value
    def run(self):
        i=0
        for _ in range(250):
            self.visited.add(i);w=self.words[i];op=w>>26
            if op==4:
                a,b=self.r[w>>21&31],self.r[w>>16&31];assert isinstance(a,int)and isinstance(b,int)or a==self.object or b==self.object
                off=w&65535;off=off if off<32768 else off-65536;take=a==b;self.execute(i+1);i=i+1+off if take else i+2
            elif op==3:
                t=(g.ENTRY+4*i+4)&0xF0000000|((w&0x3FFFFFF)<<2);self.r[31]=g.ENTRY+4*i+8;self.execute(i+1);self.call(t);i+=2
            elif op==0 and w&63==8:
                assert self.r[w>>21&31]==self.ra;self.execute(i+1)
                for r in(*range(16,24),28,29,30,31):assert self.r[r]==self.initial_r[r],r
                assert self.f[20:]==self.initial_f[20:];return self
            else:self.execute(i);i+=1
        raise AssertionError('Symbolic instruction limit')
def compare(original,raw):
    coverage=[set(),set()]
    for success in(0,1):
        a=Machine(original,success).run();b=Machine(raw,success).run()
        assert a.calls==b.calls,('All call arguments/bytes',success,a.calls,b.calls)
        assert a.r[2]==b.r[2]==(a.object if success else 0)
        assert{p:v for p,v in a.mem.items()if not a.private(p)}=={p:v for p,v in b.mem.items()if not b.private(p)}
        coverage[0].update(a.visited);coverage[1].update(b.visited)
    assert list(map(len,coverage))==[109,109]
def main(label='complete-effect-first-explicit'):
    target_packet.prepare()
    original,raw,_=g.load(label);assert len(raw)==109;compare(original,raw)
    controls=[]
    for name,test,new in[
        ('wrong-copy-size',lambda w:w==0x24060050,lambda w:w-4),
        ('wrong-entry-size',lambda w:w==0x2406001C,lambda w:w-4),
        ('wrong-source-height',lambda w:w>>26==33 and w>>21&31==16 and w&65535==8,lambda w:w+2),
        ('frame-without-offsets',lambda w:w==0x27BDFF40,lambda w:0x27BDFF48)]:
        ids=[i for i,w in enumerate(raw)if test(w)];assert len(ids)==1,(name,ids);changed=list(raw);changed[ids[0]]=new(changed[ids[0]])
        try:compare(original,changed)
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    q=dict(label=label,paths=2,executions=4,target_words_reached=[109,109],opaque_32bit_arguments=True,opaque_signed_source_halves=True,FP_expressions_and_operand_order_identical=True,arbitrary_initial_private_bytes_retained_at_absolute_addresses=True,all11_factory_arguments_all28_request_bytes_all80_payload_bytes_identical=True,arbitrary_equal_contract_factory_public_and_request_mutation=True,return_callee_saved_registers_SP_RA_equal=True,raw_frame=192,retail_frame=184,effective_controls=controls,valid_alias_domain='Mapped input/output records outside private frames and incoming homes',excluded='Fault prefixes; nondefault FCSR modes; provider inspection of private SP, unpassed registers or PC; hardware/gameplay',source_installed=target_packet.installed(),matching_credit=0,proof_sha256=hashlib.sha256(__import__('pathlib').Path(__file__).read_bytes()).hexdigest())
    (g.O/('replay-'+label+'-symbolic-proof.json')).write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
