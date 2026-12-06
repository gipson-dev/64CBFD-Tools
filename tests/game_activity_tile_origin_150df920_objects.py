"""Qualify both padders with the actual alternate-profile neighbor override."""
from pathlib import Path
import csv,io,json,shutil,struct,subprocess,sys
from tools.experiments import game_activity_tile_origin_150df920_match as p
from tools.tests.game_activity_tile_origin_150df920_normalize import LABEL,normalize
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools

MASTER=p.B/'conker/asm/10CD70.s'

def assemble(text,label):
    source,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True)
    (p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def rels(rows):return '|'.join(kind+':'+name for kind,name in rows)if rows else'-'

def same_functions(a,b):
    names=p.parse_object(a)[1];assert set(names)==set(p.parse_object(b)[1])
    fixed=[n for n in names if n!=p.FN and p.payload(a,n)==p.payload(b,n)]
    assert len(fixed)==len(names)-1==12;return len(fixed)

def original():
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    obj=p.O/'original-qualified.o'
    if obj.exists():
        assert (p.O/'original-qualified.s').read_text()==text
    else:
        obj=assemble(text,'original-qualified')
    blob,refs=p.payload(obj,p.FN)
    assert struct.pack('>172I',*p.bound_blob(blob,refs,p.SYMBOLS))==(p.O/'original-target.bin').read_bytes()
    return obj

def emit(obj,motion,kind,rules,**extra):
    overrides={'func_150DFCA8':motion,**extra.pop('function_objects',{})}
    assert not extra
    if kind=='generic':return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',p.OWNER,rodata_symbol='D_800A0FD0',word_patches_path=rules,function_objects=overrides)
    return pg.emit_padded_assembly(obj,MASTER,filename=p.OWNER,rodata_symbol='D_800A0FD0',word_patches_path=rules,function_objects=overrides)

def main():
    proof=json.loads((p.O/'closed-proof.json').read_bytes());assert proof['terminal_segments']==62 and len(proof['effective_controls'])==9
    report=json.loads((p.O/(LABEL+'-report.json')).read_bytes());raw=p.R/report['raw_object'];motion=Path(str(raw).replace('.o.compact','.o.motion.compact'))
    selected,selected_motion=p.O/'selected-owner.o',p.O/'selected-owner-motion.o'
    for dst,src in((selected,raw),(selected_motion,motion),(p.O/'selected-source.c',p.O/(LABEL+'-source.c'))):
        if dst.exists():
            assert dst.read_bytes()==src.read_bytes()
        else:
            shutil.copyfile(src,dst)
    before,before_motion=p.O/'before-owner.o',p.O/'before-owner-motion.o'
    assert p.payload(selected,p.FN)==p.payload(selected_motion,p.FN)
    metadata=[]
    for tag,a,b in(('main',before,selected),('motion',before_motion,selected_motion)):
        assert same_functions(a,b)==12 and p.normalized_pools(a)==p.normalized_pools(b)
        x,y=alloc_pools(a),alloc_pools(b);assert x.keys()==y.keys()
        changes=[]
        for name in x:
            if x[name]!=y[name]:
                assert name=='.reginfo';xa,ya=x[name],y[name];assert xa[:4]==ya[:4]and xa[5:]==ya[5:]
                old,new=struct.unpack('>6I',xa[4]),struct.unpack('>6I',ya[4]);assert old[:2]==new[:2]and old[3:]==new[3:]
                used=0
                for w in struct.unpack('>172I',p.payload(b,p.FN)[0]):
                    op,fmt,ft,fs,fd=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31
                    if op in(49,57):used|=1<<ft
                    elif op==17:
                        if fmt in(0,4):used|=1<<fs
                        elif fmt==16:used|=1<<fs|1<<fd;used|=(1<<ft)if w&63 in(0,1,2,3)else 0
                assert new[2]==old[2]|used
                changes.append(dict(section=name,old=list(old),new=list(new),added_CPR1_bits=[i for i in range(32)if(new[2]&~old[2])>>i&1]))
        metadata.append(dict(profile=tag,explicit_changes=changes))
    qualified=p.O/'original-qualified.o';blob,refs=p.payload(selected,p.FN);normal,nrefs,prov=normalize(blob,refs);assert(normal,nrefs)==p.payload(qualified,p.FN)
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(r['function']==p.FN for r in reader)
    rawwords,words=struct.unpack('>172I',blob),struct.unpack('>172I',normal);rows=[]
    for i,(a,b)in enumerate(zip(rawwords,words)):
        if a==b:continue
        row=dict.fromkeys(fields,'');row.update(filename=p.OWNER,function=p.FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=rels(refs.get(4*i,[])),replacement_relocations=rels(nrefs.get(4*i,[])),note='Normalize proved tile-origin private frame, closed FP and integer temporary roles',omit='false');rows.append(row)
    assert len(rows)==51
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=p.O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    padded={}
    for phase,obj,alt,rules in(('before',before,before_motion,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,selected_motion,guards)):
        for kind in('generic','generated'):padded[phase,kind]=assemble(emit(obj,alt,kind,rules),phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.B/'conker/build/src/game/generated_10CD70.c.o').read_bytes()
    for kind in('generic','generated'):
        reference=assemble(emit(before,before_motion,kind,p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:qualified}),'original-substitution-'+kind)
        assert reference.read_bytes()==padded['selected',kind].read_bytes()and same_functions(padded['before',kind],reference)==12
    controls=[]
    for name,field,value in(('word','expected','0x10000071'),('binding','expected_relocations','R_MIPS_HI16:guMtxIdentF')):
        bad=[dict(r)for r in rows];assert bad[0][field]!=value;bad[0][field]=value;rules=ledger('negative-'+name+'.csv',bad)
        for kind in('generic','generated'):
            try:emit(selected,selected_motion,kind,rules)
            except ValueError as ex:assert 'stale'in str(ex);controls.append([name,kind])
            else:raise AssertionError(('Stale guard accepted',name,kind))
    row=dict(function=p.FN,raw_words=172,retail_words=172,frame=112,target_guards=51,insertions=0,omissions=0,
             both_compiler_passes_target_words_equal=True,raw_neighbors_fixed_per_profile=12,padded_neighbors_fixed=12,
             existing_motion_profile_and_rodata_symbol_preserved=True,raw_nonmetadata_pools_fixed=True,explicit_register_metadata=metadata,
             both_complete_padders_equal_independent_original_substitution=True,effective_stale_guard_controls=controls,
             relocations=sum(map(len,nrefs.values())),source_sha256=p.sha(p.O/'selected-source.c'),
             padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(guards),old_guard_prefix_bytes=len(old),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':
    original()
    from tools.tests.game_activity_tile_origin_150df920_normalize import main as normalize_main
    normalize_main()
    from tools.tests.game_activity_tile_origin_150df920_proof import main as proof_main
    proof_main()
    main()
