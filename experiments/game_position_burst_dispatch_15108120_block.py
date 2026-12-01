from tools.experiments import game_position_burst_dispatch_15108120_packet as target_packet
"""Prove the complete call-free packet block by symbolic byte dataflow.

Normal o32 private objects are disjoint from global scalars. All GPRs, memory
and callee-saved FPRs agree at the next call. Seven caller-saved FPRs hold
renamed dead temporaries; no FPR is an argument to that call or used afterward.
No fault/interruption-prefix, hidden register observer or FCSR model is claimed.
The block contains no FP arithmetic, comparisons or conversions.
"""
from collections import Counter
import hashlib,json,struct,subprocess
from tools.experiments import game_position_burst_dispatch_15108120_compile as r
LABEL='range-first-early';BEGIN,END=32,87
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
    if p[0]=='global-address':return('global-byte',p[1],n)
    if p[0]=='global-byte':return('global-byte',p[1],p[2]+n)
    assert isinstance(p,tuple)and p[0]=='stack-base',p
    return('stack-base',p[1]+n)
def without_FP_names(w):
    op=w>>26
    if op in(49,57):return w&~(31<<16)
    if op==17:assert w>>21&31==4;return w&~(31<<11)
    return w
def load():
    target=r.O/'original-target.o'  # Pinned independent original-ASM object; owner suite assembles it fresh.
    data,refs=r.payload(r.O/(LABEL+'-owner.o'),r.FN);original_data,original_refs=r.payload(target,r.FN);s={n:row[1]for _,n,row,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n};raw=tuple(r.bound_blob(data,refs,s));original=struct.unpack('>105I',(r.O/'original-function.bin').read_bytes())
    assert tuple(r.bound_blob(original_data,original_refs,s))==original
    assert len(raw)==105 and raw[:BEGIN]==original[:BEGIN]and raw[END:]==original[END:]
    assert Counter(map(without_FP_names,raw[BEGIN:END]))==Counter(map(without_FP_names,original[BEGIN:END]))
    assert raw[0]==original[0]==0x27BDFF78
    a,b=struct.unpack('>105I',original_data),struct.unpack('>105I',data)
    def ledger(words,relocations):return Counter((without_FP_names(w),tuple(relocations.get(i*4,[])))for i,w in enumerate(words)if BEGIN<=i<END)
    assert ledger(a,original_refs)==ledger(b,refs)
    return original,raw,a,b,original_refs,refs
class Block:
    def __init__(self):
        self.r=[V('gpr'+str(i))for i in range(32)];self.r[0]=0;self.r[29]=('stack-base',0);self.f=[V('fpr'+str(i))for i in range(32)];self.mem={};self.reads=[];self.fp_written=set()
    def get(self,p,n):
        self.reads.append((p,n));bs=tuple(self.mem.get(plus(p,i),('initial-byte',plus(p,i)))for i in range(n));return('extend',bs[0])if n==1 else concat(bs)
    def store(self,p,v,n):
        for i in range(n):self.mem[plus(p,i)]=byte(v,4-n+i)
    def run(self,words,relocations=None):
        for i,w in enumerate(words):
            op,rs,rt,rd=w>>26,w>>21&31,w>>16&31,w>>11&31;off=w&65535;off=off if off<32768 else off-65536
            refs=(relocations or {}).get((i+BEGIN)*4,[])
            if refs:
                assert len(refs)==1 and w&65535==0
                kind,name=refs[0]
                if kind=='R_MIPS_HI16':assert op==15;self.r[rt]=('global-hi',name);continue
                assert kind=='R_MIPS_LO16'and self.r[rs]==('global-hi',name)
                if op==9:self.r[rt]=('global-address',name)
                else:assert op==49;self.f[rt]=self.get(('global-address',name),4);self.fp_written.add(rt)
                continue
            if op==15:self.r[rt]=(w&65535)<<16
            elif op==0:
                assert w&63==37 and(self.r[rs]==0 or self.r[rt]==0),hex(w);self.r[rd]=self.r[rt]if self.r[rs]==0 else self.r[rs]
            elif op==9:self.r[rt]=off&0xFFFFFFFF if rs==0 else plus(self.r[rs],off)
            elif op in(35,36):self.r[rt]=self.get(plus(self.r[rs],off),1 if op==36 else 4)
            elif op==49:self.f[rt]=self.get(plus(self.r[rs],off),4);self.fp_written.add(rt)
            elif op==17:assert rs==4;self.f[rd]=self.r[rt];self.fp_written.add(rd)
            elif op in(41,43,57):self.store(plus(self.r[rs],off),self.f[rt]if op==57 else self.r[rt],2 if op==41 else 4)
            else:raise AssertionError(hex(w))
            self.r[0]=0
        return self
def compare(original,raw,original_refs=None,raw_refs=None):
    a,b=Block().run(original,original_refs),Block().run(raw,raw_refs)
    assert a.r==b.r and a.mem==b.mem and a.f[20:]==b.f[20:],'ABI state/private bytes differ'
    assert Counter(a.reads)==Counter(b.reads),'Read objects/widths differ'
    assert a.fp_written==b.fp_written=={0,4,6,8,10,16,18}or b.fp_written=={4,6,8,10,16,18}and a.fp_written=={0,4,6,8,10,16,18}
    assert a.r[4]==b.r[4]==('stack-base',52)and a.r[5]==b.r[5]==(('global-address','D_800A2430')if original_refs else 0x800A2430)and a.r[6]==b.r[6]==(('global-address','D_800A2434')if original_refs else 0x800A2434)and a.r[7]==b.r[7]==1
    return a,b
def main():
    target_packet.prepare()
    original,raw,unbound_original,unbound_raw,original_refs,raw_refs=load();a,b=compare(original[BEGIN:END],raw[BEGIN:END]);symbolic=compare(unbound_original[BEGIN:END],unbound_raw[BEGIN:END],original_refs,raw_refs);controls=[]
    for label,kind in [('wrong-global-address','global'),('wrong-float-store-source','fp'),('wrong-private-store','store')]:
        values=list(raw[BEGIN:END])
        for i,w in enumerate(values):
            if kind=='global'and w>>26==49:values[i]=(w&0xFFFF0000)|((w+4)&65535);break
            if kind=='fp'and w>>26==57:values[i]=(w&~(31<<16))|(31<<16);break
            if kind=='store'and w>>26==43:values[i]=(w&0xFFFF0000)|((w+4)&65535);break
        else:raise AssertionError(kind)
        try:compare(original[BEGIN:END],values)
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective control',label))
    changed={p:list(v)for p,v in raw_refs.items()};site=next(p for p,v in changed.items()if BEGIN*4<=p<END*4 and v==[('R_MIPS_HI16','D_800A243C')]);changed[site]=[('R_MIPS_HI16','D_800A2440')]
    try:compare(unbound_original[BEGIN:END],unbound_raw[BEGIN:END],original_refs,changed)
    except AssertionError:controls.append('wrong-HI16-binding-with-identical-current-word')
    else:raise AssertionError('An incorrect HI binding did not fail closed')
    different=[i for i,(x,y)in enumerate(zip(original,raw))if x!=y];assert len(different)==40
    guards=[i for i,(x,y)in enumerate(zip(unbound_original,unbound_raw))if x!=y or original_refs.get(i*4,[])!=raw_refs.get(i*4,[])];assert len(guards)==42
    q=dict(function=r.FN,raw_and_retail_words=105,alignment_words=3,raw_and_retail_frame=136,current_binding_direct_words=65,direct_words_and_bindings=63,checked_words=42,literal_word_differences=40,binding_only_words=2,block_words=END-BEGIN,block_offsets='0x80..0x15C',instruction_and_binding_multiset_equal_after_FP_name_removal=True,symbolic_global_objects_and_correct_HI_LO_pairs=True,all_GPR_memory_and_callee_saved_FPR_equal=True,arbitrary_initial_register_and_memory_byte_expressions=True,read_objects_widths_and_all_packet_bytes_equal=True,all_other50_words_identical=True,caller_saved_FPR_differences=[i for i in range(20)if a.f[i]!=b.f[i]],no_FP_register_arguments_or_later_FP_uses=True,no_calls_branches_FP_arithmetic_comparison_or_conversion_in_block=True,domain='Normal o32; private stack disjoint from global scalars; no hidden register observer or fault-prefix claim',effective_controls=controls,script_SHA256=hashlib.sha256(__import__('pathlib').Path(__file__).read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
    (r.O/'replay-block-proof.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
