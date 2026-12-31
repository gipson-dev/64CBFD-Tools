"""Compile the primary IDO object for a quad callback without running the padder."""
import shlex
import subprocess
import tempfile
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob


def compiler_words(root, unit, function, symbols):
    owner = f'build/src/{unit}.c.o'
    plan = subprocess.check_output(['make', '-Bn', owner], cwd=root, text=True)
    command, = [shlex.split(line) for line in plan.splitlines()
                if '/cc -c ' in line and f' -o {owner}.compact ' in line]
    with tempfile.TemporaryDirectory(dir='/tmp') as tmp:
        obj = Path(tmp) / 'raw.o'
        subprocess.run([*command[:-2], obj, command[-1]], cwd=root, check=True)
        data, refs = payload(obj, function)
    return bound_blob(data, refs, symbols)
