"""Check the live surface-effect compiler output before guest replay."""
import csv
from pathlib import Path
import runpy
import shlex
import struct
import subprocess
import tempfile

from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


def raw_surface_effect(test, game, elf, unit, name, retail, count, offsets, *, pool=None):
    obj = f"build/src/game/generated_{unit}.c.o"
    plan = subprocess.check_output(["make", "-Bn", obj], cwd=game, text=True)
    command, = [shlex.split(line) for line in plan.splitlines()
                if "/cc -c " in line and f" -o {obj}.compact " in line]
    with tempfile.TemporaryDirectory(dir="/tmp") as folder:
        raw = Path(folder) / f"generated_{unit}.o"
        subprocess.run([*command[:-2], raw, command[-1]], cwd=game, check=True)
        code, refs = payload(raw, name)
        if pool:
            symbol, sites = pool
            checker = game.parent / "scripts/verify-game-effect-pools.py"
            runpy.run_path(str(checker))["check_pool"](raw, symbol)
            test.assertEqual(sorted(i for i, rows in refs.items()
                                    if any(n == ".rodata" for _, n in rows)), sites)
            refs = {i: [(kind, symbol if n == ".rodata" else n) for kind, n in rows]
                    for i, rows in refs.items()}
    fitted, bindings = payload(game / obj, name)
    test.assertEqual((len(code), len(fitted), len(refs)), (len(retail), len(retail), count))
    with (game / "retail_word_patches.us.csv").open(newline="") as stream:
        rows = [row for row in csv.DictReader(stream) if row["function"] == name]
    test.assertEqual([int(row["offset"], 0) for row in rows], offsets)
    changes = [i for i in range(0, len(code), 4)
               if code[i:i+4] != fitted[i:i+4] or refs.get(i) != bindings.get(i)]
    test.assertEqual(changes, offsets)
    for row, i in zip(rows, offsets):
        for key, data, table in (("expected", code, refs), ("replacement", fitted, bindings)):
            test.assertEqual(int(row[key], 0), struct.unpack_from(">I", data, i)[0])
            label = "|".join(f"{kind}:{symbol}" for kind, symbol in table.get(i, []))
            test.assertEqual(row[key + "_relocations"], label or "-")
    if offsets:
        # Only the ring span load and the independent stack address may trade places.
        left, right = offsets
        for i, j in ((left, right), (right, left)):
            test.assertEqual(code[i:i+4], fitted[j:j+4])
            test.assertEqual(refs.get(i), bindings.get(j))
    symbols = {n: r[1] for _, n, r, _ in symbol_rows(elf) if n}
    fmt = f">{len(code) // 4}I"
    test.assertEqual(struct.pack(fmt, *bound_blob(fitted, bindings, symbols)), retail)
    return struct.pack(fmt, *bound_blob(code, refs, symbols))
