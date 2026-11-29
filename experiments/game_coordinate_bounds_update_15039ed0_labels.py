"""Restore only frozen exported labels in generic padder output.

The layout CSV has no interior jump labels. This task-local metadata adapter
derives their exact section offsets from the frozen production object; it does
not obtain instructions, replacements or spacing from the generated padder.
"""
from pathlib import Path
from tools.experiments import game_coordinate_bounds_update_15039ed0_packet as target_packet
from collections import defaultdict
import re
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_actor_classifier_candidates import sections

def restore(text,frozen):
    frozen=Path(frozen);labels=defaultdict(list)
    for _,name,fields,_ in symbol_rows(frozen.read_bytes()):
        if name.startswith('.L'):
            assert fields[2:]==(0,16,0,1),(name,fields)
            labels[fields[1]].append(name)
    assert sum(map(len,labels.values()))==49
    result=[];position=0;emitted=set()
    def emit():
        for name in labels.get(position,[]):
            if name not in emitted:result.extend(['.globl '+name,name+':']);emitted.add(name)
    for line in text.splitlines():
        emit()
        space=re.fullmatch(r'\.space\s+(0x[0-9A-Fa-f]+|[0-9]+),\s*0',line)
        if space:
            end=position+int(space[1],0)
            for target in sorted(i for i in labels if position<i<end):
                result.append(f'.space 0x{target-position:X}, 0');position=target;emit()
            if end>position:result.append(f'.space 0x{end-position:X}, 0');position=end
        else:
            result.append(line)
            if line.startswith('.word '):
                assert re.fullmatch(r'\.word\s+0x[0-9A-Fa-f]{8}',line),line
                position+=4
            elif line.startswith(('.align','.balign','.p2align','.byte','.half','.short','.long','.quad','.ascii')):
                raise AssertionError(('Unqualified size directive',line))
    emit();assert emitted=={name for names in labels.values()for name in names}
    assert position==len(sections(frozen)['.text'][1])
    return '\n'.join(result)+'\n'
