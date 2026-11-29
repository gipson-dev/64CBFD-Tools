"""Replay the actual raw owner compile and measure bytes/bindings/neighbors."""
from pathlib import Path
from tools.experiments import game_actor_category_flags_15039cc8_packet as target_packet
import hashlib,json,re,shlex,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_15039CC8'
def compile_actual(source,label,include=None):
 target_packet.prepare()
 where=O/(label+'-make');target=where/'src/game/generated_64120.c.o';target.parent.mkdir(parents=True,exist_ok=True)
 p=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stderr
 commands=[shlex.split(l)for l in p.stdout.replace('\\\n','').splitlines()if l and not l.startswith('rm ')];assert len(commands)==3 and commands[0][0].endswith('/cc')
 args=[source.relative_to(C).as_posix()if a=='src/game/generated_64120.c'else a for a in commands[0]]
 if include is not None:args[args.index('-I'):args.index('-I')]=['-I',include.relative_to(C).as_posix()]
 q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,q.stderr
 normalized=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:', r'\1 <owner-source-line>:',q.stderr);(O/(label+'-normalized-diagnostics.txt')).write_text(normalized)
 if label=='before':assert 'Error ' not in normalized,normalized
 elif label=='candidate':assert normalized==(O/'before-normalized-diagnostics.txt').read_text(),('New diagnostics',normalized)
 (O/(label+'-commands.json')).write_text(json.dumps([args,*commands[1:]],indent=2)+'\n');raw=C/args[args.index('-o')+1];assert raw.is_file();return raw
