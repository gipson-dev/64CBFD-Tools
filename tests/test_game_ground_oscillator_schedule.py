"""Check the installed ground oscillator independently of the historical candidate."""
import csv
from pathlib import Path
import shlex
import struct
import subprocess
import tempfile
import unittest

from tools.tests import game_ground_link_151aadf8_dispatcher as dispatcher
from tools.tests import game_ground_link_151aadf8_oracle as guest
from tools.tests import game_ground_link_151aadf8_proof as proof

GAME = Path(__file__).resolve().parents[2] / "conker"
UNIT = "src/game/generated_1D6E80.c"
TARGET = "build/" + UNIT + ".o"
NAME = "func_151AADF8"


class GroundOscillatorSchedule(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        plan = subprocess.check_output(["make", "-n", "-W", UNIT, TARGET], cwd=GAME, text=True)
        cmd, = [shlex.split(line) for line in plan.splitlines()
                if "/cc -c " in line and f" -o {TARGET}.compact " in line]
        with tempfile.TemporaryDirectory() as folder:
            obj = Path(folder) / "raw.o"
            subprocess.run([*cmd[:-2], obj, cmd[-1]], cwd=GAME, check=True)
            cls.raw, cls.refs = guest.payload(obj, NAME)
        cls.fitted, cls.bindings = guest.payload(GAME / TARGET, NAME)
        cls.words = list(guest.bound_blob(cls.raw, cls.refs, guest.SYMS))
        with (GAME / "conker.us.bin").open("rb") as rom:
            rom.seek(0x1D82A8)
            cls.retail = list(struct.unpack(">166I", rom.read(664)))
            rom.seek(0x22FA90)
            cls.callbacks = rom.read(92)
            rom.seek(dispatcher.ENTRY - 0x14FD2B50)
            cls.parent = list(struct.unpack(">158I", rom.read(dispatcher.SIZE)))

    def test_owner_and_link(self):
        self.assertEqual((len(self.raw), len(self.fitted)), (664, 664))
        self.assertEqual((len(self.refs), len(self.bindings)), (16, 16))
        self.assertEqual(self.words[13], 0x8FBF0044)
        changes = [55, 56, 57, 58, 113, 114, 122, 124, 125, 126]
        with (GAME / "retail_word_patches.us.csv").open() as stream:
            rows = [r for r in csv.DictReader(stream) if r["function"] == NAME]
        self.assertEqual([int(r["offset"], 0) for r in rows], [4*i for i in changes])
        self.assertTrue(all(not r["insert_after"] and r["omit"] == "false" for r in rows))
        self.assertEqual([i for i in range(166) if self.words[i] != self.retail[i]], changes)
        self.assertEqual(list(guest.bound_blob(self.fitted, self.bindings, guest.SYMS)), self.retail)
        elf = (GAME / "build/conker.us.elf").read_bytes()
        for addr, data in [(guest.ENTRY, struct.pack(">166I", *self.retail)),
                           (dispatcher.TABLE, self.callbacks),
                           (dispatcher.ENTRY, struct.pack(">158I", *self.parent))]:
            start = dispatcher.elf_slot_offset(elf, addr, len(data))
            self.assertEqual(elf[start:start+len(data)], data)

    def test_private_state_and_schedule(self):
        # Only private RNG spills need moving for the complete state comparison.
        aligned = self.words[:]
        for i in (122, 124, 125, 126):
            self.assertEqual(aligned[i], self.retail[i] + 4)
            aligned[i] -= 4
        terms = proof.Terms()
        expected, _ = proof.run(self.retail, "retail", terms, None)
        actual, _ = proof.run(aligned, "raw", terms, None)
        self.assertEqual(len(expected), 7)
        self.assertEqual(actual, expected)
        aligned[122] += 4
        stale, _ = proof.run(aligned, "raw", terms, None)
        self.assertNotEqual(stale, expected)

    def test_guest_and_dispatch(self):
        self.assertEqual(struct.unpack_from(">I", self.callbacks, 56)[0], guest.ENTRY)
        for words in (self.words, self.retail):
            for case in guest.cases():
                guest.verify(words, case)
            for case in dispatcher.cases():
                dispatcher.verify(words, self.parent, case, self.callbacks)


if __name__ == "__main__":
    unittest.main()
