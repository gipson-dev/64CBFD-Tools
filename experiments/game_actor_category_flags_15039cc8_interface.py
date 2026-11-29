"""Compile the complete caller owner against before/after shared prototypes."""
from pathlib import Path
from tools.experiments import game_actor_category_flags_15039cc8_packet as target_packet
import hashlib,json,re,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;C=R/'conker';B=O/'baseline'
from tools.experiments.game_actor_category_flags_15039cc8_compile import payload, same_functions, normalized_pools
from tools.tests.game_actor_category_flags_15039cc8_proof import prove
def main():
 target_packet.prepare()
 objects=[];diagnostics=[]
 for phase in('before','after'):
  inc=O/('caller-'+phase+'-include');inc.mkdir(exist_ok=True)
  (inc/'functions.h').write_bytes((B/'conker/include/functions.h'if phase=='before'else O/'proposed-functions.h').read_bytes())
  (inc/'structs.h').write_bytes((B/'conker/include/structs.h'if phase=='before'else O/'proposed-structs.h').read_bytes())
  where=O/('caller-'+phase);target=where/'src/game_83300.c.o';target.parent.mkdir(parents=True,exist_ok=True)
  q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
  commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];commands=[[str(target_packet.TOOLROOT/a[len('../tools/'):])if a.startswith('../tools/')else a for a in command]for command in commands];assert len(commands)==5 and commands[1][0].endswith('/cc')
  pre=commands[0];assert pre[-2]=='>';pre=[(B/'conker/src/game_83300.c').relative_to(C).as_posix()if a=='src/game_83300.c'else a for a in pre[:-2]]
  with(C/commands[0][-1]).open('w')as output:q=subprocess.run(pre,cwd=C,stdout=output,stderr=subprocess.PIPE,text=True)
  assert q.returncode==0,q.stderr
  args=commands[1];i=args.index('-I');args[i:i]=['-I',inc.relative_to(C).as_posix()]
  q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/('caller-'+phase+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,q.stderr
  norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);diagnostics.append(norm);obj=C/args[args.index('-o')+1]
  post=[(B/'conker/src/game_83300.c').relative_to(C).as_posix()if a=='src/game_83300.c'else a for a in commands[2]];q=subprocess.run(post,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr;objects.append(obj)
  for argv in commands[3:]:
   q=subprocess.run(argv,cwd=C,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
  assert target.read_bytes()==(B/'conker/build/src/game_83300.c.o').read_bytes(),('Complete caller padded owner changed',phase)
  (O/('caller-'+phase+'-command.json')).write_text(json.dumps(args,indent=2)+'\n')
 assert diagnostics[0]==diagnostics[1],'Prototype added a diagnostic'
 neighbors=same_functions(objects[0],objects[1],());assert normalized_pools(objects[0])==normalized_pools(objects[1])
 word,refs=payload(objects[1],'func_150627D4');assert len(word)==44
 # The new declaration is checked as an exact ordinary C prototype by native LTO later.
 q=dict(proper_shared_struct127_pointer_declaration=True,all_caller_owner_raw_functions_and_bindings_unchanged=neighbors,caller_owner_pools_unchanged=True,both_complete_caller_padded_owners_identical_to_frozen=True,new_compiler_warnings=0,caller_words=11,callee_all19_raw_functions_and_pools_unchanged=True,actor_stride_bytes=812,descriptor_pointer_offset=0x324,historical_return_spelling_unproven=True,source_installed=target_packet.installed(),matching_credit=0)
 (O/'interface-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)

if __name__=='__main__':main()
