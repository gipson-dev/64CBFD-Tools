"""Check the view direction frame, bindings and allowed scheduling changes."""
from pathlib import Path
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


def instruction_role(word):
    """Keep the operation, integer registers and addressing mode fixed."""
    opcode = word >> 26
    base = (word >> 21) & 31
    if opcode in (49, 57):
        # The heading spill moves from sp + 40 to sp + 36.
        if base == 29 and (word & 0xffff) == 40:
            word -= 4
        return word & ~0x1f0000
    if opcode == 17:
        if base in (0, 4):
            return word & ~0xf800
        if base in (16, 20):
            return word & 0xffe0003f
    return word


class ViewDirectionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2] / 'conker'
        cls.image = (cls.root / 'build/conker.us.elf').read_bytes()
        cls.raw, cls.refs = payload(cls.root / 'build/src/game/generated_487D0.c.o', 'func_1501B320')

    def test_linked_slot_and_constants(self):
        with (self.root / 'conker.us.bin').open('rb') as rom:
            for address, offset, size in ((0x1501B320, 0x487D0, 800), (0x80096910, 0x23B3D0, 16)):
                rom.seek(offset)
                start = elf_slot_offset(self.image, address, size)
                self.assertEqual(self.image[start:start + size], rom.read(size))

    def test_calls_and_frame(self):
        self.assertEqual(struct.unpack_from('>I', self.raw)[0], 0x27BDFFB8)
        self.assertEqual(len(self.refs), 26)
        calls = {offset // 4: symbol for offset, entries in self.refs.items()
                 for kind, symbol in entries if kind == 'R_MIPS_26'}
        self.assertEqual(calls, {75: 'func_15048A70', 105: 'func_15048A70', 152: 'sinf',
                                 156: 'cosf', 164: 'sinf', 169: 'cosf'})

    def test_register_and_schedule_guards(self):
        schedule = list(range(200))
        schedule[79], schedule[82] = 82, 79
        schedule[171:192] = [172, 173, 175, 176, 177, 178, 179, 180, 181, 182, 183,
                             184, 185, 171, 186, 187, 174, 189, 190, 191, 188]
        self.assertEqual(sorted(schedule), list(range(200)))
        words = list(struct.unpack('>200I', self.raw))
        with (self.root / 'retail_word_patches.us.csv').open(newline='') as f:
            guards = [r for r in csv.DictReader(f) if r['function'] == 'func_1501B320']
        self.assertEqual(len(guards), 80)
        for row in guards:
            self.assertFalse(row['insert_after'])
            self.assertEqual(row['omit'], 'false')
            i = int(row['offset'], 0) // 4
            self.assertEqual(words[i], int(row['replacement'], 0))
            words[i] = int(row['expected'], 0)
            for key, index in [('expected', i), ('replacement', schedule.index(i))]:
                entries = self.refs.get(4 * schedule[index], [])
                spec = ':'.join(entries[0]) if entries else '-'
                self.assertEqual(row[key + '_relocations'], spec)
        target = struct.unpack('>200I', self.raw)
        for i, j in enumerate(schedule):
            self.assertEqual(instruction_role(words[i]), instruction_role(target[j]), i)

    def test_relocated_object(self):
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(self.image) if n}
        start = elf_slot_offset(self.image, 0x1501B320, 800)
        self.assertEqual(tuple(bound_blob(self.raw, self.refs, symbols)),
                         struct.unpack_from('>200I', self.image, start))
