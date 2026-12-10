"""Bind the owned switch and qualify exact complete-owner normalization."""
from tools.experiments.game_actor_orientation_phase_15036ce8_match import *
import io,re
from tools import pad_generated_object as pg
sys.modules['pad_generated_object'] = pg
from tools import pad_c_object as pc
from tools.experiments.game_local_vector_transform_15117da4_match import restore_labels


def assemble(text, label):
    source, obj = O / (label + '.s'), O / (label + '.o')
    assert not source.exists() and not obj.exists()
    source.write_text(text)
    q = subprocess.run(['mips-linux-gnu-as', '-EB', '-mtune=vr4300', '-march=vr4300',
                        '-mabi=32', '-I', 'conker/include', '-o', str(obj), str(source)],
                       cwd=R, capture_output=True, text=True)
    assert q.returncode == 0 and not (q.stdout or q.stderr), q.stderr
    return obj


def emit(path, kind, guards, overrides=None):
    options = dict(filename=OWNER, word_patches_path=guards, function_objects=overrides or {})
    if kind == 'generated':
        return pg.emit_padded_assembly(path, B / 'conker/asm/64120.s', **options)
    return restore_labels(pc.emit_padded_assembly(path, B / 'conker/retail_layout.us.txt', **options),
                          B / 'conker/asm/64120.s')


def main():
    dest = O / 'selection-v8.json'
    assert not dest.exists()
    for name in ('baseline-qualified-v2', 'inventory-v4', 'neighbor-screen-v7'):
        assert json.loads((O / (name + '.json')).read_bytes())['passed'], name
    local_original = re.sub(r'^\s*jlabel (\S+)\s*$', r'\1:', (O / 'original-target.s').read_text(), flags=re.M)
    # Private source labels are local here, so GAS resolves local branches.
    # Both padders restore the retail exported labels in the complete owner.
    original_text = ('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n' +
                     local_original + '\n.size ' + FN + ',.-' + FN + '\n')
    original = O / 'original-local-v8.o'
    if original.exists():
        assert (O / 'original-local-v8.s').read_text() == original_text
    else:
        original = assemble(original_text, 'original-local-v8')
    raw = O / 'candidate-v3-owner.o'
    a, refs = payload(raw, FN)
    b, tr = payload(original, FN)
    x, y = struct.unpack('>151I', a), struct.unpack('>147I', b)
    bound, truth = tuple(bound_blob(a, refs, SYMBOLS)), tuple(bound_blob(b, tr, SYMBOLS))
    assert truth == struct.unpack('>147I', (O / 'original-target.bin').read_bytes())
    fp = lambda values: [word for word in values if word >> 26 in (49, 57) or
                         (word >> 26 == 17 and word >> 21 & 31 != 8)]
    assert fp(bound) == fp(truth), 'FP operations or ordered FP memory words changed'
    assert bound[0] == 0x27bdffa8 and truth[0] == 0x27bdff88
    assert bound[-3] == 0x27bd0058 and truth[-3] == 0x27bd0078
    omitted = {i for i in range(len(x)) for kind, name in refs.get(4 * i, [])
               if name in ('func_150379DC', 'func_15038620') and kind in ('R_MIPS_HI16', 'R_MIPS_LO16')}
    assert omitted == {103, 104, 126, 127}, omitted
    mapped = [i for i in range(len(x)) if i not in omitted]
    assert len(mapped) == len(y)
    # These are two closed symbol-address materializations used only by their
    # immediate jalr. Their measured link bindings become direct JAL relocations.
    for first, call, final in ((103, 115, 113), (126, 140, 136)):
        assert x[first] == 0x3c190000 and x[first + 1] == 0x27390000
        assert x[call] == 0x0320f809 and y[final] >> 26 == 3
        assert mapped[final] == call
        for word in x[first + 2:call]:
            assert (word >> 21 & 31) != 25 and (word >> 16 & 31) != 25
    # Source has only the actual locals. The checked stream expands the private
    # frame by32 and moves its three real integer homes; no padding local is added.
    head = (B / 'conker/retail_word_patches.us.csv').read_bytes()
    fields = next(csv.reader(io.StringIO(head.decode())))
    out = io.StringIO(newline='')
    writer = csv.DictWriter(out, fieldnames=fields, lineterminator='\n')
    rows = []
    spec = lambda rr: ';'.join(kind + ':' + name for kind, name in rr) or '-'
    for i, word in enumerate(x):
        is_omitted = i in omitted
        index = i - sum(old < i for old in omitted)
        retail = word if is_omitted else y[index]
        replacement_refs = [] if is_omitted else tr.get(4 * index, [])
        if not is_omitted and (word, refs.get(4 * i, [])) == (retail, replacement_refs):
            continue
        row = dict(filename=OWNER, function=FN, offset=hex(4 * i), expected=hex(word),
                   replacement=hex(retail), expected_relocations=spec(refs.get(4 * i, [])),
                   replacement_relocations=spec(replacement_refs),
                   note='Normalize orientation phase private homes and integer schedule; relax closed typed calls; bind owned switch; preserve FP order',
                   insert_after='', insert_after_relocations='', omit='true' if is_omitted else 'false')
        writer.writerow(row)
        rows.append(row)
    assert 0 < len(rows) <= len(x) and sum(row['omit'] == 'true' for row in rows) == 4
    guards = O / 'selected-guards-v8.csv'
    assert not guards.exists()
    guards.write_bytes(head + out.getvalue().encode())
    (O / 'guard-suffix-v8.csv').write_bytes(out.getvalue().encode())
    routes = {}
    for kind in ('generated', 'generic'):
        before = assemble(emit(O / 'baseline-v2-owner.o', kind, B / 'conker/retail_word_patches.us.csv'), 'baseline-v8-' + kind)
        assert before.read_bytes() == (B / ('conker/build/' + SOURCE + '.o')).read_bytes()
        reference = assemble(emit(O / 'baseline-v2-owner.o', kind, B / 'conker/retail_word_patches.us.csv', {FN: original}), 'original-substitution-v8-' + kind)
        selected = assemble(emit(raw, kind, guards), 'selected-v8-' + kind)
        assert selected.read_bytes() == reference.read_bytes()
        assert payload(selected, FN) == (b, tr)
        assert same_functions(before, selected, (FN,)) == 18
        assert normalized_pools(before) == normalized_pools(selected)
        routes[kind] = dict(object=selected.name, SHA256=sha(selected))
    assert routes['generated']['SHA256'] == routes['generic']['SHA256']
    result = dict(passed=True, raw_words=151, retail_words=147, raw_frame=88, retail_frame=120,
                  same_index_direct_bound_words=34,
                  mapped_direct_bound_words=sum(bound[i] == truth[j] for j, i in enumerate(mapped)),
                  expected_word_rows=len(rows), insertions=0, omissions=4,
                  omitted_indices=sorted(omitted), closed_typed_call_relaxations=2,
                  raw_local_table_bound_to_existing_original_table=True, original_switch_entries=64,
                  all_FP_operations_and_FP_memory_words_preserve_order_and_bits=True,
                  real_private_home_offsets_raw=dict(queryKind=68, firstPass=76, followingPass=72, savedRA=60),
                  real_private_home_offsets_retail=dict(queryKind=64, firstPass=112, followingPass=88, savedRA=60),
                  private_frame_expansion=32, no_added_padding_locals_or_register_hints=True,
                  whole_owner_equals_independent_original_substitution=True,
                  all18_neighbors_and218_prior_guards_and_final_pools_unchanged=True,
                  raw256_byte_table_fully_owned_and_audited_separately=True, routes=routes,
                  private_lifetime_ABI_guest_native_controls_and_image_gates_still_required=True,
                  source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
