"""Qualify both complete padders with 88 proved record-mode guards."""
from tools.experiments.game_record_mode_registry_1511f990_match import *
import csv,io
from tools.tests.game_record_mode_registry_1511f990_normalize import normalize,original
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools

def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o');assert not src.exists() and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def emit(obj,kind,rules,**kw):
    args=dict(filename=OWNER,word_patches_path=rules,**kw)
    return (pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**args) if kind=='generic'
            else pg.emit_padded_assembly(obj,B/'conker/asm/14CE30.s',**args))

def usage(words):
    from tools.tests.game_record_mode_registry_1511f990_static import rw
    gs=set();fs=set()
    for w in words:
        reads,writes=rw(w);gs.update(reads|writes)
        op,fmt,ft,src,dest,fn=w>>26,(w>>21)&31,(w>>16)&31,(w>>11)&31,(w>>6)&31,w&63
        if op in(49,57):fs.add(ft)
        elif op in(53,61):fs.update((ft,ft+1))
        elif op==17:
            if fmt in(0,4):fs.add(src)
            elif fmt in(2,6,8):pass
            elif fmt in(16,17,20):
                fs.add(src)
                if fmt==17:fs.add(src+1)
                if fn in(0,1,2,3)or fn>=48:
                    fs.add(ft)
                    if fmt==17:fs.add(ft+1)
                if fn<48:
                    fs.add(dest)
                    # IDO conservatively reserves the paired odd destination
                    # for CVT.S.W even though this instruction writes one FPR.
                    if fmt==20 and fn==32:fs.add(dest+1)
                    if fn==33 or fmt==17 and fn not in(32,36,37):fs.add(dest+1)
            else:raise AssertionError(('Unknown target FPR usage',hex(w)))
    return sum(1<<j for j in gs if j),sum(1<<j for j in fs)

def check_pools(before,after,padded=False):
    old,new=alloc_pools(before),alloc_pools(after)
    assert set(old)==set(new) and all(old[n]==new[n] for n in old if n!='.reginfo')
    a,b=struct.unpack('>6I',old['.reginfo'][4]),struct.unpack('>6I',new['.reginfo'][4])
    gm,fm=usage(struct.unpack('>162I',payload(after,FN)[0]))
    if padded:
        assert a==b==(0,0,0,0,0,0),'The existing padded metadata changed'
        expected=a
    else:expected=(a[0]|gm,a[1],a[2]|fm,*a[3:])
    def check(v):assert v==expected,('Unexplained register metadata',v,a,gm,fm)
    check(b);controls=[]
    for label,i,mask in (('F30-bit-corruption',2,1<<30),('F1-bit-corruption',2,1<<1),('changed-GP-metadata',5,1)):
        v=list(b);v[i]^=mask
        try:check(tuple(v))
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective metadata control',label))
    return dict(before=list(map(hex,a)),candidate=list(map(hex,b)),decoded_GPR_mask=hex(gm),decoded_FPR_mask=hex(fm),
                added_FPR_bits=[i for i in range(32) if (b[2]&~a[2])>>i&1],all_other_pools_and_metadata_fields_fixed=True,padded_fixed_zero_metadata=padded,effective_controls=controls)

def main():
    proof=json.loads((O/'proof-controls-v63.json').read_bytes());assert len(proof['effective_controls'])==11
    before,selected=O/'before-owner.o',O/'selected-owner-v70.o';names=parse_object(before)[1]
    assert len(names)==2 and set(names)==set(parse_object(selected)[1])
    assert all(payload(before,n)==payload(selected,n) for n in names if n!=FN)
    metadata={'raw':check_pools(before,selected)}
    b,r=payload(selected,FN);normal,nrefs=normalize(b,r);assert (normal,nrefs)==payload(original(),FN)
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames
    assert not any(row['function']==FN for row in reader)
    spec=lambda rs:';'.join(a+':'+b for a,b in rs) if rs else '-'
    rows=[]
    for i,(a,z) in enumerate(zip(struct.unpack('>162I',b),struct.unpack('>162I',normal))):
        if a==z and r.get(4*i,[])==nrefs.get(4*i,[]):continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{z:08X}',
            expected_relocations=spec(r.get(4*i,[])),replacement_relocations=spec(nrefs.get(4*i,[])),
            note='Normalize proved record-mode loop, bounded byte masks, address scheduling and closed GPR lifetimes',omit='false');rows.append(row)
    assert len(rows)==json.loads((O/'normalization-recipe-v70.json').read_bytes())['guards'] and not any(row['insert_after'] for row in rows)
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items)
        path=O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    rules=ledger('selected-guards-v73.csv',rows)
    (O/'new-guard-rows-v73.json').write_text(json.dumps(rows,indent=2)+'\n')
    for kind in ('generic','generated'):
        a=assemble(emit(before,kind,B/'conker/retail_word_patches.us.csv'),'before-v73-'+kind)
        z=assemble(emit(selected,kind,rules),'selected-v73-'+kind)
        ref=assemble(emit(before,kind,B/'conker/retail_word_patches.us.csv',function_objects={FN:original()}),'original-v73-substitution-'+kind)
        assert z.read_bytes()==ref.read_bytes()
        assert all(payload(a,n)==payload(z,n) for n in names if n!=FN)
        metadata[kind]=check_pools(a,z,padded=True)
        if kind=='generated':assert a.read_bytes()==(B/'conker/build/src/game/generated_14CE30.c.o').read_bytes()
    controls=[]
    for label,field,value in (('word','expected','0x00000000'),('binding','expected_relocations','R_MIPS_HI16:D_800BE9C0')):
        bad=[dict(row) for row in rows];bad[0][field]=value;ledger_path=ledger('negative-v73-'+label+'.csv',bad)
        for kind in ('generic','generated'):
            try:emit(selected,kind,ledger_path)
            except ValueError as ex:assert 'stale' in str(ex);controls.append([label,kind])
            else:raise AssertionError(('Stale expected guard accepted',label,kind))
    row=dict(function=FN,raw_words=162,retail_words=162,raw_frame=0,frame=0,direct_words=len([i for i,(a,b) in enumerate(zip(struct.unpack('>162I',b),struct.unpack('>162I',normal))) if a==b and r.get(4*i,[])==nrefs.get(4*i,[])]),guards=len(rows),
             target_insertions=0,target_slot_omissions=0,old_guard_prefix_bytes=len(old),
             raw_and_padded_register_metadata_instruction_qualified=metadata,
             all_other_raw_and_padded_allocatable_pools_fixed=True,
             whole_raw_and_padded_neighbors_fixed=1,existing_GLOBAL_ASM_references_fixed=0,
             both_complete_padders_equal_independent_original_substitution=True,stale_guard_controls=controls,
             source_sha256=sha(O/'selected-source-v70.c'),padded_owner_sha256=sha(O/'selected-v73-generated.o'),
             guards_sha256=sha(rules),source_installed=False,matching_credit=0)
    (O/'objects-qualification-v73.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
