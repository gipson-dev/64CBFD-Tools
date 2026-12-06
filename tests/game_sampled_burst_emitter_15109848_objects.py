"""Qualify complete owners, both padders, register metadata and 94 guarded role/schedule words."""
from tools.experiments.game_sampled_burst_emitter_15109848_match import *
import csv,io
from tools.tests.game_sampled_burst_emitter_15109848_normalize import normalize,original
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools

def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def emit(obj,kind,rules,**kw):
    args=dict(filename=OWNER,word_patches_path=rules,**kw)
    return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',**args)if kind=='generic'else pg.emit_padded_assembly(obj,B/'conker/asm/1368C0.s',**args)

def usage(words):
    g=set();f=set()
    for w in words:
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        if not w:continue
        if op==0:
            if fn==0:g.update((rt,rd))
            elif fn==8:g.add(rs)
            elif fn==9:g.update((rs,rd))
            else:assert fn in(33,35,37);g.update((rs,rt,rd))
        elif op in(4,5,9,12,13,20,21,32,35,36,40,41,43):g.update((rs,rt))
        elif op==15:g.add(rt)
        elif op==3:g.add(31)
        elif op in(49,57):g.add(rs);f.add(rt)
        elif op in(53,61):g.add(rs);f.update((rt,rt+1))
        elif op==17:
            if rs==4:g.add(rt);f.add(rd)
            elif rs==16:
                assert fn in(0,1,2,60);f.update((rd,rt))
                if fn!=60:f.add(fd)
            else:assert rs==8
        else:raise AssertionError(('Unsupported metadata opcode',hex(w)))
    return sum(1<<j for j in g if j),sum(1<<j for j in f)

def main():
    proof=json.loads((O/'closed-block-proof-v17.json').read_bytes())
    assert proof['normalized_words']==94 and len(proof['effective_controls'])==4
    before,selected=O/'before-owner.o',O/'selected-owner-v17.o'
    names=parse_object(before)[1];assert len(names)==10 and set(names)==set(parse_object(selected)[1])
    assert all(payload(before,n)==payload(selected,n)for n in names if n!=FN)
    oldp,newp=alloc_pools(before),alloc_pools(selected)
    assert set(oldp)==set(newp)and all(oldp[n]==newp[n]for n in oldp if n!='.reginfo')
    ri0=struct.unpack('>6I',oldp['.reginfo'][4]);ri1=struct.unpack('>6I',newp['.reginfo'][4])
    gm,fm=usage(struct.unpack('>246I',payload(selected,FN)[0]));extra=ri1[2]&~(ri0[2]|fm)
    def check(v):
        assert v[0]==ri0[0]|gm and v[1]==ri0[1]and v[3:]==ri0[3:]
        surplus=v[2]&~(ri0[2]|fm);assert v[2]==ri0[2]|fm|surplus
        assert all(j%2==1 and fm>>(j-1)&1 for j in range(32)if surplus>>j&1)
    check(ri1);metadata_controls=[]
    for label,index,mask in(('missing-F4',2,1<<4),('unexplained-even-F30',2,1<<30),('changed-GP-metadata',5,1)):
        bad=list(ri1);bad[index]^=mask
        try:check(tuple(bad))
        except AssertionError:metadata_controls.append(label)
        else:raise AssertionError(('Ineffective register metadata control',label))
    reginfo=dict(before=list(map(hex,ri0)),candidate=list(map(hex,ri1)),decoded_GPR_mask=hex(gm),decoded_FPR_mask=hex(fm),
        conservative_odd_companions_added=[j for j in range(32)if extra>>j&1],
        conservative_bits_not_instruction_use_claims=True,all_other_register_metadata_fields_fixed=True,
        effective_controls=metadata_controls)
    blob,refs=payload(selected,FN);normal,nrefs=normalize(blob,refs);assert(normal,nrefs)==payload(original(),FN)
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames
    assert not any(r['function']==FN for r in reader)
    spec=lambda rs:';'.join(a+':'+b for a,b in rs)if rs else'-'
    rows=[]
    for i,(a,b)in enumerate(zip(struct.unpack('>246I',blob),struct.unpack('>246I',normal))):
        if a==b and refs.get(4*i,[])==nrefs.get(4*i,[]):continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',
            expected_relocations=spec(refs.get(4*i,[])),replacement_relocations=spec(nrefs.get(4*i,[])),
            note='Normalize symbolically proved emitter register allocation and independent scheduling',omit='false');rows.append(row)
    assert len(rows)==94 and not any(r['insert_after']for r in rows)
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items)
        path=O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards-v18.csv',rows)
    (O/'new-guard-rows-v18.json').write_text(json.dumps(rows,indent=2)+'\n')
    for kind in('generic','generated'):
        a=assemble(emit(before,kind,B/'conker/retail_word_patches.us.csv'),'before-v18-'+kind)
        b=assemble(emit(selected,kind,guards),'selected-v18-'+kind)
        ref=assemble(emit(before,kind,B/'conker/retail_word_patches.us.csv',function_objects={FN:original()}),'original-v18-substitution-'+kind)
        assert b.read_bytes()==ref.read_bytes()and all(payload(a,n)==payload(b,n)for n in names if n!=FN)
        if kind=='generated':assert a.read_bytes()==(B/'conker/build/src/game/generated_1368C0.c.o').read_bytes()
        reginfo[kind+'_padded_allocation_metadata_fixed']=alloc_pools(a)==alloc_pools(b)
        assert reginfo[kind+'_padded_allocation_metadata_fixed']
    (O/'reginfo-transition-v18.json').write_text(json.dumps(reginfo,indent=2)+'\n')
    controls=[]
    for label,field,value in(('word','expected','0x00000000'),('binding','expected_relocations','R_MIPS_HI16:D_800A2634')):
        bad=[dict(r)for r in rows];bad[0][field]=value;rules=ledger('negative-v18-'+label+'.csv',bad)
        for kind in('generic','generated'):
            try:emit(selected,kind,rules)
            except ValueError as ex:assert 'stale'in str(ex);controls.append([label,kind])
            else:raise AssertionError(('Stale guard accepted',label,kind))
    report=dict(function=FN,raw_words=246,retail_words=246,frame=272,direct_words=152,guards=94,insertions=0,omissions=0,
        whole_raw_and_padded_neighbors_fixed=9,shared_caller_raw_body_and_bindings_unchanged=True,
        both_complete_padders_equal_independent_original_substitution=True,
        all_padded_allocatable_nontext_and_register_metadata_fixed=True,
        raw_reginfo_instruction_and_conservative_bit_accounting=reginfo,stale_controls=controls,
        source_sha256=sha(O/'selected-source-v17.c'),padded_owner_sha256=sha(O/'selected-v18-generated.o'),
        guards_sha256=sha(guards),old_guard_prefix_bytes=len(old),source_installed=False,matching_credit=0)
    (O/'objects-screen-v18.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
