"""Recheck the queue drawer against the private US image and production build."""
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
from tools.tests.game_text_queue_15043384_replay import (
    ROOT, FN, ENTRY, QueueGuest, CASES, native, native_inputs, MUTATIONS,
)
from tools.tests.game_text_queue_15043384_schedule import schedule

C = ROOT / 'conker'


class QueueTest(unittest.TestCase):
    project = C
    image = C / 'build/conker.us.elf'

    @classmethod
    def setUpClass(cls):
        cls.source = (cls.project / 'src/game_70200.c').read_text()
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.gold = struct.unpack_from('>415I', cls.rom, 0x70834)
        cls.elf = cls.image.read_bytes()
        recipe = subprocess.check_output(
            ['make', '--no-print-directory', '-Bn', 'build/src/game_70200.c.o'],
            cwd=C, text=True)
        cmd, = [shlex.split(row) for row in recipe.replace('\\\n', ' ').splitlines()
                if row.startswith('../ido/') and row.endswith('src/game_70200.c')]
        with tempfile.TemporaryDirectory(dir=C / 'build') as tmp:
            src = Path(tmp) / 'queue.c'
            src.write_text(cls.source)
            obj = src.with_suffix('.o')
            subprocess.run([*cmd[:-2], obj.relative_to(C), src.relative_to(C)],
                           cwd=C, check=True, capture_output=True)
            raw, refs = payload(obj, FN)
        symbols = {n: r[1] for _, n, r, _ in symbol_rows(cls.elf) if n}
        cls.words = bound_blob(raw, refs, symbols)

    def test_schedule_and_calls(self):
        raw = struct.pack('>415I', *self.words)
        queue_first = self.source.index('entry = (TextLine *)D_800CBD64;') < self.source.index(
            'D_80085CD0 = (s32)((u32)D_80085CD0 + 1);')
        pulse_test = self.words[275] == 0x29890040
        guards = 48 if pulse_test else 95 if queue_first else 101
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         '36622a8b3b8305cf699d5140fd7ff172148848e65d5a93793f1798b3892c646b'
                         if pulse_test else
                         'af099435dc22cbc7b2522807d51c4bfe6808ba16c891ab3a4a6553b6c52757a5'
                         if queue_first else
                         '70cde302e08ea9d4210dcf26a97542b1dcdb49a602db83b29523d635e2d8d4bd')
        self.assertEqual(self.words[0], 0x27BDFF18)
        self.assertEqual(sum(a == b for a, b in zip(self.words, self.gold)), 415 - guards)
        ledger = (self.project / 'retail_word_patches.us.csv').read_text()
        self.assertEqual(ledger.count(',' + FN + ','), guards)
        expected, _ = schedule(raw, queue_first=queue_first)
        self.assertEqual(expected, struct.pack('>415I', *self.gold))
        off = elf_slot_offset(self.elf, ENTRY, len(raw))
        self.assertEqual(self.elf[off:off + len(raw)], expected)
        for pc in (0x15018C58, 0x15019F08, 0x15042D60):
            off = elf_slot_offset(self.elf, pc, 4)
            jal = struct.pack('>I', 0x0C000000 | ((ENTRY >> 2) & 0x03FFFFFF))
            self.assertEqual(self.elf[off:off + 4], jal)
            self.assertEqual(self.rom[pc - ENTRY + 0x70834:pc - ENTRY + 0x70838], jal)

    def test_guest(self):
        self.assertEqual(len(CASES), 179)
        for case in CASES:
            with self.subTest(case=case):
                self.assertEqual(QueueGuest([0., 0., 0.]).simulate(self.gold, case),
                                 QueueGuest([0., 0., 0.]).simulate(self.words, case))

    def test_native(self):
        text = self.source
        line = text[text.index('typedef struct TextLine'):text.index('extern u8 D_80085CC0')]
        start = text.index('typedef struct {\n    u8 pad[0x14];')
        body = text[start:text.index('void func_15043A00', start)].strip()
        source = native_inputs('#include <string.h>\n\n' + body, self.gold, line)
        for opt in ('-O0', '-O2'):
            native(source, opt)
        for before, after, code in MUTATIONS:
            self.assertIn(before, source)
            native(source.replace(before, after), expect=code)
