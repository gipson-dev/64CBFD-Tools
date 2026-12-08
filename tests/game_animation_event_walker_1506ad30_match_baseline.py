from tools.experiments.game_animation_event_walker_1506ad30_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
def main():
    dest=O/'baseline-qualified-v20.json';assert not dest.exists()
    raw=O/'baseline-v19-owner.o';before=B/'conker/build/src/game_981E0.c.o'
    assembly=pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')
    source=O/'baseline-padded-v20.s';obj=O/'baseline-padded-v20.o';assert not source.exists()and not obj.exists();source.write_text(assembly)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(source)],cwd=C,capture_output=True,text=True)
    assert q.returncode==0,q.stderr
    n=same_functions(before,obj);assert normalized_pools(before)==normalized_pools(obj)
    result=dict(passed=True,functions_identical=n,pools_identical=True,existing_guards=425,
      original_raw_vs_padded_comparison_rejected='v19 compared guarded padded functions to compact raw C; v20 applies actual padder before comparison',
      GLOBAL_ASM_preprocess_compile_postprocess_and_pad_assemble_completed=True,profile=commands('baseline-profile-v20'),
      fresh_raw_SHA256=sha(raw),fresh_padded_SHA256=sha(obj),frozen_padded_SHA256=sha(before),
      candidate_compiles=0,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='profile'}),flush=True)
if __name__=='__main__':main()
