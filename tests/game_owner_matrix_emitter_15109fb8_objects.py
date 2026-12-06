"""Qualify both complete padders with exactly eight derived expected-word guards."""
from tools.experiments.game_owner_matrix_emitter_15109fb8_match import *
import csv,io
from tools.tests.game_owner_matrix_emitter_15109fb8_normalize import normalize,original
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
            else pg.emit_padded_assembly(obj,B/'conker/asm/1368C0.s',**args))

def usage(words):
    g=set();f=set()
    for w in words:
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if not w:continue
        if op==0:
            if fn==0:g.update((rt,rd))
            elif fn==8:g.add(rs)
            elif fn==9:g.update((rs,rd))
            else:assert fn in (33,35,37);g.update((rs,rt,rd))
        elif op in (4,5,9,12,13,20,21,32,35,36,40,41,43):g.update((rs,rt))
        elif op==15:g.add(rt)
        elif op==3:g.add(31)
        elif op in (49,57):g.add(rs);f.add(rt)
        elif op in (53,61):g.add(rs);f.update((rt,rt+1))
        elif op==17:
            if rs in (0,4):g.add(rt);f.add(rd)
            elif rs==16:
                assert fn in (0,1,2,60);f.update((rd,rt))
                if fn!=60:f.add(fd)
            else:assert rs==8
        else:raise AssertionError(('Unsupported metadata instruction',hex(w)))
    return sum(1<<j for j in g if j),sum(1<<j for j in f)

def check_pools(before,after,padded=False):
    old,new=alloc_pools(before),alloc_pools(after)
    assert set(old)==set(new) and all(old[n]==new[n] for n in old if n!='.reginfo')
    a,b=struct.unpack('>6I',old['.reginfo'][4]),struct.unpack('>6I',new['.reginfo'][4])
    gm,fm=usage(struct.unpack('>227I',payload(after,FN)[0]))
    if padded:
        assert a==b==(0,0,0,0,0,0),'The existing padded metadata changed'
        expected=a
    else:expected=(a[0]|gm,a[1],a[2]|fm,*a[3:])
    def check(v):assert v==expected,('Unexplained register metadata',v,a,gm,fm)
    check(b);controls=[]
    for label,i,mask in (('F22-bit-corruption',2,1<<22),('unexplained-F30',2,1<<30),('changed-GP-metadata',5,1)):
        v=list(b);v[i]^=mask
        try:check(tuple(v))
        except AssertionError:controls.append(label)
        else:raise AssertionError(('Ineffective metadata control',label))
    return dict(before=list(map(hex,a)),candidate=list(map(hex,b)),decoded_GPR_mask=hex(gm),decoded_FPR_mask=hex(fm),
                added_FPR_bits=[i for i in range(32) if (b[2]&~a[2])>>i&1],all_other_pools_and_metadata_fields_fixed=True,padded_fixed_zero_metadata=padded,effective_controls=controls)

def main():
    proof=json.loads((O/'closed-proof-v11.json').read_bytes());assert len(proof['effective_controls'])==8
    before,selected=O/'before-owner.o',O/'selected-owner-v11.o';names=parse_object(before)[1]
    assert len(names)==10 and set(names)==set(parse_object(selected)[1])
    assert all(payload(before,n)==payload(selected,n) for n in names if n!=FN)
    metadata={'raw':check_pools(before,selected)}
    b,r=payload(selected,FN);normal,nrefs,prov=normalize(b,r);assert (normal,nrefs)==payload(original(),FN)
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames
    assert not any(row['function']==FN for row in reader)
    spec=lambda rs:';'.join(a+':'+b for a,b in rs) if rs else '-'
    rows=[]
    for i,(a,z) in enumerate(zip(struct.unpack('>227I',b),struct.unpack('>227I',normal))):
        if a==z and r.get(4*i,[])==nrefs.get(4*i,[]):continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{z:08X}',
            expected_relocations=spec(r.get(4*i,[])),replacement_relocations=spec(nrefs.get(4*i,[])),
            note='Normalize proved weight-address fusion and conditional loop delay-slot copy',omit='false');rows.append(row)
    assert len(rows)==8 and not any(row['insert_after'] for row in rows)
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items)
        path=O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    rules=ledger('selected-guards-v13.csv',rows)
    (O/'new-guard-rows-v13.json').write_text(json.dumps(rows,indent=2)+'\n')
    for kind in ('generic','generated'):
        a=assemble(emit(before,kind,B/'conker/retail_word_patches.us.csv'),'before-v13-'+kind)
        z=assemble(emit(selected,kind,rules),'selected-v13-'+kind)
        ref=assemble(emit(before,kind,B/'conker/retail_word_patches.us.csv',function_objects={FN:original()}),'original-v13-substitution-'+kind)
        assert z.read_bytes()==ref.read_bytes()
        assert all(payload(a,n)==payload(z,n) for n in names if n!=FN)
        metadata[kind]=check_pools(a,z,padded=True)
        if kind=='generated':assert a.read_bytes()==(B/'conker/build/src/game/generated_1368C0.c.o').read_bytes()
    controls=[]
    for label,field,value in (('word','expected','0x00000000'),('binding','expected_relocations','R_MIPS_HI16:D_800A2568')):
        bad=[dict(row) for row in rows];bad[0][field]=value;ledger_path=ledger('negative-v13-'+label+'.csv',bad)
        for kind in ('generic','generated'):
            try:emit(selected,kind,ledger_path)
            except ValueError as ex:assert 'stale' in str(ex);controls.append([label,kind])
            else:raise AssertionError(('Stale expected guard accepted',label,kind))
    row=dict(function=FN,raw_words=227,retail_words=227,frame=272,direct_words=219,guards=8,
             target_insertions=0,target_slot_omissions=0,old_guard_prefix_bytes=len(old),
             raw_and_padded_register_metadata_instruction_qualified=metadata,
             all_other_raw_and_padded_allocatable_pools_fixed=True,
             whole_raw_and_padded_neighbors_fixed=9,shared_constructor_machine_body_and_bindings_fixed=True,
             both_complete_padders_equal_independent_original_substitution=True,stale_guard_controls=controls,
             source_sha256=sha(O/'selected-source-v11.c'),padded_owner_sha256=sha(O/'selected-v13-generated.o'),
             guards_sha256=sha(rules),source_installed=False,matching_credit=0)
    (O/'objects-qualification-v13.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
