"""Verify raw and scheduled multiplayer standings against the US image.

Run from the parent checkout with python3 -m tools.experiments.game_round_151e565c.
The production owner, patch list and build products are read-only inputs.
"""
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile

from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.pad_generated_object import emit_padded_assembly, parse_object
from tools.tests.test_game_round_151e565c import ENTRY, ROOT, TABLE, verify

CONKER = ROOT / 'conker'
OWNER = 'generated_20AE20'
SOURCE = Path('src/game') / (OWNER + '.c')
OBJECT = Path('build/src/game') / (OWNER + '.c.o')
NAME = 'func_151E565C'
DISPATCH = 'jtbl_800ABA38'


def run(*args):
    return subprocess.check_output(args, cwd=CONKER)


def schedule(raw):
    """Reassign IDO registers and schedule the two ranking loops by word index."""
    src = struct.unpack('>578I', raw)
    order = list(range(len(src)))
    # Both ranking paths start at index zero. Share the initialization,
    # rematerialize the -1 sentinel and store it in the end-test delay slot.
    order[79:92] = [139, 79, 80, 81, 82, 86, 30, 85, 87, 83, 89, 88, 84]
    order[92:105] = range(90, 103)
    order[105:115] = [106, 111, 105, 104, 107, 108, 109, 110, 112, 113]
    order[115:140] = range(114, 139)
    order[141:151] = [150, *range(141, 150)]
    # Keep the two score bases through the first tie. Recompute them for
    # the final tie only. Move the early-out increment to the likely branch.
    order[399:403] = [400, 399, 402, 401]
    order[411:428] = [425, *range(415, 425), 412, 413, 411, 426, 414, 427]
    # Annul the next mask test when the first team is eligible.
    order[486] = 501
    order[499:502] = [501, 499, 500]
    words = [src[i] for i in order]

    def rename(start, stop, mapping):
        for i in range(start, stop):
            word = words[i]
            if word >> 26 in (2, 3):
                continue
            for shift in ((21, 16, 11) if word >> 26 == 0 else (21, 16)):
                reg = word >> shift & 31
                words[i] += (mapping.get(reg, reg) - reg) << shift

    # Rotate the four scratch registers across the individual score scan.
    rotate = {14: 15, 15: 24, 24: 25, 25: 14}
    rename(33, 34, rotate)
    rename(41, 79, {3: 4, 4: 3, 11: 12, 9: 10})
    rename(80, 85, {2: 3, 11: 12})
    rename(85, 86, {21: 15})
    rename(86, 87, {14: 2, 2: 3})
    rename(87, 88, {1: 14, 14: 2})
    rename(89, 90, {11: 12})
    rename(90, 91, {1: 14})
    rename(91, 92, {21: 15})
    rename(92, 105, {**rotate, 2: 3, 10: 8})
    rename(105, 138, {5: 10, 10: 8, 2: 7, 9: 5, 8: 6, 7: 4,
                      3: 2, 6: 17, 4: 3, 15: 25, 25: 14})
    for i in (108, 137):
        rename(i, i + 1, {4: 7})  # finish flag spill and reload
    rename(138, 294, {**rotate, 13: 31, 12: 13, 8: 6, 31: 11, 11: 12, 6: 8})
    for i in (143, 156, 250):
        words[i] -= 8
    for i in (285, 290):
        words[i] -= 4
    for i in (291, 298):
        words[i] -= 84

    # Add the prior score before the scaled stat, then add the bonus.
    rename(294, 301, {24: 14, 15: 24, 14: 15})
    rename(301, 358, rotate)
    for i in (124, 300):
        word = words[i]
        assert word >> 26 == 0 and word & 63 == 33
        swap = ((word >> 21) ^ (word >> 16)) & 31
        words[i] ^= (swap << 21) | (swap << 16)

    # Team count, placement cursors and the two score comparisons.
    rename(352, 358, {8: 9})
    rename(358, 396, {8: 9, 9: 10, 11: 12, 6: 8, 25: 8, 24: 14, 15: 25, 14: 24})
    for i in (392, 395):
        rename(i, i + 1, {8: 15})
    rename(394, 395, {25: 3})
    rename(397, 399, {25: 24, 24: 5, 6: 8})
    rename(399, 400, {24: 5})
    rename(400, 401, {14: 25, 15: 3})
    rename(401, 404, {3: 4, 4: 6, 14: 25})
    rename(410, 411, {3: 4, 4: 6})
    rename(411, 412, {6: 8})
    rename(412, 413, {2: 3, 3: 2})
    rename(413, 417, {5: 4, 4: 5, 3: 2})
    rename(417, 421, {14: 24, 25: 15})
    rename(421, 422, {3: 2, 5: 4})
    rename(422, 424, {15: 14, 6: 8, 4: 25})
    rename(424, 425, {24: 15})
    rename(425, 426, {4: 25})
    rename(426, 427, {24: 15, 2: 14})
    rename(427, 429, {2: 14, 15: 25})
    rename(430, 441, {6: 8, 8: 9, 14: 15, 25: 14})

    # Team mask, active count, eligible count and descending placements.
    rename(442, 477, {6: 8, 8: 6, 31: 11, 25: 14, 15: 25, 14: 15})
    rename(479, 561, {3: 4, 4: 3, 6: 8, 7: 6, 25: 14, 15: 25, 14: 15})

    # Retarget local edges after the moves and exchange the likely branches.
    for i, delta in ((39, 1), (102, -1), (107, -1), (136, -1),
                     (142, -1), (419, 3), (421, 3)):
        words[i] += delta
    for i, direction in ((410, 1), (421, -1), (485, 1)):
        words[i] += direction * ((16 << 26) + 1)
    return words, order


def guard_rows(raw, refs):
    words, order = schedule(raw)
    words[336] -= 0x80
    def spec(i):
        if 4*i not in refs:
            return '-'
        row, = refs[4*i]
        return ':'.join(row)
    rows = []
    for i, (a, b) in enumerate(zip(struct.unpack('>578I', raw), words)):
        old, new = spec(i), spec(order[i])
        if i in (334, 336):
            assert new.endswith(':.rodata')
            new = new.replace('.rodata', 'jtbl_800ABA38')
        if a != b or old != new:
            rows.append(f'generated_20AE20,func_151E565C,0x{i*4:X},0x{a:08X},0x{b:08X},'
                        f'{old},{new},Normalize round ranking register lifetimes and loop scheduling,,,false')
    return rows


def check_owner(temp, draft, rom):
    stub = 's32 func_151E565C() {\n    return 0;\n}'
    owner = (CONKER / SOURCE).read_text()
    installed = stub not in owner
    if installed:
        assert owner.count(draft.strip()) == 1
    else:
        assert owner.count(stub) == 1
    source = temp / 'round.c'
    source.write_text(owner.replace(stub, draft))
    compact = temp / 'round.o'
    commands = run('make', '-n', '-W', SOURCE, OBJECT).decode().splitlines()
    compile_line, = [shlex.split(line) for line in commands if line.endswith(' ' + str(SOURCE))]
    assert compile_line[-3] == '-o' and '-O2' in compile_line and '-g3' in compile_line
    run(*compile_line[:-3], '-o', compact, source)

    _, funcs, _ = parse_object(compact)
    raw, refs = payload(compact, NAME)
    assert len(raw) == 578 * 4
    assert [i for i, (w,) in enumerate(struct.iter_unpack('>I', raw)) if w >> 26 == 3] == [
        288, 292, 306, 370]
    pool = temp / 'pool'
    run('mips-linux-gnu-objcopy', '-O', 'binary', '-j', '.rodata', compact, pool)
    targets = struct.unpack_from('>11I', pool.read_bytes(), 0x80)
    table = struct.pack('>11I', *(ENTRY + t - funcs[NAME]['value'] for t in targets))
    assert table == rom[0x2504F8:0x250524]

    # Derive the entire ledger from compact code and its relocations.
    for i, kind, addend in ((334, 'HI16', 0), (336, 'LO16', 0x80)):
        assert refs[i*4] == [('R_MIPS_' + kind, '.rodata')]
        assert struct.unpack_from('>I', raw, i*4)[0] & 0xffff == addend
    expected = guard_rows(raw, refs)
    assert len(expected) == 342
    patches = temp / 'patches.csv'
    rows = (CONKER / 'retail_word_patches.us.csv').read_text().splitlines()
    actual = [r for r in rows if f',{NAME},' in r]
    assert actual == (expected if installed else [])
    if not installed:
        rows.extend(expected)
    patches.write_text('\n'.join(rows) + '\n')
    asm = temp / 'padded.s'
    asm.write_text(emit_padded_assembly(
        compact, CONKER / 'asm/20AE20.s', word_patches_path=patches,
        filename=OWNER, rodata_symbol='jtbl_800AB994'))
    padded = temp / 'padded.o'
    run('mips-linux-gnu-as', '-EB', '-mtune=vr4300', '-march=vr4300',
        '-mabi=32', '-I', 'include', '-o', padded, asm)

    baseline, old_funcs, old_refs = parse_object(CONKER / OBJECT)
    text, new_funcs, new_refs = parse_object(padded)
    assert old_funcs.keys() == new_funcs.keys()
    for name in old_funcs:
        assert old_funcs[name]['value'] == new_funcs[name]['value']
    start = new_funcs[NAME]['value']
    end = start + len(raw)
    assert text[:start] == baseline[:start] and text[end:] == baseline[end:]
    for at in old_refs.keys() | new_refs.keys():
        if not start <= at < end:
            assert old_refs.get(at) == new_refs.get(at), at
    body, bindings = payload(padded, NAME)
    assert len(body) == len(raw)
    for i, kind in ((334, 'HI16'), (336, 'LO16')):
        assert bindings[i*4] == [('R_MIPS_' + kind, DISPATCH)]
    elf = (CONKER / 'build/conker.us.elf').read_bytes()
    symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
    assert symbols[DISPATCH] == 0x80000000 + TABLE
    words = bound_blob(body, bindings, symbols, elf_order=True)
    if installed:
        assert (body, bindings) == payload(CONKER / OBJECT, NAME)
    direct = bound_blob(raw, refs, dict(symbols, **{'.rodata': symbols[DISPATCH] - 0x80}),
                               elf_order=True)
    retail = struct.unpack_from('>578I', rom, 0x212B0C)
    adjusted = struct.pack('>578I', *words)
    assert tuple(words) == retail
    if installed:
        from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
        at = elf_slot_offset(elf, ENTRY, len(raw))
        assert elf[at:at+len(raw)] == rom[0x212B0C:0x213414]
    words = direct
    assert words[0] == retail[0] == 0x27BDFF40
    # Keep the finish flag in a3 until its team-path spill, -1 in s5,
    # and both outer player-count reads in s2. The two aggregation reads
    # still use a different temporary, so check only their bound address.
    for i in (11, 23, 30, 34, 35, 256, 267, 288, 292, 306, 370, 443, 444):
        assert words[i] == retail[i], (i, hex(words[i]), hex(retail[i]))
    for i in (265, 316):
        assert bindings[i * 4] == [('R_MIPS_LO16', 'D_8008FD8C')]
        assert words[i] & 0xffff == retail[i] & 0xffff
    print(len(new_funcs) - 1, 'neighbors unchanged, 11 retail targets, 4 calls aligned')
    matches = sum(a == b for a, b in zip(words, retail))
    assert matches == 237, matches
    print(matches, 'direct matches, 342 guards, 578 scheduled matches')
    return struct.pack('>578I', *direct), adjusted, table


def main():
    if not __debug__:
        raise RuntimeError('The layout audit requires enabled assertions')
    draft = (ROOT / 'tools/tests/fixtures/round_151e565c_candidate.inc').read_text()
    rom = (CONKER / 'conker.us.bin').read_bytes()
    with tempfile.TemporaryDirectory() as directory:
        code, adjusted, table = check_owner(Path(directory), draft, rom)
    from tools.tests.test_game_round_151e565c import cases, replay
    rows = list(cases())
    reference = list(replay(rom[0x212B0C:0x213414], table, rows))
    assert list(replay(adjusted, table, rows)) == reference
    # A stuck completion flag must be visible to the repeated-frame checks.
    mutated = bytearray(adjusted)
    assert struct.unpack_from('>I', mutated, 15*4)[0] == 0x24020001
    mutated[15*4 + 3] = 0
    assert next(replay(bytes(mutated), table, rows[:1])) != reference[0]
    print(verify(draft, code, table), 'frames matched raw, scheduled and native -O0/-O2')


if __name__ == '__main__':
    main()
