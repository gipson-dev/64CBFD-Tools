"""Verify the remaining owner packet schedules against the current build."""
import csv
import itertools
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest
from unittest.mock import patch

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
from tools.tests import game_owner_packet_pair_1514d64c_guest as pair
from tools.tests import game_owner_effect_packet_1514e31c_guest as single


class OwnerPacketTests(unittest.TestCase):
    def test_live_callbacks(self):
        root = Path(__file__).resolve().parents[2]
        game = root / 'conker'
        obj = 'build/src/game/generated_179F30.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=game, text=True)
        args, = [shlex.split(line) for line in plan.splitlines()
                 if '/cc -c ' in line and f' -o {obj}.compact ' in line]
        elf = (game / 'build/conker.us.elf').read_bytes()
        with (game / 'retail_word_patches.us.csv').open(newline='') as stream:
            rows = list(csv.DictReader(stream))
        with tempfile.TemporaryDirectory(dir='/tmp') as directory:
            raw = Path(directory) / 'owner.o'
            subprocess.run([*args[:-2], raw, args[-1]], cwd=game, check=True)
            for model, size, count in [(pair, 800, 14), (single, 492, 18)]:
                name = f'func_{model.ENTRY:08X}'
                code, refs = pair.payload(raw, name)
                fitted, bindings = pair.payload(game / obj, name)
                self.assertEqual(len(code), size)
                self.assertEqual(refs, bindings)
                changes = [(i, code[i:i+4], fitted[i:i+4]) for i in range(0, size, 4)
                           if code[i:i+4] != fitted[i:i+4]]
                guards = [(int(r['offset'], 16), bytes.fromhex(r['expected'][2:]),
                           bytes.fromhex(r['replacement'][2:]))
                          for r in rows if r['function'] == name]
                self.assertEqual(len(guards), count)
                self.assertEqual(changes, sorted(guards))
                start = elf_slot_offset(elf, model.ENTRY, size)
                with (game / 'conker.us.bin').open('rb') as rom:
                    rom.seek(model.ENTRY - 0x14FD2B50)
                    retail = rom.read(size)
                self.assertEqual(elf[start:start + size], retail)
                linked = tuple(pair.bound_blob(fitted, refs, model.S))
                self.assertEqual(linked, struct.unpack(f'>{size // 4}I', retail))
                with patch.object(model, 'B', root):
                    self.replay(model, pair.bound_blob(code, refs, model.S), linked)

    def replay(self, model, raw, linked):
        masks = (range(4), range(16)) if model is pair else (range(2), range(4), range(4))
        for values in itertools.product((0, 1, 127, 128, 255), *masks, (0, 1, 11, 12), (0, 8)):
            case = model.Case(*values)
            for deep in (False, True):
                for words in (raw, linked):
                    # The pair has eight unused high bytes before frame normalization.
                    args = (304 if words is raw else 296, deep) if model is pair else (deep,)
                    machine = model.Oracle(words, case, *args)
                    machine.run()
                    expected = model.reference(case, *args)
                    self.assertEqual((model.public(machine.memory), machine.calls, machine.snaps), expected)
                    self.assertEqual(machine.r[2], 0x76543210)
                    self.assertEqual(machine.r[16:24], machine.before[16:24])
                    self.assertEqual(machine.r[28:], machine.before[28:])
                    self.assertEqual(machine.f[20:], machine.before_f[20:])
