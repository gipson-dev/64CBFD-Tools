"""Select only the qualified source and check both complete object padders."""
from tools.experiments.game_timed_palette_overlay_1517f564_match import *
from tools.tests.game_timed_palette_overlay_1517f564_match_helpers import emit,assemble
import csv,io
from tools.experiments import game_timed_palette_overlay_1517f564_match as owner
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_player_status_accessor_match import alloc_pools
from tools.experiments.game_actor_state_tick_integration import symbol_rows
OWNER='generated_1AC2F0'

def main():
    assert json.loads((O/'symbolic-qualification-v7.json').read_bytes())['passed'];assert not(O/'objects-qualification-v10.json').exists()
    selected=O/'selected-v8-owner.o';original=O/'original-qualified-v8.o';source=O/'selected-source-v8.c'
    old=(B/'conker/retail_word_patches.us.csv').read_bytes();rows=json.loads((O/'new-guard-rows-v8.json').read_bytes());rules=O/'selected-guards-v8.csv'
    fields=next(csv.reader(io.StringIO(old.decode())))
    def ledger(name,items):
        out=io.StringIO(newline='');csv.DictWriter(out,fields,lineterminator='\n').writerows(items)
        path=O/name;assert not path.exists();path.write_bytes(old+out.getvalue().encode());return path
    before=O/'before-owner.o';names=set(parse_object(selected)[1]);assert names==set(parse_object(before)[1])and len(names)==28
    for n in names-{FN}:assert payload(before,n)==payload(selected,n),n
    assert normalized_pools(before)==normalized_pools(selected)
    for kind in('generated','generic'):
        obj=assemble(emit(selected,kind,rules),'selected-v10-'+kind)
        ref=assemble(emit(selected,kind,B/'conker/retail_word_patches.us.csv',function_objects={FN:original}),'original-substitution-v10-'+kind)
        assert obj.read_bytes()==ref.read_bytes()and payload(obj,FN)==payload(original,FN)
        for n in names-{FN}:assert payload(obj,n)==payload(B/'conker/build/src/game/generated_1AC2F0.c.o',n),n
        assert alloc_pools(obj)==alloc_pools(B/'conker/build/src/game/generated_1AC2F0.c.o')
    assert(O/'selected-v10-generated.o').read_bytes()==(O/'selected-v10-generic.o').read_bytes()
    controls=[]
    for label,field,value in(('word','expected','0x00000000'),('binding','expected_relocations','R_MIPS_HI16:D_800DDD89')):
        changed=[dict(row)for row in rows];changed[0][field]=value;bad=ledger('negative-v10-'+label+'.csv',changed)
        for kind in('generated','generic'):
            try:emit(selected,kind,bad)
            except ValueError as error:assert 'stale'in str(error);controls.append([label,kind])
            else:raise AssertionError(('Accepted stale guard',label,kind))
    # Match the real caller's pointer ABI in both declarations, and prove that
    # its complete emitted owner remains identical through the actual route.
    caller=(B/'conker/src/game_45B80.c').read_text();a='s32  func_1517F564(s32 arg0);';b='commands = (Gfx *)func_1517F564((s32)commands);'
    assert caller.count(a)==caller.count(b)==1
    caller=caller.replace(a,'Gfx *func_1517F564(Gfx *commands);').replace(b,'commands = func_1517F564(commands);')
    caller_source=O/'selected-caller-v10.c';assert not caller_source.exists();caller_source.write_text(caller)
    previous=owner.SOURCE;owner.SOURCE='src/game_45B80.c'
    prior=compile_actual(B/'conker/src/game_45B80.c','caller-before-v10',False);prior_copy=O/'caller-before-v10.o';prior_copy.write_bytes(prior.read_bytes())
    after=compile_actual(caller_source,'caller-after-v10',False);after_copy=O/'caller-after-v10.o';after_copy.write_bytes(after.read_bytes());owner.SOURCE=previous
    cnames=set(parse_object(prior_copy)[1]);assert cnames==set(parse_object(after_copy)[1])and len(cnames)==16
    for n in cnames:assert payload(prior_copy,n)==payload(after_copy,n),n
    assert normalized_pools(prior_copy)==normalized_pools(after_copy)
    ctext=pc.emit_padded_assembly(after_copy,B/'conker/retail_layout.us.txt',filename='game_45B80',word_patches_path=rules)
    cobj=assemble(ctext,'selected-caller-v10-padded');assert cobj.read_bytes()==(B/'conker/build/src/game_45B80.c.o').read_bytes()
    report=dict(passed=True,function=FN,raw_words=111,retail_words=111,slot_words=111,frame=48,target_guards=17,direct_retained_words=94,target_omissions=0,target_insertions=0,old_guard_prefix_bytes=len(old),real_raw_and_padded_neighbors_fixed=27,caller_functions_fixed=16,caller_complete_padded_object_byte_equal=True,all_allocatable_pools_fixed=True,retained_GLOBAL_ASM_body_fixed=True,both_complete_padders_equal_independent_original_substitution=True,stale_guard_controls=controls,padded_owner_SHA256=sha(O/'selected-v10-generated.o'),guards_SHA256=sha(rules),source_SHA256=sha(source),caller_source_SHA256=sha(caller_source),source_installed=False,matching_credit=0)
    (O/'objects-qualification-v10.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
