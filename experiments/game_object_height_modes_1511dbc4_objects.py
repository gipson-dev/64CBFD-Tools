"""Check both full padders against the frozen owner and independent retail ASM."""
import json, shutil, sys
from tools.experiments import game_object_height_modes_1511dbc4_match as p
from tools import pad_generated_object as pg
sys.modules['pad_generated_object'] = pg
from tools import pad_c_object as pc

OWNER = 'generated_142560'
GUARDS = p.B / 'conker/retail_word_patches.us.csv'
ASM = p.B / 'conker/asm/142560.s'

def assemble(text, label):
    path = p.O / (label + '.s')
    obj = path.with_suffix('.o')
    if path.exists() or obj.exists():
        assert path.read_bytes() == text.encode() and obj.is_file()
        return obj
    path.write_bytes(text.encode())
    q = p.subprocess.run(['mips-linux-gnu-as', '-EB', '-mtune=vr4300', '-march=vr4300',
                          '-mabi=32', '-I', 'conker/include', '-o', str(obj), str(path)],
                         cwd=p.R, capture_output=True, text=True)
    (p.O / (label + '-as.log')).write_bytes((q.stdout + q.stderr).encode())
    assert q.returncode == 0 and not q.stderr, q.stderr[-2000:]
    return obj

def emit(kind, obj, override=None):
    args = dict(word_patches_path=GUARDS, function_objects=override)
    if kind == 'generated':
        return pg.emit_padded_assembly(obj, ASM, filename=OWNER, **args)
    text = pc.emit_padded_assembly(obj, p.B / 'conker/retail_layout.us.txt', OWNER, **args)
    # Generic layout omits local jump exports. Restore original names and
    # offsets only; never add, omit, or replace an instruction for comparison.
    start, end, functions, original_labels = pg.parse_retail_slice(ASM)
    labels = {address - start: names for address, names in original_labels.items()}
    seen, offset, lines = set(), 0, []
    for line in text.splitlines():
        if offset in labels and offset not in seen and line.startswith(('.word ', '.reloc ', '.space ')):
            for name in labels[offset]:
                lines.extend(('.globl ' + name, name + ':'))
            seen.add(offset)
        if line.startswith('.space '):
            end = offset + int(line.split()[1].rstrip(','), 0)
            # Some original jump exports lie inside a placeholder's zero gap.
            # Split only that zero-filled gap to retain names at exact offsets.
            for at in sorted(i for i in labels if offset < i < end):
                lines.append('.space 0x%X, 0' % (at - offset))
                offset = at
                for name in labels[at]:
                    lines.extend(('.globl ' + name, name + ':'))
                seen.add(at)
            if offset != end:
                lines.append('.space 0x%X, 0' % (end - offset))
            offset = end
            continue
        lines.append(line)
        if line.startswith('.word '):
            offset += 4
    assert seen == set(labels)
    return '\n'.join(lines) + '\n'

def main():
    selected = p.O / 'selected-owner.o'
    source = p.O / 'selected-source.c'
    row = json.loads((p.O / 'candidate04-report.json').read_bytes())
    assert row['raw_exact'] and row['frame'] == 40 and not row['changed_neighbors'] and row['pools_fixed']
    assert p.sha(p.O / 'candidate04.o') == row['raw_object_sha256']
    assert p.sha(p.O / 'candidate04-source.c') == row['source_sha256']
    if selected.exists() or source.exists():
        assert p.sha(selected) == p.MANIFEST['selected_raw_sha256'] and p.sha(source) == p.MANIFEST['selected_sha256']
        assert source.read_bytes() == (p.O / 'candidate04-source.c').read_bytes().replace(b"/* Update the object's four-mode height state and retained phase. */", b"/* Update the object's four-mode angle state and retained phase. */").replace(b'void *allocate_memory(s32, s32, s32, s32);', b's32 allocate_memory(s32, s32, s32, s32);').replace(b'existing = allocate_memory(16, 1, 0, 0);', b'existing = (f32 *)allocate_memory(16, 1, 0, 0);')
    else:
        shutil.copyfile(p.O / 'candidate04.o', selected)
        shutil.copyfile(p.O / 'candidate04-source.c', source)
    assert p.same_functions(p.O / 'candidate04.o', selected, set()) == 84
    assert p.normalized_pools(p.O / 'candidate04.o') == p.normalized_pools(selected)
    outputs = []
    truth = p.payload(p.O / 'original-target.o', p.FN)
    for kind in ('generated', 'generic'):
        before = assemble(emit(kind, p.O / 'before.o'), 'before-' + kind)
        assert before.read_bytes() == (p.B / 'conker/build/src/game/generated_142560.c.o').read_bytes()
        after = assemble(emit(kind, selected), 'selected-' + kind)
        independent = assemble(emit(kind, p.O / 'before.o', {p.FN: p.O / 'original-target.o'}),
                               'original-substitution-' + kind)
        assert after.read_bytes() == independent.read_bytes()
        assert p.payload(after, p.FN) == truth == p.payload(selected, p.FN)
        assert p.same_functions(before, after, {p.FN}) == 83
        assert p.normalized_pools(before) == p.normalized_pools(after)
        outputs.append(after)
    assert outputs[0].read_bytes() == outputs[1].read_bytes()
    report = dict(function=p.FN, source_sha256=p.sha(source), raw_object_sha256=p.sha(selected),
                  padded_object_sha256=p.sha(outputs[0]), raw_words=117, retail_words=117,
                  frame=40, raw_byte_exact=True, guard_rows_added=0, insertions=0, omissions=0,
                  all83_neighbor_bodies_bindings_and_pools_fixed=True,
                  both_complete_padders_equal=True, independent_original_substitution_equal=True,
                  generic_comparison_original_jump_label_exports=sum(len(v) for v in pg.parse_retail_slice(ASM)[3].values()),
                  generic_overlay_changes_no_words=True, source_installed=False, matching_credit=0,
                  actual_Make_gate='pending', whole_image_gate='pending', execution_and_ABI_gates='pending')
    (p.O / 'objects-screen.json').write_bytes((json.dumps(report, indent=2) + '\n').encode())
    print(json.dumps(report), flush=True)

if __name__ == '__main__':
    main()
