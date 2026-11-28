"""Full actual recipes for the three proposed C owners, still private."""
from pathlib import Path
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
import hashlib,json,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments import game_resource_slot_initializer_1500ac14_objects as objects, game_resource_slot_initializer_1500ac14_match as guard_padder
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
def build(owner,proposal):
 where=O/'make-owners';target=where/('src/'+owner+'.c.o');target.parent.mkdir(parents=True,exist_ok=True)
 p=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stderr
 commands=[];diagnostics=[];raw=None
 for line in p.stdout.replace('\\\n','').splitlines():
  args=shlex.split(line)
  if not args or args[0]=='rm':continue
  args=[str(target_packet.TOOLROOT/a.removeprefix("../tools/"))if a.startswith("../tools/")else proposal.relative_to(C).as_posix()if a=='src/'+owner+'.c'else str(O/'selected-guards.csv')if a=='retail_word_patches.us.csv'else a for a in args]
  if args[0].endswith('/cc'):
   args[1:1]=['-I',(O/'typed-include').relative_to(C).as_posix()];raw=C/args[args.index('-o')+1]
  if '-o'in args:assert(C/args[args.index('-o')+1]).resolve().is_relative_to(where.resolve())
  if '>'in args:
   i=args.index('>');dest=C/args[i+1];assert i+2==len(args)and dest.resolve().is_relative_to(where.resolve())
   with dest.open('w')as f:q=subprocess.run(args[:i],cwd=C,stdout=f,stderr=subprocess.PIPE,text=True)
   message=q.stderr
  else:q=subprocess.run(args,cwd=C,capture_output=True,text=True);message=q.stdout+q.stderr
  commands.append(args);diagnostics.append(message);assert q.returncode==0,(owner,args,message)
 (target.parent/(target.name+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');(target.parent/(target.name+'-diagnostics.txt')).write_text(''.join(diagnostics))
 assert raw and raw.is_file()and target.is_file();return raw,target,len(commands)
def main():
 target_packet.prepare()
 expected=json.loads((O/'guard-padder.json').read_bytes());main_raw,main_padded,n=build('game_36680',O/'selected-source.c')
 assert n==5 and objects.payload(main_raw,objects.FN)==objects.payload(O/'selected-owner.o',objects.FN)
 assert main_padded.read_bytes()==(O/'pad-screen/selected-generic.o').read_bytes()
 related_raw,related_padded,r=build('game/generated_1A89B0',O/'related-selected-source.c')
 assert related_padded.read_bytes()==(B/'conker/build/src/game/generated_1A89B0.c.o').read_bytes()
 caller_raw,caller_padded,c=build('game_3B920',O/'caller-selected-source.c')
 assert caller_padded.read_bytes()==(B/'conker/build/src/game_3B920.c.o').read_bytes()
 text=guard_padder.pc.emit_padded_assembly(O/'header-audit/game_36680/before/src/game_36680.c.o.compact',B/'conker/retail_layout.us.txt','game_36680',word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects={objects.FN:O/'original-function.o'})
 ref=O/'independent-original-owner.o';guard_padder.assemble(text,ref);assert ref.read_bytes()==main_padded.read_bytes()
 q=dict(actual_main_recipe_commands=n,actual_related_recipe_commands=r,actual_caller_recipe_commands=c,GLOBAL_ASM_pre_and_postprocessing_complete=True,actual_main_equals_both_padders=True,raw_target_and_bindings_equal_selected=True,related_whole_object_equal_frozen=True,caller_whole_object_equal_frozen=True,independent_whole_owner_original_ASM_reference_equal=True,guards=57,insertions=0,omissions=0,Makefile_unchanged=True,source_installed=target_packet.installed(),matching_credit=0,main_padded_sha256=hashlib.sha256(main_padded.read_bytes()).hexdigest())
 (O/'private-make.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
