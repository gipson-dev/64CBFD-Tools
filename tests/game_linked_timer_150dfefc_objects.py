"""Both complete owner padders, closed guards and independent original substitution."""
from pathlib import Path
import csv,io,json,shutil,struct,subprocess,sys
from tools.experiments import game_linked_timer_150dfefc_match as p
from tools.tests.game_linked_timer_150dfefc_normalize import LABEL,SOURCES,normalize,original
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
MASTER=p.B/'conker/asm/10CD70.s'
def assemble(text,label):
    source,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not source.exists() and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def rels(rows):return '|'.join(k+':'+n for k,n in rows) if rows else '-'
def same_functions(a,b):
    names=p.parse_object(a)[1];assert set(names)==set(p.parse_object(b)[1]);fixed=[n for n in names if n!=p.FN and p.payload(a,n)==p.payload(b,n)];assert len(fixed)==len(names)-1==12;return len(fixed)
def emit(obj,motion,kind,rules,**extra):
    overrides={'func_150DFCA8':motion,**extra.pop('function_objects',{})};assert not extra
    if kind=='generic':return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',p.OWNER,rodata_symbol='D_800A0FD0',word_patches_path=rules,function_objects=overrides)
    return pg.emit_padded_assembly(obj,MASTER,filename=p.OWNER,rodata_symbol='D_800A0FD0',word_patches_path=rules,function_objects=overrides)
def registers(words):
    g=f=0
    for w in words:
        op,rs,rt,rd,fd,fn=w>>26,w>>21&31,w>>16&31,w>>11&31,w>>6&31,w&63
        gs=[];fs=[]
        if not w:pass
        elif op==0:
            if fn in (0,2,3):gs=[rt,rd]
            elif fn in (33,35,37,42):gs=[rs,rt,rd]
            elif fn==27:gs=[rs,rt]
            elif fn in (16,18):gs=[rd]
            elif fn==8:gs=[rs]
            else:assert fn==13
        elif op==3:gs=[31]
        elif op in (1,6,7,22,23):gs=[rs]
        elif op in (4,5,9,10,12,13,20,21,32,33,35,36,40,41,43):gs=[rs,rt]
        elif op==15:gs=[rt]
        elif op in (49,53,57,61):gs=[rs];fs=[rt,rt+1] if op in (53,61) else [rt]
        elif op==17:
            if rs in (0,4):gs=[rt];fs=[rd]
            else:assert rs==16;fs=[rd,fd]+([rt] if fn in (0,1,2,3) else [])
        else:raise AssertionError(('Unknown register use',hex(w)))
        for r in gs:
            if r:g|=1<<r
        for r in fs:f|=1<<r
    return g,f
def main():
    proof=json.loads((p.O/'closed-proof.json').read_bytes());assert proof['terminal_segments']==22 and len(proof['effective_controls'])==9
    report=json.loads((p.O/(LABEL+'-report.json')).read_bytes());raw=p.R/report['raw_object'];motion=Path(str(raw).replace('.o.compact','.o.motion.compact'))
    selected,selected_motion=p.O/'selected-owner.o',p.O/'selected-owner-motion.o'
    for dst,src in ((selected,raw),(selected_motion,motion)):
        assert not dst.exists();shutil.copyfile(src,dst)
    before,before_motion=p.O/'before-owner.o',p.O/'before-owner-motion.o';assert p.payload(selected,p.FN)==p.payload(selected_motion,p.FN)
    blob,refs=p.payload(selected,p.FN);normal,nrefs,prov=normalize(blob,refs);qualified=original();assert (normal,nrefs)==p.payload(qualified,p.FN)
    metadata=[];usedg,usedf=registers(struct.unpack('>240I',blob))
    for tag,a,b in (('main',before,selected),('motion',before_motion,selected_motion)):
        assert same_functions(a,b)==12 and p.normalized_pools(a)==p.normalized_pools(b)
        x,y=alloc_pools(a),alloc_pools(b);assert x.keys()==y.keys();changes=[]
        for name in x:
            if x[name]!=y[name]:
                assert name=='.reginfo';xa,ya=x[name],y[name];assert xa[:4]==ya[:4] and xa[5:]==ya[5:]
                old,new=struct.unpack('>6I',xa[4]),struct.unpack('>6I',ya[4]);assert new==(old[0]|usedg,old[1],old[2]|usedf,*old[3:]),(old,new,hex(usedg),hex(usedf))
                changes.append(dict(section=name,old=list(old),new=list(new),added_GPR_bits=[j for j in range(32) if (new[0]&~old[0])>>j&1],added_CPR1_bits=[j for j in range(32) if (new[2]&~old[2])>>j&1]))
        metadata.append(dict(profile=tag,explicit_changes=changes))
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(r['function']==p.FN for r in reader)
    rw,ww=struct.unpack('>240I',blob),struct.unpack('>241I',normal);physical={s:i for i,s in enumerate(SOURCES) if s is not None};rows=[]
    for s in range(240):
        i=physical[s];incoming,outgoing=refs.get(4*s,[]),nrefs.get(4*i,[]);extra=ww[i+1] if i+1==193 else None
        if rw[s]==ww[i] and incoming==outgoing and extra is None:continue
        row=dict.fromkeys(fields,'');row.update(filename=p.OWNER,function=p.FN,offset=hex(4*s),expected=f'0x{rw[s]:08X}',replacement=f'0x{ww[i]:08X}',expected_relocations=rels(incoming),replacement_relocations=rels(outgoing),note='Normalize proved linked-timer RNG roles and expanded state-pointer reload copy',omit='false')
        if extra is not None:row.update(insert_after=f'0x{extra:08X}',insert_after_relocations=rels(nrefs.get(4*(i+1),[])))
        rows.append(row)
    assert len(rows)==8 and sum(bool(r['insert_after']) for r in rows)==1
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=p.O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');padded={}
    for phase,obj,alt,rules in (('before',before,before_motion,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,selected_motion,guards)):
        for kind in ('generic','generated'):padded[phase,kind]=assemble(emit(obj,alt,kind,rules),phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.B/'conker/build/src/game/generated_10CD70.c.o').read_bytes()
    for kind in ('generic','generated'):
        reference=assemble(emit(before,before_motion,kind,p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:qualified}),'original-substitution-'+kind)
        assert reference.read_bytes()==padded['selected',kind].read_bytes() and same_functions(padded['before',kind],reference)==12
    controls=[]
    for name,field,value in (('word','expected','0x10000071'),('binding','expected_relocations','R_MIPS_HI16:guMtxIdentF')):
        bad=[dict(r) for r in rows];assert bad[0][field]!=value;bad[0][field]=value;rules=ledger('negative-'+name+'.csv',bad)
        for kind in ('generic','generated'):
            try:emit(selected,selected_motion,kind,rules)
            except ValueError as ex:assert 'stale' in str(ex);controls.append([name,kind])
            else:raise AssertionError(('Stale guard accepted',name,kind))
    bad=[dict(r) for r in rows];index=next(j for j,r in enumerate(bad) if r['insert_after']);bad[index]['insert_after']=f"0x{int(bad[index]['insert_after'],16)^1:08X}";rules=ledger('negative-insertion.csv',bad)
    for kind in ('generic','generated'):
        mutant=assemble(emit(selected,selected_motion,kind,rules),'negative-insertion-'+kind);assert p.payload(mutant,p.FN)!=p.payload(qualified,p.FN)
    row=dict(function=p.FN,raw_words=240,retail_words=241,frame=176,target_guards=8,insertions=1,logical_insertions=[193],omissions=0,both_compiler_profiles_target_equal=True,raw_and_padded_neighbors_fixed_per_profile=12,existing_motion_profile_and_rodata_binding_preserved=True,raw_nonmetadata_pools_fixed=True,explicit_register_metadata=metadata,both_complete_padders_equal_independent_original_substitution=True,effective_stale_controls=controls,effective_inserted_word_controls=2,relocations=22,source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(guards),old_guard_prefix_bytes=len(old),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
