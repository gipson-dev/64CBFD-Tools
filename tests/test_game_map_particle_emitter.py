"""Check the slot 32 map emitter against its US code, packet model and native C."""
import csv
import struct
import subprocess
import tempfile
import unittest
from dataclasses import replace
from pathlib import Path

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_randomized_map_particle_emitter_150ec6b0_guest as guest
from tools.tests import game_randomized_map_particle_emitter_150ec6b0_native as native

ROOT = Path(__file__).resolve().parents[2]
C = ROOT / 'conker'
EMITTER = guest.Emitter(0x150AF328, 0x8009F7B8, (199, 120, 8, 255, 48, 14, 0), 71., 80.)
NAME = 'func_150AF328'
SOURCE = 'src/game/generated_DC6B0.c'


class MapEmitterTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.elf = (C / 'build/conker.us.elf').read_bytes()
        cls.words = list(struct.unpack_from('>239I', cls.rom, 0xDC7D8))

    def test_linked(self):
        def linked(address, size):
            start = elf_slot_offset(self.elf, address, size)
            return self.elf[start:start + size]

        symbols = {name: row[1] for _, name, row, _ in symbol_rows(self.elf) if name}
        self.assertEqual(symbols[NAME], EMITTER.entry)
        self.assertEqual(linked(EMITTER.entry, 956), self.rom[0xDC7D8:0xDCB94])
        data, refs = payload(C / 'build' / (SOURCE + '.o'), NAME)
        self.assertEqual(len(refs), 27)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        self.assertEqual(linked(EMITTER.pool, 24), struct.pack('>6I', *guest.LITERALS))
        self.assertEqual(linked(EMITTER.pool, 24), self.rom[0x244278:0x244290])
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        self.assertEqual(linked(0x8008A4E8, 392), self.rom[0x22EFA8:0x22F130])
        self.assertEqual(linked(0x8008A4E8 + 32 * 4, 4), struct.pack('>I', EMITTER.entry))

    def test_schedule(self):
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == NAME]
        self.assertEqual([int(r['offset'], 16) // 4 for r in guards],
                         [*range(50, 58), 100, 168, 172])
        self.assertTrue(all(r['omit'] == 'false' and r['expected_relocations'] ==
                            r['replacement_relocations'] == '-' for r in guards))
        self.assertEqual([r['insert_after'] for r in guards if r['insert_after']], ['0x00000000'])
        self.assertEqual(guards[7]['insert_after'], '0x00000000')
        # Moving the branch up one word and the target down one increases its offset by two.
        self.assertEqual(int(guards[6]['expected'], 16) + 2, self.words[55])
        self.assertEqual(self.words[57:59], [0x44800000, 0])
        self.assertEqual(self.words[101], 0x27B7009C)
        self.assertEqual(self.words[174], 0x01B8C825)

    def test_paths(self):
        visited = set()
        for case in guest.cases():
            vm = guest.check(self.words, replace(case, emitter=EMITTER), capture_failure=False)
            visited.update(vm.visits)
        missing = [w for i, w in enumerate(self.words) if EMITTER.entry + 4*i not in visited]
        # The four divisions have constant nonzero divisors.
        self.assertEqual(missing, [0x0007000D] * 4)

    def test_native(self):
        source = (C / SOURCE).read_text()
        start = source.index('typedef struct { f32 x, y, z; } RandomParticlePointDC6B0;')
        end = source.index('\n}', source.index('void ' + NAME + '(')) + 2
        harness = native.HARNESS.replace('1199D0', 'DC6B0').replace('func_150EC6B0', NAME)
        headers = """#include <ultra64.h>
#include "structs.h"
f32 func_150ADA68(void);
u32 func_150ADA20(void);
void *memcpy(void *, const void *, u32);
extern f32 D_800BE9A4;
"""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(native.vectors(path, EMITTER), 133)
            src, exe = path / 'emitter.c', path / 'emitter'
            src.write_text(headers + source[start:end] + '\n#include "native-vectors.h"\n'
                           + harness + native.START)
            for opt in ('-O0', '-O2', '-O3'):
                cmd = native.native_command(opt) + ['-fstrict-aliasing', str(src), '-o', str(exe)]
                result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=10).returncode, 0, opt)
