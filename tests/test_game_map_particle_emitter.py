"""Check map emitters against their US code, packet models and native C."""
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

class MapEmitterTests(unittest.TestCase):
    slot, owner, rng_type = 32, 'DC6B0', 'u32'
    emitter = guest.Emitter(0x150AF328, 0x8009F7B8, (199, 120, 8, 255, 48, 14, 0), 71., 80.)
    rom_start, word_count, pool_start, relocations = 0xDC7D8, 239, 0x244278, 27
    offsets = [*range(50, 58), 100, 168, 172]
    branch, hazard = 55, 7

    @classmethod
    def setUpClass(cls):
        cls.rom = (C / 'conker.us.bin').read_bytes()
        cls.elf = (C / 'build/conker.us.elf').read_bytes()
        cls.name = f'func_{cls.emitter.entry:08X}'
        cls.source = f'src/game/generated_{cls.owner}.c'
        cls.words = list(struct.unpack_from(f'>{cls.word_count}I', cls.rom, cls.rom_start))

    def test_linked(self):
        def linked(address, size):
            start = elf_slot_offset(self.elf, address, size)
            return self.elf[start:start + size]

        symbols = {name: row[1] for _, name, row, _ in symbol_rows(self.elf) if name}
        self.assertEqual(symbols[self.name], self.emitter.entry)
        size = 4 * self.word_count
        self.assertEqual(linked(self.emitter.entry, size), self.rom[self.rom_start:self.rom_start + size])
        data, refs = payload(C / 'build' / (self.source + '.o'), self.name)
        self.assertEqual(len(refs), self.relocations)
        self.assertEqual(bound_blob(data, refs, symbols), self.words)
        pool = b''.join(struct.pack('>I', word) for word in self.emitter.literals)
        self.assertEqual(linked(self.emitter.pool, len(pool)), pool)
        self.assertEqual(pool, self.rom[self.pool_start:self.pool_start + len(pool)])
        self.assertEqual(linked(0x15149264, 180), self.rom[0x176714:0x1767C8])
        self.assertEqual(linked(0x8008A4E8, 392), self.rom[0x22EFA8:0x22F130])
        self.assertEqual(linked(0x8008A4E8 + self.slot * 4, 4), struct.pack('>I', self.emitter.entry))

    def test_schedule(self):
        with (C / 'retail_word_patches.us.csv').open() as ledger:
            guards = [r for r in csv.DictReader(ledger) if r['function'] == self.name]
        self.assertEqual([int(r['offset'], 16) // 4 for r in guards], self.offsets)
        self.assertTrue(all(r['omit'] == 'false' and r['expected_relocations'] ==
                            r['replacement_relocations'] == '-' for r in guards))
        self.assertEqual([r['insert_after'] for r in guards if r['insert_after']], ['0x00000000'])
        self.assertEqual(guards[self.hazard]['insert_after'], '0x00000000')
        # Moving the branch up one word and the target down one increases its offset by two.
        self.assertEqual(int(guards[self.hazard - 1]['expected'], 16) + 2, self.words[self.branch])
        self.assertEqual(self.words[self.branch + 2:self.branch + 4], [0x44800000, 0])
        self.assertEqual(self.words[self.branch + 46], 0x27B7009C)
        self.assertEqual(self.words[self.branch + 119], 0x01B8C825)

    def test_paths(self):
        visited = set()
        for case in guest.cases():
            vm = guest.check(self.words, replace(case, emitter=self.emitter), capture_failure=False)
            visited.update(vm.visits)
        missing = [w for i, w in enumerate(self.words) if self.emitter.entry + 4*i not in visited]
        # The four divisions have constant nonzero divisors.
        self.assertEqual(missing, [0x0007000D] * 4)

    def test_native(self):
        source = (C / self.source).read_text()
        start = source.index('typedef struct { f32 x, y, z; } RandomParticlePoint' + self.owner + ';')
        end = source.index('\n}', source.index('void ' + self.name + '(')) + 2
        harness = native.HARNESS.replace('1199D0', self.owner).replace('func_150EC6B0', self.name)
        harness = harness.replace('u32 func_150ADA20', self.rng_type + ' func_150ADA20')
        headers = f"""#include <ultra64.h>
#include "structs.h"
f32 func_150ADA68(void);
{self.rng_type} func_150ADA20(void);
void *memcpy(void *, const void *, u32);
extern f32 D_800BE9A4;
"""
        with tempfile.TemporaryDirectory() as temp:
            path = Path(temp)
            self.assertEqual(native.vectors(path, self.emitter), 133)
            src, exe = path / 'emitter.c', path / 'emitter'
            src.write_text(headers + source[start:end] + '\n#include "native-vectors.h"\n'
                           + harness + native.START)
            for opt in ('-O0', '-O2', '-O3'):
                cmd = native.native_command(opt) + ['-fstrict-aliasing', str(src), '-o', str(exe)]
                result = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True)
                self.assertEqual(result.returncode, 0, result.stderr[:1500])
                self.assertEqual(subprocess.run([str(exe)], timeout=10).returncode, 0, opt)


class KindOneEmitterTests(MapEmitterTests):
    slot, owner, rng_type = 73, 'DF260', 's32'
    emitter = guest.Emitter(
        0x150B1F90, 0x8009F8E0, (103, 108, 108, 255, 22, 11, 0), 503., 405.,
        kind=1, literals=(0x3DA0F909, 0x3D0DB8BB, 0x3F7ABA06, 0x3F821BFC,
                          0x43CA8000, 0x43FB8000, 0x3E0A3D71, 0x3E560419))
    rom_start, word_count, pool_start, relocations = 0xDF440, 236, 0x2443A0, 31
    offsets = [*range(48, 55), 97, 165, 169]
    branch, hazard = 52, 6
