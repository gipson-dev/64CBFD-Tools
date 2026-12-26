"""Verify the installed timed point effect independently of the original adoption snapshot."""
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.experiments import game_timed_point_effect_15156b54_compile as owner
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import game_timed_point_effect_15156b54_guest as guest
from tools.tests import game_timed_point_effect_15156b54_native as native


class DirectTimedPointEffectTests(unittest.TestCase):
    def test_installed_effect(self):
        game = owner.R / 'conker'
        obj = 'build/' + owner.SOURCE + '.o'
        self.assertNotIn(',' + owner.FN + ',', (game / 'retail_word_patches.us.csv').read_text())
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=game, text=True)
        args, = [shlex.split(line) for line in plan.splitlines()
                 if '/cc -c ' in line and ' -o ' + obj + '.compact ' in line]
        with tempfile.TemporaryDirectory(dir='/tmp') as folder:
            out = Path(folder)
            subprocess.run([*args[:-2], out / 'raw.o', args[-1]], cwd=game, check=True)
            raw, refs = owner.payload(out / 'raw.o', owner.FN)
            self.assertEqual((len(raw), len(refs)), (464, 11))
            self.assertEqual((raw, refs), owner.payload(game / obj, owner.FN))
            elf = (game / 'build/conker.us.elf').read_bytes()
            symbols = {n: row[1] for _, n, row, _ in owner.symbol_rows(elf) if n}
            compiled = tuple(owner.bound_blob(raw, refs, symbols))
            rom = (game / 'conker.us.bin').read_bytes()
            for addr, size in [(guest.ENTRY, 464), (0x151602C0, 188), (0x1516037C, 128)]:
                offset = addr - 0x14FD2B50
                data = rom[offset:offset + size]
                (out / ('original-func_%08X.bin' % addr)).write_bytes(data)
                at = elf_slot_offset(elf, addr, size)
                self.assertEqual(elf[at:at + size], data)
            source = (game / owner.SOURCE).read_text()
            start = source.index('void func_15156B54(u8 *owner) {')
            body = source[start:source.index('\n}', start) + 2]
            decl = source[source.rindex('typedef struct {', 0, source.index('} ResourceEffectPoint15156B54;')):
                          source.index('/* Submit an effect at a registered point')]
            providers = native.PROVIDERS.replace('s32 func_15156D24(ResourceEffectPoint15156B54 *p,s32 id)',
                                                 'void func_15156D24(ResourceEffectPoint15156B54 *p,u8 id)')
            providers = providers.replace('return (s32)0xDEADBEEFu;', '')
            with patch.object(owner, 'O', out), patch.object(owner, 'B', owner.R):
                self.assertEqual(guest.truth(), compiled)
                images = [('retail', guest.truth()), ('compiled', compiled)]
                cases = list(guest.corpus())
                self.assertEqual(len(cases), 1544)
                for case in cases:
                    guest.compare(case, images)
                self.assertEqual(guest.connected_screen(images), 96)
                case = guest.Case(maximum=-1)
                for _, words in images:
                    vm = guest.Oracle(words, guest.fixture(case), case)
                    with self.assertRaises(guest.DivideBreak):
                        vm.run()
                    self.assertTrue(vm.break_seen)
            self.check_native(out, cases, decl, providers, body)

    def check_native(self, out, cases, declarations, providers, body):
        table = 'static const Row rows[]={\n' + ',\n'.join(map(native_row, cases)) + '\n};\n'
        point = 'D_800DCA30[group][index]'
        changes = [
            ('wrong row', point, 'D_800DCA30[(group + 1) % 3][index]'),
            ('wrong coordinate', '(s32)' + point + '.x', '(s32)' + point + '.y'),
            ('wrong minimum', 'range[0] +', 'range[1] +'),
            ('early expiry', '0x2C) < 0', '0x2C) <= 0'),
            ('signed group', '(u32)func_150ADA20() % 3', 'func_150ADA20() % 3'),
            ('wrong slot', 'owner[0xC]', 'owner[0xD]'),
        ]
        variants = [(opt, body, opt, True) for opt in ('-O0', '-O2', '-O3')]
        for label, before, after in changes:
            self.assertIn(before, body)
            variants.append((label, body.replace(before, after), '-O2', False))
        captures = ''.join('            position.unk%d = (s32)%s.%s;\n' % (i*4, point, axis)
                           for i, axis in enumerate('xyz'))
        self.assertEqual(body.count(captures), 1)
        marker = '            header.unk0 = 3;'
        early = body.replace(captures, '').replace(marker, captures + marker)
        variants.append(('early read', early, '-O2', False))
        for label, code, opt, valid in variants:
            with self.subTest(profile=label):
                src = out / 'native.c'
                exe = out / 'native'
                src.write_text('\n'.join([native.HEADER, declarations, providers, code, table,
                                          native.HARNESS, native.START]))
                subprocess.run(native.native_command(opt) + ['-mstackrealign', '-fstrict-aliasing',
                               '-fno-inline', '-fno-builtin', '-o', exe, src], cwd=owner.R, check=True)
                result = subprocess.run([exe], cwd=out, timeout=10, capture_output=True)
                self.assertEqual(result.returncode == 0, valid, result.stderr)


def native_row(case):
    """Encode one reference result for the 32-bit little-endian harness."""
    memory, calls, broken = guest.reference(guest.fixture(case), case)
    assert not broken
    def array(items):
        return '{' + ','.join(str(item) for item in items) + '}'
    def words(items):
        return array('0x%Xu' % guest.u32(item) for item in items)
    encoded = []
    for target, args, *payload in calls:
        if target == guest.RNG:
            kind, values = 0, []
        elif target == guest.POINT:
            kind, values = 1, [(args[0] - guest.TABLE) // 16, args[1]]
        else:
            assert target == guest.EFFECT
            header, position = payload
            kind = 2
            values = [*header[:2], int.from_bytes(bytes(header[2:4]), 'big'), header[4],
                      *position, *args[2:]]
            assert len(values) == 16
        encoded.append(array([kind, words(values)]))
    record = bytearray(memory[guest.OWNER+i] for i in range(64))
    for offset in (0x28, 0x2A, 0x2C):
        record[offset:offset+2] = record[offset:offset+2][::-1]
    table = words(guest.get(memory, guest.TABLE+4*i) for i in range(120))
    return array([guest.s16(case.timer), case.minimum, case.maximum, case.zero,
                  hex(guest.u32(case.ticks))+'u', words(case.rng), case.mutation, case.seed,
                  len(calls), array(encoded), array(record), table, hex(guest.get(memory, guest.TICKS))+'u'])
