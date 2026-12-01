from tools.experiments import game_tagged_resource_constructor_15011d60_packet as target_packet
"""Prove the only differing basic block equal for arbitrary initial CPU/memory.

The other 94 instructions are byte-identical. This block contains no calls,
branches or FP arithmetic. The mapped global count word must be disjoint from
the active stack frame. Fault/interruption prefixes are not claimed.
"""
from collections import Counter
import hashlib,json,struct
from tools.experiments import game_tagged_resource_constructor_15011d60_compile as r
LABEL='interleaved'
V=lambda n:('value',n)
def byte(v,i):
    if isinstance(v,int):return v>>(24-8*i)&255
    if v[0]=='concat':return v[1][i]
    if v[0]=='extend':return v[1]if i==3 else 0
    return('byte',v,i)
def concat(bs):
    bs=tuple(bs)
    if all(isinstance(x,int)for x in bs):return int.from_bytes(bytes(bs),'big')
    if all(isinstance(x,tuple)and x[0]=='byte'for x in bs):
        value=bs[0][1]
        if bs==tuple(('byte',value,i)for i in range(4)):return value
    return('concat',bs)
def plus(p,n):
    if isinstance(p,int):return(p+n)&0xFFFFFFFF
    assert isinstance(p,tuple)and p[0]=='stack-base',p
    return('stack-base',p[1]+n)
def load():
    blob,refs=r.payload(r.O/(LABEL+'-owner.o'),r.FN)
    symbols={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
    raw=tuple(r.bound_blob(blob,refs,symbols));original=struct.unpack('>109I',(r.O/'original-function.bin').read_bytes())
    assert len(raw)==109 and raw[:45]==original[:45]and raw[60:]==original[60:]
    assert Counter(raw[45:60])==Counter(original[45:60])
    return original,raw
class Block:
    def __init__(self):
        self.r=[V('gpr'+str(i))for i in range(32)];self.r[0]=0;self.r[29]=('stack-base',0)
        self.f=[V('fpr'+str(i))for i in range(32)];self.mem={};self.trace=[]
    def get(self,p,n):
        bs=tuple(self.mem.get(plus(p,i),('initial-byte',plus(p,i)))for i in range(n))
        return ('extend',bs[0])if n==1 else concat(bs)
    def store(self,p,v,n):
        for i in range(n):self.mem[plus(p,i)]=byte(v,4-n+i)
    def run(self,words):
        for w in words:
            op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31;off=w&65535;off=off if off<32768 else off-65536
            if op==15:self.r[rt]=(w&65535)<<16
            elif op==0:
                assert w&63==37 and(self.r[rs]==0 or self.r[rt]==0),hex(w)
                self.r[rd]=self.r[rt]if self.r[rs]==0 else self.r[rs]
            elif op==9:
                if rs==0:self.r[rt]=off&0xFFFFFFFF
                else:self.r[rt]=plus(self.r[rs],off)
            elif op in(35,36):
                self.r[rt]=self.get(plus(self.r[rs],off),1 if op==36 else 4)
            elif op in(40,41,43,57):
                self.store(plus(self.r[rs],off),self.f[rt]if op==57 else self.r[rt],{40:1,41:2,43:4,57:4}[op])
            else:raise AssertionError(hex(w))
            self.r[0]=0
        return self
def compare(a,b):
    a=Block().run(a);b=Block().run(b)
    assert(a.r,a.f,a.mem)==(b.r,b.f,b.mem),'Full block state/bytes differ'
def main():
    target_packet.prepare()
    original,raw=load();compare(original[45:60],raw[45:60]);controls=[]
    for name,old,new in[('wrong-query-offset',0x27A7004C,0x27A70050),('wrong-global-address',0x8CA53094,0x8CA53098),('wrong-private-store',0xE7A000B8,0xE7A000BC)]:
        words=list(raw[45:60]);assert words.count(old)==1;words[words.index(old)]=new
        try:compare(original[45:60],words)
        except AssertionError:controls.append(name)
        else:raise AssertionError(('Ineffective control',name))
    q=dict(function=r.FN,raw_body_words=109,retail_body_words=109,alignment_words=3,raw_and_retail_frame=216,differing_words=14,block_words=15,block_offsets='0xB4..0xF0',instruction_multiset_equal=True,arbitrary_initial_GPR_FPR_and_memory_bytes=True,all_GPR_FPR_and_written_memory_equal_after_block=True,all94_other_words_identical=True,no_calls_branches_or_FP_arithmetic_in_block=True,domain='Mapped disjoint stack and global count; normal o32; no fault/interruption-prefix claim',effective_controls=controls,source_installed=target_packet.installed(),matching_credit=0,script_SHA256=hashlib.sha256(__import__('pathlib').Path(__file__).read_bytes()).hexdigest())
    (r.O/'replay-schedule-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
    return q
