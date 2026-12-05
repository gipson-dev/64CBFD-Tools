"""Both full GLOBAL_ASM-owner padders and independent original substitution."""
from pathlib import Path
import csv,io,json,struct,subprocess,sys
from tools.experiments import game_timed_hud_151ec1f0_match as p
from tools.tests.game_timed_hud_151ec1f0_normalize import LABEL,normalize
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_215960';MASTER=p.B/'conker/asm/215960.s'
def assemble(text,label):
    source,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def relocations(rows):return '|'.join(kind+':'+name for kind,name in rows)if rows else'-'
def same_functions(a,b):
    names=p.parse_object(a)[1];assert set(names)==set(p.parse_object(b)[1]);fixed=[n for n in names if n!=p.FN and p.payload(a,n)==p.payload(b,n)];assert len(fixed)==len(names)-1;return len(fixed)
def main():
    proof=json.loads((p.O/'closed-proof.json').read_bytes());assert proof['terminal_paths']==38 and len(proof['effective_controls'])==8
    report=json.loads((p.O/(LABEL+'-report.json')).read_bytes());selected=p.O/'selected-owner.o';assert not selected.exists();selected.write_bytes((p.R/report['raw_object']).read_bytes());(p.O/'selected-source.c').write_bytes((p.O/(LABEL+'-source.c')).read_bytes());before=p.O/'before-owner.o'
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN),'original-qualified')
    raw,refs=p.payload(selected,p.FN);normal,nrefs,provenance=normalize(raw,refs);truth,trefs=p.payload(original,p.FN);assert normal==truth and nrefs==trefs
    assert same_functions(before,selected)==26 and p.normalized_pools(before)==p.normalized_pools(selected)and alloc_pools(before)==alloc_pools(selected)
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;assert not any(r['function']==p.FN for r in reader);raw_words=struct.unpack('>125I',raw);normal_words=struct.unpack('>126I',normal);rows=[];j=0
    for i,w in enumerate(raw_words):
        desired=normal_words[j];incoming,outgoing=refs.get(4*i,[]),nrefs.get(4*j,[]);row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(4*i),expected=f'0x{w:08X}',replacement=f'0x{desired:08X}',expected_relocations=relocations(incoming),replacement_relocations=relocations(outgoing),note='Normalize proven timed-HUD alpha temporary roles and relocated else-arm shift',omit='false');changed=w!=desired or incoming!=outgoing;j+=1
        if i==26:assert j==27;row.update(insert_after=f'0x{normal_words[j]:08X}',insert_after_relocations=relocations(nrefs.get(4*j,[])));changed=True;j+=1
        if changed:rows.append(row)
    assert j==126
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items);path=p.O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    guards=ledger('selected-guards.csv',rows);(p.O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');padded={}
    for phase,obj,rules in(('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=rules);padded[phase,kind]=assemble(text,phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.B/'conker/build/src/game/generated_215960.c.o').read_bytes()
    for kind in('generic','generated'):
        text=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original});reference=assemble(text,'original-substitution-'+kind)
        assert reference.read_bytes()==padded['selected',kind].read_bytes()and same_functions(padded['before',kind],reference)==26
    controls=[]
    for name,field,value in(('word','expected','0x10000071'),('binding','expected_relocations','R_MIPS_HI16:D_800E0A90')):
        bad=[dict(r)for r in rows];assert bad[0][field]!=value;bad[0][field]=value;rules=ledger('negative-'+name+'.csv',bad)
        for kind in('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules)
                else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=rules)
            except ValueError as ex:assert 'stale'in str(ex);controls.append([name,kind])
            else:raise AssertionError(('Stale guard accepted',name,kind))
    row=dict(function=p.FN,raw_words=125,retail_words=126,frame=40,new_guards=len(rows),insertions=1,omissions=0,old_guard_bytes_preserved=len(old),all_26_raw_and_padded_neighbors_fixed=True,GLOBAL_ASM_function_unchanged=True,all_allocatable_raw_pools_and_register_metadata_equal=True,both_complete_padders_equal_independent_original_substitution=True,complete_assembled_metadata_and_labels_equal_reference=True,effective_controls=controls,relocations=sum(map(len,nrefs.values())),source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(p.O/'selected-generated.o'),guards_sha256=p.sha(guards),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
