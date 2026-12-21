"""Build the round-ranking draft in isolation and verify its retail switch layout.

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


def check_owner(temp, draft, rom):
    stub = 's32 func_151E565C() {\n    return 0;\n}'
    owner = (CONKER / SOURCE).read_text()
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

    # The owner's default .rodata base belongs to another switch. Bind this
    # pair directly and remove the compact section offset from the load.
    patches = temp / 'patches.csv'
    rows = (CONKER / 'retail_word_patches.us.csv').read_text().rstrip('\n') + '\n'
    for i, kind, addend in ((334, 'HI16', 0), (336, 'LO16', 0x80)):
        at = i * 4
        reloc = 'R_MIPS_' + kind
        assert refs[at] == [(reloc, '.rodata')]
        word, = struct.unpack_from('>I', raw, at)
        assert word & 0xffff == addend
        rows += (f'{OWNER},{NAME},0x{at:X},0x{word:08X},0x{word-addend:08X},'
                 f'{reloc}:.rodata,{reloc}:{DISPATCH},Bind round mode table,,,false\n')
    patches.write_text(rows)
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
    assert words == bound_blob(raw, refs, dict(symbols, **{'.rodata': symbols[DISPATCH] - 0x80}),
                               elf_order=True)
    retail = struct.unpack_from('>578I', rom, 0x212B0C)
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
    assert matches >= 237, matches
    print(matches, 'of 578 words match')
    return struct.pack('>578I', *words), table


def main():
    if not __debug__:
        raise RuntimeError('The layout audit requires enabled assertions')
    draft = (ROOT / 'tools/tests/fixtures/round_151e565c_candidate.inc').read_text()
    rom = (CONKER / 'conker.us.bin').read_bytes()
    with tempfile.TemporaryDirectory() as directory:
        code, table = check_owner(Path(directory), draft, rom)
    print(verify(draft, code, table), 'frames matched US MIPS and native -O0/-O2')


if __name__ == '__main__':
    main()
