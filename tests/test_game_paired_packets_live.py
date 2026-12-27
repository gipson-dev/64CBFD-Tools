"""Recompile both fixed-size owner packets and replay their callers and native ABI."""
import csv
from pathlib import Path
import shlex
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests import game_paired_packet_constructors_guest as guest
from tools.tests import game_paired_packet_constructors_native as native
from tools.tests import game_paired_packet_constructors_window as window


class FixedPacketTests(unittest.TestCase):
    def test_live_packets(self):
        game = Path(__file__).resolve().parents[2] / 'conker'
        obj = 'build/src/game/generated_179F30.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=game, text=True)
        args, = [shlex.split(line) for line in plan.splitlines()
                 if '/cc -c ' in line and f' -o {obj}.compact ' in line]
        elf = (game / 'build/conker.us.elf').read_bytes()
        with (game / 'retail_word_patches.us.csv').open(newline='') as stream:
            guarded = {row[1] for row in csv.reader(stream) if row}

        with tempfile.TemporaryDirectory(dir='/tmp') as directory:
            out = Path(directory)
            raw = out / 'paired.o'
            subprocess.run([*args[:-2], raw, args[-1]], cwd=game, check=True)
            with (game / 'conker.us.bin').open('rb') as retail:
                for address, offset in [(0x1514E00C, 0x17B4BC), (0x1514E194, 0x17B644)]:
                    name = f'func_{address:08X}'
                    self.assertNotIn(name, guarded)
                    code, refs = payload(raw, name)
                    self.assertEqual((len(code), len(refs)), (392, 7))
                    self.assertEqual((code, refs), payload(game / obj, name))
                    at = elf_slot_offset(elf, address, len(code))
                    retail.seek(offset)
                    self.assertEqual(elf[at:at + len(code)], retail.read(len(code)))

            # Isolate the shared packet types and the two live bodies for the SDK32 harness.
            source = (game / args[-1]).read_text()
            start = source.index('typedef struct { f32 v[6]')
            stop = source.index('extern f32 D_800A5DF4', start)
            callbacks = source.index('/* Construct the fixed packet', stop)
            end = source.index('\n}', source.index('void func_1514E194(u8 *owner) {', callbacks))
            (out / 'paired_source.c').write_text(source[start:stop] + source[callbacks:end + 2])
            with patch.object(guest, 'out', out), patch.object(native, 'out', out):
                guest.main()
                window.main()
                native.main()
