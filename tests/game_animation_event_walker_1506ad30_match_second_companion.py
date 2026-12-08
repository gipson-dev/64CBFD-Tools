from tools.experiments.game_animation_event_walker_1506ad30_match import *
def main():
    dest=O/'second-companion-v53.json';assert not dest.exists()
    source_name='src/game/generated_A9260.c';accepted=(TOOLROOT/'experiments/game_player_position_setup_15005818_match.py').read_text();tree=ast.parse(accepted);ns=dict(globals(),SOURCE=source_name)
    for name in('commands','compile_actual'):
        node=next(n for n in tree.body if isinstance(n,ast.FunctionDef)and n.name==name);code=ast.get_source_segment(accepted,node)
        code=code.replace("'pad_c_object.py'in rows[-2][1]","any(v in rows[-2][1]for v in('pad_c_object.py','pad_generated_object.py'))")
        exec(compile(code,'<qualified-second-caller-actual-Make>','exec'),ns)
    baseline=ns['compile_actual'](B/'conker'/source_name,'second-caller-baseline-v53');before=O/'second-caller-baseline-v53-owner.o';assert not before.exists();before.write_bytes(baseline.read_bytes())
    t=(B/'conker'/source_name).read_text();declaration='extern f32 func_1506AD30(struct127 *actor, f32 frame, s32 mode);';store='*(f32 *)&actor->padB4 = state->frame;'
    assert t.count(declaration)==t.count(store)==1
    source=O/'second-caller-source-v53.c';assert not source.exists();source.write_text('#include <ultra64.h>\n#include "'+(O/'candidate-v32-structs.h').relative_to(C).as_posix()+'"\n'+
      t.replace(declaration,declaration.replace('s32 mode','u8 mode')).replace(store,'actor->animationFrame = state->frame;'))
    new=ns['compile_actual'](source,'second-caller-v53');after=O/'second-caller-v53-owner.o';assert not after.exists();after.write_bytes(new.read_bytes())
    n=same_functions(before,after);assert normalized_pools(before)==normalized_pools(after)
    padded=[]
    for label in('second-caller-baseline-v53','second-caller-v53'):
        rows=json.loads((O/(label+'-commands.json')).read_bytes())['expanded_frozen_recipe'];assert len(rows)==3
        for row in rows[1:]:
            q=subprocess.run(row,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr
        obj=C/rows[-1][rows[-1].index('-o')+1];saved=O/(label+'-padded.o');assert not saved.exists();saved.write_bytes(obj.read_bytes());padded.append(saved)
    expected=B/'conker/build/src/game/generated_A9260.c.o';assert padded[0].read_bytes()==padded[1].read_bytes()==expected.read_bytes()
    result=dict(passed=True,source='conker/'+source_name,qualified_changes=['event-walker declaration s32 to u8','previous-frame store through new SDK union member'],
      raw_functions_identical=n,pools_identical=True,complete_padded_owner_byte_identical=True,actual_Make_cc_pad_assemble_both_variants=True,
      previous_only_one_semantic_C_caller_claim_corrected=True,current_semantic_C_callers=['generated_A9260.c','generated_B21B0.c'],
      two_timeline_call_sites_and_one_placement_call_site_covered=True,remaining_fourth_site_in_GLOBAL_ASM_parent=True,
      source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
