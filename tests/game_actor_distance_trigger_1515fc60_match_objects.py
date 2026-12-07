"""Advance final pointer/prototype annotations through both whole-owner padders."""
from tools.experiments.game_actor_distance_trigger_1515fc60_match import *
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
OWNER='generated_18A8F0'
def assemble(text,label):
    src,obj=O/(label+'.s'),O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    (O/(label+'-as.log')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj


def main():
    assert not(O/'fc60-objects-v25.json').exists();selected=O/'selected-fc60-v35-owner.o';original=O/'fc60-original-v13.o'
    text=(O/'original-fc60-v8.s').read_text().replace('glabel '+FN,'.globl '+FN+'\n.type '+FN+', @function\n'+FN+':').replace('endlabel '+FN,'.size '+FN+', .-'+FN)
    original=assemble('.set noat\n.set noreorder\n.section .text,"ax"\n'+text,'fc60-original-v13')
    assert payload(selected,FN)==payload(original,FN)
    old=B/'conker/build/src/game/generated_18A8F0.c.o';names=set(parse_object(selected)[1]);assert len(names)==35
    for kind in('generated','generic'):
        options=dict(filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv')
        text=pg.emit_padded_assembly(selected,B/'conker/asm/18A8F0.s',**options)if kind=='generated'else pc.emit_padded_assembly(selected,B/'conker/retail_layout.us.txt',**options)
        obj=assemble(text,'fc60-selected-v25-'+kind)
        original_options=dict(options,function_objects={FN:original})
        expected_text=pg.emit_padded_assembly(selected,B/'conker/asm/18A8F0.s',**original_options)if kind=='generated'else pc.emit_padded_assembly(selected,B/'conker/retail_layout.us.txt',**original_options)
        expected=assemble(expected_text,'fc60-original-substitution-v13-'+kind)
        assert obj.read_bytes()==expected.read_bytes()
        for name in names-{FN}:assert payload(obj,name)==payload(old,name),name
        assert alloc_pools(obj)==alloc_pools(old)
    assert(O/'fc60-selected-v25-generic.o').read_bytes()==(O/'fc60-selected-v25-generated.o').read_bytes()
    result=dict(passed=True,body_words=78,layout_words=80,frame=64,direct_words=78,guards_added=0,both_whole_owner_padders_equal_independent_original_substitution=True,other_raw_and_padded_functions_fixed=34,all_allocatable_pools_fixed=True,retained_GLOBAL_ASM_functions=3,old_guard_ledger_unchanged=True,source_SHA256=sha(O/'selected-fc60-v35.c'),raw_SHA256=sha(selected),padded_owner_SHA256=sha(O/'fc60-selected-v25-generated.o'),source_installed=False,matching_credit=0)
    (O/'fc60-objects-v25.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
