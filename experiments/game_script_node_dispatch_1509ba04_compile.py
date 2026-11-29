"""Compile the complete mixed C/ASM owner via the unchanged Make-expanded recipe."""
from pathlib import Path
from tools.experiments import game_script_node_dispatch_1509ba04_packet as target_packet
import hashlib,json,re,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_1509BA04';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def compile_actual(source,label,include=None):
    where=O/(label+'-make');target=where/'src/game_C8950.c.o';target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(commands)==5 and commands[1][0].endswith('/cc')
    commands=[[str(target_packet.TOOLROOT/a[len('../tools/'):])if a.startswith('../tools/')else a for a in cmd]for cmd in commands]
    pre=commands[0];assert pre[-2]=='>';pre=[source.relative_to(C).as_posix()if a=='src/game_C8950.c'else a for a in pre[:-2]]
    with(C/commands[0][-1]).open('w')as out:q=subprocess.run(pre,cwd=C,stdout=out,stderr=subprocess.PIPE,text=True)
    assert q.returncode==0,q.stderr
    args=commands[1]
    if include is not None:args[args.index('-I'):args.index('-I')]=['-I',include.relative_to(C).as_posix()]
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,q.stderr
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);(O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    post=[source.relative_to(C).as_posix()if a=='src/game_C8950.c'else a for a in commands[2]];q=subprocess.run(post,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    (O/(label+'-commands.json')).write_text(json.dumps([pre,args,post,*commands[3:]],indent=2)+'\n');return C/args[args.index('-o')+1]
