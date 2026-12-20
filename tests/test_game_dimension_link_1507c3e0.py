"""Isolated Make and link check for the unguarded actor dimensions draft."""
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import tempfile
import unittest

from tools.check_game_data_layout import audit_layout
from tools.experiments.game_actor_state_tick_integration import (
    elf_slot_offset, same_functions, symbol_rows,
)
from tools.tests import test_game_dimension_switch_1507c3e0_study as study


class DimensionLink(unittest.TestCase):
    def test_private_link(self):
        conker = study.ROOT / 'conker'
        src = study.SOURCE.relative_to(conker)
        obj = Path('build') / (src.as_posix() + '.o')
        linker = conker / 'build/conker.ld'
        live = conker / 'build/conker.us.elf'
        inputs = (study.SOURCE, live, linker, conker / obj, conker / 'retail_word_patches.us.csv')

        def fingerprints():
            return [hashlib.sha256(p.read_bytes()).digest() for p in inputs]

        original = fingerprints()
        self.addCleanup(lambda: self.assertEqual(fingerprints(), original))
        self.assertNotIn(',' + study.NAME + ',', inputs[-1].read_text())
        with tempfile.TemporaryDirectory(dir='/tmp') as work:
            root = Path(work)
            mirror = root / 'conker'
            (mirror / src.parent).mkdir(parents=True)
            (mirror / obj.parent).mkdir(parents=True)
            for item in ('asm', 'include', 'tools', 'retail_layout.us.txt',
                         'retail_word_patches.us.csv', 'Makefile'):
                (mirror / item).symlink_to(conker / item)
            for item in ('ido', 'tools'):
                (root / item).symlink_to(study.ROOT / item)
            (mirror / src).write_text(study.proposed(study.SOURCE.read_text()))
            # Limit the original table base to this one disposable owner.
            result = subprocess.run(
                ['make', '--no-print-directory', 'RETAIL_RODATA_SYMBOL=jtbl_8009B4A0_game',
                 obj.as_posix()], cwd=mirror, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'),
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr[-2000:])
            self.assertIn('--rodata-symbol jtbl_8009B4A0_game', result.stdout)
            self.assertEqual(same_functions(conker / obj, mirror / obj, (study.NAME,)), 4)

            script = linker.read_text()
            self.assertEqual(script.count(obj.as_posix()), 1)
            private = root / 'trial.ld'
            private.write_text(script.replace(obj.as_posix(), (mirror / obj).as_posix()))
            elf = root / 'trial.elf'
            subprocess.run(['mips-linux-gnu-ld', '-T', str(private), '-Tundefined_syms.us.txt',
                            '-Tundefined_funcs.us.txt', '-Tundefined_syms_auto.txt',
                            '-Tundefined_funcs_auto.txt', '--no-check-sections',
                            '--no-warn-mismatch', '-o', str(elf)], cwd=conker, check=True)
            self.check_image(live.read_bytes(), elf.read_bytes())
            layout = audit_layout(elf, conker)
            self.assertTrue(layout['exact'])
            self.assertEqual((layout['different_bytes'], layout['bytes'], layout['owner_count']),
                             (0, 189088, 720))

    def check_image(self, before, linked):
        start = elf_slot_offset(before, study.ENTRY, 1280)
        self.assertEqual(elf_slot_offset(linked, study.ENTRY, 1280), start)
        body = linked[start:start + 1268]
        self.assertEqual(hashlib.sha256(body).hexdigest(), study.BOUND_HASH)
        self.assertEqual(linked[start + 1268:start + 1280], bytes(12))
        table = elf_slot_offset(linked, study.TABLE, 488)
        rom = (study.ROOT / 'conker/conker.us.bin').read_bytes()
        self.assertEqual(linked[table:table + 488], rom[study.ROM_TABLE:study.ROM_TABLE + 488])

        expected = bytearray(before)
        expected[start:start + 1280] = body + bytes(12)
        # GNU ld can reorder equally long global absolute names when the
        # relocation set changes. Rebuild each such row from its old value.
        old = symbol_rows(before)
        new = symbol_rows(linked)
        self.assertEqual(len(old), len(new))
        absolute = {n: r for _, n, r, _ in old if r[3:] == (16, 0, 0xFFF1)}
        self.assertCountEqual([n for _, n, _, _ in old], [n for _, n, _, _ in new])
        seen = 0
        for (p, name, row, loc), (q, other, new_row, dest) in zip(old, new):
            if name == study.NAME:
                self.assertEqual(row[1:3], (study.ENTRY, 1240))
                struct.pack_into('>I', expected, p + 8, len(body))
                seen += 1
            elif name != other:
                self.assertEqual((p, loc, len(name)), (q, dest, len(other)))
                self.assertEqual(row, absolute[name])
                self.assertEqual(new_row[1:], absolute[other][1:])
                struct.pack_into('>I', expected, p + 4, absolute[other][1])
                expected[loc:loc + len(name)] = other.encode('ascii')
        self.assertEqual(seen, 1)
        self.assertTrue(expected == linked, 'Unexplained change outside the dimension slot')
