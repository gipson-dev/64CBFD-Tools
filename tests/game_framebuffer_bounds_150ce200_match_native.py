"""Full SDK32 gate with varying live record addresses and every original check."""
from tools.tests.game_framebuffer_bounds_150ce200_match_native_base import *
from tools.tests.game_framebuffer_bounds_150ce200_match_native_fixture import varied_records

def main():
    dest=O/'native-v57.json';assert not dest.exists()
    assert json.loads((O/'guest-v24.json').read_bytes())['passed']
    head,root,support,count=prepare();support=varied_records(support)
    old='fill(&storage,sizeof(storage),c->seed);'
    assert support.count(old)==1
    support=support.replace(old,'fill(&storageInstances[0],sizeof(storageInstances[0]),c->seed);fill(&storageInstances[1],sizeof(storageInstances[1]),c->seed);')
    old='  for(i=0;i<sizeof(matrixStorage);i++)if(matrixStorage[i]!=(u8)(i*13+c->seed*19+165))return 14;'
    new=old+'\n  if(storageAddress!=&storageInstances[n&1])return 15;\n  for(i=0;i<sizeof(storageInstances[0]);i++)if(((u8*)&storageInstances[(n&1)^1])[i]!=(u8)(i*13+c->seed*19+165))return 15;'
    assert support.count(old)==1;support=support.replace(old,new)
    profiles=[]
    for opt in('-O0','-O2','-O3'):
        row=build_run(head,root,support,'native-v57-'+opt[1:],opt)
        assert row['exit']==0,row
        profiles.append(row);print(json.dumps(dict(stage='native_positive',cases=count,**row)),flush=True)
    controls={'inverted_state':root.replace('->interaction_state == 0','->interaction_state != 0'),'inverted_identity':root.replace('payload->identity !=','payload->identity =='),'cleared_all_flags':root.replace('payload->enabled &= ~1','payload->enabled = 0'),'wrong_enable_bit':root.replace('payload->enabled |= 1','payload->enabled |= 2'),'wrong_selector':root.replace('(u8)D_80082FA4','(u8)(D_80082FA4 + 1)'),'wrong_matrix_offset':root.replace('+ 0xD00','+ 0xD04'),'wrong_first_X':root.replace('payload->projected[0] - halfWidth','payload->projected[0] + halfWidth'),'wrong_last_Y':root.replace('payload->projected[1] + halfHeight','payload->projected[1] - halfHeight'),'wrong_upper_X_limit':root.replace('291.0f','290.0f')}
    negatives=[]
    for label,body in controls.items():
        assert body!=root
        row=build_run(head,body,support,'native-v57-bad-'+label,'-O2')
        assert row['exit']==11,(label,row)
        negatives.append(dict(control=label,**row));print(json.dumps(dict(stage='ordinary_negative',control=label,exit=row['exit'])),flush=True)
    result=dict(passed=True,cases_per_profile=count,profiles=profiles,effective_defined_C_negative_controls=len(negatives),negative_controls=negatives,ordinary_exit11_required_no_signal_credit=True,guest_only_undefined_C_float_to_signed_conversion_cases_excluded=True,actual_SDK_struct127_and_0x8F0_payload=True,typed_point_union_and_helper_ABI_observed=True,all_original_value_and_canary_assertions_retained=True,both_live_records_protected_including_inactive_record=True,record_address_varies_each_case=True,test_fixture_index_volatile_only_no_product_hints=True,strict_aliasing_LTO_and_all_trap_UBSan_checks_enabled=True,helpers_inline_eligible_no_provider_attributes=True,helpers_are_typed_observers_not_actual_deep_implementations=True,singleton_fixture_optimized_object_size_failure_retained_without_credit=True,source_SHA256=sha(SELECTED),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k not in('profiles','negative_controls')}),flush=True)
if __name__=='__main__':main()
