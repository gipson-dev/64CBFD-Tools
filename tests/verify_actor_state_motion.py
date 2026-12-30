"""Check the current actor motion handler independently of the frozen study."""
import csv
import struct
import tempfile
from pathlib import Path

from tools.experiments import game_actor_state_motion_150b12fc_match as study
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.primary_object import compile_primary


def verify(work, source, ledger, raw):
    game = study.ROOT / 'conker'
    name = 'func_150B12FC'
    fitted = payload(game / 'build/src/game/generated_DE5A0.c.o', name)
    code, refs = raw
    assert len(code) == len(fitted[0]) == 392
    assert refs == fitted[1] and len(refs) == 11
    with ledger.open() as stream:
        rows = [r for r in csv.DictReader(stream) if r['function'] == name]
    assert [int(r['offset'], 0) // 4 for r in rows] == [
        5, 21, 34, 38, 39, 40, 41, 42, 43, 74, 77, 78, 79, 80]
    adjusted = bytearray(code)
    for row in rows:
        offset = int(row['offset'], 0)
        assert offset % 4 == 0 and offset not in refs
        assert row['expected_relocations'] == row['replacement_relocations'] == '-'
        assert not row['insert_after'] and row['omit'] == 'false'
        assert struct.unpack_from('>I', code, offset)[0] == int(row['expected'], 0)
        struct.pack_into('>I', adjusted, offset, int(row['replacement'], 0))
    assert adjusted == fitted[0]

    # Use the study's independent oracles in a fresh process with live inputs.
    study.OUT = work
    elf_path = game / 'build/conker.us.elf'
    baseline = work / 'baseline/conker/build'
    baseline.mkdir(parents=True)
    (baseline / elf_path.name).symlink_to(elf_path)
    from tools.tests import game_actor_state_motion_150b12fc_guest as guest
    from tools.tests import game_actor_state_motion_150b12fc_symbolic as symbolic
    from tools.tests import game_actor_state_motion_150b12fc_native as native

    text = source.read_text()
    start = text.index('void ' + name + '(struct127 *actor) {')
    study.MANIFEST['body'] = text[start:text.index('\n}', start) + 2]
    rom = (game / 'conker.us.bin').read_bytes()
    elf = elf_path.read_bytes()

    def linked(address, size):
        pos = elf_slot_offset(elf, address, size)
        return elf[pos:pos + size]

    assert struct.unpack('>I', linked(0x80086030, 4))[0] == guest.ENTRY
    caller = 0x1504AB00
    offset = caller - 0x15000000 + 0x2D4B0
    window = rom[offset:offset + 56]
    assert linked(caller, 56) == window
    (work / 'original-caller-window.bin').write_bytes(window)
    programs = dict(raw=bound_blob(code, refs, guest.S),
                    fitted=bound_blob(*fitted, guest.S),
                    linked=struct.unpack('>98I', linked(guest.ENTRY, 392)),
                    retail=struct.unpack('>98I', rom[0xDE7AC:0xDE934]))
    guest.streams = lambda: programs
    assert len(symbolic.proof(raw, fitted)['paths']) == 6
    # The likely branch executes the duplicated load at 54 and lands at 58.
    # Its other path jumps from 55 to 64, leaving word 57 unreachable.
    for words in programs.values():
        assert words[53] == 0x45020004 and words[55] == 0x10000008
        assert words[54] == words[57]
    assert guest.main()['unexecuted_original_words'] == [57]
    guest.callers()
    guest.faults()
    print((work / 'callers.json').read_text())
    print((work / 'faults.json').read_text())
    native.main()


if __name__ == '__main__':
    if not __debug__:
        raise RuntimeError('Assertions required')
    root = study.ROOT / 'conker'
    path = 'src/game/generated_DE5A0.c'
    with tempfile.TemporaryDirectory() as tmp:
        verify(Path(tmp), root / path, root / 'retail_word_patches.us.csv',
               compile_primary(root, path, study.FUNCTION)[:2])
