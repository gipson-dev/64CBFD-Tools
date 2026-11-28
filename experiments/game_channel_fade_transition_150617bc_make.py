"""Replay the actual GLOBAL_ASM owner recipe with only private source/guard inputs."""
from pathlib import Path
from tools.experiments import game_channel_fade_transition_150617bc_packet as target_packet
import hashlib,json,shlex,subprocess,sys
from tools.experiments import game_channel_fade_transition_150617bc_match as objects
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_actor_transform_position_match import diagnostic_rows
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';FN='func_150617BC'
def main():
 target_packet.prepare()
 shadow=O/'make-owner';source='src/game_83300.c';target=shadow/(source+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 command=['make','-f','Makefile','-n','-B','-o','Makefile','BUILD_DIR='+shadow.relative_to(C).as_posix(),target.relative_to(C).as_posix()];p=subprocess.run(command,cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stderr;(O/'actual-Make-plan.txt').write_text(p.stdout+p.stderr);commands=[];diagnostics=[]
 for line in p.stdout.replace('\\\n','').splitlines():
  args=shlex.split(line)
  if not args or args[0]in('rm','true'):continue
  assert args[0]in('../ido/ido5.3_recomp/cc','python3','mips-linux-gnu-as'),args
  args=[str(target_packet.TOOLROOT/a.removeprefix('../tools/'))if a.startswith('../tools/')else(O/'selected-guards.csv').relative_to(C).as_posix()if a=='retail_word_patches.us.csv'else(O/'selected-owner.c').relative_to(C).as_posix()if a==source else a for a in args]
  if '>'in args:
   pos=args.index('>');assert pos==len(args)-2;p=subprocess.run(args[:pos],cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stderr;(C/args[-1]).write_text(p.stdout);diagnostics.append(p.stderr)
  else:p=subprocess.run(args,cwd=C,capture_output=True,text=True);assert p.returncode==0,(args,p.stdout,p.stderr);assert not p.stdout;diagnostics.append(p.stderr)
  commands.append(args)
 assert len(commands)==5,commands
 assert diagnostic_rows(''.join(diagnostics))==diagnostic_rows((O/'before-qualified-diagnostics.txt').read_text())==diagnostic_rows((O/'selected-owner-diagnostics.txt').read_text())
 assert target.read_bytes()==(O/'qualified-owner/selected-generated.o').read_bytes();raw=Path(str(target)+'.compact');assert payload(raw,FN)==payload(O/'selected-owner.o',FN)and normalized_pools(raw)==normalized_pools(O/'selected-owner.o');assert objects.same_functions(raw,O/'selected-owner.o')==89
 (O/'actual-Make-commands.json').write_text(json.dumps(commands,indent=2)+'\n');q=dict(commands=5,GLOBAL_ASM_processing=True,original_handwritten_neighbors=18,whole_padded_owner_equal=True,raw_body_bindings_and_pools_equal=True,profile_unchanged=True,new_diagnostics=0,existing_diagnostics=8,padded_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0);(O/'private-Make.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
