"""Complete byte-domain/symbolic region proof of the source-derived projection.

The streams differ only at three checked regions. The opening schedule has
identical full state; the setter schedule has identical arguments/read order
and full state after its delay slot. The switch is a closed V0/V1 role swap
over all256 byte values. Those two unpassed volatile roles are never read
before the following factory call. At that call the public state, arguments
and callee-saved state agree; only two unpassed volatile registers differ.
Common modeled output havoc joins the full states. Arbitrary concrete callees
may retain an incoming volatile register, so raw full-volatile-return equality
is not asserted. All other words/branch entries are literally equal.
No interrupted-prefix or hardware-timing equivalence is asserted.
"""
import json
from tools.experiments import game_actor_resource_hit_scan_151becb8_match as p
from tools.tests.game_actor_resource_hit_scan_151becb8_programs import streams,normalize
SP=0x70000000;BASE=0x30000;ACTOR=0x800cc2d0
imm=lambda w:((w&65535)^32768)-32768
class Region:
    def __init__(self,words,mode=0):
        self.words=words;self.mode=mode;self.r=[('GPR',i)for i in range(32)];self.f=[('FPR',i)for i in range(32)];self.r[0]=0;self.r[29]=SP;self.r[16]=BASE;self.r[17]=BASE+0x120;self.r[19]=ACTOR;self.memory={};self.heap=('public-heap',);self.fcsr=('FCSR',);self.hi=('HI',);self.lo=('LO',);self.trace=[];self.calls=[]
    def read(self,address,size):
        value=self.mode if address==BASE+0x48 and size==1 else 0 if address==BASE+0x49 and size==1 else('public-value',self.heap,address,size);self.trace.append(('R',address,size,value));return value
    def execute(self,i):
        w=self.words[i];op,rs,rt,rd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w&63;a,b=self.r[rs],self.r[rt]
        if w==0:pass
        elif op==9:self.r[rt]=((a+imm(w))&0xffffffff)if isinstance(a,int)else('add',a,imm(w))
        elif op==15:self.r[rt]=(w&65535)<<16
        elif op==0 and fn==37:self.r[rd]=a if b==0 else b if a==0 else('or',a,b)
        elif op in(35,36):assert isinstance(a,int);self.r[rt]=self.read(a+imm(w),1 if op==36 else 4)
        elif op==49:assert isinstance(a,int);self.f[rt]=self.read(a+imm(w),4)
        elif op==43:assert isinstance(a,int);at=a+imm(w);self.memory[at]=b;self.trace.append(('W',at,4,b))
        elif op==17 and rs==4:self.f[rd]=b
        else:raise AssertionError(('Unsupported regional opcode',i,hex(w)))
        self.r[0]=0
    def run(self,start,end):
        pc=start
        for _ in range(100):
            if pc==end:return self
            assert start<=pc<end;w=self.words[pc];op,rs,rt=w>>26,w>>21&31,w>>16&31
            if op in(4,5):
                a,b=self.r[rs],self.r[rt];assert isinstance(a,int)and isinstance(b,int);take=(a==b)if op==4 else(a!=b);self.execute(pc+1);pc=pc+1+imm(w)if take else pc+2
            elif op==3:
                target=((p.ENTRY+4*pc+4)&0xf0000000)|((w&0x3ffffff)<<2);self.r[31]=p.ENTRY+4*pc+8;self.execute(pc+1);n=3 if target==0x15085710 else 9;args=tuple(self.r[4:4+min(n,4)])+tuple(self.memory.get(SP+4*i,('home',i))for i in range(4,n));args=(self.f[12],*args[1:])if n==9 else args;self.calls.append((target,args));pc+=2
            else:self.execute(pc);pc+=1
        raise AssertionError('Nonterminating regional program')
    def state(self):return(self.r,self.f,self.memory,self.heap,self.fcsr,self.hi,self.lo,self.trace,self.calls)
def read_GPRs(w):
    op,rs,rt,fn=w>>26,w>>21&31,w>>16&31,w&63
    if w==0:return set()
    if op in(9,12,35,36,49):return{rs}
    if op==43:return{rs,rt}
    if op==3:return set()
    if op==0 and fn==37:return{rs,rt}
    raise AssertionError(('Unexpected factory bridge opcode',hex(w)))
def prove(original,raw,check_projection=True):
    projected=original
    if check_projection:assert normalize(raw)==original
    a,b=Region(raw).run(13,17),Region(projected).run(13,17);assert a.state()==b.state()
    a,b=Region(raw).run(53,57),Region(projected).run(53,57);assert a.state()==b.state();assert a.calls[0][0]==0x15085710
    factory=next(i for i in range(89,119)if raw[i]>>26==3);assert factory==98
    assert all(not(read_GPRs(w)&{2,3})for w in raw[89:factory+2])
    for mode in range(256):
        a,b=Region(raw,mode).run(68,89),Region(projected,mode).run(68,89);assert a.memory.get(SP+16,('unwritten',))==b.memory.get(SP+16,('unwritten',))==(mode if mode in(1,2)else 0)
        assert a.r[2]==b.r[3]and a.r[3]==b.r[2]==mode
        a.r[2],a.r[3]=a.r[3],a.r[2];assert a.state()==b.state(),('Byte role mismatch',mode)
    # These regions have no entry except their start, and switch-internal edges.
    regions=((13,17),(53,57),(68,89));control_edges=[]
    for i,w in enumerate(raw):
        op,rs=w>>26,w>>21&31
        if op in(4,5)or op==17 and rs==8:
            target=i+1+imm(w);control_edges.append((i,target))
            for start,end in regions:
                assert not(start<target<end)or start<=i<end,('External region entry',i,target)
    return dict(all256_byte_values_qualified=True,full_opening_and_setter_schedule_states_equal=True,closed_V0_V1_roles_only_and_factory_args_read_order_equal=True,only_unpassed_volatile_roles_differ_before_next_ABI_callback=True,full_volatile_return_equality_for_arbitrary_concrete_callees_not_claimed=True,factory_call_word=factory,region_external_entries_checked=True,control_edges=control_edges)
def main():
    original,raw,_=streams();report=prove(original,raw);controls=[]
    for name,index,word in(('wrong-default-zero',70,0x24020001),('wrong-mode-two',84,0x24020003),('wrong-mode-store',88,0xafa20014),('wrong-selector-field',68,0x92030049),('wrong-condition',71,raw[71]^(1<<26)),('wrong-volume-field',85,raw[85]^4),('wrong-count-update',53,0x24150001)):
        bad=raw[:];bad[index]=word
        try:prove(original,bad,check_projection=False)
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective regional negative',name))
    report.update(effective_controls=controls,raw_interrupted_prefix_or_hardware_timing_parity_not_claimed=True,source_installed=False,matching_credit=0);(p.O/'symbolic-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
