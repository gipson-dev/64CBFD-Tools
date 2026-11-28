"""Replay the actual generated Make recipe using the expanded original table anchor."""
from pathlib import Path
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_packet as target_packet
import hashlib,json,re,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
from tools.experiments import game_preset_pointer_selector_1519003c_match as prior
from tools.experiments import game_actor_matrix_extents_15184150_sequenced_match as objects
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests.game_owner_pool import normalized_pools
def main():
 target_packet.prepare()
 assert(O/'selected-guards.csv').read_bytes().startswith((O/'committed-guard-origin.csv').read_bytes())
 old=(B/'conker/Makefile').read_bytes();makefile=O/'selected-Makefile';makefile.write_bytes(old)
 shadow=O/'make-owner';source='src/game/generated_1B1600.c';target=shadow/(source+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(makefile),'-n','-B','-o','Makefile','BUILD_DIR='+shadow.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 warnings=[]
 for line in q.stderr.splitlines():
  m=re.fullmatch(r".+:\d+: warning: ((?:overriding|ignoring old) recipe for target '[^']+')",line);assert m,line;warnings.append(m[1])
 assert len(warnings)==6;(O/'actual-Make-plan.txt').write_text(q.stdout+q.stderr);commands=[];diagnostics=''
 for line in q.stdout.replace('\\\n','').splitlines():
  args=shlex.split(line)
  if not args or args[0]=='rm':continue
  assert args[0]in('../ido/ido5.3_recomp/cc','python3','mips-linux-gnu-as'),args
  args=[str(target_packet.TOOLROOT/a.removeprefix('../tools/'))if a.startswith('../tools/')else(O/'selected-guards.csv').relative_to(C).as_posix()if a=='retail_word_patches.us.csv'else(O/'selected-source.c').relative_to(C).as_posix()if a==source else a for a in args]
  p=subprocess.run(args,cwd=C,capture_output=True,text=True);assert p.returncode==0,(args,p.stdout,p.stderr)
  if args[0].endswith('/cc'):diagnostics=p.stdout+p.stderr
  else:assert not(p.stdout or p.stderr),(args,p.stdout,p.stderr)
  commands.append(args)
 assert len(commands)==3 and not diagnostics
 assert prior.diagnostics(diagnostics)==prior.diagnostics((O/'before-qualified-diagnostics.txt').read_text())
 assert target.read_bytes()==(O/'pad-screen/selected-generated.o').read_bytes()
 raw=Path(str(target)+'.compact');assert payload(raw,'func_15184150')==payload(O/'selected-owner.o','func_15184150')and normalized_pools(raw)==normalized_pools(O/'selected-owner.o')
 (O/'actual-Make-commands.json').write_text(json.dumps(commands,indent=2)+'\n');(O/'actual-Make-compiler-diagnostics.txt').write_text(diagnostics)
 q=dict(commands=3,generated_padder=True,Makefile_unchanged=True,whole_padded_owner_equal=True,raw_body_bindings_and_pool_equal=True,profile_unchanged=True,existing_guard_history_preserved=True,new_guard_rows=2,padded_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),selected_makefile_sha256=hashlib.sha256(makefile.read_bytes()).hexdigest(),preexisting_compiler_warnings=0,new_compiler_warnings=0,preexisting_Make_recipe_warnings=sorted(warnings),new_Make_recipe_warnings=0,source_installed=target_packet.installed(),matching_credit=0,goal_status='active')
 (O/'private-Make.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
