"""Ordinary defined C mutations must fail actual observable service checks."""
from tools.tests.game_actor_edge_effect_150bd740_match_native import *
def main():
    dest=O/'controls-v20.json';assert not dest.exists();assert json.loads((O/'native-v14.json').read_bytes())['passed']
    root,harness,count=prepare();rows=[]
    changes=(
        ('wrong-matrix-gate','actor + 0x1D4) != NULL','actor + 0x1D4) == NULL',1),
        ('wrong-first-input','firstInput = D_8009FF40','firstInput = D_8009FF70',1),
        ('wrong-second-input','secondInput = D_8009FF70','secondInput = D_8009FFA0',1),
        ('wrong-third-input','thirdInput = D_8009FFA0','thirdInput = D_8009FF40',1),
        ('wrong-first-delta-sign','third[2].axis[0] - second[2].axis[0]','third[2].axis[0] + second[2].axis[0]',1),
        ('wrong-first-delta-point','third[2].axis[1] - second[2].axis[1]','third[1].axis[1] - second[2].axis[1]',1),
        ('wrong-second-delta-sign','third[3].axis[1] - second[3].axis[1]','third[3].axis[1] + second[3].axis[1]',1),
        ('wrong-second-delta-point','third[3].axis[2] - second[3].axis[2]','third[3].axis[2] - second[2].axis[2]',1),
        ('wrong-random-scale','func_150ADA68() * 6.0f','func_150ADA68() * 5.0f',2),
        ('wrong-random-base','* 6.0f + 14.0f','* 6.0f + 13.0f',2),
        ('wrong-selector','sampleCount, 13, 0, 0.0f','sampleCount, 12, 0, 0.0f',2),
        ('wrong-first-start','func_1514C470(first[2].axis[0]','func_1514C470(first[1].axis[0]',1),
        ('wrong-first-end','first[3].axis[2],\n                      sampleCount','first[0].axis[2],\n                      sampleCount',1),
        ('wrong-second-start','func_1514C470(first[3].axis[0]','func_1514C470(first[2].axis[0]',1),
        ('wrong-second-end','first[0].axis[2],\n                      sampleCount','first[3].axis[2],\n                      sampleCount',1),
        ('wrong-second-direction','0.0f, &secondDirection, flags','0.0f, flags ? &firstDirection : &secondDirection, flags',1),
        ('lost-first-flags','0.0f, &firstDirection, flags','0.0f, &firstDirection, 0',1),
        ('lost-second-flags','0.0f, &secondDirection, flags','0.0f, &secondDirection, 0',1))
    variants=[]
    for label,old,new,n in changes:
        assert root.count(old)==n,(label,root.count(old));variants.append((label,root.replace(old,new)))
    old='                         *(u8 **)(actor + 0x1D4));'
    assert root.count(old)==3
    cached=root.replace('    f32 sampleCount;','    f32 sampleCount;\n    u8 *cachedMatrix;',1).replace('        firstInput = D_8009FF40;','        cachedMatrix = *(u8 **)(actor + 0x1D4);\n        firstInput = D_8009FF40;',1).replace(old,'                         cachedMatrix);')
    variants.append(('cached-matrix-across-transforms',cached))
    for label,changed in variants:
        assert changed!=root;row=run_native(changed,harness,'negative-v20-'+label,'-O2')
        assert row['exit_code']in range(10,24),(label,row)
        rows.append(dict(name=label,**row))
    result=dict(passed=True,effective_C_semantic_negatives=len(rows),cases=count,controls=rows,all_compile_and_fail_explicit_checks=True,no_signal_only_shape_or_undefined_memory_controls=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps({k:v for k,v in result.items()if k!='controls'}),flush=True)
if __name__=='__main__':main()
