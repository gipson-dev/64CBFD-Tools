"""Verify the live actor death switch before and after guard application."""
import csv
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.pad_generated_object import parse_object


class DeathTransitionTests(unittest.TestCase):
    def test_switch_schedule(self):
        game = Path(__file__).resolve().parents[2] / 'conker'
        obj = 'build/src/game_A9D90.c.o'
        name = 'func_1507CD64'
        entry = 0x1507CD64
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=game, text=True)
        args, = [shlex.split(line) for line in plan.splitlines()
                 if '/cc -c ' in line and f' -o {obj}.compact ' in line]
        with tempfile.TemporaryDirectory(dir='/tmp') as directory:
            raw = Path(directory) / 'owner.o'
            table = Path(directory) / 'table.bin'
            subprocess.run([*args[:-2], raw, args[-1]], cwd=game, check=True)
            code, refs = payload(raw, name)
            installed, bindings = payload(game / obj, name)
            self.assertEqual((len(code), len(refs)), (1012, 33))
            anchored = {off: [(kind, 'jtbl_8009B690_game' if sym == '.rodata' else sym)
                              for kind, sym in rows] for off, rows in refs.items()}
            self.assertEqual(anchored, bindings)
            with (game / 'retail_word_patches.us.csv').open(newline='') as stream:
                guards = [(int(r['offset'], 16), bytes.fromhex(r['expected'][2:]),
                           bytes.fromhex(r['replacement'][2:]))
                          for r in csv.DictReader(stream) if r['function'] == name]
            self.assertEqual(sorted(i for i, _, _ in guards),
                             [0x110, 0x114, 0x118, 0x120, 0x124, 0x12C, 0x130, 0x134])
            self.assertEqual(sorted(guards), [
                (i, code[i:i+4], installed[i:i+4]) for i in range(0, len(code), 4)
                if code[i:i+4] != installed[i:i+4]])

            # IDO stores the jump destinations relative to the raw text section.
            start = parse_object(raw)[1][name]['value']
            subprocess.run(['mips-linux-gnu-objcopy', '-j', '.rodata', '-O', 'binary',
                            raw, table], check=True)
            relocs = subprocess.check_output(
                ['mips-linux-gnu-objdump', '-r', '-j', '.rodata', raw], text=True)
            offsets = {int(row[0], 16) for line in relocs.splitlines()
                       if (row := line.split())[1:] == ['R_MIPS_32', '.text']}
            self.assertTrue(set(range(0, 68, 4)) <= offsets)
            targets = struct.unpack_from('>17I', table.read_bytes())
            addresses = struct.pack('>17I', *(entry + t - start for t in targets))
            elf = (game / 'build/conker.us.elf').read_bytes()
            with (game / 'conker.us.bin').open('rb') as rom:
                rom.seek(0xAA214)
                body = rom.read(1012)
                rom.seek(0x2275E0 + 0x8009B690 - 0x80082B20)
                self.assertEqual(addresses, rom.read(68))
            for addr, expected in [(entry, body), (0x8009B690, addresses)]:
                at = elf_slot_offset(elf, addr, len(expected))
                self.assertEqual(elf[at:at + len(expected)], expected)
