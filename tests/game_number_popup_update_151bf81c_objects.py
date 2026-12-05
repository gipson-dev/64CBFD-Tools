"""Direct complete owner padding and independent retail substitution, no guards."""
import json,struct,sys
from tools.experiments import game_number_popup_update_151bf81c_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_1E73B0';MASTER=p.B/'conker/asm/1E73B0.s'
def assemble(text,label):
    path,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not path.exists()and not obj.exists();path.write_text(text)
    q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True)
    (p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN)
    original=assemble(text,'original-target-qualified');before,selected=p.O/'before-owner.o',p.O/'selected-owner.o';truth,refs=p.payload(original,p.FN);assert p.payload(selected,p.FN)==(truth,refs)and len(truth)==784
    assert p.same_functions(before,selected,{p.FN})==56 and p.normalized_pools(before)==p.normalized_pools(selected)
    assert alloc_pools(before)==alloc_pools(selected)
    assert (p.O/'before-normalized-diagnostics.txt').read_bytes()==(p.O/'selected-normalized-diagnostics.txt').read_bytes()
    rules=p.B/'conker/retail_word_patches.us.csv';(p.O/'selected-guards.csv').write_bytes(rules.read_bytes());padded={}
    for phase,obj in(('before',before),('selected',selected)):
        for kind in('generic','generated'):
            text=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules)if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=rules)
            padded[phase,kind]=assemble(text,phase+'-'+kind)
    assert padded['before','generated'].read_bytes()==(p.O/'before-padded-owner.o').read_bytes()
    for kind in('generic','generated'):
        text=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=rules,function_objects={p.FN:original})if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,word_patches_path=rules,function_objects={p.FN:original})
        reference=assemble(text,'original-substitution-'+kind);assert reference.read_bytes()==padded['selected',kind].read_bytes();assert p.payload(reference,p.FN)==(truth,refs);assert p.same_functions(padded['before',kind],reference,{p.FN})==56
    report=dict(function=p.FN,raw_words=196,retail_words=196,frame=40,raw_byte_exact=True,raw_same_index_words=196,relocations=sum(map(len,refs.values())),new_guards=0,insertions=0,omissions=0,guard_ledger_bytes_unchanged=rules.stat().st_size,unchanged_raw_and_padded_neighbors=56,pools_and_all_allocated_sections_fixed=True,both_complete_padders_equal_independent_original_substitution=True,complete_metadata_equal_independent_reference=True,compiler_diagnostics_equal=True,source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(padded['selected','generated']),source_installed=False,matching_credit=0)
    (p.O/'objects-screen.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(report),flush=True)
if __name__=='__main__':main()
