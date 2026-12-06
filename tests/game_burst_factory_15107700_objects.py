"""Both whole-owner padders, exact original substitution and 42 schedule guards."""
from pathlib import Path
import csv,io,json,shutil,struct,subprocess,sys
from tools.experiments import game_burst_factory_15107700_match as p
from tools.tests.game_burst_factory_15107700_normalize import normalize,original,SOURCES
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
MASTER=p.B/'conker/asm/133190.s'
def assemble(text,label):
    source,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not source.exists() and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def rels(rows):return '|'.join(k+':'+n for k,n in rows) if rows else '-'
def same_functions(a,b):
    names=p.parse_object(a)[1];assert set(names)==set(p.parse_object(b)[1]);fixed=[n for n in names if n!=p.FN and p.payload(a,n)==p.payload(b,n)];assert len(fixed)==len(names)-1==36;return len(fixed)
def emit(obj,kind,rules,**extra):
    if kind=='generic':return pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',p.OWNER,rodata_symbol='D_800A2420',word_patches_path=rules,**extra)
    return pg.emit_padded_assembly(obj,MASTER,filename=p.OWNER,rodata_symbol='D_800A2420',word_patches_path=rules,**extra)
def main():
    proof=json.loads((p.O/'closed-proof.json').read_bytes());assert proof['terminal_segments']==14 and len(proof['effective_controls'])==7
    report=json.loads((p.O/'selected-report.json').read_bytes());raw=p.R/report['raw_object'];selected=p.O/'selected-owner.o';assert not selected.exists();shutil.copyfile(raw,selected);before=p.O/'before-owner.o'
    assert same_functions(before,selected)==36 and alloc_pools(before)==alloc_pools(selected)
    blob,refs=p.payload(selected,p.FN);normal,nrefs,prov=normalize(blob,refs);qualified=original();assert (normal,nrefs)==p.payload(qualified,p.FN)
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(r['function']==p.FN for r in reader)
    rw,ww=struct.unpack('>121I',blob),struct.unpack('>121I',normal);rows=[]
    for i in range(121):
        incoming,outgoing=refs.get(4*i,[]),nrefs.get(4*i,[])
        if rw[i]==ww[i] and incoming==outgoing:continue
        row=dict.fromkeys(fields,'');row.update(filename=p.OWNER,function=p.FN,offset=hex(4*i),expected=f'0x{rw[i]:08X}',replacement=f'0x{ww[i]:08X}',expected_relocations=rels(incoming),replacement_relocations=rels(outgoing),note='Normalize proved closed actor-trail initialization and argument schedule permutation',omit='false');rows.append(row)
    assert len(rows)==42 and not any(r['insert_after'] for r in rows)
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=p.O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');padded={}
    for phase,obj,rules in (('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in ('generic','generated'):padded[phase,kind]=assemble(emit(obj,kind,rules),phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.B/'conker/build/src/game/generated_133190.c.o').read_bytes()
    for kind in ('generic','generated'):
        reference=assemble(emit(before,kind,p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:qualified}),'original-substitution-'+kind)
        assert reference.read_bytes()==padded['selected',kind].read_bytes() and same_functions(padded['before',kind],reference)==36
    controls=[]
    for name,field,value in (('word','expected','0x10000070'),('binding','expected_relocations','R_MIPS_HI16:guMtxIdentF')):
        bad=[dict(r) for r in rows];assert bad[0][field]!=value;bad[0][field]=value;rules=ledger('negative-'+name+'.csv',bad)
        for kind in ('generic','generated'):
            try:emit(selected,kind,rules)
            except ValueError as ex:assert 'stale' in str(ex);controls.append([name,kind])
            else:raise AssertionError(('Stale guard accepted',name,kind))
    row=dict(function=p.FN,raw_words=121,retail_words=121,frame=288,target_guards=42,insertions=0,omissions=0,whole_raw_and_padded_neighbors_fixed=36,GLOBAL_ASM_definitions_preserved=4,all_raw_allocatable_pools_and_register_metadata_fixed=True,rodata_binding_preserved='D_800A2420',both_complete_padders_equal_independent_original_substitution=True,effective_stale_controls=controls,relocations=5,all_121_raw_words_have_unique_permutation_provenance=True,source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(guards),old_guard_prefix_bytes=len(old),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
