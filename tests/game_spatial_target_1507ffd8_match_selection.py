"""Closed spatial-query allocation, private-role split and required F24 preservation."""
from tools.experiments.game_spatial_target_1507ffd8_match import *
from tools import pad_generated_object as pg,pad_c_object as pc
import io
RAW=O/'candidate-v7-owner.o';ORIGINAL=O/'original-v3.o';GUARDS=O/'guards-v15.csv'
PERM=(45,42,43,44,48,49,47,52,50,51,55,58,59,56,57,54,60,61,53,46,62,63)
G={18:20,19:18,20:19,22:23,23:22,15:2}
F={14:16,16:18,18:20,20:22,22:24}
def field(w,shift,v):return (w&~(31<<shift))|(v<<shift)
def imm(w,v):return(w&0xffff0000)|(v&65535)
def reg(w,shift,m):return field(w,shift,m.get(w>>shift&31,w>>shift&31))
def core(w,i):
    op,rs=w>>26,w>>21&31
    if op==0:
        for sh in(21,16,11):w=reg(w,sh,G)
    elif op==17:
        if rs in(0,4):w=reg(w,16,G);w=reg(w,11,F)
        elif rs==16:
            for sh in(16,11,6):w=reg(w,sh,F)
    elif op in(49,57):w=reg(w,21,G);w=reg(w,16,F)
    elif op not in(2,3):
        w=reg(w,21,G);w=reg(w,16,G)
    if i==83:assert w==0x46083280;w=field(w,6,14)
    if i==84:assert w==0x4616503c;w=field(w,11,14)
    return w

def setup(w,i):
    # Every materialized pointer below denotes an existing private object role.
    if i==45:assert w==0x27a20090;return imm(field(w,16,12),0x98)
    if i==46:assert w==0x27b2009c;return imm(field(w,16,20),0x7c)
    if i==53:assert w==0x0240b025;return(9<<26)|(29<<21)|(23<<16)|0xa4
    if i==61:assert w==0x0040a825;return(9<<26)|(29<<21)|(21<<16)|0x98
    if i in(42,43):
        assert w>>16 in(0x3c0c,0x258c);w=reg(w,21,{12:13});return reg(w,16,{12:13})
    if i in(44,48,52):
        assert w>>21&31==12;w=field(w,21,13)
        if i==48:assert w>>16&31==14;w=field(w,16,15)
        return w
    if i in(47,51,55):
        assert w>>21&31==2;w=field(w,21,12)
        if i==51:assert w>>16&31==14;w=field(w,16,15)
        return w
    if i==57:assert w>>16&31==20;return field(w,16,22)
    if i==59:assert w==0x4481b000;return field(w,11,24)
    if i==63:assert w==0x8eaf0000;return field(w,16,2)
    if i in(49,50,54,60,62):
        w=reg(w,21,G);return reg(w,16,G)
    assert i in(56,58);return w

def transfer(a,refs):
    assert len(a)==133 and a[0]==0x27bdff58 and a[132]==0x27bd00a8
    assert a[10]==0xafb0003c and a[11:13]==(0xf7b60030,0xf7b40028)
    assert a[120:123]==(0x8fbf005c,0xd7b40028,0xd7b60030)
    assert set(PERM)==set(range(42,64)) and len(PERM)==22
    slots=[]
    for i in range(133):
        source=PERM[i-42] if 42<=i<64 else i;w=a[source]
        if i==0:w=imm(w,-176)
        elif 1<=i<=10:
            if w>>26==43 and w>>21&31==29:w=imm(w,(w&65535)+8)
        elif 42<=i<64:w=setup(w,source)
        elif 64<=i<120:w=core(w,source)
        elif i>=120:
            if w>>26==35 and w>>21&31==29:w=imm(w,(w&65535)+8)
            if i==132:w=imm(w,176)
        slots.append((w,source))
    positions={};seq=[]
    for i,(w,src) in enumerate(slots):
        positions[src]=len(seq);seq.append((w,src,i))
        if i==10:seq.append(((61<<26)|(29<<21)|(24<<16)|0x38,None,i))
        if i==122:seq.append(((53<<26)|(29<<21)|(24<<16)|0x38,None,i))
    out=[];rr={};replacements={};insertions={}
    for pos,(w,source,slot) in enumerate(seq):
        if source is not None:
            op,rs=a[source]>>26,a[source]>>21&31
            branch=op in(1,4,5,6,7,20,21,22,23) or op==17 and rs==8
            if branch:
                delta=((a[source]&65535)^32768)-32768;target=source+1+delta
                if source==26:assert op==5 and target==42;target=41
                assert target in positions;w=imm(w,positions[target]-pos-1)
            if source*4 in refs:rr[pos*4]=list(refs[source*4])
            replacements[slot]=(w,list(refs.get(source*4,[])))
        else:insertions[slot]=w
        out.append(w)
    assert len(out)==135 and len(positions)==133 and set(insertions)=={10,122}
    return tuple(out),rr,replacements,insertions

def assemble(text,label):
    asm=O/(label+'.s');obj=O/(label+'.o');assert not asm.exists() and not obj.exists();asm.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-march=vr4300','-mabi=32','-I',str(C/'include'),'-o',str(obj),str(asm)],capture_output=True,text=True);assert q.returncode==0,q.stderr;return obj

def emit(raw,guards):return pg.emit_padded_assembly(raw,B/'conker/asm/AC030.s',word_patches_path=guards,filename=OWNER)
def spec(rows):return ';'.join(k+':'+n for k,n in rows) if rows else '-'
def main():
    dest=O/'normalization-v15.json';assert not dest.exists() and not GUARDS.exists()
    data,refs=payload(RAW,FN);truth,tr=payload(ORIGINAL,FN);a=struct.unpack('>133I',data);b=struct.unpack('>135I',truth)
    out,rr,replacements,insertions=transfer(a,refs);assert out==b and rr==tr,[(i,hex(x),hex(y)) for i,(x,y) in enumerate(zip(out,b)) if x!=y]
    assert same_functions(O/'baseline-v2-owner.o',RAW,excluded=(FN,))==15 and normalized_pools(O/'baseline-v2-owner.o')==normalized_pools(RAW)
    head=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(head.decode())));f=io.StringIO(newline='');writer=csv.DictWriter(f,fieldnames=fields,lineterminator='\r\n' if head.endswith(b'\r\n') else '\n');rows=0
    for i,(w,r) in replacements.items():
        if w==a[i] and r==list(refs.get(i*4,[])) and i not in insertions:continue
        writer.writerow(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=hex(a[i]),replacement=hex(w),expected_relocations=spec(refs.get(i*4,[])),replacement_relocations=spec(r),
            note='Normalize spatial query allocation, private roles and shared area gate; preserve newly used F24',insert_after=hex(insertions[i]) if i in insertions else '',insert_after_relocations='-' if i in insertions else '',omit='false'));rows+=1
    (O/'guard-suffix-v15.csv').write_bytes(f.getvalue().encode());GUARDS.write_bytes(head+f.getvalue().encode())
    normalized=assemble(emit(RAW,GUARDS),'normalized-v15')
    original=assemble(pg.emit_padded_assembly(O/'baseline-v2-owner.o',B/'conker/asm/AC030.s',function_objects={FN:ORIGINAL},word_patches_path=B/'conker/retail_word_patches.us.csv',filename=OWNER),'original-substitution-v15')
    assert normalized.read_bytes()==original.read_bytes()
    generic=assemble(pc.emit_padded_assembly(RAW,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=GUARDS),'generic-route-v15');assert payload(generic,FN)==payload(normalized,FN)==payload(ORIGINAL,FN)
    before=B/('conker/build/'+SOURCE+'.o');assert same_functions(before,normalized,excluded=(FN,))==15 and normalized_pools(before)==normalized_pools(normalized)==normalized_pools(generic)
    report=dict(passed=True,raw_words=133,retail_body_words=135,layout_words=138,trailing_alignment_words=3,raw_frame=168,retail_frame=176,guard_rows=rows,
        inserted_original_F24_save_and_restore=2,omissions=0,added_C_dummy_operations=0,all_133_source_words_used_once=True,setup_permutation_words=22,
        GP_allocation_cycles=[[18,20,19],[22,23]],FP_value_allocation=[['node_x',14,16],['node_y',16,18],['node_z',18,20],['range',20,22],['limit',22,24]],
        private_output_role_from_home_minus12_to_home_minus52=True,group_end_and_output_original_CSE_split_by_distinct_roles=True,
        F24_preserved_before_first_call_and_restored_on_all_returns=True,first_nonzero_area_result_rejoins_its_redundant_false_zero_test=True,
        other_raw_and_padded_functions_fixed=15,all_pools_fixed=True,prior_owner_guards=32,prior_guard_prefix_unchanged=True,
        primary_owner_equals_independent_original_substitution=True,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
