"""Compile both caller owners with an explicit, consistent void(s32) interface."""
from pathlib import Path
from tools.experiments import game_actor_corner_quad_1506e2cc_packet as target_packet
import hashlib,json,re,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def compile_owner(owner,source,label):
    where=O/(label+'-make');target=where/'src'/(owner+'.c.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile',
        'BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    assert q.returncode==0,q.stderr
    commands=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
    commands=[[str(target_packet.TOOLROOT/a[9:])if a.startswith('../tools/')else a for a in cmd]for cmd in commands]
    assert len(commands) in(3,5),commands
    diagnostics='';raw=None
    for args in commands:
        if args[0].endswith('pad_c_object.py') or any('pad_c_object.py' in a for a in args):break
        args=[source.relative_to(C).as_posix() if a=='src/'+owner+'.c' else a for a in args]
        if '>' in args:
            assert args[-2]=='>'
            with (C/args[-1]).open('w') as dest:q=subprocess.run(args[:-2],cwd=C,stdout=dest,stderr=subprocess.PIPE,text=True)
        else:q=subprocess.run(args,cwd=C,capture_output=True,text=True)
        assert q.returncode==0,q.stderr
        if args[0].endswith('/cc'):raw=C/args[args.index('-o')+1];diagnostics=q.stdout+q.stderr
        else:assert not q.stderr,q.stderr
    assert raw
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',diagnostics)
    (O/(label+'-commands.json')).write_bytes((json.dumps(commands,indent=2)+'\n').encode())
    (O/(label+'-diagnostics.txt')).write_bytes(diagnostics.encode());return raw,norm
