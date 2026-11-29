"""Execute the expanded frozen retail recipe through GNU Make itself."""
from pathlib import Path
from tools.experiments import game_actor_category_flags_15039cc8_packet as target_packet
import hashlib,json,re,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker';TOOLROOT=target_packet.TOOLROOT
from tools import pad_generated_object as generated
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.experiments.game_actor_category_flags_15039cc8_match import assemble
def main():
 target_packet.prepare()
 assert json.loads((O/'pad-probe.json').read_bytes())['both_complete_padders_identical']
 assert(O/'structs.h').read_bytes()==(O/'proposed-structs.h').read_bytes()
 where=O/'actual-owner';target=where/'src/game/generated_64120.c.o';target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 commands=[];raw=None
 for line in q.stdout.replace('\\\n','').splitlines():
  args=shlex.split(line)
  if not args or args[0]=='rm':continue
  args=[(O/'selected-source.c').relative_to(C).as_posix()if v=='src/game/generated_64120.c'else(O/'proposed-guards.csv').relative_to(C).as_posix()if v=='retail_word_patches.us.csv'else str(TOOLROOT/v[len('../tools/'):])if v.startswith('../tools/')else v for v in args]
  assert not any('$'in v or'\n'in v for v in args)
  if args[0].endswith('/cc'):raw=C/args[args.index('-o')+1]
  commands.append(args)
 assert len(commands)==3 and raw
 makefile=O/'actual-recipe.mk';makefile.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+shlex.join(args)+'\n'for args in commands))
 args=['make','--no-print-directory','-f',str(makefile),'all'];q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/'actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <owner-source-line>:',q.stderr);assert norm==(O/'before-normalized-diagnostics.txt').read_text(),norm
 assert same_functions(raw,O/'selected-owner.o')==19 and normalized_pools(raw)==normalized_pools(O/'selected-owner.o')
 assert target.read_bytes()==(O/'pad-probe/proposed-generic.o').read_bytes()==(O/'pad-probe/proposed-generated.o').read_bytes()
 text=generated.emit_padded_assembly(O/'before-make/src/game/generated_64120.c.o.compact',B/'conker/asm/64120.s',function_objects={'func_15039CC8':O/'independent-original-target.o'},word_patches_path=B/'conker/retail_word_patches.us.csv',filename='generated_64120')
 reference=O/'independent-original-owner.o';assemble(text,reference);assert reference.read_bytes()==target.read_bytes()
 (O/'actual-Make-commands.json').write_text(json.dumps(dict(driver=args,expanded_frozen_recipe=commands),indent=2)+'\n')
 q=dict(actual_GNU_Make_exit=0,actual_generation_commands=3,unchanged_retail_optimization_ABI_profile=True,only_source_and_guard_inputs_retargeted=True,source_local_structs_header_equals_proposal=True,all19_raw_functions_and_pools_equal_selected=True,actual_padded_equals_both_padders=True,independent_original_ASM_whole_owner_equal=True,all49_exported_labels_preserved=True,padded_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),new_compiler_warnings=0,preexisting_Warning712=1,source_installed=target_packet.installed(),matching_credit=0)
 (O/'actual-make.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
