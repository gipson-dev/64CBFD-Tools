"""Exercise the live point descriptor independently of the Note 2803 snapshot."""
import csv
import math
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.experiments import game_point_effect_descriptor_15156d24_compile as owner
from tools.experiments.game_point_effect_descriptor_15156d24_block import sequence
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import game_point_effect_descriptor_15156d24_guest as guest
from tools.tests import game_point_effect_descriptor_15156d24_native as native


class PointEffectTests(unittest.TestCase):
    def test_live_descriptor(self):
        game = owner.R / 'conker'
        obj = 'build/src/game/generated_183640.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=game, text=True)
        args, = [shlex.split(s) for s in plan.splitlines()
                 if '/cc -c ' in s and ' -o ' + obj + '.compact ' in s]
        with tempfile.TemporaryDirectory(dir='/tmp') as folder:
            out = Path(folder)
            subprocess.run([*args[:-2], out / 'raw.o', args[-1]], cwd=game, check=True)
            raw, refs = owner.payload(out / 'raw.o', owner.FN)
            fitted, bindings = owner.payload(game / obj, owner.FN)
            self.assertEqual((len(raw), len(refs)), (624, 17))
            self.assertEqual(refs, bindings)
            with (game / 'retail_word_patches.us.csv').open(newline='') as stream:
                rows = [(int(r[2], 16), int(r[3], 16), int(r[4], 16))
                        for r in csv.reader(stream) if r[1] == owner.FN]
            self.assertEqual([r[0] for r in rows], [0x84, 0x88, 0xA0, 0xA8, 0xAC, 0xB0])
            adjusted = bytearray(raw)
            for offset, before, after in rows:
                self.assertNotIn(offset, refs)
                self.assertEqual(struct.unpack_from('>I', raw, offset)[0], before)
                struct.pack_into('>I', adjusted, offset, after)
            self.assertEqual(adjusted, fitted)
            # Prove the block ends in the same state for arbitrary incoming registers.
            self.assertEqual(sequence(struct.unpack('>156I', raw)[14:45]),
                             sequence(struct.unpack('>156I', fitted)[14:45]))
            elf = (game / 'build/conker.us.elf').read_bytes()
            symbols = {n: row[1] for _, n, row, _ in owner.symbol_rows(elf) if n}
            rom = (game / 'conker.us.bin').read_bytes()
            for addr, size in [(guest.ENTRY, 624), (0x15156B54, 464), (0x151568F8, 604),
                               (0x150ADA20, 72), (0x150ADA68, 100), (0x15130374, 72)]:
                offset = addr - 0x14FD2B50
                data = rom[offset:offset + size]
                (out / ('original-func_%08X.bin' % addr)).write_bytes(data)
                at = elf_slot_offset(elf, addr, size)
                self.assertEqual(elf[at:at + size], data)
            with patch.object(owner, 'O', out), patch.object(owner, 'B', owner.R):
                self.assertEqual(tuple(owner.bound_blob(fitted, refs, symbols)), guest.truth())
                images = [('retail', guest.truth()), ('raw', tuple(owner.bound_blob(raw, refs, symbols)))]
                cases = list(guest.corpus())
                self.assertEqual(len(cases), 956)
                for case in cases:
                    guest.compare(case, images)
                self.assertEqual(guest.connected_screen(images), 8 * len(guest.SEEDS))
            source = (game / args[-1]).read_text()
            start = source.index('void func_15156D24(ResourceEffectPoint15156B54 *point, u8 slot) {')
            self.check_native(out, source[start:source.index('\n}', start)+2], cases)

    def check_native(self, out, body, cases):
        rows = [native_row(c) for c in cases if not c.fcsr and math.isfinite(guest.flt(c.sample))]
        self.assertEqual(len(rows), 933)
        table = 'static const Row rows[]={\n' + ',\n'.join(rows) + '\n};\n'
        padding = 'static const u32 padding[]={' + ','.join(map(str, guest.PADDING)) + '};'
        variants = [(opt, body, opt, True) for opt in ('-O0', '-O2', '-O3')]
        for field in ['copiedBytes[0]', 'copiedBytes[1]', 'colorBytes[4]', 'colorBytes[5]',
                      'field8A', 'field8B', 'firstAngleRange']:
            assignment = 'descriptor.' + field + ' = 255;'
            self.assertIn(assignment, body)
            variants.append((field, body.replace(assignment, assignment.replace('255', '254')), '-O2', False))
        for label, code, opt, valid in variants:
            with self.subTest(profile=label):
                src, exe = out / 'native.c', out / 'native'
                src.write_text('\n'.join([native.HEADER, owner.DECL, padding, native.PROVIDERS,
                                          code, table, native.HARNESS, native.START]))
                subprocess.run(native.native_command(opt) + ['-mstackrealign', '-fstrict-aliasing',
                               '-fno-inline', '-fno-builtin', '-o', exe, src], cwd=owner.R, check=True)
                result = subprocess.run([exe], cwd=out, timeout=10, capture_output=True)
                self.assertEqual(result.returncode == 0, valid, result.stderr)


def native_row(case):
    initial = guest.fixture(case)
    expected, _, packet, _ = guest.reference(initial, case)
    encoded = bytearray(packet)
    for width, fields in [(4, guest.WORDS), (2, guest.HALVES)]:
        for offset in fields:
            encoded[offset:offset+width] = encoded[offset:offset+width][::-1]

    def array(items):
        return '{' + ','.join(str(x) for x in items) + '}'

    def words(items):
        return array('0x%Xu' % guest.u32(x) for x in items)

    fields = [words(case.integers)]
    fields.extend('0x%Xu' % guest.u32(x) for x in (case.sample, case.slot, case.alias, case.mutation, case.seed))
    for memory in (initial, expected):
        fields.append(words(guest.get(memory, guest.POINT + 4*i) for i in range(4)))
        fields.append(words(guest.get(memory, guest.GLOBALS[0] + 4*i) for i in range(7)))
    return array([*fields, array(encoded)])
