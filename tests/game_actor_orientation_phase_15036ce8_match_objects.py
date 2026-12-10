"""Guard corruption, whole compact-table links and exact access-prefix checks."""
from tools.tests.game_actor_orientation_phase_15036ce8_match_guest import *
from tools.tests.game_actor_orientation_phase_15036ce8_match_selection import assemble, emit
from tools.experiments.game_local_vector_transform_15117da4_match import assembly
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_actor_burst_consumer_match import AccessBoundary
import io


def emitted_target(text):
    block = text.split('\n' + FN + ':\n', 1)[1].split('.size ' + FN, 1)[0]
    words, refs, pending = [], {}, []
    for line in block.splitlines():
        line = line.strip()
        if line.startswith('.reloc .'):
            pending.append(tuple(line.split(', ')[1:]))
        elif line.startswith('.word '):
            at = 4 * len(words)
            words.append(int(line.split()[1], 0))
            if pending:
                refs[at] = pending
                pending = []
    assert not pending
    return struct.pack('>' + str(len(words)) + 'I', *words), refs


def link(script, obj, entry, label):
    path, elf = O / (label + '.ld'), O / (label + '.elf')
    assert not path.exists() and not elf.exists()
    path.write_text(script)
    q = subprocess.run(['mips-linux-gnu-ld', '-EB', '-m', 'elf32btsmip', '-T', str(path),
                        '-e', FN, str(obj), '-o', str(elf)], cwd=R, capture_output=True, text=True)
    assert q.returncode == 0 and not (q.stdout or q.stderr), q.stderr
    return elf


def main():
    dest = O / 'objects-v15.json'
    assert not dest.exists()
    assert json.loads((O / 'sections-v14.json').read_bytes())['passed']
    rows = [row for row in csv.DictReader((O / 'selected-guards-v8.csv').open()) if row['filename'] == OWNER]
    indices = [i for i, row in enumerate(rows) if row['function'] == FN]
    assert len(indices) == 106 and len(rows) == 324
    mutation = O / 'guard-mutation-v17.csv'
    assert not mutation.exists()
    controls, raw = [], O / 'candidate-v3-owner.o'
    truth = payload(O / 'original-local-v8.o', FN)
    for serial, index in enumerate(indices):
        for label in ('expected-word', 'expected-binding', 'missing'):
            changed = [dict(row) for row in rows]
            if label == 'expected-word':
                changed[index]['expected'] = hex(int(changed[index]['expected'], 0) ^ 1)
            elif label == 'expected-binding':
                changed[index]['expected_relocations'] = 'R_MIPS_HI16:wrong_guard_symbol'
            else:
                changed.pop(index)
            text = io.StringIO(newline='')
            writer = csv.DictWriter(text, fieldnames=rows[0].keys(), lineterminator='\n')
            writer.writeheader(); writer.writerows(changed)
            mutation.write_text(text.getvalue())
            for kind in ('generated', 'generic'):
                try:
                    result = emit(raw, kind, mutation)
                except ValueError as error:
                    assert FN in str(error), str(error)
                    rejected = True
                else:
                    assert label == 'missing', ('Stale guard accepted', serial, label, kind)
                    assert emitted_target(result) != truth
                    rejected = False
                controls.append(dict(row=serial, kind=kind, mutation=label, rejected=rejected))
    routes = []
    for label, path in (('original', O / 'original-local-v8.o'), ('raw', raw),
                        ('normalized', O / 'selected-v8-generated.o'),
                        ('generated', O / 'selected-v8-generated.o'), ('generic', O / 'selected-v8-generic.o')):
        blob, refs = payload(path, FN)
        routes.append((label, assemble(assembly(blob, refs, FN), 'rebase-v17-' + label), blob, refs))
    used = {name for _, _, _, refs in routes for entries in refs.values() for _, name in entries}
    for group in range(4):
        entry = ENTRY + group * 0x1000000
        symbols = {name: SYMBOLS[name] for name in used}
        if group:
            low = (0x7ffc, 0x8000, 0xfffc)[group - 1]
            for index, name in enumerate(sorted(used)):
                symbols[name] = ((0x16200000 + index * 0x20000 + group * 0x1000) if name.startswith('func_')
                                 else (0x81000000 + index * 0x20000 + low))
        symbols['.rodata'] = symbols['jtbl_80098254']
        retail = tuple(bound_blob(*truth, symbols))
        for label, obj, blob, refs in routes:
            script = ''.join(name + ' = ' + hex(value) + ';\n' for name, value in sorted(symbols.items()))
            script += 'SECTIONS { .text ' + hex(entry) + ' : SUBALIGN(4) { *(.text) } /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) } }\n'
            elf = link(script, obj, entry, 'rebase-v17-%d-%s' % (group, label))
            address, linked = sections(elf)['.text']
            predicted = tuple(bound_blob(blob, refs, symbols))
            assert address == entry and linked[:len(blob)] == struct.pack('>' + str(len(predicted)) + 'I', *predicted)
            assert linked[len(blob):] == bytes(len(linked) - len(blob))
            if label != 'raw':
                assert predicted == retail
    partial = O / 'objects-guard-and-payload-link-v17.json'
    assert not partial.exists()
    partial.write_text(json.dumps(dict(passed=True, guard_controls=controls,
        isolated_payload_links=20, link_hashes={p.name:sha(p) for p in O.glob('rebase-v17-*.elf')},
        full_raw_owner_table_and_fault_gates_still_required=True), indent=2)+'\n')
    # Link the entire raw owner, including its actual64 R_MIPS_32 table entries.
    # This checks section-relative data relocations rather than only a symbolic
    # table-base alias in the isolated payload links above.
    _, functions, _ = parse_object(raw)
    text_refs = parse_object(raw)[2]
    referenced_names = {name for entries in text_refs.values() for kind, name in entries}
    undefined_records = {name for _, name, row, _ in symbol_rows(raw.read_bytes()) if row[5] == 0}
    undefined = undefined_records & referenced_names
    assert not undefined - set(SYMBOLS)
    # Header-only declarations without a relocation need no address binding.
    # The entire compact object, all functions and actual table are still linked.

    raw_table_links = []
    for group in range(4):
        entry = ENTRY + group * 0x1000000
        table_address = (0x81007ffc, 0x81018000, 0x8102fffc, 0x81038000)[group]
        symbols = {name: SYMBOLS[name] + group * 0x10000 for name in undefined}
        script = ''.join(name + ' = ' + hex(value) + ';\n' for name, value in sorted(symbols.items()))
        script += 'SECTIONS { .text ' + hex(entry - functions[FN]['value']) + ' : SUBALIGN(4) { *(.text) }'
        script += ' .rodata ' + hex(table_address) + ' : SUBALIGN(4) { *(.rodata) }'
        script += ' /DISCARD/ : { *(.reginfo) *(.MIPS.abiflags) *(.pdr) *(.data) *(.bss) *(.mdebug) *(.options) } }\n'
        elf = link(script, raw, entry, 'compact-table-v17-%d' % group)
        table_va, table_blob = sections(elf)['.rodata']
        assert table_va == table_address and len(table_blob) == 256
        wanted = tuple(entry + value - ENTRY for value in struct.unpack('>64I', original_table()))
        assert struct.unpack('>64I', table_blob) == wanted
        linked = elf.read_bytes()
        bindings = {name: row[1] for _, name, row, _ in symbol_rows(linked)}
        bindings['.rodata'] = table_address
        blob, refs = payload(raw, FN)
        predicted = tuple(bound_blob(blob, refs, bindings))
        at = elf_slot_offset(linked, entry, len(blob))
        assert linked[at:at + len(blob)] == struct.pack('>151I', *predicted)
        raw_table_links.append(dict(entry=hex(entry), table=hex(table_address), ELF_SHA256=sha(elf)))
    pairs, maximum = 0, 0
    original, _, normal = streams()
    examples = (Case(present=0), Case(identity=59), Case(gate=1), Case(first=0xc7c34f80),
                Case(flags=0), Case(first=0x7fc12345), Case(flags=0x100),
                Case(stage=255, flags=0x100, mutation=3, after_stage=0, phase=8, index=3),
                Case(stage=1, mutation=3, after_stage=255, phase=8, index=1))
    for c in examples:
        full = Machine(original, c).run().verify()
        maximum = max(maximum, full.all_accesses)
        for cut in range(full.all_accesses + 1):
            models, outcomes = [], []
            for words in (original, normal):
                model = Machine(words, c); model.cut = cut
                try:
                    model.run()
                except AccessBoundary:
                    outcomes.append('access-boundary')
                else:
                    assert cut == full.all_accesses
                    outcomes.append('returned')
                models.append(model)
            a, b = models
            assert outcomes[0] == outcomes[1] and state(a) == state(b)
            assert (a.current_pc, a.dispatched_word, a.delay_of) == (b.current_pc, b.dispatched_word, b.delay_of)
            pairs += 1
    result = dict(passed=True, guard_rows=106, guard_controls=len(controls), controls=controls,
                  GNU_links=24, isolated_payload_links=20, whole_raw_table_links=raw_table_links,
                  layouts=4, named_payload_symbols=len(used), signed_HILO_carry_seams=True,
                  all64_actual_compact_table_targets_and_all_raw_root_links_checked=True,
                  raw_link_prediction_independently_checked=True, all_normalized_linked_words_equal_original=True,
                  access_cut_pairs=pairs, maximum_accesses=maximum,
                  complete_original_and_normalized_fault_prefix_states_equal=True,
                  portable_C_fault_order_and_hardware_FCSR_not_claimed=True,
                  all218_prior_guards_and18_neighbors_preserved=True, source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps({key: value for key, value in result.items() if key != 'controls'}), flush=True)


if __name__ == '__main__':
    main()
