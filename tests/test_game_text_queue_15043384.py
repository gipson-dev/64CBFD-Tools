"""Recheck the queue drawer against the private US image and production build."""
import csv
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
        cls.raw, cls.refs = raw, refs
        cls.words = bound_blob(raw, refs, symbols)

    def test_schedule_and_calls(self):
        raw = struct.pack('>415I', *self.words)
        guards = 37
        self.assertEqual(hashlib.sha256(raw).hexdigest(),
                         'b4a20a007369e1c1c8e410a460acc1f50fb3f741900fa6ff88fad26d57195e05')
        self.assertEqual(self.words[0], 0x27BDFF18)
        self.assertEqual(sum(a == b for a, b in zip(self.words, self.gold)), 415 - guards)
        fitted, bindings = payload(self.project / 'build/src/game_70200.c.o', FN)
        scheduled, origins = schedule(self.raw, saved_first=True)
        self.assertEqual(scheduled, fitted)
        self.assertEqual((len(self.refs), len(bindings)), (63, 65))
        self.assertEqual({i*4: self.refs[j*4] for i, j in enumerate(origins) if j*4 in self.refs},
                         bindings)
        with (self.project / 'retail_word_patches.us.csv').open() as stream:
            rows = [r for r in csv.DictReader(stream) if r['function'] == FN]
        changes = [i for i in range(0, len(raw), 4)
                   if self.raw[i:i+4] != fitted[i:i+4] or self.refs.get(i) != bindings.get(i)]
        self.assertEqual(len(rows), guards)
        self.assertEqual([int(r['offset'], 0) for r in rows], changes)
        for i, row in zip(changes, rows):
            self.assertEqual(row['omit'], 'false')
            self.assertFalse(row['insert_after'] or row['insert_after_relocations'])
            for key, data, refs in [('expected', self.raw, self.refs), ('replacement', fitted, bindings)]:
                self.assertEqual(int(row[key], 0), struct.unpack_from('>I', data, i)[0])
                sites = '|'.join(':'.join(pair) for pair in refs.get(i, [])) or '-'
                self.assertEqual(row[key + '_relocations'], sites)
        expected, _ = schedule(raw, saved_first=True)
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
