"""Replay the existing five-command mixed-owner Make recipe privately."""
from pathlib import Path
from tools.experiments import game_type_parameter_defaults_151216f8_packet as target_packet
import hashlib,json,re,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests.game_owner_pool import normalized_pools
FN='func_151216F8';OWNER='generated_14D110'
def main():
 target_packet.prepare()
 makefile=B/'conker/Makefile';shadow=O/'make-owner';source='src/game/generated_14D110.c';target=shadow/(source+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 cmd=['make','-f',str(makefile),'-n','-B','-o','Makefile','BUILD_DIR='+shadow.relative_to(C).as_posix(),target.relative_to(C).as_posix()]
 q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 warnings=[]
 for line in q.stderr.splitlines():
  m=re.fullmatch(r".+:\d+: warning: ((?:overriding|ignoring old) recipe for target '[^']+')",line);assert m,line;warnings.append(m[1])
 assert len(warnings)==6
 (O/'actual-Make-plan.txt').write_text(q.stdout+q.stderr);commands=[]
 for line in q.stdout.replace('\\\n','').splitlines():
  args=shlex.split(line)
  if not args or args[0]=='rm':continue
  assert args[0]in('../ido/ido5.3_recomp/cc','python3','mips-linux-gnu-as'),args
  args=[str(target_packet.TOOLROOT/a.removeprefix('../tools/'))if a.startswith('../tools/')else(O/'selected-guards.csv').relative_to(C).as_posix()if a=='retail_word_patches.us.csv'else(O/'selected-source.c').relative_to(C).as_posix()if a==source else a for a in args]
  if '>'in args:
   at=args.index('>');assert at==len(args)-2;q=subprocess.run(args[:at],cwd=C,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr;(C/args[-1]).write_text(q.stdout)
  else:
   q=subprocess.run(args,cwd=C,capture_output=True,text=True);assert q.returncode==0,(args,q.stdout,q.stderr);assert not(q.stdout or q.stderr),(q.stdout,q.stderr)
  commands.append(args)
 assert len(commands)==5
 assert target.read_bytes()==(O/'qualified-owner/selected-generated.o').read_bytes()
 raw=Path(str(target)+'.compact');assert payload(raw,FN)==payload(O/'selected-owner.o',FN)and normalized_pools(raw)==normalized_pools(O/'selected-owner.o')
 (O/'actual-Make-commands.json').write_text(json.dumps(commands,indent=2)+'\n')
 q=dict(commands=5,GLOBAL_ASM_processing=True,original_ASM_neighbors=1,Makefile_unchanged=True,whole_padded_owner_equal=True,raw_body_bindings_and_pool_equal=True,profile_unchanged=True,
  padded_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),diagnostics=0,preexisting_Make_recipe_warnings=sorted(warnings),new_Make_recipe_warnings=0,
  source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'private-Make.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
