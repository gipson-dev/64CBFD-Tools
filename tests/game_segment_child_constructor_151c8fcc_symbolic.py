from tools.experiments import game_segment_child_constructor_151c8fcc_packet as target_packet
"""Structural byte-expression proof for all opaque inputs on four control paths.

Only the constructor is interpreted here. Calls are equal-contract boundaries:
same argument words and all passed bytes, arbitrary effects on passed buffers
and public memory, o32 register/home clobbers, and no unpassed-frame inspection.
This is not C undefined-behavior, instruction-fault or hardware equivalence.
"""
import hashlib, json
from tools.tests import game_segment_child_constructor_151c8fcc_boundary as g
S=g.STACK
V=lambda name:("value",name)

def plus(v,n):
    if isinstance(v,int):return g.u32(v+n)
    if not n:return v
    if v[0]=="plus":return plus(v[1],g.u32(v[2]+n))
    return("plus",v,g.u32(n))

def byte(v,i):
    if isinstance(v,int):return v>>(24-8*i)&255
    if v[0]=="concat":return v[1][i]
    if v[0]=="zero_extend":return v[1] if i==3 else 0
    if v[0]=="and"and v[2]==255:return byte(v[1],3)if i==3 else 0
    return("extract",v,i)

def concat(bs):
    bs=tuple(bs)
    if all(isinstance(x,int)for x in bs):return int.from_bytes(bytes(bs),"big")
    if all(isinstance(x,tuple)and x[0]=="extract"for x in bs):
        v=bs[0][1]
        if bs==tuple(("extract",v,i)for i in range(4)):return v
    return("concat",bs)

def bor(a,b):
    if isinstance(a,int)and isinstance(b,int):return a|b
    if a==0:return b
    if b==0:return a
    if a==b:return a
    return("or",a,b)

class Machine:
    def __init__(self,words,flag,success):
        self.words=words;self.flag=flag;self.success=success;self.mem={}
        self.r=[V("gpr"+str(i))for i in range(32)];self.r[0]=0
        self.f=[V("fpr"+str(i))for i in range(32)]
        self.r[29]=S;self.ra=V("return_address");self.r[31]=self.ra
        self.initial_r=self.r[:];self.initial_f=self.f[:];self.epoch="initial"
        self.visited=set();self.calls=[];self.object=V("created_object")
        self.a=[V("arg"+str(i))for i in range(10)];self.a[7]=flag
        self.r[4:8]=self.a[:4]
        for i,v in enumerate(self.a[4:]):self.store(S+16+4*i,v,4)
        for i,v in enumerate((0x41F0CCCD,0x3E99999A,0x358637BD)):self.store(0x800AAC70+4*i,v,4)
    def private(self,p):return isinstance(p,int)and S-0x800<=p<S+0x100
    def getbyte(self,p):
        if p in self.mem:return self.mem[p]
        return("initial_private"if self.private(p)else self.epoch,p)
    def buffer(self,p,n):return tuple(self.getbyte(plus(p,i))for i in range(n))
    def load(self,p,n):
        bs=self.buffer(p,n)
        if n==1:return bs[0]if isinstance(bs[0],int)else("zero_extend",bs[0])
        assert n==4
        return concat(bs)
    def store(self,p,v,n):
        for i in range(n):self.mem[plus(p,i)]=byte(v,4-n+i)
    def execute(self,i):
        self.visited.add(i);w=self.words[i]
        op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31
        imm=w&65535;off=imm if imm<32768 else imm-65536
        if w==0:pass
        elif op==0:
            assert w&63==37,hex(w)
            self.r[rd]=bor(self.r[rs],self.r[rt])
        elif op==15:self.r[rt]=imm<<16
        elif op==9:self.r[rt]=plus(self.r[rs],off)
        elif op==12:
            v=self.r[rs];self.r[rt]=v&imm if isinstance(v,int)else("and",v,imm)
        elif op==13:self.r[rt]=bor(self.r[rs],imm)
        elif op in(35,36,49):
            value=self.load(plus(self.r[rs],off),1 if op==36 else 4)
            if op==49:self.f[rt]=value
            else:self.r[rt]=value
        elif op in(40,41,43,57):
            self.store(plus(self.r[rs],off),self.f[rt]if op==57 else self.r[rt],
                       {40:1,41:2,43:4,57:4}[op])
        elif op==17:
            assert rs==4,hex(w)
            self.f[rd]=self.r[rt]
        else:raise AssertionError(("Unsupported instruction",i,hex(w)))
        self.r[0]=0
    def arguments(self,n):return tuple(self.r[4:8]+[self.load(self.r[29]+16+4*i,4)for i in range(n-4)])[:n]
    def call(self,t):
        if t==g.FACTORY:
            a=self.arguments(10)
            desc=self.buffer(a[2],88);src=self.buffer(a[0],100)
            self.calls.append((t,a,desc,src))
            # The real wrapper has no access to the unpassed owner word.
            # Permit even arbitrary passed-source/descriptor mutation here.
            for p,n in((a[2],88),(a[0],100)):
                assert isinstance(p,int)
                for i in range(n):self.mem[p+i]=("factory_mutation",p+i)
            self.epoch="after_factory"
            self.mem={p:v for p,v in self.mem.items()if self.private(p)}
            value=self.object if self.success else 0
        else:
            assert t==g.COPY
            a=self.arguments(3);assert a[2]==4
            bs=self.buffer(a[1],4);self.calls.append((t,a,bs))
            for i,b in enumerate(bs):self.mem[plus(a[0],i)]=b
            value=V("copy_return")
        for i in range(4):self.store(self.r[29]+4*i,V("provider_home"+str(i)),4)
        for reg in(1,2,3,*range(4,16),24,25):self.r[reg]=V("provider_gpr"+str(reg))
        for reg in range(20):self.f[reg]=V("provider_fpr"+str(reg))
        self.r[2]=value
    def run(self):
        i=0
        for _ in range(300):
            self.visited.add(i);w=self.words[i];op=w>>26
            if op==4:
                a,b=self.r[w>>21&31],self.r[w>>16&31]
                assert isinstance(a,int)and isinstance(b,int)or a==self.object or b==self.object,(i,a,b)
                take=a==b
                off=w&65535
                if off&32768:off-=65536
                self.execute(i+1);i=i+1+off if take else i+2
            elif op==3:
                t=(g.ENTRY+4*i+4)&0xF0000000|((w&0x3FFFFFF)<<2)
                self.r[31]=g.ENTRY+4*i+8
                self.execute(i+1);self.call(t);i+=2
            elif op==0 and w&63==8:
                assert self.r[w>>21&31]==self.ra
                self.execute(i+1)
                for r in(*range(16,24),28,29,30,31):assert self.r[r]==self.initial_r[r],r
                assert self.f[20:]==self.initial_f[20:]
                return self
            else:self.execute(i);i+=1
        raise AssertionError("Symbolic instruction limit")

def compare(original,raw):
    visits=[set(),set()]
    for flag in(0,1):
        for success in(0,1):
            a=Machine(original,flag,success).run();b=Machine(raw,flag,success).run()
            assert a.calls==b.calls,(flag,success,"call arguments or all passed bytes")
            assert a.r[2]==b.r[2],(flag,success,"return")
            assert a.r[2]==(a.object if success else 0)
            if success:
                expected=tuple(byte(a.a[0],i)for i in range(4))
                assert a.buffer(plus(a.object,0x170),4)==expected
                assert b.buffer(plus(b.object,0x170),4)==expected
            pa={p:v for p,v in a.mem.items()if not a.private(p)}
            pb={p:v for p,v in b.mem.items()if not b.private(p)}
            assert pa==pb and a.epoch==b.epoch,(flag,success,"public mutation")
            visits[0].update(a.visited);visits[1].update(b.visited)
    assert list(map(len,visits))==[115,115]
    return visits

def main():
    target_packet.prepare()
    original,_,_=g.load()
    elf=(g.O/"baseline/conker/build/conker.us.elf").read_bytes()
    syms={n:row[1]for _,n,row,_ in g.symbol_rows(elf)if n}
    data,refs=g.payload(g.O/"selected-snapshot-owner.o","func_151C8FCC")
    raw=tuple(g.bound_blob(data,refs,syms));compare(original,raw)
    controls={}
    for name,old,new in(
        ("wrong-copy-size",0x24050064,0x24050060),
        ("wrong-owner-home",0xAFA4003C,0xAFA400F8),
        ("wrong-flag",0x3C020100,0x3C020080),
        ("wrong-owner-destination",0x24440170,0x24440174),
        ("frame-only-adjustment",0x27BDFF08,0x27BDFF10),
    ):
        changed=list(raw);assert changed.count(old)==1,(name,hex(old))
        changed[changed.index(old)]=new
        try:compare(original,changed)
        except AssertionError:controls[name]=True
        else:raise AssertionError(("Ineffective symbolic control",name))
    q=dict(paths=4,executions=8,target_words_reached=[115,115],
        all_opaque_32bit_owner_color_leaf_channel_context_values=True,
        arbitrary_initial_private_bytes_preserved_at_copied_addresses=True,
        all_arguments_all88_descriptor_bytes_all100_source_bytes_identical=True,
        arbitrary_equal_contract_factory_buffer_and_public_effects=True,
        owner_snapshot_disjoint_from_passed_factory_buffers=True,
        four_byte_copy_arguments_and_source_bytes_identical=True,
        return_and_callee_saved_registers_equal=True,
        entry_SP_and_return_address_restored=True,
        raw_frame=248,retail_frame=240,raw_words=115,retail_words=115,
        flag_partition="zero versus any nonzero narrowed byte; no other flag use",
        valid_alias_domain="input/output storage outside active private frames and incoming homes",
        excluded_observations="private SP, unpassed registers or instruction PC inside providers; instruction-fault or hardware state",
        effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,
        proof_script_sha256=hashlib.sha256(__import__("pathlib").Path(__file__).read_bytes()).hexdigest())
    (g.O/"replay-symbolic-snapshot-proof.json").write_text(json.dumps(q,indent=2)+"\n")
    print(json.dumps(q),flush=True)
    return q
