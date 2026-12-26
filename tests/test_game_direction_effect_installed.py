"""Compare the installed directional emitter with the US image and provider model."""
import csv
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

from tools.experiments.game_actor_state_tick_integration import elf_slot_offset, symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests import game_direction_effect_factory_integration as caller
from tools.tests import game_direction_effect_factory_oracle as model

ROOT = Path(__file__).resolve().parents[2]
GAME = ROOT / 'conker'
NAME = 'func_15154684'


class DirectionEffectInstalled(unittest.TestCase):
    def test_caller_and_emitter(self):
        obj = 'build/src/game/generated_17CAF0.c.o'
        plan = subprocess.check_output(['make', '-Bn', obj], cwd=GAME, text=True)
        args, = [shlex.split(line) for line in plan.splitlines()
                 if '/cc -c ' in line and ' -o ' + obj + '.compact ' in line]
        with tempfile.TemporaryDirectory(dir='/tmp') as folder:
            tmp = Path(folder)
            proof = caller.qualify(ROOT, tmp)
            self.assertEqual(proof['original_callers'], 1)
            self.assertTrue(proof['all_required_input_bytes_have_pre_call_store_evidence'])
            subprocess.run([*args[:-2], tmp / 'raw.o', args[-1]], cwd=GAME, check=True)
            raw, refs = payload(tmp / 'raw.o', NAME)
        fitted, bindings = payload(GAME / obj, NAME)
        self.assertEqual((len(raw), len(refs)), (512, 11))
        self.assertEqual(refs, bindings)
        with (GAME / 'retail_word_patches.us.csv').open(newline='') as stream:
            guards = [(int(row[2], 16), int(row[3], 16), int(row[4], 16))
                      for row in csv.reader(stream) if row[1] == NAME]
        self.assertEqual(guards, [(0x140, 0x46148482, 0x4610A482),
                                  (0x164, 0x46164282, 0x4608B282)])
        adjusted = bytearray(raw)
        for at, before, after in guards:
            self.assertEqual(struct.unpack_from('>I', raw, at)[0], before)
            self.assertNotIn(at, refs)
            struct.pack_into('>I', adjusted, at, after)
        self.assertEqual(adjusted, fitted)
        elf = (GAME / 'build/conker.us.elf').read_bytes()
        symbols = {n: row[1] for _, n, row, _ in symbol_rows(elf) if n}
        rom = (GAME / 'conker.us.bin').read_bytes()
        retail = struct.unpack_from('>128I', rom, model.ROM)
        at = elf_slot_offset(elf, model.ENTRY, 512)
        self.assertEqual(struct.unpack_from('>128I', elf, at), retail)
        self.assertEqual(tuple(bound_blob(fitted, refs, symbols)), retail)
        compiled = bound_blob(raw, refs, symbols)
        seen = set()
        for channel in range(256):
            case = model.Case(channel % 8, (channel // 8) % 8, channel % 2 * 8, channel)
            initial = model.fixture(case, symbols)
            memory, calls, payloads, ni, nf, count = model.reference(initial, case, symbols)
            machines = [model.Machine(code, initial, case, model.ENTRY, symbols).run()
                        for code in (retail, compiled)]
            reference, actual = machines
            self.assertEqual(model.semantic_state(actual), model.semantic_state(reference))
            self.assertEqual(model.public(actual.memory, case), model.public(memory, case))
            self.assertEqual(model.normalize_calls(actual), model.normalize_expected(calls, symbols))
            self.assertEqual(model.normalize_payloads(actual.payloads), model.normalize_payloads(payloads))
            self.assertEqual((actual.rng_i, actual.rng_f, actual.submits), (ni, nf, count))
            seen.update(actual.visits)
        self.assertEqual(len(seen.intersection(range(model.ENTRY, model.ENTRY + 512, 4))), 124)
