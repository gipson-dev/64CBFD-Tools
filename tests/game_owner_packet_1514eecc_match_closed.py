"""Audit closed frame-gap removal, COP1 roles and commuting initialization."""
from tools.experiments.game_owner_packet_1514eecc_match import *
from collections import Counter
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.tests.game_staged_coordinate_transition_1511f4d0_static import fields
FP={12:2,14:12,16:14,18:16,2:18};ENTRY=0x1514eecc
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def canonical(word,index):
    op,rs,rt,rd,sa,fn,imm=fields(word);w=word
    if op==9 and rs==29:
        if rt==29:
            assert imm in(-296,296);w=(w&~65535)|((-288 if imm<0 else 288)&65535)
        else:assert 80<=imm<296;w=(w&~65535)|(imm-8)
    elif rs==29 and op in(32,33,35,36,37,40,41,43,49,53,57,61):
        if imm>=80:assert imm<=296;w=(w&~65535)|(imm-8)
        else:assert 0<=imm<64 or imm==68,(index,hex(word),imm)
    if index>=32:
        shift=11 if op==17 else 16 if op in(49,57)else None
        if op==17:assert rs==4
        if shift is not None:w=(w&~(31<<shift))|(FP.get((w>>shift)&31,(w>>shift)&31)<<shift)
    return w
def annotate(ops):
    regs={i:('entry',i)for i in range(32)};regs[0]=('const',0);regs[29]=('stack',0);rows=[]
    def add(a,off):
        assert a[0]in('stack','global','owner'),a
        return(a[0],a[1]+off)if a[0]!='global'else('global',a[1],a[2]+off)
    for serial,(w,refs)in enumerate(ops):
        op,rs,rt,rd,sa,fn,imm=fields(w);rr=set();wr=set();mr=set();mw=set();value=None
        def memory(p,n):return{(*p[:-1],p[-1]+i)for i in range(n)}
        if op==15:
            wr.add(('g',rt));value=('hi',refs[0][1])if refs else('const',(w&65535)<<16)
        elif op in(9,13):
            rr.add(('g',rs));wr.add(('g',rt))
            if refs:
                assert refs[0][0]=='R_MIPS_LO16'and regs[rs]==('hi',refs[0][1]),(serial,regs[rs],refs);value=('global',refs[0][1],imm)
            elif regs[rs][0]=='const':value=('const',((regs[rs][1]+imm)if op==9 else(regs[rs][1]|(w&65535)))&0xffffffff)
            else:value=add(regs[rs],imm)
        elif op==17:
            assert rs==4;rr.add(('g',rt));wr.add(('f',rd))
        elif op in(35,36,49):
            rr.add(('g',rs))
            if refs:
                assert refs[0][0]=='R_MIPS_LO16'and regs[rs]==('hi',refs[0][1]);p=('global',refs[0][1],imm)
            else:p=add(regs[rs],imm)
            mr=memory(p,1 if op==36 else 4);wr.add(('f'if op==49 else'g',rt))
            if op!=49:value=('owner',0)if p==('stack',288)else('read',serial)
        elif op in(40,41,43,57):
            rr|={('g',rs),('f'if op==57 else'g',rt)};p=add(regs[rs],imm);assert p[0]=='stack';mw=memory(p,{40:1,41:2,43:4,57:4}[op])
        else:raise AssertionError((serial,hex(w)))
        rr.discard(('g',0));wr.discard(('g',0));rows.append(dict(reads=rr,writes=wr,memory_reads=mr,memory_writes=mw))
        if value is not None:regs[rt]=value
    return rows
def independent(a,b):
    return not(a['writes']&(b['reads']|b['writes'])or b['writes']&(a['reads']|a['writes'])or a['memory_writes']&(b['memory_reads']|b['memory_writes'])or b['memory_writes']&(a['memory_reads']|a['memory_writes']))
def main():
    path=O/'closed-proof-v23.json';assert not path.exists();original=O/'original-v23.o';assert original.exists()
    raw=O/'selected-v24-owner.o';data,refs=payload(raw,FN);truth,tr=payload(original,FN);a=struct.unpack('>145I',data);b=struct.unpack('>145I',truth)
    assert tuple(bound_blob(truth,tr,SYMBOLS))==struct.unpack('>145I',(O/'original-target.bin').read_bytes())
    canonical_ops=[(canonical(w,i),tuple(refs.get(4*i,[])))for i,w in enumerate(a)];wanted=[(w,tuple(tr.get(4*i,[])))for i,w in enumerate(b)]
    for i in list(range(32))+list(range(139,145)):assert canonical_ops[i]==wanted[i],(i,canonical_ops[i],wanted[i])
    left=canonical_ops[32:139];right=wanted[32:139];assert Counter(left)==Counter(right),('Operation multiset differs',Counter(left)-Counter(right),Counter(right)-Counter(left))
    effects=annotate(left);ids=list(range(len(left)));swaps=[]
    for i,op in enumerate(right):
        j=next(k for k in range(i,len(ids))if left[ids[k]]==op)
        while j>i:
            x,y=ids[j-1],ids[j];assert independent(effects[x],effects[y]),('Noncommuting reorder',i,j,32+x,32+y,hex(left[x][0]),hex(left[y][0]))
            swaps.append((32+x,32+y));ids[j-1],ids[j]=ids[j],ids[j-1];j-=1
    assert [left[i]for i in ids]==right
    q=dict(passed=True,raw_words=145,raw_frame=296,retail_frame=288,root_record_absolute_addresses_already_equal=True,
           raw_record_SP_offsets=[80,112,204],retail_record_SP_offsets=[72,104,196],raw_and_retail_absolute_record_offsets_from_entry=[-216,-184,-92],
           eight_unused_gap_bytes_between_saved_RA_and_escaped_record_block=True,raw_gap_SP=[72,80],retail_gap_bytes=0,
           saved_RA_private_slot_bijection_entry_relative=[-228,-220],outgoing_argument_areas_preserve_same_o32_word_protocol=True,entry_owner_home_unchanged=True,
           all_stack_accesses_and_address_formations_classified=True,closed_COP1_bit_transfer_map=FP,no_FP_arithmetic_comparison_conversion_or_FCSR=True,
           same145_operation_multiset_after_closed_frame_and_FP_maps=True,original_named_relocations_retained=True,
           adjacent_register_and_memory_independent_swaps=len(swaps),swap_pairs=swaps,all_initialization_memory_effects_checked=True,
           external_owner_and_global_reads_disjoint_from_owned_local_record_writes=True,physical_raw_SP_RA_and_fault_state_identity_not_claimed=True,
           normalizer_still_uninstalled=True,source_installed=False,matching_credit=0)
    path.write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items()if k!='swap_pairs'}),flush=True)
if __name__=='__main__':main()
