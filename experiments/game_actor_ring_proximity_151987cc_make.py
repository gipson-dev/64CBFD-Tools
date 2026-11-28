"""Replay the actual compiler/checker/binder/padder recipe without live source edits."""
from pathlib import Path
from tools.experiments import game_actor_ring_proximity_151987cc_packet as target_packet
import hashlib,json,re,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.tests.game_owner_pool import normalized_pools
OWNER='generated_1C2C60';FN='func_151987CC'
RULE='''# This actor/ring callback has one verified 2500.0f literal and twelve zero alignment bytes.
# Bind only after checking the complete compact owner, all functions, pool and relocations.
ifeq ($(VERSION),us)
$(BUILD_DIR)/$(SRC_DIR)/game/generated_1C2C60.c.o: $(SRC_DIR)/game/generated_1C2C60.c asm/1C2C60.s include/structs.h ../tools/check_actor_ring_proximity_151987cc_pool.py ../tools/experiments/game_actor_ring_proximity_151987cc_manifest.json ../tools/pad_generated_object.py retail_word_patches.us.csv Makefile
\t$(CC) -c -32 $(CFLAGS) $(OPT_FLAGS) $(MIPSBIT) -o $@.compact $<
\t$(PYTHON) ../tools/check_actor_ring_proximity_151987cc_pool.py $@.compact --bind-assembly $@.bound.s
\t$(AS) $(ASFLAGS) -o $@.bound.compact $@.bound.s
\t$(PYTHON) ../tools/pad_generated_object.py $@.bound.compact asm/1C2C60.s $@.padded.s --word-patches retail_word_patches.us.csv --filename generated_1C2C60
\t$(AS) $(ASFLAGS) -o $@ $@.padded.s
\t$(RM) $@.compact $@.padded.s $@.bound.compact $@.bound.s
endif

'''
def selected_makefile():
 s=(B/'conker/Makefile').read_text();old='$(BUILD_DIR)/$(SRC_DIR)/game/generated_116D40.c.o,$(GENERATED_SLICE_O_FILES))';assert s.count(old)==1;s=s.replace(old,'$(BUILD_DIR)/$(SRC_DIR)/game/generated_116D40.c.o $(BUILD_DIR)/$(SRC_DIR)/game/generated_1C2C60.c.o,$(GENERATED_SLICE_O_FILES))')
 at=s.index('$(STANDARD_GENERATED_SLICE_O_FILES): $(BUILD_DIR)/$(SRC_DIR)/game/generated_%.c.o:');s=s[:at]+RULE+s[at:];(O/'selected-Makefile').write_text(s);return O/'selected-Makefile'
def main():
 target_packet.prepare()
 makefile=selected_makefile();shadow=O/'make-owner';source='src/game/generated_1C2C60.c';target=shadow/(source+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 cmd=['make','-f',str(makefile),'-n','-B','-o','Makefile','BUILD_DIR='+shadow.relative_to(C).as_posix(),target.relative_to(C).as_posix()];q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 baseline_cmd=cmd[:];baseline_cmd[2]=str(B/'conker/Makefile');baseline=subprocess.run(baseline_cmd,cwd=C,capture_output=True,text=True);assert baseline.returncode==0,baseline.stderr
 def warnings(value):
  rows=[]
  for line in value.splitlines():
   m=re.fullmatch(r".+:\d+: warning: ((?:overriding|ignoring old) recipe for target '[^']+')",line);assert m,line;rows.append(m[1])
  return sorted(rows)
 existing_warnings=warnings(baseline.stderr);assert warnings(q.stderr)==existing_warnings,(q.stderr,baseline.stderr)
 (O/'actual-Make-plan.txt').write_text(q.stdout+q.stderr);commands=[]
 for line in q.stdout.replace('\\\n','').splitlines():
  args=shlex.split(line)
  if not args or args[0]=='rm':continue
  assert args[0]in('../ido/ido5.3_recomp/cc','python3','mips-linux-gnu-as'),args
  args=[str(target_packet.TOOLROOT/a.removeprefix('../tools/'))if a.startswith('../tools/')else(O/'selected-guards.csv').relative_to(C).as_posix()if a=='retail_word_patches.us.csv'else(O/'selected-source.c').relative_to(C).as_posix()if a==source else a for a in args]
  q=subprocess.run(args,cwd=C,capture_output=True,text=True);assert q.returncode==0,(args,q.stdout,q.stderr);assert not q.stderr,q.stderr;assert not q.stdout or args[1].endswith('check_actor_ring_proximity_151987cc_pool.py'),q.stdout;commands.append(args)
 assert len(commands)==5
 assert target.read_bytes()==(O/'qualified-owner/selected-generated.o').read_bytes()
 raw=Path(str(target)+'.compact');assert payload(raw,FN)==payload(O/'selected-owner.o',FN)and normalized_pools(raw)==normalized_pools(O/'selected-owner.o')
 (O/'actual-Make-commands.json').write_text(json.dumps(commands,indent=2)+'\n');q=dict(commands=5,pool_checker_executed=True,whole_padded_owner_equal=True,raw_body_bindings_and_pool_equal=True,profile_unchanged=True,selected_makefile_sha256=hashlib.sha256(makefile.read_bytes()).hexdigest(),padded_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),diagnostics=0,preexisting_Make_recipe_warnings=existing_warnings,new_Make_recipe_warnings=0,source_installed=target_packet.installed(),matching_credit=0,goal_status='active');(O/'private-Make.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
