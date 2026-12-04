"""Raw exactness, complete owner metadata and both original-substitution padders."""
import json,struct,sys
from tools.experiments import game_actor_matrix_effect_150afe64_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_DC6B0';MASTER=p.B/'conker/asm/DC6B0.s'
def assemble(text,label):
    path,obj=p.O/(label+'.s'),p.O/(label+'.o');assert not path.exists()and not obj.exists();path.write_text(text);q=p.subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],cwd=p.R,capture_output=True,text=True);(p.O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
    text='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(p.O/'original-target.s').read_text().replace('endlabel '+p.FN,'.size '+p.FN+',.-'+p.FN);original=assemble(text,'original-target-qualified');selected=p.O/'selected-owner.o';before=p.O/'before-owner.o';raw,refs=p.payload(selected,p.FN);truth,tr=p.payload(original,p.FN);assert (raw,refs)==(truth,tr)and len(raw)==472
    assert struct.pack('>118I',*p.bound_blob(raw,refs,{n:int(n.rsplit('_',1)[1],16)for r in refs.values()for _,n in r}))==(p.O/'original-target.bin').read_bytes()
    assert p.same_functions(before,selected,{p.FN})==17 and p.normalized_pools(before)==p.normalized_pools(selected)
    old,new,retail=[alloc_pools(f)for f in(before,selected,original)];assert{k:v for k,v in old.items()if k!='.reginfo'}=={k:v for k,v in new.items()if k!='.reginfo'};masks=[list(struct.unpack('>6I',a['.reginfo'][4]))for a in(old,new,retail)]
    assert masks[0][:2]+masks[0][3:]==masks[1][:2]+masks[1][3:] and masks[0][2]^masks[1][2]==0x300000
    assert struct.pack('>I',0xf7b40070)in truth and struct.pack('>I',0xd7b40070)in truth
    padding={}
    for phase,obj in(('before',before),('selected',selected)):
        for kind in('generic','generated'):
            asm=pc.emit_padded_assembly(obj,p.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv')if kind=='generic'else pg.emit_padded_assembly(obj,MASTER,filename=OWNER,word_patches_path=p.B/'conker/retail_word_patches.us.csv');padding[phase,kind]=assemble(asm,phase+'-'+kind)
    assert padding['before','generated'].read_bytes()==(p.O/'before-padded-owner.o').read_bytes()
    # A direct match needs no target normalization or guard ledger mutation.
    for kind in('generic','generated'):
        asm=pc.emit_padded_assembly(before,p.B/'conker/retail_layout.us.txt',OWNER,function_objects={p.FN:original},word_patches_path=p.B/'conker/retail_word_patches.us.csv')if kind=='generic'else pg.emit_padded_assembly(before,MASTER,filename=OWNER,function_objects={p.FN:original},word_patches_path=p.B/'conker/retail_word_patches.us.csv')
        substitution=assemble(asm,'original-substitution-'+kind);assert substitution.read_bytes()==padding['selected',kind].read_bytes();assert p.payload(substitution,p.FN)==(truth,tr);assert p.same_functions(padding['before',kind],substitution,{p.FN})==17 and alloc_pools(padding['before',kind])==alloc_pools(substitution)
    report=dict(function=p.FN,raw_exact=True,words=118,frame=168,bindings=len(refs),all17_neighbors_and_pools_fixed=True,raw_register_masks=masks,both_complete_padders_equal_original_substitution=True,padded_metadata_fixed=True,new_guards=0,insertions=0,omissions=0,source_sha256=p.sha(p.O/'selected-source.c'),padded_owner_sha256=p.sha(padding['selected','generated']),source_installed=False,matching_credit=0);(p.O/'objects-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
