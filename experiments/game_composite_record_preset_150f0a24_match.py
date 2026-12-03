"""Sealed composite attachment preset: fresh original-profile owner replays."""
from pathlib import Path
import hashlib,json,os,shlex,shutil,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-composite-record-preset-150f0a24-n199-private';B=PACKET/'baseline';FN='func_150F0A24';SRC='src/game/generated_11C2B0.c'
MANIFEST=json.loads((TOOLROOT/'experiments/game_composite_record_preset_150f0a24_manifest.json').read_bytes())
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert sha(receipt)==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid'] and proof['manifest_sha256']==sha(TOOLROOT/'experiments/game_composite_record_preset_150f0a24_manifest.json')
assert proof['function']==FN and proof['checked_inputs']==len(MANIFEST['inputs'])
O=Path(os.environ['CBFD_REPLAY_OUTPUT']).resolve();assert PACKET in O.parents and O.name.startswith('replay-') and not O.exists();O.mkdir()
for name,digest in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/name;assert sha(src)==digest;dst=O/name;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools

def run(args,cwd=C,log=None):
 q=subprocess.run([str(a) for a in args],cwd=cwd,capture_output=True,text=True)
 if log:(O/log).write_text(q.stdout+q.stderr)
 assert q.returncode==0,(args,q.stdout[-2000:],q.stderr[-2000:])
 return q.stdout

def compile_raw(text,label):
 source=O/(label+'-source.c');source.write_text(text);build=O/(label+'-make');target=build/(SRC+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 dry=run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],log=label+'-dry-Make.log')
 commands=[shlex.split(line) for line in dry.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
 assert len(commands)==3 and commands[0][0]=='../ido/ido5.3_recomp/cc' and commands[1][1]=='../tools/pad_generated_object.py' and commands[2][0]=='mips-linux-gnu-as',commands
 assert all(v in commands[0] for v in ('-O2','-g3','-mips2','-o32'))
 commands=[[(source.relative_to(C).as_posix() if v==SRC else v) for v in row] for row in commands]
 (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');run(commands[0],log=label+'-compiler.log')
 obj=O/(label+'-owner.o');obj.write_bytes(Path(C/commands[0][commands[0].index('-o')+1]).read_bytes())
 return obj

def fresh_owners():
 before=compile_raw((B/('conker/'+SRC)).read_text(),'before')
 after=compile_raw((O/'selected-source.c').read_text(),'candidate07')
 assert payload(after,FN)==payload(PACKET/'qualified-inputs/selected-owner.o',FN)
 assert same_functions(before,after,{FN})==43 and normalized_pools(before)==normalized_pools(after)
 assert payload(before,'func_150EEE00')==payload(after,'func_150EEE00')
 return before,after
