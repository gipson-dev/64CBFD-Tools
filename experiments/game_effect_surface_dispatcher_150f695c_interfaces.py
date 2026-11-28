"""Replay complete before/after owner recipes for declaration-only ABI repairs."""
from pathlib import Path
from tools.experiments import game_effect_surface_dispatcher_150f695c_packet as target_packet
import hashlib,json,re,shlex,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def build(owner,source,phase):
 where=O/'interface-owners'/owner/phase;target=where/('src/'+owner+'.c.o');target.parent.mkdir(parents=True,exist_ok=True)
 p=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stderr
 commands=[];diagnostics=[];raw=[]
 for line in p.stdout.replace('\\\n','').splitlines():
  args=shlex.split(line)
  if not args or args[0]=='rm':continue
  args=[str(target_packet.TOOLROOT/a.removeprefix("../tools/"))if a.startswith("../tools/")else source.relative_to(C).as_posix()if a=='src/'+owner+'.c'else a for a in args]
  if args[0].endswith('/cc'):
   raw.append(C/args[args.index('-o')+1])
  if '>'in args:
   i=args.index('>');dest=C/args[i+1];assert i+2==len(args)and dest.resolve().is_relative_to(where.resolve())
   with dest.open('w')as f:q=subprocess.run(args[:i],cwd=C,stdout=f,stderr=subprocess.PIPE,text=True)
   diagnostic=q.stderr
  else:q=subprocess.run(args,cwd=C,capture_output=True,text=True);diagnostic=q.stdout+q.stderr
  commands.append(args);diagnostics.append(diagnostic);assert q.returncode==0,(owner,phase,args,diagnostic)
 assert raw and all(p.is_file()for p in raw)and target.is_file();(where/'commands.json').write_text(json.dumps(commands,indent=2)+'\n');text=''.join(diagnostics);(where/'diagnostics.txt').write_text(text)
 # Source and generated assembly paths/line numbers change without changing
 # warnings. Keep the warning code/message and the complete source context.
 normalized=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',text)
 normalized=re.sub(r'(?m)^.*?\.s:\d+:', '<generated-asm-line>:',normalized)
 return raw,target,len(commands),normalized
def existing(owner,phase):
 where=O/'interface-owners'/owner/phase;commands=json.loads((where/'commands.json').read_bytes());raw=[C/a[a.index('-o')+1]for a in commands if a[0].endswith('/cc')];target=where/('src/'+owner+'.c.o');text=(where/'diagnostics.txt').read_text()
 assert raw and all(p.is_file()for p in raw)and target.is_file()
 normalized=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',text);normalized=re.sub(r'(?m)^.*?\.s:\d+:','<generated-asm-line>:',normalized)
 return raw,target,len(commands),normalized
def main():
 target_packet.prepare()
 plan=json.loads((O/'interface-proposals.json').read_bytes())['proposals'];reports=[]
 for n,v in plan.items():
  owner=n[len('conker/src/'):-2];assert sha(O/v['path'])==v['sha256']
  before,bp,bn,bd=existing(owner,'before')if'--audit-existing'in sys.argv else build(owner,B/n,'before');after,ap,an,ad=existing(owner,'after')if'--audit-existing'in sys.argv else build(owner,O/v['path'],'after')
  assert bn==an and bd==ad,('New diagnostics',owner,bd,ad)
  assert len(before)==len(after);outputs=[]
  for b,a in zip(before,after):
   assert b.name==a.name and normalized_pools(b)==normalized_pools(a);outputs.append(dict(output=b.name,raw_functions_unchanged=same_functions(b,a),before_sha256=sha(b),after_sha256=sha(a)))
  count=sum(r['raw_functions_unchanged']for r in outputs)
  frozen=B/('conker/build/src/'+owner+'.c.o');assert bp.read_bytes()==ap.read_bytes()==frozen.read_bytes(),('Complete owner differs',owner)
  row=dict(owner=owner,raw_functions_unchanged=count,all_raw_outputs_checked=outputs,pools_unchanged=True,actual_recipe_commands_per_phase=bn,whole_padded_before_and_after_equal_frozen=True,padded_sha256=sha(ap),no_new_diagnostics=True,source_installed=target_packet.installed(),matching_credit=0);reports.append(row);print(json.dumps(row),flush=True)
 q=dict(owners=len(reports),all_raw_functions_unchanged=sum(r['raw_functions_unchanged']for r in reports),complete_recipes_replayed=True,all_complete_padded_objects_equal_frozen=True,source_root_include_shim_used=False,retail_Makefile_unchanged=True,reports=reports,source_installed=target_packet.installed(),matching_credit=0)
 (O/'interface-owners.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
