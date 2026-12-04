"""Replay the actual five-stage owner Make recipe in private output directories."""
import json, shlex, shutil
from tools.experiments import game_object_group_callbacks_15113e54_match as p

def build(label, source, expected):
    directory = p.O / ('actual-counted-' + label + '-make')
    target = directory / 'src/game/generated_13D350.c.o'
    assert not directory.exists()
    target.parent.mkdir(parents=True)
    copy = p.O / ('actual-counted-' + label + '-source.c')
    copy.write_bytes(source.read_bytes())
    dry_args = ['make', '--no-print-directory', '-f', str(p.B / 'conker/Makefile'),
                '-n', '-B', '-o', 'Makefile', 'BUILD_DIR=' + directory.relative_to(p.C).as_posix(),
                target.relative_to(p.C).as_posix()]
    q = p.subprocess.run(dry_args, cwd=p.C, capture_output=True, text=True)
    (p.O / ('actual-counted-' + label + '-dry-run.log')).write_bytes((q.stdout + q.stderr).encode())
    assert q.returncode == 0, q.stderr[-2000:]
    commands = [shlex.split(line) for line in q.stdout.replace('\\\n', '').splitlines()
                if line and not line.startswith('rm ')]
    assert len(commands) == 5
    cc = [row for row in commands if row[0] == '../ido/ido5.3_recomp/cc']
    assert len(cc) == 1 and all(flag in cc[0] for flag in ('-O2', '-g3', '-mips2', '-o32'))
    assert not any('-Wo,' in value for value in cc[0])
    source_name = 'src/game/generated_13D350.c'
    commands = [[copy.relative_to(p.C).as_posix() if value == source_name else
                 ((p.B / 'conker/retail_word_patches.us.csv') if label == 'before' else (p.O / 'proposed-guards.csv')).relative_to(p.C).as_posix()
                 if value == 'retail_word_patches.us.csv' else value for value in row]
                for row in commands]
    (p.O / ('actual-counted-' + label + '-commands.json')).write_bytes((json.dumps(commands, indent=2) + '\n').encode())
    mk = p.O / ('actual-counted-' + label + '.mk')
    mk.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n' + ''.join(
        '\t' + ' '.join(value if value == '>' else shlex.quote(value) for value in row) + '\n'
        for row in commands)).encode())
    q = p.subprocess.run(['make', '--no-print-directory', '-f', str(mk), 'all'],
                         cwd=p.C, capture_output=True, text=True)
    (p.O / ('actual-counted-' + label + '-Make.log')).write_bytes((q.stdout + q.stderr).encode())
    assert q.returncode == 0, q.stderr[-2000:]
    assert q.stderr == (p.O / 'before-diagnostics.txt').read_text(), 'New Make diagnostic; inspect saved log'
    assert target.read_bytes() == expected.read_bytes()
    raw = p.Path(str(target) + '.compact')
    helper = p.O / ('before.o' if label == 'before' else 'selected-owner.o')
    assert p.same_functions(helper, raw, set()) == 34
    assert p.normalized_pools(helper) == p.normalized_pools(raw)
    return dict(label=label, actual_recipe_stages=len(commands), profile=['-O2', '-g3', '-mips2', '-o32'],
                compiler_invocations=1, complete_padded_object_equal=True, all34_raw_bodies_bindings_and_pools_equal=True,
                source_sha256=p.sha(copy), padded_sha256=p.sha(target), raw_sha256=p.sha(raw),
                baseline_CRLF_diagnostics_unchanged=True)

def main():
    rows = [build('before', p.B / p.SRC, p.B / 'conker/build/src/game/generated_13D350.c.o'),
            build('selected', p.O / 'selected-source.c', p.O / 'selected-generated.o')]
    out = dict(function=p.FN, recipes=rows, stages=10, raw_byte_exact=False,
               source_installed=False, matching_credit=0)
    (p.O / 'actual-Make-screen.json').write_bytes((json.dumps(out, indent=2) + '\n').encode())
    print(json.dumps(out), flush=True)

if __name__ == '__main__':
    main()
