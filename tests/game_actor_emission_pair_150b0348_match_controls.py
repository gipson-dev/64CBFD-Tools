"""Ordinary defined C negatives must compile and fail explicit protocol checks."""
from tools.tests.game_actor_emission_pair_150b0348_match_native import *
def main():
    dest=O/'controls-v11.json';assert not dest.exists()
    assert json.loads((O/'native-v10.json').read_bytes())['passed'];root,harness,count=prepare()
    changes={
        'snapshot_height':(' + 30.0f;',' + 31.0f;'),
        'snapshot_z':('*(f32 *)(actor + 0x1C)','*(f32 *)(actor + 0x14)'),
        'emission_count':('emission.count = 10;','emission.count = 11;'),
        'emission_range':('emission.countRange = 7;','emission.countRange = 8;'),
        'emission_kind':('emission.kind = 108;','emission.kind = 107;'),
        'emission_resource':('emission.field06 = 0x5103;','emission.field06 = 0x5102;'),
        'emission_header':('emission.header = 0x200005;','emission.header = 0x200004;'),
        'emission_speed':('emission.field50 = 25.0f;','emission.field50 = 24.0f;'),
        'emission_flags':('emission.flags = 0x40E07;','emission.flags = 0x40E06;'),
        'emission_byte':('emission.field61 = -1;','emission.field61 = 0;'),
        'first_mode':('(&emission, 255, priority, context)','(&emission, 254, priority, context)'),
        'first_priority':('(&emission, 255, priority, context)','(&emission, 255, 0, context)'),
        'first_context':('(&emission, 255, priority, context)','(&emission, 255, priority, 0)'),
        'lost_snapshot':('burst.position = position;','burst.position.unk0 = *(f32 *)(actor + 0x14); burst.position.unk4 = *(f32 *)(actor + 0x18) + 30.0f; burst.position.unk8 = *(f32 *)(actor + 0x1C);'),
        'reused_mutated_packet':('burst.position = position;','burst.position = emission.position;'),
        'burst_count':('burst.count = 36;','burst.count = 35;'),
        'burst_pitch':('burst.pitch = -40;','burst.pitch = -39;'),
        'burst_vertical':('burst.vertical = D_8009F7F0;','burst.vertical = D_8009F7F4;'),
        'burst_spread':('burst.spread = D_8009F800;','burst.spread = D_8009F7FC;'),
        'burst_lifetime':('burst.lifetime = 34;','burst.lifetime = 33;'),
        'resource_array':('(&burst, D_8009F790, D_8009F7A4,','(&burst, D_8009F790 + 1, D_8009F7A4,'),
        'scale_array':('(&burst, D_8009F790, D_8009F7A4,','(&burst, D_8009F790, D_8009F7A4 + 1,'),
        'array_count':(', 5, 65.0f, 0, priority, context)',', 4, 65.0f, 0, priority, context)'),
        'burst_height':(', 5, 65.0f, 0, priority, context)',', 5, 64.0f, 0, priority, context)'),
        'burst_mode':(', 5, 65.0f, 0, priority, context)',', 5, 65.0f, 1, priority, context)'),
        'burst_priority':(', 5, 65.0f, 0, priority, context)',', 5, 65.0f, 0, 0, context)'),
        'burst_context':(', 5, 65.0f, 0, priority, context)',', 5, 65.0f, 0, priority, 0)'),
    }
    rows=[]
    for name,(old,new)in changes.items():
        assert root.count(old)==1,(name,root.count(old))
        r=run_native(root.replace(old,new),harness,'negative-v11-'+name,'-O2')
        assert 10<=r['exit_code']<=16,(name,r)
        rows.append(dict(name=name,exit=r['exit_code'],executable_SHA256=r['executable_SHA256']))
    result=dict(passed=True,ordinary_defined_C_negatives=len(rows),all_compile=True,
        all_fail_explicit_protocol_checks=True,no_signal_or_invalid_memory_rejection_credit=True,
        baseline_cases_per_profile=count,controls=rows,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
