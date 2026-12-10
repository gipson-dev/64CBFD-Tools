"""Defined semantic mutations must compile and fail explicit observable checks."""
from tools.tests.game_actor_burst_150aeeb0_match_native import *
def main():
    dest=O/'controls-v23.json';assert not dest.exists();assert json.loads((O/'native-v22.json').read_bytes())['passed']
    root,harness,count=prepare();rows=[]
    changes=(
        ('attempt-cap','remaining = 30','remaining = 29'),
        ('ignored-failure','if (result == NULL)','if (result != NULL)'),
        ('render-mode','render.field04 = 1','render.field04 = 2'),
        ('render-resource','render.field08 = 0x160600','render.field08 = 0x160601'),
        ('render-kind','render.field1D = 9','render.field1D = 8'),
        ('request-mode','request.field0E = 1','request.field0E = 2'),
        ('payload-kind','payload.kind = 8','payload.kind = 9'),
        ('alpha-shift','>> 5) << 6','>> 6) << 6'),
        ('payload-flags','payload.field18 = 40','payload.field18 = 8'),
        ('yaw-mask','yaw &= 255','yaw &= 127'),
        ('pitch-range','% 21U','% 20U'),
        ('pitch-quarter','(u8)(pitch - 64)','(u8)(pitch - 63)'),
        ('speed-scale','* 5.0f + 10.0f','* 4.0f + 10.0f'),
        ('radial-radius','100.0f * yawCos','99.0f * yawCos'),
        ('vertical-jitter','* 15.0f','* 14.0f'),
        ('particle-count','% 7U + 3','% 6U + 3'),
        ('lifetime','% 26U + 35','% 25U + 35'),
        ('size-range','* 6.0f + 2.0f','* 5.0f + 2.0f'),
        ('velocity-sign','-speed * pitchCos','speed * pitchCos'),
        ('factory-selector','&payload, 0, 1, 3, 0','&payload, 0, 1, 2, 0'),
        ('lost-flags','&render, 0, flags, 0','&render, 0, 0, 0'))
    variants=[]
    for label,old,new in changes:
        assert root.count(old)==1,(label,root.count(old));variants.append((label,root.replace(old,new)))
    old='        payload.kind = 8;';assert old in root
    variants.append(('reinitialized-defaults-in-loop',root.replace('        do {','        do {\n            payload.kind = 8;')))
    for label,changed in variants:
        row=run_native(changed,harness,'negative-v23-'+label,'-O2');assert row['exit_code']in range(10,22),(label,row)
        rows.append(dict(name=label,**row))
    result=dict(passed=True,effective_C_semantic_negatives=len(rows),cases=count,controls=rows,all_compile_and_fail_explicit_checks=True,no_signal_only_or_undefined_memory_controls=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)
if __name__=='__main__':main()
