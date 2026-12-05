"""Select direct C and retire only caller guards already emitted naturally."""
import csv,io,json,struct,sys
from tools.experiments import game_position_effect_provider_151bf0c8_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_1E73B0';CALLER='func_151BECB8';MASTER=p.B/'conker/asm/1E73B0.s'
def assemble(text,label):
    path,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not path.exists()and not obj.exists();path.write_text(text)
    q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    original=assemble(text,'original-target-qualified');before,selected=p.O/'before-owner.o',p.O/'selected-owner.o';truth,refs=p.payload(original,p.FN)
    assert p.payload(selected,p.FN)==(truth,refs)and len(truth)==632 and sum(map(len,refs.values()))==22
    assert p.same_functions(before,selected,{p.FN,CALLER})==55 and p.normalized_pools(before)==p.normalized_pools(selected)and alloc_pools(before)==alloc_pools(selected)
    assert(p.O/'before-normalized-diagnostics.txt').read_bytes()==(p.O/'selected-normalized-diagnostics.txt').read_bytes()
    old=(p.B/'conker/retail_word_patches.us.csv').read_bytes();lines=old.splitlines(keepends=True);header=lines[0];kept=[header];retired=[]
    oldbody,oldrefs=p.payload(before,CALLER);newbody,newrefs=p.payload(selected,CALLER);assert len(oldbody)==len(newbody)==476 and oldrefs==newrefs
    differences=[i for i,(a,b)in enumerate(zip(struct.unpack('>119I',oldbody),struct.unpack('>119I',newbody)))if a!=b];assert len(differences)==10
    for line in lines[1:]:
        rowlist=list(csv.DictReader(io.StringIO((header+line).decode())));assert len(rowlist)==1;row=rowlist[0]
        if row['filename']==OWNER and row['function']==CALLER and int(row['offset'],0)//4 in differences:
            at=int(row['offset'],0);a,b=struct.unpack_from('>I',oldbody,at)[0],struct.unpack_from('>I',newbody,at)[0]
            assert int(row['expected'],0)==a and int(row['replacement'],0)==b and row['expected_relocations']==row['replacement_relocations']=='-'and not row['insert_after']and row['omit']=='false'
            retired.append(row)
        else:kept.append(line)
    assert len(retired)==10 and sorted(int(r['offset'],0)//4 for r in retired)==differences
    guards=p.O/'selected-guards.csv';guards.write_bytes(b''.join(kept));(p.O/'retired-caller-guards.json').write_text(json.dumps(retired,indent=2)+'\n')
    padded={}
    for phase,obj,rules in(('before',before,p.B/'conker/retail_word_patches.us.csv'),('selected',selected,guards)):
        for kind in('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=rules)
            padded[phase,kind]=assemble(text,phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.O/'before-padded-owner.o').read_bytes()
    for kind in('generic','generated'):
        rules=p.B/'conker/retail_word_patches.us.csv'
        text=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules,function_objects={p.FN:original})if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=rules,function_objects={p.FN:original})
        reference=assemble(text,'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes()and p.payload(reference,p.FN)==(truth,refs)
        assert p.same_functions(padded['before',kind],reference,{p.FN})==56
    # Keeping the old caller guards must reject this new natural allocation.
    controls=0
    for kind in('generic','generated'):
        try:
            if kind=='generic':pc.emit_padded_assembly(selected,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv')
            else:pg.emit_padded_assembly(selected,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv')
        except ValueError as exc:assert 'stale'in str(exc)and CALLER in str(exc);controls+=1
        else:raise AssertionError('Obsolete caller guard accepted')
    row=dict(function=p.FN,raw_words=158,retail_words=158,frame=200,raw_byte_exact=True,raw_same_index_words=158,relocations=22,new_guards=0,retired_caller_guards=10,caller_remaining_guards=7,insertions=0,omissions=0,all_other_guard_rows_byte_preserved=True,historical_ledger_frozen_bytes=len(old),unchanged_raw_neighbors=55,changed_raw_caller_explicitly_audited=True,unchanged_padded_neighbors=56,pools_allocated_sections_masks_diagnostics_fixed=True,both_complete_padders_equal_independent_original_substitution=True,complete_metadata_equal_independent_reference=True,stale_old_caller_ledger_rejects=controls,source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(padded['selected','generated']),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
