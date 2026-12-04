"""Replay the actual three-stage owner Make recipe in private output directories."""
import json, shlex, shutil
from tools.experiments import game_sequence_resource_cleanup_1501e540_match as p
from tools.experiments.game_actor_state_tick_integration import same_functions
p.same_functions = same_functions

def build(label, source, expected):
    directory = p.O / ('actual-three-' + label + '-make')
    target = directory / 'src/game/generated_49D30.c.o'
    assert not directory.exists()
    target.parent.mkdir(parents=True)
    copy = p.O / ('actual-three-' + label + '-source.c')
    copy.write_bytes(source.read_bytes())
    dry_args = ['make', '--no-print-directory', '-f', str(p.B / 'conker/Makefile'),
                '-n', '-B', '-o', 'Makefile', 'BUILD_DIR=' + directory.relative_to(p.C).as_posix(),
                target.relative_to(p.C).as_posix()]
    q = p.subprocess.run(dry_args, cwd=p.C, capture_output=True, text=True)
    (p.O / ('actual-three-' + label + '-dry-run.log')).write_bytes((q.stdout + q.stderr).encode())
    assert q.returncode == 0, q.stderr[-2000:]
    commands = [shlex.split(line) for line in q.stdout.replace('\\\n', '').splitlines()
                if line and not line.startswith('rm ')]
    assert len(commands) == 3
    cc = [row for row in commands if row[0] == '../ido/ido5.3_recomp/cc']
    assert len(cc) == 1 and all(flag in cc[0] for flag in ('-O2', '-g3', '-mips2', '-o32'))
    assert '-Wo,-loopunroll,0' in cc[0]
    source_name = 'src/game/generated_49D30.c'
    commands = [[copy.relative_to(p.C).as_posix() if value == source_name else
                 (p.B / 'conker/retail_word_patches.us.csv').relative_to(p.C).as_posix()
                 if value == 'retail_word_patches.us.csv' else value for value in row]
                for row in commands]
    (p.O / ('actual-three-' + label + '-commands.json')).write_bytes((json.dumps(commands, indent=2) + '\n').encode())
    mk = p.O / ('actual-three-' + label + '.mk')
    mk.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n' + ''.join(
        '\t' + ' '.join(value if value == '>' else shlex.quote(value) for value in row) + '\n'
        for row in commands)).encode())
    q = p.subprocess.run(['make', '--no-print-directory', '-f', str(mk), 'all'],
                         cwd=p.C, capture_output=True, text=True)
    (p.O / ('actual-three-' + label + '-Make.log')).write_bytes((q.stdout + q.stderr).encode())
    assert q.returncode == 0, q.stderr[-2000:]
    assert q.stderr == (p.O / 'before-diagnostics.txt').read_text(), 'New Make diagnostic; inspect saved log'
    assert target.read_bytes() == expected.read_bytes()
    raw = p.Path(str(target) + '.compact')
    helper = p.O / ('before.o' if label == 'before' else 'selected-owner.o')
    assert p.same_functions(helper, raw, set()) == 57
    assert p.normalized_pools(helper) == p.normalized_pools(raw)
    return dict(label=label, actual_recipe_stages=len(commands), profile=['-O2', '-g3', '-Wo,-loopunroll,0', '-mips2', '-o32'],
                compiler_invocations=1, complete_padded_object_equal=True, all57_raw_bodies_bindings_and_pools_equal=True,
                source_sha256=p.sha(copy), padded_sha256=p.sha(target), raw_sha256=p.sha(raw),
                baseline_CRLF_diagnostics_unchanged=True)

def main():
    rows = [build('before', p.B / p.SRC, p.B / 'conker/build/src/game/generated_49D30.c.o'),
            build('selected', p.O / 'selected-source.c', p.O / 'selected-generated.o')]
    out = dict(function=p.FN, recipes=rows, stages=6, raw_byte_exact=True,
               source_installed=False, matching_credit=0)
    (p.O / 'actual-Make-screen.json').write_bytes((json.dumps(out, indent=2) + '\n').encode())
    print(json.dumps(out), flush=True)

if __name__ == '__main__':
    main()
