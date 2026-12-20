"""Recheck the HUD piece update against the private US image and production build."""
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
from tools.tests.game_hud_pieces_1508f0d4_replay import ENTRY, packed, replay
from tools.tests.game_hud_pieces_1508f0d4_native import native
from tools.tests.game_hud_pieces_1508f0d4_schedule import schedule

FN = 'func_1508F0D4'
ROOT = Path(__file__).resolve().parents[2]

C = ROOT / 'conker'


class HudPiecesTest(unittest.TestCase):
    project = C
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.source = (cls.project / 'src/game_BC510.c').read_text()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.gold = cls.rom[0xBC584:0xBCC6C]
        cls.elf = cls.image.read_bytes()
        recipe = subprocess.check_output(
            ['make', '--no-print-directory', '-Bn', 'build/src/game_BC510.c.o'],
            cwd=C, text=True)
        cmd, = [shlex.split(row) for row in recipe.replace('\\\n', ' ').splitlines()
                if row.startswith('../ido/') and row.endswith('src/game_BC510.c')
                and '-Wo,-loopunroll,0' not in row]
        with tempfile.TemporaryDirectory(dir=C / 'build') as tmp:
            src = Path(tmp) / 'pieces.c'
            src.write_text(cls.source)
            obj = src.with_suffix('.o')
            subprocess.run([*cmd[:-2], obj.relative_to(C), src.relative_to(C)],
                           cwd=C, check=True, capture_output=True)
            raw, refs = payload(obj, FN)
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        cls.raw = struct.pack('>442I', *bound_blob(raw, refs, symbols))


    def test_schedule_and_calls(self):
        self.assertEqual(hashlib.sha256(self.raw).hexdigest(),
                         '7e6e1094d469d56ce80a45ce13a709ea358509363f2ce90076af8cda339bb058')
        self.assertEqual(schedule(self.raw)[0], self.gold)
        ledger = (self.project / 'retail_word_patches.us.csv').read_text()
        self.assertEqual(ledger.count(',' + FN + ','), 146)
        for pc, size in ((ENTRY, 1768), (0x1508F0A4, 48)):
            off = elf_slot_offset(self.elf, pc, size)
            start = pc - 0x15000000 + 0x2D4B0
            self.assertEqual(self.elf[off:off + size], self.rom[start:start + size])
        jal = struct.pack('>I', 0x0C000000 | ((ENTRY >> 2) & 0x03FFFFFF))
        self.assertEqual([i + 0x15000000 - 0x2D4B0 for i in range(0x2D4B0, 0x21D1B0, 4)
                          if self.rom[i:i+4] == jal], [0x1508F0AC])

    def test_guest_and_native(self):
        seen = set()
        trace = bytearray()
        for index, (gold, actual) in enumerate(zip(replay(self.gold, self.rom),
                                                   replay(self.raw, self.rom), strict=True)):
            self.assertEqual(gold, actual, index)
            seen.update(gold[0])
            trace.extend(packed(*gold))
        self.assertEqual(index + 1, 512)
        self.assertEqual(seen, {11, 12, 13, 20, 30, 40})
        self.assertEqual(len(trace), 132496)
        body = self.source[self.source.index('extern s32 D_800BE9E4, D_800D2444;'):
                           self.source.index('void func_1508F7BC(void) {')]
        for opt in ('-O0', '-O2'):
            self.assertTrue(native(body, opt) == trace, opt)
        for before, after in (('unk94 -= 5.0f', 'unk94 -= 4.0f'),
                              ('life <= 0', 'life < 0'), ('i < 4', 'i < 2'),
                              ('j < 6', 'j < 5'), ('speed < spring', 'speed > spring'),
                              ('*link = node->unk80;', '*link = NULL;')):
            self.assertEqual(body.count(before), 1)
            self.assertTrue(native(body.replace(before, after), '-O2') != trace, before)
