"""Check the actor tick's earlier activity test and direct timer argument."""
import csv
import hashlib
import itertools
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

from tools.experiments import game_actor_state_tick_layout as layout
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows, elf_slot_offset
from tools.tests import test_game_actor_state_tick_layout as cases

GAME = Path(__file__).resolve().parents[2] / 'conker'
NAME = 'func_1508A6FC'
OWNER = 'build/src/game/generated_B3020.c.o'


def previous_schedule(raw, refs):
    """Map this IDO schedule back to the input of the checked layout recipe."""
    if hashlib.sha256(raw).hexdigest() != 'c11a354c1880e7c50db918ee4d4a5a330ecc4a3d3996780ddb8b94ae2a3056c8':
        raise ValueError('Unknown actor tick schedule')
    words = struct.unpack('>678I', raw)
    old = list(words)
    # IDO now initializes a2 at 389 and sets it at 407 instead of
    # carrying the timer flag in s5 across the earlier helper calls.
    old[288] = 0x0000A825  # move s5, zero
    old[389], old[390] = words[390], words[396]
    old[392] -= 1  # the timer branch now targets 402 instead of 401
    old[396:422] = words[397:423]
    old[406] = 0x24150001  # li s5, 1
    old[422] = 0x02A03025  # move a2, s5
    old[423:428] = words[424:429]
    old[428] = words[423]  # move a3, s4
    moved = {pos - 4 if 397 * 4 <= pos <= 422 * 4 else pos: entries
             for pos, entries in refs.items()}
    if len(moved) != len(refs):
        raise ValueError('Overlapping actor tick relocations')
    return struct.pack('>678I', *old), moved


class ActorTickSchedule(unittest.TestCase):
    def test_activity_and_timer(self):
        plan = subprocess.check_output(['make', '-Bn', OWNER], cwd=GAME, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if f' -o {OWNER}.compact ' in line and '/cc -c ' in line]
        with tempfile.TemporaryDirectory(dir='/tmp') as folder:
            obj = Path(folder) / 'tick.o'
            subprocess.run([*cmd[:-2], obj, 'src/game/generated_B3020.c'], cwd=GAME, check=True)
            raw, refs = payload(obj, NAME)
        previous = previous_schedule(raw, refs)
        fitted = layout.normalize(*previous)
        self.assertEqual(fitted, payload(GAME / OWNER, NAME))
        output, bindings = fitted
        with (GAME / 'retail_word_patches.us.csv').open() as stream:
            rows = [row for row in csv.DictReader(stream) if row['function'] == NAME]
        changes = [i for i in range(0, 2712, 4)
                   if raw[i:i+4] != output[i:i+4] or refs.get(i) != bindings.get(i)]
        self.assertEqual(len(changes), 331)
        self.assertEqual(changes, [int(row['offset'], 0) for row in rows])
        for i, row in zip(changes, rows):
            for key, data, table in [('expected', raw, refs), ('replacement', output, bindings)]:
                self.assertEqual(int(row[key], 0), struct.unpack_from('>I', data, i)[0])
                spec = '|'.join(':'.join(pair) for pair in table.get(i, ())) or '-'
                self.assertEqual(row[key + '_relocations'], spec)
        elf = (GAME / 'build/conker.us.elf').read_bytes()
        symbols = {n: f[1] for _, n, f, _ in symbol_rows(elf) if n}
        retail = struct.unpack_from('>678I', (GAME / 'conker.us.bin').read_bytes(), cases.guest.screen.ROM)
        pos = elf_slot_offset(elf, symbols[NAME], 2712)
        self.assertEqual(struct.unpack_from('>678I', elf, pos), retail)
        current, prior, linked = [bound_blob(*pair, symbols, elf_order=True)
                                  for pair in ((raw, refs), previous, fitted)]
        self.assertEqual(tuple(linked), retail)
        # Private slot writes distinguish raw code from the fitted schedule.
        # Compare like with like, including provider calls and public reads.
        names = (*cases.layout.source.MATCHED_HOMES, *cases.spills.CURSORS, 'eventByte', 'drawActor')
        self.assertEqual(len(names), 29)
        for name, phase in itertools.product(names, (0, 8)):
            factory = cases.draw if name in cases.layout.source.MATCHED_HOMES else cases.spills
            memory, options, target = factory.alias_case(name, phase)
            models = [cases.LiteralOracle(w, memory, phase, **options).run()
                      for w in (current, prior, linked, retail)]
            for model in models:
                self.assertGreater(model.provider.occurrences.get(target, 0), 0)
            self.assertTrue(cases.homes.observation(models[0]) == cases.homes.observation(models[1]), name)
            self.assertTrue(cases.state(models[2]) == cases.state(models[3]), name)
