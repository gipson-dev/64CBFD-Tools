"""Isolated Make and link check for a private generated Game owner."""
import hashlib
import os
from pathlib import Path
import struct
import subprocess
import tempfile

from tools.check_game_data_layout import audit_layout
from tools.experiments.game_actor_state_tick_integration import (
    elf_slot_offset, same_functions, symbol_rows,
)

class PrivateOwnerLink:
    """Check one replacement using production inputs and a temporary object."""

    def proposed_source(self):
        return self.study.proposed(self.study.SOURCE.read_text())

    def private_ledger(self, ledger):
        self.assertNotIn(',' + self.study.NAME + ',', ledger)
        return ledger

    def test_private_link(self):
        study = self.study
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
        ledger = self.private_ledger(inputs[-1].read_text())
        with tempfile.TemporaryDirectory(dir='/tmp') as work:
            root = Path(work)
            mirror = root / 'conker'
            (mirror / src.parent).mkdir(parents=True)
            (mirror / obj.parent).mkdir(parents=True)
            (mirror / inputs[-1].name).write_text(ledger)
            for item in ('asm', 'include', 'tools', 'retail_layout.us.txt', 'Makefile'):
                (mirror / item).symlink_to(conker / item)
            for item in ('ido', 'tools'):
                (root / item).symlink_to(study.ROOT / item)
            (mirror / src).write_text(self.proposed_source())
            result = subprocess.run(
                ['make', '--no-print-directory', *self.make_args,
                 obj.as_posix()], cwd=mirror, env=dict(os.environ, PYTHONDONTWRITEBYTECODE='1'),
                capture_output=True, text=True)
            self.assertEqual(result.returncode, 0, result.stderr[-2000:])
            self.assertIn(self.recipe_marker, result.stdout)
            self.assertEqual(same_functions(conker / obj, mirror / obj, (study.NAME,)), self.neighbors)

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
        study = self.study
        start = elf_slot_offset(before, self.entry, self.slot_size)
        self.assertEqual(elf_slot_offset(linked, self.entry, self.slot_size), start)
        body = linked[start:start + self.body_size]
        self.assertEqual(hashlib.sha256(body).hexdigest(), self.body_hash)
        self.assertEqual(linked[start + self.body_size:start + self.slot_size],
                         bytes(self.slot_size - self.body_size))
        self.check_extra(linked)

        expected = bytearray(before)
        expected[start:start + self.slot_size] = body + bytes(self.slot_size - self.body_size)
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
                self.assertEqual(row[1:3], (self.entry, self.old_size))
                struct.pack_into('>I', expected, p + 8, len(body))
                seen += 1
            elif name != other:
                self.assertEqual((p, loc, len(name)), (q, dest, len(other)))
                self.assertEqual(row, absolute[name])
                self.assertEqual(new_row[1:], absolute[other][1:])
                struct.pack_into('>I', expected, p + 4, absolute[other][1])
                expected[loc:loc + len(name)] = other.encode('ascii')
        self.assertEqual(seen, 1)
        self.assertTrue(expected == linked, 'Unexplained change outside the private function slot')
