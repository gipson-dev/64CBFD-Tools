"""Account for all raw owner sections, symbols, masks and the new owned table."""
from tools.experiments.game_actor_emission_pair_150b0348_match import *
import ast
def gpr_decoder():
    s=(B/'tools/tests/game_actor_effect_dispatch_151c9ba0_match_interfaces.py').read_text();node=next(n for n in ast.parse(s).body if isinstance(n,ast.FunctionDef)and n.name=='gpr_effects');scope={}
    exec(compile(ast.get_source_segment(s,node),'<frozen-GPR-operands>','exec'),scope);return scope['gpr_effects']
from collections import Counter
from tools.experiments.game_actor_classifier_candidates import sections
from tools.pad_generated_object import ELF_HEADER, SECTION_HEADER, read_c_string


def header_names(path):
    data = path.read_bytes()
    header = ELF_HEADER.unpack_from(data)
    headers = [SECTION_HEADER.unpack_from(data, header[6] + i * header[11]) for i in range(header[12])]
    strings_header = headers[header[13]]
    strings = data[strings_header[4]:strings_header[4] + strings_header[5]]
    return header, headers, [read_c_string(strings, entry[0]) for entry in headers]


def masks(blob):
    effects = gpr_decoder()
    gp, fp = set(), set()
    for word in struct.unpack('>' + str(len(blob) // 4) + 'I', blob):
        if word>>26==0 and word&63==13:
            assert word in (0x0007000d,0x0006000d);reads,writes=set(),set()
        else:reads,writes=effects(word)
        gp |= reads | writes
        op, rs, rt, fs, fd, fn = word >> 26, word >> 21 & 31, word >> 16 & 31, word >> 11 & 31, word >> 6 & 31, word & 63
        if op in (49, 57):
            fp.add(rt)
        elif op in (53, 61):
            fp |= {rt, rt + 1}
        elif op == 17:
            if rs in (0, 4):
                fp.add(fs)
            elif rs == 17:
                pass
            else:
                assert rs in (16, 17, 20), hex(word)
                fp.add(fs)
                if rs == 17:
                    fp.add(fs + 1)
                if fn in (0, 1, 2, 3, 50, 60, 62):
                    fp.add(rt)
                    if rs == 17:
                        fp.add(rt + 1)
                if fn < 48:
                    fp.add(fd)
                    if rs == 17 and fn != 32:
                        fp.add(fd + 1)
    mask = lambda registers: sum(1 << register for register in registers)
    return mask(gp), mask(fp), mask(fp | {register ^ 1 for register in fp})


def main():
    dest = O / 'sections-v14.json'
    assert not dest.exists()
    assert json.loads((O / 'neighbor-screen-v8.json').read_bytes())['passed']
    old, new = O / 'baseline-v2-owner.o', O / 'candidate-v7-owner.o'
    left, right = sections(old), sections(new)
    assert set(right)==set(left)
    before, fs, br = parse_object(old)
    after, gs, ar = parse_object(new)
    assert set(fs) == set(gs) and len(fs) == 18
    assert same_functions(old, new, (FN,)) == 17
    gaps = []
    for blob, functions, refs in ((before, fs, br), (after, gs, ar)):
        end, gap = 0, 0
        for name, symbol in sorted(functions.items(), key=lambda row: row[1]['value']):
            start, stop = symbol['value'], symbol['value'] + symbol['size']
            assert end <= start < stop <= len(blob)
            assert not any(blob[end:start])
            gap += start - end
            end = stop
        assert not any(blob[end:])
        gap += len(blob) - end
        for offset in refs:
            assert sum(symbol['value'] <= offset < symbol['value'] + symbol['size'] for symbol in functions.values()) == 1
        gaps.append(gap)
    changed = {name for name in left if left[name] != right[name]}
    assert changed <= {'.text', '.symtab', '.strtab', '.rel.text', '.options', '.reginfo', '.mdebug', '.shstrtab'}, changed
    registers = []
    for section, blob in ((left, before), (right, after)):
        gp, actual_fp, paired_fp = masks(blob)
        words = struct.unpack('>6I', section['.reginfo'][1])
        assert words[0] == gp
        assert actual_fp & ~words[2] == 0 and words[2] & ~paired_fp == 0, (words, actual_fp, paired_fp)
        assert section['.options'][1][:8] == b'\x01\x20\x00\x00\x00\x00\x00\x00'
        assert section['.options'][1][8:] == section['.reginfo'][1]
        registers.append(dict(words=list(words), actual_GPR_mask=gp, actual_FPR_mask=actual_fp,
                              conservative_FPR_companion_bits=words[2] & ~actual_fp))
    assert registers[0]['words'][1] == registers[1]['words'][1] == 0
    assert registers[0]['words'][3:] == registers[1]['words'][3:]
    tables = []
    new_externals = set()
    allowed={'D_8009F7E0', 'D_8009F7DC', 'D_8009F7F8', 'D_8009F7A4', 'func_15153634', 'D_8009F790', 'D_8009F7EC', 'D_8009F7F0', 'D_8009F7E8', 'D_8009F7F4', 'func_15152190', 'D_8009F7E4', 'D_8009F7FC', 'D_8009F800'}
    prior_externals={name for _,name,row,_ in symbol_rows(old.read_bytes())if name and row[5]==0}
    expected_externals=allowed-prior_externals
    all_symbols = []
    orphan_strings=[]
    for path, functions, selected in ((old, fs, False), (new, gs, True)):
        ss = sections(path)
        header, headers, names = header_names(path)
        pool = ss['.strtab'][1]
        covered = bytearray(len(pool))
        covered[0] = 1
        result, external, symbol_rows_seen = [], {}, []
        sym_header = headers[names.index('.symtab')]
        for position, name, row, _ in symbol_rows(path.read_bytes()):
            index = (position - sym_header[4]) // 16
            start = row[0]
            encoded = name.encode() + b'\0'
            assert pool[start:start + len(encoded)] == encoded
            covered[start:start + len(encoded)] = b'\x01' * len(encoded)
            fields = list(row[1:])
            section = names[row[5]] if row[5] < len(names) else 'reserved:' + str(row[5])
            fields[-1] = section
            symbol_rows_seen.append((name, row, index))
            if row[5] == 0 and name:
                external[name] = fields
            if row[3] & 15 == 4:
                assert Path(name).name == ('candidate-v7.c' if selected else 'generated_DC6B0.c')
                name = '<measured-C-source>'
            if name in functions:
                assert fields[:2] == [functions[name]['value'], functions[name]['size']]
                fields[0] = 0
                if name == FN:
                    fields[1] = 0
            elif row[3] & 15 == 3 and name == '.text':
                assert fields[:2] == [0, len(ss['.text'][1])]
                fields[1] = 0
            if selected and row[5] == 0 and name in expected_externals:
                new_externals.add(name)
                assert fields[0]==0 and fields[2]==(17 if name.startswith('D_') else 18) and fields[3]==0 and fields[-1]==''
                assert fields[1]==(20 if name in ('D_8009F790','D_8009F7A4')else 4 if name.startswith('D_')else 0)
                continue
            result.append((name, tuple(fields)))
        orphan=[];start=0
        while start<len(pool):
            stop=pool.index(0,start);value=pool[start:stop]
            if value and not all(covered[start:stop+1]):
                assert not any(covered[start:stop+1]),('Partially referenced string',start,value)
                orphan.append(value.decode('ascii'));covered[start:stop+1]=bytes([1])*(stop-start+1)
            start=stop+1
        assert orphan==['_asmpp_func1','func_150AF200','_asmpp_func1_asm_start','func_151149AC','_asmpp_func1_asm_end']
        orphan_strings.append(orphan)
        assert all(flag or pool[i] == 0 for i, flag in enumerate(covered))
        # The shared named-symbol iterator intentionally omits unnamed records.
        # Account for them separately rather than treating its last field (a
        # string-file offset) as a symbol index.
        for index in range(sym_header[5] // 16):
            row = struct.unpack_from('>IIIBBH', ss['.symtab'][1], index * 16)
            if row[0] != 0:
                continue
            section = names[row[5]] if row[5] < len(names) else 'reserved:' + str(row[5])
            fields = list(row[1:]); fields[-1] = section
            if row[3] & 15 == 3 and section == '.text':
                assert fields[:2] == [0, len(ss['.text'][1])]; fields[1] = 0
            result.append(('<unnamed>', tuple(fields)))
            symbol_rows_seen.append(('', row, index))
        tables.append(Counter(result))
        all_symbols.append((header, headers, names, symbol_rows_seen, external))
    # Some expected target globals may already occur in a previous neighbor.
    old_external = set(all_symbols[0][4])
    assert not old_external & new_externals, old_external & new_externals
    assert tables[0] == tables[1], dict(before_only=list((tables[0] - tables[1]).items()), after_only=list((tables[1] - tables[0]).items()))
    assert set(all_symbols[1][4]) - old_external == new_externals
    assert not old_external - set(all_symbols[1][4])
    old_header, old_headers, old_names, _, _ = all_symbols[0]
    new_header, new_headers, new_names, _, _ = all_symbols[1]
    assert old_header[:6] == new_header[:6] and old_header[7:12] == new_header[7:12]
    byname = lambda headers, names: dict(zip(names, headers))
    old_h, new_h = byname(old_headers, old_names), byname(new_headers, new_names)
    for name in old_h:
        a, b = old_h[name], new_h[name]
        assert a[1:4] == b[1:4] and a[8:] == b[8:], ('section flags/alignment', name)
        assert (old_names[a[6]] if a[6] else '') == (new_names[b[6]] if b[6] else ''), ('section link', name)
        if a[1] == 18:
            assert old_names[a[7]] == new_names[b[7]], ('relocation target section', name)
        elif a[1] != 2:
            assert a[7] == b[7]
    for header, headers, names, entries, external in all_symbols:
        info = headers[names.index('.symtab')][7]
        # symbol_rows omits the null record; ELF sh_info includes its index.
        assert all((row[3] >> 4 == 0) == (index < info) for name, row, index in entries)
    assert orphan_strings[0]==orphan_strings[1]
    assert any(name=="func_151149AC"for entries in br.values()for kind,name in entries)
    result = dict(passed=True, functions=18,unchanged_asm_processor_orphan_string_records=orphan_strings,all_orphan_bytes_explicitly_accounted=True, all17_neighbors_unchanged=True, prior36_guards_unchanged=True,
                  complete_text_and_zero_gap_accounting=True, zero_gap_bytes=gaps,
                  every_text_relocation_owned_by_one_function=True,
                  no_new_pool_or_table_bytes=True,
                  complete_symbol_records_and_string_bytes_accounted=True, new_target_externals=sorted(new_externals),
                  section_header_flags_alignment_and_symbolic_links_accounted=True,
                  ELF_object_header_changes_only_layout_and_section_count=True,
                  register_masks=registers, GPR_masks_equal_actual_operands=True,
                  FPR_allocation_bits_all_actual_or_conservative_companions=True,
                  conservative_bits_not_claimed_as_executed_operands=True,
                  options_exactly_repeat_reginfo_with_fixed_header=True,
                  all_other_register_and_GP_fields_fixed=True,
                  added_sections=[], changed_common_sections=sorted(changed),
                  debug_mdebug_changes_explicit=True, source_installed=False, matching_credit=0)
    dest.write_text(json.dumps(result, indent=2) + '\n')
    print(json.dumps(result), flush=True)


if __name__ == '__main__':
    main()
