"""Both full padders and independent assembly substitution for the resource owner."""
from pathlib import Path
import csv,io,json,struct,subprocess,sys
from tools.experiments import game_display_list_resource_151ed90c_match as p
from tools.tests.game_display_list_resource_151ed90c_normalize import LABEL,normalize
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_215960';MASTER=p.B/'conker/asm/215960.s'
def assemble(text,label):
    source,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def rels(rows):return '|'.join(kind+':'+name for kind,name in rows)if rows else'-'
def same_functions(a,b):
    names=p.parse_object(a)[1];assert set(names)==set(p.parse_object(b)[1]);fixed=[n for n in names if n!=p.FN and p.payload(a,n)==p.payload(b,n)];assert len(fixed)==len(names)-1;return len(fixed)
def main():
    proof=json.loads((p.O/'closed-proof.json').read_bytes());assert proof['terminal_segments']==52 and len(proof['effective_controls'])==8
    report=json.loads((p.O/(LABEL+'-report.json')).read_bytes());selected=p.O/'selected-owner.o';assert not selected.exists();selected.write_bytes((p.R/report['raw_object']).read_bytes());(p.O/'selected-source.c').write_bytes((p.O/(LABEL+'-source.c')).read_bytes());before=p.O/'before-owner.o';original=p.O/'original-qualified.o';blob,refs=p.payload(selected,p.FN);normal,nrefs,_=normalize(blob,refs);truth,trefs=p.payload(original,p.FN);assert normal==truth and nrefs==trefs
    assert same_functions(before,selected)==26 and p.normalized_pools(before)==p.normalized_pools(selected)and alloc_pools(before)==alloc_pools(selected)
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(r['function']==p.FN for r in reader);raw=struct.unpack('>147I',blob);words=struct.unpack('>147I',normal);rows=[]
    for i,(a,b)in enumerate(zip(raw,words)):
        incoming,outgoing=refs.get(4*i,[]),nrefs.get(4*i,[])
        if a==b and incoming==outgoing:continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(4*i),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=rels(incoming),replacement_relocations=rels(outgoing),note='Normalize proved display-list resource temporary roles and equal opcode byte',omit='false');rows.append(row)
    assert len(rows)==44
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=p.O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');padded={}
    for phase,obj,rules in(('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=rules);padded[phase,kind]=assemble(text,phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.B/'conker/build/src/game/generated_215960.c.o').read_bytes()
    for kind in('generic','generated'):
        text=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original});reference=assemble(text,'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes()and same_functions(padded['before',kind],reference)==26
    controls=[]
    for name,field,value in(('word','expected','0x10000071'),('binding','expected_relocations','R_MIPS_HI16:guMtxIdentF')):
        bad=[dict(r)for r in rows];assert bad[0][field]!=value;bad[0][field]=value;rules=ledger('negative-'+name+'.csv',bad)
        for kind in('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules)
                else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=rules)
            except ValueError as ex:assert 'stale'in str(ex);controls.append([name,kind])
            else:raise AssertionError(('Stale guard accepted',name,kind))
    row=dict(function=p.FN,raw_words=147,retail_words=147,frame=64,target_guards=44,insertions=0,omissions=0,old_guard_bytes_preserved=len(old),all_26_raw_and_padded_neighbors_fixed=True,existing_deallocator_body_and_binding_unchanged=True,GLOBAL_ASM_function_unchanged=True,all_allocatable_raw_pools_and_ABI_register_metadata_equal=True,both_complete_padders_equal_independent_original_substitution=True,effective_controls=controls,relocations=sum(map(len,nrefs.values())),source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(guards),source_installed=False,matching_credit=0);(p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
