"""Ordinary C semantic negatives, independent of compiler word shape."""
from tools.tests.game_actor_effect_dispatch_151c9ba0_match_native import *

def main():
    dest=O/'controls-v19.json';assert not dest.exists()
    assert json.loads((O/'native-v18.json').read_bytes())['passed']
    root,reset,harness,count=prepare();controls=[]
    changes=(
      ('cached-attached-slot','func_151C9ED4(owner);\n    slot = owner->unk3D0->unk65;','slot = owner->unk3D0->unk65;\n    func_151C9ED4(owner);'),
      ('signed-kind','kind = D_800CC2D0[slot - 1].id;','kind = (s8)D_800CC2D0[slot - 1].id;'),
      ('missing-kind-8a','kind == 0x23 || kind == 0x8A','kind == 0x23'),
      ('no-op-18-lost','    case 18:\n',''),
      ('command35-order','func_151C9F38(owner, 1, 1, -1, 255);\n        func_151CA6A0(owner, 0);','func_151CA6A0(owner, 0);\n        func_151C9F38(owner, 1, 1, -1, 255);'),
      ('selector-254','func_151C9F38(owner, 1, 1, -1, 255);','func_151C9F38(owner, 1, 1, -1, 254);'),
      ('mode-gate-reversed','D_80082FA0 == 0','D_80082FA0 != 0'),
      ('reset-omitted','    func_151C9ED4(owner);','    ;'),
      ('wrong-override-command','command = 27;','command = 26;'))
    for label,old,new in changes:
        assert root.count(old)==1,(label,root.count(old))
        row=run_native(root.replace(old,new),reset,harness,'negative-v19-'+label,'-O2')
        assert row['exit_code']in range(10,23),row
        controls.append(dict(name=label,**row))
    result=dict(passed=True,effective_C_semantic_negatives=len(controls),controls=controls,native_cases=count,
                ordinary_C_compiles_not_word_shape_rejections=True,no_signal_only_negative_accepted=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
