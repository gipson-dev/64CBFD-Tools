"""Recheck the alternate actor update against the private US image and production build."""
import hashlib
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_actor_pass_1504a730_replay import ARGS, ENTRY, replay
from tools.tests.game_actor_pass_1504a730_native import expected, native
from tools.tests.game_actor_pass_1504a730_schedule import schedule

FN = 'func_1504A730'
ROOT = Path(__file__).resolve().parents[2]

C = ROOT / 'conker'


class ActorPassTest(unittest.TestCase):
    project = C
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.source = (cls.project / 'src/game_77AD0.c').read_text()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.gold = cls.rom[0x77BE0:0x78280]
        cls.elf = cls.image.read_bytes()
        recipe = subprocess.check_output(
            ['make', '--no-print-directory', '-Bn', 'build/src/game_77AD0.c.o'],
            cwd=C, text=True)
        cmd, = [shlex.split(row) for row in recipe.replace('\\\n', ' ').splitlines()
                if row.startswith('../ido/') and row.endswith('src/game_77AD0.c')]
        with tempfile.TemporaryDirectory(dir=C / 'build') as tmp:
            src = Path(tmp) / 'actors.c'
            src.write_text(cls.source)
            obj = src.with_suffix('.o')
            subprocess.run([*cmd[:-2], obj.relative_to(C), src.relative_to(C)],
                           cwd=C, check=True, capture_output=True)
            raw, refs = payload(obj, FN)
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        cls.raw = struct.pack('>425I', *bound_blob(raw, refs, symbols))


    def test_schedule_and_calls(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         'e7ea88fdc41f5a5c6d8586f19a28dc997a08a23745198c4b6735cfe67d5d3bf2')
        self.assertEqual(schedule(self.raw)[0], self.gold)
        ledger = (self.project / 'retail_word_patches.us.csv').read_text()
        self.assertEqual(ledger.count(',' + FN + ','), 140)
        for pc, size in ((ENTRY, 1696), (0x15018DFC, 140), (0x1502378C, 216)):
            off = elf_slot_offset(self.elf, pc, size)
            start = pc - 0x15000000 + 0x2D4B0
            self.assertEqual(self.elf[off:off + size], self.rom[start:start + size])
        jal = struct.pack('>I', 0x0C000000 | ((ENTRY >> 2) & 0x03FFFFFF))
        self.assertEqual([i + 0x15000000 - 0x2D4B0 for i in range(0x2D4B0, 0x21D1B0, 4)
                          if self.rom[i:i+4] == jal], [0x15018E54, 0x150237C0])

    def test_guest_and_native(self):
        seen = set()
        trace = bytearray()
        for index, (gold, actual) in enumerate(zip(replay(self.gold), replay(self.raw), strict=True)):
            self.assertEqual(gold[0], actual[0], index)
            self.assertTrue(gold[1:] == actual[1:], index)
            seen.update(e[0] for e in gold[0])
            trace.extend(expected(*gold[1:]))
        self.assertEqual(seen, set(ARGS))
        self.assertEqual(len(trace), 111616)
        body = self.source[self.source.index('extern u16 D_800CBDA0[];'):
                           self.source.index('void func_150ED578(struct127 *actor);')]
        for opt in ('-O0', '-O2'):
            self.assertTrue(native(body, opt) == trace, opt)
        for before, after in (('0xFFEE5FFF', '0xFFEE7FFF'), ('limit = 5.0f', 'limit = 4.0f'),
                              ('pad56 = 5', 'pad56 = 4'), ('0x84', '0x80'),
                              ('result == 2', 'result == 1'), ('i != 25', 'i != 24')):
            self.assertEqual(body.count(before), 1)
            self.assertTrue(native(body.replace(before, after), '-O2') != trace, before)
