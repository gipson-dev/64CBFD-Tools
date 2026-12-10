"""Effective defined C negatives using the immutable original-execution goldens."""
from tools.tests.game_randomized_model_burst_15152190_match_native import *
def main():
    dest=O/'controls-v16.json';assert not dest.exists()
    assert json.loads((O/'native-v14.json').read_bytes())['passed'];root,harness,golden,count=prepare()
    changes={
      'count_skip_last':('while (remaining != 0)','while (remaining > 1)'),
      'count_missing_base':(' + (u32)input->count;',' + 0U;'),
      'default_one':('descriptor.field00 = 1.0f;','descriptor.field00 = 2.0f;'),
      'reset_persistent_default':('while (remaining != 0) {','while (remaining != 0) { descriptor.field00 = 1.0f;'),
      'mode_flag':('0x100000U : 0U','0x200000U : 0U'),
      'base_flags':('| 0x29E8U','| 0x29E9U'),
      'default_byte':('descriptor.field61 = 8;','descriptor.field61 = 7;'),
      'default_half':('descriptor.field74 = 21;','descriptor.field74 = 20;'),
      'angle_base':('+ input->angle);','+ input->pitch);'),
      'rotation_factor':('descriptor.rotation[1] = func_150ADA68() * 360.0f;','descriptor.rotation[1] = func_150ADA68() * 180.0f;'),
      'speed_base':('sample * input->speedRange + input->speed,','sample * input->speedRange + input->vertical,'),
      'spread':('descriptor.field40[0] = sample * (input->spread + input->spread) - input->spread;','descriptor.field40[0] = sample * input->spread - input->spread;'),
      'vertical':('sample * input->verticalRange + input->vertical;','sample * input->verticalRange + input->speed;'),
      'duration':('+ input->lifetime);','+ input->angle);'),
      'radius':('angle, pitch, radius, descriptor.position','angle, pitch, 1.0f, descriptor.position'),
      'position':('descriptor.position[2] += input->position[2];','descriptor.position[2] += input->position[0];'),
      'first_table_entry':('selected = random % (u32)variants;','selected = 0;'),
      'resource':('descriptor.resource = (s16)resources[selected];','descriptor.resource = 0;'),
      'late_resource':('descriptor.resource = (s16)resources[selected];\n        sample = func_150ADA68();','sample = func_150ADA68();\n        descriptor.resource = (s16)resources[selected];'),
      'scale_table':('scales[selected] *','1.0f *'),
      'scale_copy':('descriptor.field08 = descriptor.field0C;','descriptor.field08 = 1.0f;'),
      'model_kind':('(&descriptor, 3, 255, 0, priority, context)','(&descriptor, 4, 255, 0, priority, context)'),
      'model_value':('(&descriptor, 3, 255, 0, priority, context)','(&descriptor, 3, 254, 0, priority, context)'),
      'priority':('(&descriptor, 3, 255, 0, priority, context)','(&descriptor, 3, 255, 0, 0, context)'),
      'context':('(&descriptor, 3, 255, 0, priority, context)','(&descriptor, 3, 255, 0, priority, 0)'),
      'stop_on_NULL':('func_15132A4C(&descriptor, 3, 255, 0, priority, context);','if (func_15132A4C(&descriptor, 3, 255, 0, priority, context) == NULL) return;')}
    rows=[]
    for name,(old,new)in changes.items():
      assert root.count(old)==1,(name,root.count(old))
      r=run_native(root.replace(old,new),harness,golden,'negative-v16-'+name,'-O2')
      assert 11<=r['exit_code']<=22,(name,r)
      rows.append(dict(name=name,exit=r['exit_code'],executable_SHA256=r['executable_SHA256']))
    result=dict(passed=True,ordinary_defined_C_negatives=len(rows),all_compile=True,all_fail_explicit_protocol_checks=True,
      no_signal_timeout_or_invalid_memory_credit=True,cases=count,controls=rows,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
