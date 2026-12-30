"""Compile a particle emitter with its primary Make recipe before padding."""
import shlex
import subprocess
import tempfile
from pathlib import Path

from tools.experiments.game_paired_ground_constructor_match import payload


def compile_emitter(game, source, name):
    target = 'build/' + source + '.o'
    plan = subprocess.check_output(
        ['make', '-n', '-W', source, target], cwd=game, text=True
    )
    (cmd,) = [shlex.split(line) for line in plan.splitlines()
              if line.startswith('../ido/') and f' -o {target}.compact ' in line]
    if cmd[-1] != source:
        raise ValueError(f'Unexpected emitter source {cmd[-1]}')
    with tempfile.TemporaryDirectory() as temp:
        obj = Path(temp) / 'emitter.o'
        subprocess.run([*cmd[:-2], obj, source], cwd=game, check=True)
        raw, reloc = payload(obj, name)
        pool = Path(temp) / 'pool.bin'
        subprocess.run(['mips-linux-gnu-objcopy', '-O', 'binary', '-j', '.rodata', obj, pool],
                       check=True)
        return raw, reloc, pool.read_bytes()
