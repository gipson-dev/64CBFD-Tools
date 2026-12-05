"""Exact guarded projection, both complete-owner padders, independent substitution."""
from pathlib import Path
import csv,io,json,struct,subprocess,sys
from tools.experiments import game_matrix_position_query_15037698_match as p
R,O=p.R,p.O
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_64120';MASTER=p.B/'conker/asm/64120.s'
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True);(O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def relocations(rows):return '|'.join(kind+':'+name for kind,name in rows)if rows else'-'
def main():
    proof=json.loads((O/'closed-source-proof.json').read_bytes());assert proof['terminal_paths']==10
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    original=O/'original-target-qualified.o'
    if original.exists():assert (O/'original-target-qualified.s').read_text()==text and not(O/'original-target-qualified-as.log').read_bytes()
    else:original=assemble(text,'original-target-qualified')
    before,selected=O/'before-owner.o',O/'selected-owner.o';truth,desired=p.payload(original,p.FN);blob,refs=p.payload(selected,p.FN)
    raw=list(struct.unpack('>122I',blob));normal=list(struct.unpack('>122I',truth));assert tuple(p.bound_blob(truth,desired,p.SYMBOLS))==struct.unpack('>122I',(O/'original-target.bin').read_bytes())
    assert p.same_functions(before,selected,{p.FN})==18 and p.normalized_pools(before)==p.normalized_pools(selected)and alloc_pools(before)==alloc_pools(selected)
    assert(O/'before-normalized-diagnostics.txt').read_bytes()==(O/'selected-normalized-diagnostics.txt').read_bytes()
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;existing=list(reader);assert not any(r['function']==p.FN for r in existing);rows=[];projected=list(raw);projected_refs=dict(refs)
    for i,(expected,replacement)in enumerate(zip(raw,normal)):
        offset=4*i;incoming=refs.get(offset,[]);outgoing=desired.get(offset,[])
        if expected==replacement and incoming==outgoing:continue
        row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(offset),expected=f'0x{expected:08X}',replacement=f'0x{replacement:08X}',expected_relocations=relocations(incoming),replacement_relocations=relocations(outgoing),note='Normalize qualified matrix-query compiler register, home, branch and FP scheduling',omit='false');rows.append(row)
        assert projected[i]==int(row['expected'],16)and projected_refs.get(offset,[])==incoming;projected[i]=replacement
        if outgoing:projected_refs[offset]=outgoing
        else:projected_refs.pop(offset,None)
    assert len(rows)==75 and struct.pack('>122I',*projected)==truth and projected_refs==desired
    def ledger(name,entries):
        stream=io.StringIO(newline='');csv.DictWriter(stream,fields,lineterminator='\n').writerows(entries);path=O/name;assert not path.exists();path.write_bytes(old+stream.getvalue().encode());return path
    rules=ledger('selected-guards.csv',rows);(O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');padded={}
    for phase,obj,guards in [('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,rules)]:
        for kind in('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=guards)
            padded[phase,kind]=assemble(text,phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(O/'before-padded-owner.o').read_bytes()
    for kind in('generic','generated'):
        text=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})
        reference=assemble(text,'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes()and p.payload(reference,p.FN)==(truth,desired)and p.same_functions(padded['before',kind],reference,{p.FN})==18
    controls=[]
    for name,field,value in [('word','expected','0x44876001'),('binding','expected_relocations','R_MIPS_HI16:D_800CC4A4')]:
        bad=[dict(r)for r in rows];assert bad[0][field]!=value;bad[0][field]=value;bad_rules=ledger('negative-'+name+'.csv',bad)
        for kind in('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=bad_rules)
                else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=bad_rules)
            except ValueError as e:assert 'stale'in str(e)and p.FN in str(e);controls.append(dict(control=name,padder=kind,rejected=True))
            else:raise AssertionError(('Stale guard accepted',name,kind))
    record=dict(function=p.FN,raw_words=122,retail_words=122,frame=104,raw_same_index_words=47,new_guards=75,insertions=0,omissions=0,old_guard_bytes_preserved=len(old),unchanged_raw_and_padded_neighbors=18,both_complete_padders_equal_independent_original_substitution=True,complete_metadata_pools_masks_and_diagnostics_equal_reference=True,all_owner_exported_labels_preserved=True,effective_controls=controls,relocations=sum(map(len,desired.values())),source_sha256=p.sha(O/'selected-source.c'),padded_owner_sha256=p.sha(padded['selected','generated']),guards_sha256=p.sha(rules),source_installed=False,matching_credit=0)
    (O/'objects-screen.json').write_text(json.dumps(record,indent=2)+'\n');print(json.dumps(record),flush=True)
if __name__=='__main__':main()
