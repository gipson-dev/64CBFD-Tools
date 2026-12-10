"""Effective ordinary C descriptor, argument, payload and return controls."""
from tools.tests.game_pulse_model_constructor_151b5bf0_match_native import *

def main():
    dest=O/'controls-v11.json';assert not dest.exists();assert json.loads((O/'native-v10.json').read_bytes())['passed']
    root,service,harness,count=prepare();rows=[]
    changes=(
        ('sentinel-duration','if (duration == -1)','if (duration == 0)',1),
        ('default-duration','descriptor.duration = 300','descriptor.duration = 301',1),
        ('duration-direction','descriptor.duration = duration + step','descriptor.duration = duration - step',1),
        ('duration-mode-flag','descriptor.flags = 0xB988','descriptor.flags = 0xB908',1),
        ('missing-velocity-flag','descriptor.flags |= 0x20','descriptor.flags |= 0',1),
        ('missing-angular-flag','descriptor.flags |= 0x40','descriptor.flags |= 0',1),
        ('wrong-boolean-flag','descriptor.flags |= 1;','descriptor.flags |= 2;',1),
        ('wrong-global-scale','D_800AA430 * baseScale','baseScale * baseScale',1),
        ('wrong-field04-lane','descriptor.field04 = field04','descriptor.field04 = field4C',1),
        ('wrong-step','step = 256 >> shift','step = 512 >> shift',2),
        ('wrong-ratio','255 / step','254 / step',1),
        ('wrong-resource','descriptor.resource = 2','descriptor.resource = 4',1),
        ('wrong-slot','sizeof(payload), slot, context','sizeof(payload), 0, context',1),
        ('wrong-phase-scale','payload.baseScale = baseScale','payload.baseScale = 0.0f',1),
        ('wrong-angular-vector','descriptor.angularVelocity = *angularVelocity','descriptor.angularVelocity = *rotation',1),
        ('interior-result','    return created;','    return created == NULL ? NULL : (u8 *)created + 0x170;',1),
        ('wrong-checksum-combine','checksum += *cursor;','checksum ^= *cursor;',1),
        ('wrong-checksum-shift','checksum <<= 1;','checksum <<= 2;',1),
        ('wrong-checksum-bound','cursor < end','cursor + 1 < end',1),
        ('wrong-checksum-expected','checksum != 0x80D2D760','checksum != 0x80D2D762',1),
        ('missing-checksum-flag','D_8008FDA8 = -1','D_8008FDA8 = 0x5a',1))
    for label,old,new,n in changes:
        assert root.count(old)==n,(label,root.count(old))
        row=run_native(root.replace(old,new),service,harness,'negative-v11-'+label,'-O2')
        assert row['exit_code']in range(10,24),(label,row)
        rows.append(dict(name=label,**row))
    result=dict(passed=True,effective_C_semantic_negatives=len(rows),cases=count,controls=rows,
        all_compile_and_fail_explicit_observable_checks=True,no_signal_only_or_word_shape_rejections=True,
        source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)

if __name__=='__main__':main()
