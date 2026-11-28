"""Actual target recipe and independent original-ASM whole-owner reference."""
from pathlib import Path
from tools.experiments import game_linked_attachments_update_150f6178_packet as target_packet
import hashlib,json,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker';from tools.experiments import game_linked_attachments_update_150f6178_objects as objects
from tools.experiments import game_linked_attachments_update_150f6178_match as guard_padder
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
def main():
 target_packet.prepare()
 where=O/'make-owner';target=where/'src/game/generated_1228D0.c.o';target.parent.mkdir(parents=True,exist_ok=True)
 p=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stderr
 commands=[];diagnostics=[];raw=None
 for line in p.stdout.replace('\\\n','').splitlines():
  args=shlex.split(line)
  if not args or args[0]=='rm':continue
  args=[str(target_packet.TOOLROOT/a.removeprefix("../tools/"))if a.startswith("../tools/")else(O/'selected-source.c').relative_to(C).as_posix()if a=='src/game/generated_1228D0.c'else str(O/'selected-guards.csv')if a=='retail_word_patches.us.csv'else a for a in args]
  if args[0].endswith('/cc'):raw=C/args[args.index('-o')+1]
  if '>'in args:
   i=args.index('>');dest=C/args[i+1]
   with dest.open('w')as f:q=subprocess.run(args[:i],cwd=C,stdout=f,stderr=subprocess.PIPE,text=True)
   text=q.stderr
  else:q=subprocess.run(args,cwd=C,capture_output=True,text=True);text=q.stdout+q.stderr
  assert q.returncode==0,(args,text);commands.append(args);diagnostics.append(text)
 assert len(commands)==3 and raw and raw.is_file()
 assert same_functions(raw,O/'selected-owner.o')==24 and normalized_pools(raw)==normalized_pools(O/'selected-owner.o')
 assert target.read_bytes()==(O/'pad-screen/selected-generic.o').read_bytes()==(O/'pad-screen/selected-generated.o').read_bytes()
 reference=O/'independent-original-owner.o';text=guard_padder.pc.emit_padded_assembly(O/'before-make/src/game/generated_1228D0.c.o.compact',B/'conker/retail_layout.us.txt','generated_1228D0',word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects={objects.FN:O/'original-function.o'});guard_padder.assemble(text,reference);assert reference.read_bytes()==target.read_bytes()
 (O/'private-Make-commands.json').write_text(json.dumps(commands,indent=2)+'\n');(O/'private-Make-diagnostics.txt').write_text(''.join(diagnostics))
 q=dict(actual_commands=3,unchanged_retail_profile=True,all24_raw_functions_and_pools_equal_selected=True,actual_padded_equals_both_padders=True,independent_original_ASM_whole_owner_equal=True,padded_sha256=hashlib.sha256(target.read_bytes()).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'private-make.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
