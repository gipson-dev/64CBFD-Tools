"""Check the derived recipe through both actual complete-owner padders."""
from pathlib import Path
import csv,io,json,struct,subprocess,sys
from tools.experiments import game_linked_emitter_150faaec_match as p
R,O=p.R,p.O
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_126F60';MASTER=p.B/'conker/asm/126F60.s';R=p.R;O=p.O
def assemble(text,label):
    source,obj=O/(label+'.s'),O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True);(O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def same_functions(a,b):
    aa=p.parse_object(a)[1];bb=p.parse_object(b)[1];assert set(aa)==set(bb)
    fixed=[name for name in aa if name!=p.FN and p.payload(a,name)==p.payload(b,name)];assert len(fixed)==len(aa)-1;return len(fixed)
def relocations(rows):return '|'.join(kind+':'+name for kind,name in rows)if rows else'-'
def main():
    proof=json.loads((O/'closed-loop-proof.json').read_bytes());assert proof['loop_induction']and len(proof['effective_negative_controls'])==6
    recipe=json.loads((O/'normalization-recipe.json').read_bytes());report=json.loads((O/'selected-report.json').read_bytes())
    before=O/'before-owner.o';selected=O/'selected-owner.o';assert selected.read_bytes()==(R/report['raw_object']).read_bytes()
    original=O/'original-qualified.o';truth,desired=p.payload(original,p.FN);blob,refs=p.payload(selected,p.FN);raw=list(struct.unpack('>127I',blob));normal=recipe['normalized_words_unbound'];desired_recipe={int(k):[tuple(r)for r in v]for k,v in recipe['normalized_relocations'].items()};assert struct.pack('>126I',*normal)==truth and desired_recipe==desired
    assert same_functions(before,selected)==17 and p.normalized_pools(before)==p.normalized_pools(selected)
    aa,bb=alloc_pools(before),alloc_pools(selected);assert set(aa)==set(bb)and {k for k in aa if aa[k]!=bb[k]}=={'.reginfo'}
    assert aa['.reginfo'][4].hex()=='a301fffe00000000000f07d5000000000000000000007ff0'
    assert bb['.reginfo'][4].hex()=='a37ffffe00000000ffff0ff5000000000000000000007ff0'
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();reader=csv.DictReader(io.StringIO(old.decode()));fields=reader.fieldnames;existing=list(reader);assert not any(r['function']==p.FN for r in existing)
    omitted={r['source']for r in recipe['omitted']};insertions={j for j,at in enumerate(recipe['target_order'])if recipe['atoms'][at]['source']is None};assert len(omitted)==3 and len(insertions)==2
    rows=[];j=0;projected=[];projected_refs={};provenance=[]
    for i,expected in enumerate(raw):
        incoming=refs.get(4*i,[]);row=dict.fromkeys(fields,'');row.update(filename=OWNER,function=p.FN,offset=hex(4*i),expected=f'0x{expected:08X}',expected_relocations=relocations(incoming),note='Normalize proven linked-emitter register roles, frame, resource-field address loads and instruction schedule',omit='false')
        if i in omitted:
            row.update(replacement=f'0x{expected:08X}',replacement_relocations=relocations(incoming),omit='true');rows.append(row);continue
        assert j not in insertions
        replacement=normal[j];outgoing=desired.get(4*j,[]);row.update(replacement=f'0x{replacement:08X}',replacement_relocations=relocations(outgoing));changed=expected!=replacement or incoming!=outgoing
        projected.append(replacement)
        if outgoing:projected_refs[4*j]=outgoing
        provenance.append(dict(raw_slot=i,retail_slot=j,derived_atom=recipe['target_order'][j]));j+=1
        if j in insertions:
            row.update(insert_after=f'0x{normal[j]:08X}',insert_after_relocations=relocations(desired.get(4*j,[])));changed=True;projected.append(normal[j])
            if desired.get(4*j):projected_refs[4*j]=desired[4*j]
            provenance.append(dict(raw_insert_after=i,retail_slot=j,derived_atom=recipe['target_order'][j]));j+=1
        if changed:rows.append(row)
    assert j==126 and struct.pack('>126I',*projected)==truth and projected_refs==desired and len(provenance)==126
    def ledger(name,entries):
        stream=io.StringIO(newline='');csv.DictWriter(stream,fields,lineterminator='\n').writerows(entries);path=O/name;assert not path.exists();path.write_bytes(old+stream.getvalue().encode());return path
    rules=ledger('selected-guards.csv',rows);(O/'new-guard-rows.json').write_text(json.dumps(rows,indent=2)+'\n');(O/'guard-atom-provenance.json').write_text(json.dumps(provenance,indent=2)+'\n');padded={}
    for phase,obj,guards in [('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,rules)]:
        for kind in('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=guards)
            padded[phase,kind]=assemble(text,phase+'-'+kind)
    for kind in('generic','generated'):
        text=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv',function_objects={p.FN:original})
        reference=assemble(text,'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes()and p.payload(reference,p.FN)==(truth,desired)and same_functions(padded['before',kind],reference)==17
    controls=[]
    for name,field,value in [('word','expected','0x27BDFF49'),('binding','expected_relocations','R_MIPS_HI16:D_800CC4A4')]:
        bad=[dict(r)for r in rows];assert bad[0][field]!=value;bad[0][field]=value;bad_rules=ledger('negative-'+name+'.csv',bad)
        for kind in('generic','generated'):
            try:
                if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=bad_rules)
                else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=bad_rules)
            except ValueError as e:assert 'stale'in str(e)and p.FN in str(e);controls.append(dict(control=name,padder=kind,rejected=True))
            else:raise AssertionError(('Stale guard accepted',name,kind))
    row=dict(function=p.FN,raw_words=127,retail_words=126,raw_frame=184,normalized_frame=176,new_guards=len(rows),insertions=2,omissions=3,all_output_words_have_derived_atom_provenance=True,old_guard_bytes_preserved=len(old),unchanged_raw_and_padded_neighbors=17,both_complete_padders_equal_independent_original_substitution=True,complete_assembled_metadata_pools_and_exported_labels_equal_reference=True,effective_controls=controls,relocations=sum(map(len,desired.values())),source_sha256=p.sha(O/'selected-source.c'),padded_owner_sha256=p.sha(padded['selected','generated']),guards_sha256=p.sha(rules),source_installed=False,matching_credit=0)
    (O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
