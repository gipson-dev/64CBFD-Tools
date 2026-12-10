"""Defined C mutations must compile and fail actual lane/value/lifetime checks."""
from tools.tests.game_directed_model_150b0094_match_native import *
def main():
    dest=O/'controls-v15.json';assert not dest.exists();assert json.loads((O/'native-v12.json').read_bytes())['passed']
    root,harness,count=prepare();changes=(
        ('reverse-x','end->unk0 - start->unk0','start->unk0 - end->unk0',1),
        ('reverse-y','end->unk4 - start->unk4','start->unk4 - end->unk4',1),
        ('reverse-z','end->unk8 - start->unk8','start->unk8 - end->unk8',1),
        ('normalizer-gate','if (func_15145128(&direction, &direction, &length, &reciprocalLength))','if (!func_15145128(&direction, &direction, &length, &reciprocalLength))',1),
        ('copied-endpoint','descriptor.position = *start','descriptor.position = *end',1),
        ('scalar-sign','descriptor.field0C = D_8009F7D8','descriptor.field0C = -D_8009F7D8',1),
        ('speed','* 80.0f','* 79.0f',3),
        ('orientation-input','func_15145974(&descriptor.velocity,','func_15145974(&direction,',1),
        ('rotation-z','descriptor.rotation.unk8 = 0.0f','descriptor.rotation.unk8 = 1.0f',1),
        ('model-flags','descriptor.flags = 0x19A0','descriptor.flags = 0x19A1',1),
        ('duration','descriptor.duration = 300','descriptor.duration = 301',1),
        ('resource','descriptor.resource = 210','descriptor.resource = 211',1),
        ('descriptor-kind','descriptor.field58 = 7','descriptor.field58 = 6',1),
        ('spatial-pointer','descriptor.spatialLeaf = NULL','descriptor.spatialLeaf = &direction',1),
        ('mode-byte','descriptor.field61 = 8','descriptor.field61 = 9',1),
        ('phase-step','descriptor.field72 = 1','descriptor.field72 = 2',1),
        ('phase-extent','descriptor.field74 = 255','descriptor.field74 = 254',1),
        ('tail-word','descriptor.field78 = 0','descriptor.field78 = 1',1),
        ('factory-resource','(u8 *)&descriptor, 3, 255','(u8 *)&descriptor, 4, 255',1),
        ('factory-payload-size','NULL, 4, priority, context','NULL, 5, priority, context',1),
        ('lost-factory-priority','NULL, 4, priority, context','NULL, 4, 0, context',1),
        ('initial-payload','payload.zero = 0','payload.zero = 1',1),
        ('wrong-copy-destination','memcpy(attachment, &payload.zero, 4)','memcpy(&created, &payload.zero, 4)',1),
        ('callback-index','&payload, 1, 8, priority','&payload, 2, 8, priority',1),
        ('callback-size','&payload, 1, 8, priority','&payload, 1, 4, priority',1),
        ('lost-callback-priority','&payload, 1, 8, priority','&payload, 1, 8, 0',1))
    variants=[]
    for label,old,new,n in changes:assert root.count(old)==n,(label,root.count(old));variants.append((label,root.replace(old,new)))
    old='            *attachment = func_151B7328(&payload, 1, 8, priority, context);';assert root.count(old)==1
    variants.append(('reload-mutated-payload-owner-after-callback',root.replace(old,'            {\n                u8 *result = func_151B7328(&payload, 1, 8, priority, context);\n                *(u8 **)(payload.owner + 0x170) = result;\n            }')))
    rows=[]
    for label,source in variants:
        row=run_native(source,harness,'negative-v15-'+label,'-O2');assert row['exit_code']in range(10,24),(label,row)
        rows.append(dict(name=label,**row))
    result=dict(passed=True,effective_C_semantic_negatives=len(rows),cases=count,controls=rows,all_compile_and_fail_explicit_checks=True,no_signal_only_or_invalid_memory_controls=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)
if __name__=='__main__':main()
