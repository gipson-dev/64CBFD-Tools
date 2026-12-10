"""All semantic controls with the fired unsigned-modulo witnesses included."""
from tools.tests.game_timed_owner_effect_150bdf0c_match_supplement import *

def main():
    dest=O/'controls-v19.json';assert not dest.exists();assert json.loads((O/'supplement-v18.json').read_bytes())['passed']
    root,services,harness,count=prepare(list(cases())+list(unsigned_cases()));rows=[]
    changes=(
      ('timer-zero-is-expired','if (*(s16 *)(record + 0x2C) < 0)','if (*(s16 *)(record + 0x2C) <= 0)'),
      ('tick-direction',' - (u32)D_800BE9E4',' + (u32)D_800BE9E4'),
      ('signed-color-modulo','(u32)func_150ADA20() % 156','func_150ADA20() % 156'),
      ('signed-reset-modulo','(u32)func_150ADA20() % 151','func_150ADA20() % 151'),
      ('wrong-resource','config.resource = 0xAB','config.resource = 0xAA'),
      ('wrong-lifetime','config.lifetime = 1000','config.lifetime = 999'),
      ('wrong-color-range','% 156 + 100','% 155 + 100'),
      ('wrong-timer-range','% 151 + 25','% 150 + 25'),
      ('wrong-selector','record[0xC], 0','0, 0'),
      ('payload-rate-base','+ D_800A0004;','+ D_800A0000;'),
      ('wrong-payload-copy','(u8 *)created + 0x70','(u8 *)created + 0x6C'),
      ('wrong-flags','config.flags14 = 0x31','config.flags14 = 0x30'))
    for label,old,new in changes:
        assert root.count(old)==1,(label,root.count(old))
        row=run_native(root.replace(old,new),services,harness,'negative-v19-'+label,'-O2')
        assert row['exit_code']in range(10,25),(label,row)
        rows.append(dict(name=label,**row))
    variants={
        'early-owner-snapshot':root.replace('    TimedEffectConfig88 config;','    void *earlyOwner = *(void **)(record + 0x28);\n    TimedEffectConfig88 config;').replace('payload.owner = context->owner;','payload.owner = earlyOwner;'),
        'early-rate-snapshot':root.replace('    TimedEffectConfig88 config;','    f32 earlyRate = D_800A0000, earlyBase = D_800A0004;\n    TimedEffectConfig88 config;').replace('* D_800A0000 + D_800A0004;','* earlyRate + earlyBase;')}
    for label,changed in variants.items():
        assert changed!=root
        row=run_native(changed,services,harness,'negative-v19-'+label,'-O2')
        assert row['exit_code']in range(10,25),(label,row)
        rows.append(dict(name=label,**row))
    result=dict(passed=True,effective_C_semantic_negatives=len(rows),controls=rows,cases=count,
        fired_original_RNG_sign_boundary_witnesses_included=True,
        all_compile_and_fail_by_explicit_observable_check=True,no_signal_only_negative_accepted=True,
        initial_v16_ineffective_signed_color_control_not_credited=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)

if __name__=='__main__':main()
