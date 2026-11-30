from tools.experiments import game_record_actor_spawn_150130b4_packet as target_packet
"""Derive a bounded allocation/schedule normalization from the proven complete C.

Each output instruction must consume exactly one same-opcode/immediate/relocation
input instruction, with allocation fields changed. Only CFG-preserving branch
displacements, the proved equivalent local-index base and one stall NOP differ.
The independent symbolic proof separately checks the reordered effects.
"""
import collections,csv,io,json,shutil,struct
from tools.experiments import game_record_actor_spawn_150130b4_compile as m
from tools.experiments.game_record_actor_spawn_150130b4_inventory import blocks,signature,transformed
O=m.O;B=m.B;FN=m.FN

def regmask(w):
    op=w>>26
    if op==0:return(31<<21)|(31<<16)|(31<<11)
    if op==17:return((31<<16)|(31<<11)|(31<<6))if(w>>21&31)in(16,20)else((31<<16)|(31<<11))
    if op in(2,3):return 0
    if op==1:return(31<<21)|65535
    if op in(4,5,6,7,20,21,22,23):return(31<<21)|(31<<16)|65535
    return(31<<21)|(31<<16)

def main():
    target_packet.prepare()
    identity=json.loads((O/'normalization-shape.json').read_bytes());assert identity['canonical_source_SHA256']==m.sha(O/'canonical.c')and identity['canonical_raw_SHA256']==m.sha(O/'canonical-owner.o')
    proof=json.loads((O/'lower_exact-symbolic.json').read_bytes());assert proof['symbolic_paths']==320 and proof['memory_access_multisets_equal_per_epoch']and proof['floating_operation_multiset_and_last_operation_equal_per_epoch']
    controls=json.loads((O/'symbolic-controls.json').read_bytes());assert len(controls)==8 and all(r['rejected']for r in controls)
    raw,refs=m.payload(O/'canonical-owner.o',FN);original,original_refs=m.payload(O/'normalization-original.o',FN)
    assert m.payload(O/'lower_exact-owner.o',FN)==(raw,refs)
    w,rr,address=transformed(raw,refs);truth=list(struct.unpack('>406I',original));source=list(struct.unpack('>405I',raw))
    pools=m.normalized_pools(O/'canonical-owner.o')['.rodata'];newtargets=[v//4 for off,name,v in pools[1]];oldtargets=[v+1 for v in newtargets]
    aa,ag,ai=blocks(w,rr,newtargets);ba,bg,bi=blocks(truth,original_refs,oldtargets);assert ag==bg and len(ai)==len(bi)==40
    # The only cross-block moves are pure setup within the same helper epoch:
    # model-address HI16, lifetime300 and SET's zero argument. They cross only
    # unsigned-byte conversion fallbacks; no memory access or floating op moves.
    for i in set(range(40))-set(range(2,8)):assert ai[i]==bi[i],i
    x=sum((ai[i]for i in range(2,8)),collections.Counter());y=sum((bi[i]for i in range(2,8)),collections.Counter())
    assert not(x-y)and y-x==collections.Counter({('nop',):1})
    regions=[(aa[i],aa[i+1]if i+1<40 else 405,ba[i],ba[i+1]if i+1<40 else 406)for i in range(40)if i not in range(3,8)]
    regions=[(a,aa[8],b,ba[8])if a==aa[2]else(a,z,b,t)for a,z,b,t in regions]
    emitted=[];provenance=[];used=set()
    for a,z,b,t in regions:
        available=set(range(a,z))
        for out in range(b,t):
            if out==65:
                assert truth[out]==0;emitted.append(0);provenance.append(dict(output=out,input=None,kind='stall NOP'));continue
            hits=[i for i in available if signature(w[i],rr.get(i*4,()))==signature(truth[out],original_refs.get(out*4,()))]
            assert hits,('unmatched instruction',out,hex(truth[out]))
            nominal=out if out<65 else out-1
            i=min(hits,key=lambda i:(i!=nominal,w[i]!=truth[out],abs(i-nominal),i));available.remove(i);used.add(i)
            mask=regmask(w[i]);value=(w[i]&~mask)|(truth[out]&mask)
            assert value==truth[out],('non-allocation change',i,out,hex(w[i]),hex(truth[out]))
            assert signature(w[i],rr.get(i*4,()))==signature(value,original_refs.get(out*4,()))
            emitted.append(value);provenance.append(dict(output=out,input=i,kind='allocation and CFG-preserving schedule'))
        assert not available,available
    assert used==set(range(405))and len(emitted)==406
    assert struct.pack('>406I',*emitted)==original
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));textrefs=lambda rr:';'.join(k+':'+n for k,n in rr)if rr else'-';rows=[]
    for i,v in enumerate(source):
        out=i if i<65 else i+1;insert=i==64
        if v==emitted[out]and refs.get(i*4,[])==original_refs.get(out*4,[])and not insert:continue
        row={n:''for n in fields};row.update(filename='game_40490',function=FN,offset=hex(i*4),expected=hex(v),replacement=hex(emitted[out]),expected_relocations=textrefs(refs.get(i*4)),replacement_relocations=textrefs(original_refs.get(out*4)),note='Normalize proven descriptor callback allocation and independent schedule with equivalent local code indexing',omit='false')
        if insert:row.update(insert_after='0x00000000',insert_after_relocations='-')
        rows.append(row)
    s=io.StringIO(newline='');csv.DictWriter(s,fields,lineterminator='\r\n').writerows(rows);dst=O/'replay-derived-proposed-word-patches.csv';dst.write_bytes(old+s.getvalue().encode())
    assert m.sha(O/'canonical.c')==m.sha(O/'qualified-source.c') and m.sha(O/'canonical-owner.o')==m.sha(O/'qualified-owner.o')
    (O/'replay-derived-normalized-function.o.bin').write_bytes(original)
    (O/'replay-derived-normalization-provenance.json').write_text(json.dumps(dict(instructions=provenance,CFG=ag,raw_block_starts=aa,original_block_starts=ba,equivalent_address_index=address),indent=2)+'\n')
    q=dict(raw_C_words=405,retail_words=406,retail_slot_words=406,alignment_words=0,frame=400,raw_same_index_direct_words=84,mapped_unchanged_words=sum(source[i]==emitted[i if i<65 else i+1]and refs.get(i*4,[])==original_refs.get((i if i<65 else i+1)*4,[])for i in range(405)),guards=len(rows),relocation_guards=sum(r['expected_relocations']!='-'or r['replacement_relocations']!='-'for r in rows),insertions=1,omissions=0,complete_C_instruction_inventory_consumed_once=True,CFG_blocks=40,CFG_preserved=True,all_nonallocation_fields_derived_from_C_except_proven_local_index_equation_and_branch_displacements=True,symbolic_paths=320,effective_symbolic_controls=8,source_SHA256=m.sha(O/'qualified-source.c'),raw_SHA256=m.sha(O/'qualified-owner.o'),source_installed=target_packet.installed(),matching_credit=0)
    (O/'replay-derived-normalization.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
