"""Detect loss of a float32 ULP when recovering the detached effect's blend."""
import csv
import struct
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_motion_impact_151b118c_screen import ROOT
from tools.tests import game_motion_impact_151b118c_oracle as guest


def coefficients():
    conker = ROOT / 'conker'
    elf = (conker / 'build/conker.us.elf').read_bytes()
    offset = elf_slot_offset(elf, guest.COEF, 12)
    with (conker / 'conker.us.bin').open('rb') as rom:
        rom.seek(0x24EDB0)
        expected = rom.read(12)
    assert expected == elf[offset:offset + 12]
    return expected


def verify_motion(words, constants):
    """Exercise both impact paths and compare the exposed state at a wider separation."""
    count = 0
    for case in guest.cases():
        initial = guest.fixture(case)
        guest.st(initial, guest.A + 0x40, (case.seed + 32) * 8.0)
        for index, byte in enumerate(constants):
            initial[guest.COEF + index] = byte
        expected, service, result = guest.reference(initial, case)
        actual = guest.Oracle(words, initial, case).run()
        assert actual.service.calls == service.calls, case
        assert actual.r[2] == result, case
        assert guest.public(actual.memory) == guest.public(expected), case
        count += 1
    return count


class MotionPrecisionTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.constants = coefficients()
        with (ROOT / 'conker/conker.us.bin').open('rb') as rom:
            rom.seek(0x1DE63C)
            cls.words = struct.unpack('>187I', rom.read(748))

    def test_linked_motion_callback(self):
        conker = ROOT / 'conker'
        elf = (conker / 'build/conker.us.elf').read_bytes()
        symbols = {name: row[1] for _, name, row, _ in symbol_rows(elf) if name}
        name = 'func_151B118C'
        self.assertEqual(symbols[name], guest.ENTRY)
        offset = elf_slot_offset(elf, guest.ENTRY, 748)
        self.assertEqual(struct.unpack_from('>187I', elf, offset), self.words)
        table = elf_slot_offset(elf, 0x80089CB8, 42 * 4)
        self.assertEqual(struct.unpack_from('>I', elf, table + 16 * 4)[0], guest.ENTRY)
        start = elf_slot_offset(elf, 0x1513D038, 60)
        with (conker / 'conker.us.bin').open('rb') as rom:
            rom.seek(0x16A4E8)
            self.assertEqual(elf[start:start + 60], rom.read(60))
            rom.seek(0x22E778)
            self.assertEqual(elf[table:table + 168], rom.read(168))
        obj = conker / 'build/src/game/generated_1DD500.c.o'
        body, refs = payload(obj, name)
        self.assertEqual(len(refs), 12)
        self.assertEqual(tuple(bound_blob(body, refs, symbols)), self.words)
        with (conker / 'retail_word_patches.us.csv').open() as ledger:
            rows = [r for r in csv.DictReader(ledger) if r['function'] == name]
        self.assertEqual(len(rows), 116)
        self.assertEqual([int(r['insert_after'], 0) for r in rows if r['insert_after']],
                         [0xC7AA0050, 0xC7A6004C])
        self.assertFalse(any(r['omit'].lower() == 'true' for r in rows))

    def test_interpolation_rounding(self):
        case = guest.Case(enabled=0, time=0.0)

        def trailing_x(bits):
            initial = guest.fixture(case)
            guest.st(initial, guest.A + 0x40, 256.0)
            guest.put(initial, guest.COEF, bits)
            result = guest.Oracle(self.words, initial, case).run()
            return guest.read(result.memory, guest.A + 0x40)

        retail = int.from_bytes(self.constants[:4], 'big')
        self.assertEqual(retail, 0x3F34BC6B)
        self.assertEqual(trailing_x(retail), 0x432BFD50)
        # Rounding the constant to 0.706f also changes the last bit of the result.
        self.assertEqual(guest.bits(0.706), retail - 1)
        self.assertEqual(trailing_x(retail - 1), 0x432BFD4F)

    def test_widely_separated_positions(self):
        self.assertEqual(verify_motion(self.words, self.constants), 360)
