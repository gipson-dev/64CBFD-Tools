"""Both complete owner padders and proved 27-word normalization guards."""
from pathlib import Path
import csv,io,json,struct,subprocess,sys
from tools.experiments import game_projected_position_15108e10_match as p
from tools.tests.game_projected_position_15108e10_normalize import normalize,original
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools

def assemble(text,label):
    src,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr);return obj
def emit(obj,kind,rules,**extra):
    args=dict(filename=p.OWNER,word_patches_path=rules,**extra)
    if kind=='generic':return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',**args)
    return pg.emit_padded_assembly(obj,p.B/'conker/asm/135D00.s',**args)
def main():
    proof=json.loads((p.O/'closed-proof.json').read_bytes());assert proof['terminal_segments']==8 and len(proof['effective_controls'])==6
    before,selected=p.O/'before-owner.o',p.O/'selected-owner.o';names=p.parse_object(before)[1];assert len(names)==11 and set(names)==set(p.parse_object(selected)[1])
    assert all(p.payload(before,n)==p.payload(selected,n)for n in names if n!=p.FN)
    pools0,pools1=alloc_pools(before),alloc_pools(selected);assert set(pools0)==set(pools1)and all(pools0[n]==pools1[n]for n in pools0 if n!='.reginfo')
    info0,info1=pools0['.reginfo'],pools1['.reginfo'];assert info0[:4]==info1[:4]and info0[5]==info1[5]==()
    ri0,ri1=struct.unpack('>6I',info0[4]),struct.unpack('>6I',info1[4]);assert ri0[0]&0x1800==0 and ri0[2]&0x4000==0 and ri1==(ri0[0]|0x1800,ri0[1],ri0[2]|0x4000,*ri0[3:])
    code=struct.unpack('>123I',p.payload(selected,p.FN)[0]);assert 0x27ab0058 in code and 0x27ac00b0 in code and 0xc62e0010 in code
    reginfo=dict(before=[f'{v:08X}'for v in ri0],selected=[f'{v:08X}'for v in ri1],only_added_GPRs=['t3','t4'],only_added_FPRs=['f14'],derived_from_actual_target_definitions=['27AB0058','27AC00B0','C62E0010'],all_other_register_metadata_fields_fixed=True,all_other_allocatable_pools_fixed=True)
    blob,refs=p.payload(selected,p.FN);normal,nrefs,prov=normalize(blob,refs);qualified=original();assert(normal,nrefs)==p.payload(qualified,p.FN)
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(r['function']==p.FN for r in reader)
    raw,truth=struct.unpack('>123I',blob),struct.unpack('>123I',normal);rows=[]
    for j,(a,b)in enumerate(zip(raw,truth)):
        if a==b:continue
        assert 4*j not in refs;row=dict.fromkeys(fields,'');row.update(filename=p.OWNER,function=p.FN,offset=hex(4*j),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations='-',replacement_relocations='-',note='Normalize proved projected-position ray argument schedule and closed FP allocation',omit='false');rows.append(row)
    assert len(rows)==27 and not any(r['insert_after']for r in rows)
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=p.O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n')
    for kind in('generic','generated'):
        a=assemble(emit(before,kind,p.B/'conker/retail_word_patches.us.csv'),'before-'+kind);b=assemble(emit(selected,kind,guards),'selected-'+kind);ref=assemble(emit(before,kind,p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:qualified}),'original-substitution-'+kind)
        assert b.read_bytes()==ref.read_bytes()and all(p.payload(a,n)==p.payload(b,n)for n in names if n!=p.FN)
        if kind=='generated':assert a.read_bytes()==(p.B/'conker/build/src/game/generated_135D00.c.o').read_bytes()
        reginfo[kind+'_padded_metadata_equal']=alloc_pools(a)==alloc_pools(b)
    (p.O/'reginfo-transition.json').write_text(json.dumps(reginfo,indent=2)+'\n')
    controls=[]
    for label,field,value in(('word','expected','0x00000000'),('binding','expected_relocations','R_MIPS_HI16:D_800A2494')):
        bad=[dict(r)for r in rows];bad[0][field]=value;rules=ledger('negative-'+label+'.csv',bad)
        for kind in('generic','generated'):
            try:emit(selected,kind,rules)
            except ValueError as ex:assert'stale'in str(ex);controls.append([label,kind])
            else:raise AssertionError(('Stale guard accepted',label,kind))
    row=dict(function=p.FN,raw_words=123,retail_words=123,frame=200,raw_same_index_words=96,target_guards=27,insertions=0,omissions=0,all_123_raw_words_have_unique_provenance=True,closed_symbolic_paths=8,whole_raw_and_padded_neighbors_fixed=10,GLOBAL_ASM_definitions_preserved=0,all_raw_allocatable_pools_fixed_except_derived_reginfo=True,raw_reginfo_added_GPRs=['t3','t4'],raw_reginfo_added_FPRs=['f14'],raw_reginfo_transition_fully_qualified=True,all_padded_allocatable_pools_and_register_metadata_fixed=reginfo['generic_padded_metadata_equal']and reginfo['generated_padded_metadata_equal'],rodata_symbol_not_forced=True,both_complete_padders_equal_independent_original_substitution=True,effective_stale_controls=controls,relocations=5,ordinary_JALs=3,HI16_LO16_bindings=2,source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(guards),old_guard_prefix_bytes=len(old),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
