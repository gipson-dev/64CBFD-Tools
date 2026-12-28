"""Exercise the installed particle callback and its two rounding paths."""
import csv
import json
import shlex
import struct
import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from tools.experiments.game_particle_state_15176b84_match import NAME, ROM, SOURCE
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests import game_particle_state_15176b84_native as native
from tools.tests import game_particle_state_15176b84_oracle as guest


class DirectParticleState(unittest.TestCase):
    def test_installed_dispatch(self):
        source = guest.source
        root = source.ROOT
        c = root / "conker"
        target = "build/src/game/generated_1A20A0.c.o"
        with (c / "retail_word_patches.us.csv").open() as ledger:
            self.assertFalse(any(r["function"] == NAME for r in csv.DictReader(ledger)))
        with tempfile.TemporaryDirectory(dir=c / "build") as folder:
            out = Path(folder)
            plan = subprocess.check_output(["make", "-Bn", target], cwd=c, text=True)
            cmd, = [shlex.split(line) for line in plan.splitlines()
                    if line.startswith("../ido/") and target + ".compact " in line]
            obj = out / "raw.o"
            cmd[cmd.index(target + ".compact")] = obj.relative_to(c).as_posix()
            subprocess.run(cmd, cwd=c, check=True)
            raw = payload(obj, NAME)
            fitted = payload(c / target, NAME)
            self.assertEqual(raw, fitted)
            retail = list(struct.unpack_from(">155I", (c / "conker.us.bin").read_bytes(), ROM))
            self.assertEqual(list(source.bound(*raw)), retail)
            owner = (root / SOURCE).read_text()
            start = owner.index("void " + NAME + "(")
            body = owner[start:owner.index("\n}", start) + 2]
            # Force the IDO cast on the host as a rounding regression control.
            implicit = body.replace("#if defined(__sgi) && !defined(__GNUC__)", "#if 1")
            (out / "selected.c").write_text(owner)
            with patch.object(source, "OUT", out):
                guest.main([retail, list(source.bound(*raw)), list(source.bound(*fitted))])
                native.main(body, implicit)
            report = json.loads((out / "behavior.json").read_text())
            self.assertEqual((report["cases"], report["dispatcher_cases"],
                              report["predivision_zero_prefixes"]), (841, 128, 16))
            native_runs = json.loads((out / "native-report.json").read_text())
            self.assertEqual([(r["cases"], r["effective_controls"]) for r in native_runs],
                             [(597, 5)] * 3)
