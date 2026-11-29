"""Compile the complete one-function owner using its frozen Make profile."""
from pathlib import Path
from tools.experiments import game_template_instance_150121c0_packet as target_packet
import hashlib, json, shlex, struct, subprocess, sys
R = target_packet.ROOT; O = target_packet.OUT; B = O / 'baseline'; C = R / 'conker'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
FN = 'func_150121C0'; OWNER = 'game_3F670'
def compile_actual(source, label, owner=OWNER):
    where = O / (label + '-make'); target = where / ('src/' + owner + '.c.o')
    target.parent.mkdir(parents=True, exist_ok=True)
    q = subprocess.run(['make', '-f', str(B/'conker/Makefile'), '-n', '-B', '-o', 'Makefile',
        'BUILD_DIR='+where.relative_to(C).as_posix(), target.relative_to(C).as_posix()],
        cwd=C, capture_output=True, text=True)
    assert q.returncode == 0, q.stderr
    commands = [shlex.split(s) for s in q.stdout.replace('\\\n', '').splitlines() if s and not s.startswith('rm ')]
    commands=[[str(target_packet.TOOLROOT/x[9:]) if x.startswith("../tools/") else x for x in args] for args in commands]
    assert len(commands) in (3,5), commands
    diagnostics='';ran=[];raw=None
    for command in commands[:1 if len(commands)==3 else 3]:
        args=[source.relative_to(C).as_posix() if a=='src/'+owner+'.c' else a for a in command]
        if '>' in args:
            assert args[-2]=='>'
            with (C/args[-1]).open('w') as f:q=subprocess.run(args[:-2],cwd=C,stdout=f,stderr=subprocess.PIPE,text=True)
        else:q=subprocess.run(args,cwd=C,capture_output=True,text=True)
        assert q.returncode==0,q.stderr
        diagnostics+=q.stderr;ran.append(args)
        if args[0].endswith('/cc'):raw=C/args[args.index('-o')+1]
    assert raw
    (O/(label+'-diagnostics.txt')).write_text(diagnostics)
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=commands, executed_raw_stages=ran), indent=2)+'\n')
    return raw
def main():
    target_packet.prepare()
    for label, source in [('before', B/'conker/src/game_3F670.c'), ('selected', O/'selected.c')]:
        obj = compile_actual(source, label)
        d, refs = payload(obj, FN)
        symbols = {n:int(n.rsplit('_',1)[1],16) for rr in refs.values() for _,n in rr if n != 'memcpy'}
        symbols['memcpy'] = 0x10022ec0
        words = bound_blob(d, refs, symbols)
        truth = struct.unpack('>105I', (O/'original-function.bin').read_bytes())
        (O/(label+'-words.json')).write_text(json.dumps(dict(words=words, relocations=refs), indent=2)+'\n')
        print(json.dumps(dict(label=label, words=len(words), frame=(-words[0])&65535,
            direct_words=sum(a==b for a,b in zip(words,truth)),
            differences=[(i,f'{a:08X}',f'{b:08X}') for i,(a,b) in enumerate(zip(words,truth)) if a!=b],
            source_SHA256=hashlib.sha256(source.read_bytes()).hexdigest())), flush=True)
if __name__ == '__main__': main()
