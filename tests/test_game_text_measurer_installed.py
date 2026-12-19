"""Exercise the installed text measurer with the retail font and icon helpers."""
import itertools
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

from tools.pad_generated_object import parse_object
from tools.tests import test_game_text_measurer_recovery as oracle


class InstalledTextMeasurerTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.root = Path(__file__).resolve().parents[2]
        conker = cls.root / 'conker'
        rom = (conker / 'conker.us.bin').read_bytes()
        elf = (conker / 'build/conker.us.elf').read_bytes()
        cls.table = rom[oracle.lookup.TABLE_ROM:oracle.lookup.TABLE_ROM + 96]
        cls.connected = {}
        for helper, count in ((oracle.lookup, 65), (oracle.metrics, 115)):
            offset = oracle.elf_slot_offset(elf, helper.ENTRY, 4 * count)
            words = struct.unpack_from('>%dI' % count, elf, offset)
            if words != struct.unpack_from('>%dI' % count, rom, helper.ROM):
                raise AssertionError('helper mismatch at %08X' % helper.ENTRY)
            cls.connected.update({helper.ENTRY + 4*i: w for i, w in enumerate(words)})

        target = 'build/src/game/generated_6E770.c.o'
        plan = subprocess.check_output(['make', '-Bn', target], cwd=conker, text=True)
        recipe, = [shlex.split(line) for line in plan.splitlines()
                   if ' -o ' + target + '.measure.compact ' in line]
        # Keep the output path relative so IDO never sees spaces in the checkout path.
        with tempfile.TemporaryDirectory(dir=conker / 'build') as tmp:
            path = Path(tmp) / 'raw.o'
            recipe[recipe.index('-o') + 1] = path.relative_to(conker).as_posix()
            subprocess.run(recipe, cwd=conker, check=True, capture_output=True)
            text, functions, relocs = parse_object(path)
        fn = functions[oracle.screen.FUNCTION]
        start = fn['value']
        cls.raw = list(struct.unpack_from('>219I', text, start))
        if fn['size'] != 876:
            raise AssertionError(fn['size'])
        for off, pairs in relocs.items():
            if start <= off < start + 876:
                for kind, symbol in pairs:
                    addr = oracle.screen.SYMBOLS[symbol]
                    value = {'R_MIPS_HI16': (addr + 32768) >> 16,
                             'R_MIPS_LO16': addr & 65535,
                             'R_MIPS_26': (addr >> 2) & 0x3ffffff}[kind]
                    cls.raw[(off - start) // 4] |= value
        cls.retail = list(struct.unpack_from('>219I', rom, oracle.screen.ROM))
        offset = oracle.elf_slot_offset(elf, oracle.screen.ENTRY, 876)
        cls.linked = list(struct.unpack_from('>219I', elf, offset))

    def test_slot_and_helpers(self):
        self.assertEqual(self.raw[0], 0x27BDFF80)
        self.assertEqual(sum(x == y for x, y in zip(self.raw, self.retail)), 109)
        self.assertEqual(self.linked, self.retail)
        compare = oracle.GameTextMeasurerRecoveryTests.compare
        for byte, phase in itertools.product(range(256), (0, 8)):
            text = bytes((byte, 7, 65, 0)) if byte == 188 else bytes((byte, 0, 0, 0))
            compare(self, text, phase=phase)
        for text, alias, phase in itertools.product(
                (b'Hello\nA\0', b' A\xa8\xaf\xbc\x03b\0', b'\n\n\0', b'\xa8\nA\0'),
                range(10), (0, 8)):
            compare(self, text, alias, phase, (1.25, .75))
        compare(self, b'A\0', null=True)
        compare(self, bytes((170, 0)), factor=1/18)

    def test_widest_line_keeps_all_32_bits(self):
        memory, args = oracle.fixture(b'A'*96 + b'\nA\0', self.table)
        for i in range(256):
            memory[oracle.FONT + 4*i] = 250
            memory[oracle.FONT + 4*i + 2] = 200
        for words in (self.retail, self.raw, self.linked):
            model = oracle.MeasurerOracle(words, memory, args, self.connected).run()
            self.assertEqual(oracle.read(model.memory, oracle.OUTPUT), 449*96)

    def test_interrupted_accesses(self):
        for text, phase in itertools.product(
                (b'A\0', b' \0', b'\n\0', b'\xa8\0', b'\xbc\x02a\0'), (0, 8)):
            memory, args = oracle.fixture(text, self.table, scales=(1., 1.))
            def models():
                return [oracle.InstructionFaultMeasurer(w, memory, args, self.connected, phase)
                        for w in (self.retail, self.raw, self.linked)]
            a, b, c = [m.run() for m in models()]
            self.assertEqual(a.events, b.events)
            self.assertEqual(a.events, c.events)
            for cut in range(a.accesses):
                retail, raw, linked = models()
                for model in (retail, raw, linked):
                    model.fault = cut
                    with self.assertRaises(oracle.guest.AccessFault):
                        model.run()
                    self.assertEqual(model.accesses, cut)
                    self.assertEqual(model.memory, retail.memory)
                    self.assertEqual(model.events, retail.events)
                self.assertEqual((linked.r, linked.f, linked.condition),
                                 (retail.r, retail.f, retail.condition))
