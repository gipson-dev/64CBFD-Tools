"""Replay every affected actual owner recipe with explicit header overlays."""
import json,shlex
from tools.experiments import game_player_status_setter_15085710_match as p
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools

def build(row,label):
 owner,name,key=row['owner'],row['source'],row['object'];directory=p.O/('actual-'+owner+'-'+label);assert not directory.exists()
 target=directory/'src'/('game/'+owner+'.c.o' if owner.startswith('generated_') else owner+'.c.o');target.parent.mkdir(parents=True)
 make=p.O/('Makefile-'+label);recipe=(p.B/'conker/Makefile').read_text()
 old='game/generated_B21B0.c.o: RETAIL_RODATA_SYMBOL := jtbl_8009D9A0';assert recipe.count(old)==1
 if label=='after':recipe=recipe.replace(old,old.replace('D9A0','D970'),1)
 if make.exists():assert make.read_text()==recipe
 else:make.write_bytes(recipe.encode())
 args=['make','--no-print-directory','-f',str(make),'-n','-B','-o','Makefile','BUILD_DIR='+directory.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()]
 q=p.subprocess.run(args,cwd=p.C,capture_output=True,text=True);(p.O/('actual-'+owner+'-'+label+'-dry-run.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr
 commands=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
 source=p.O/('selected-source.c' if label=='after' else 'before.c') if owner=='generated_B21B0' else p.O/('abi-'+owner+'-normal-'+label+'.c')
 assert source.is_file();original=name.removeprefix('conker/');replaced=source.relative_to(p.C).as_posix();guards=(p.O/'proposed-guards.csv' if label=='after' else p.B/'conker/retail_word_patches.us.csv').relative_to(p.C).as_posix()
 # Processed sources must preserve the recipe's complete relative directory.
 # Replacing its embedded source suffix also keeps input/postprocessor paired.
 def replace(a):
  if a=='retail_word_patches.us.csv':return guards
  if a==original:return replaced
  if a.endswith('/'+original):return a[:-len(original)]+replaced
  return a
 commands=[[replace(a) for a in row] for row in commands]
 for row in commands:
  if '>' in row:(p.C/row[row.index('>')+1]).parent.mkdir(parents=True,exist_ok=True)
 compilers=[row for row in commands if row[0]=='../ido/ido5.3_recomp/cc'];assert len(compilers)==(2 if owner in ('game_33990','generated_B3020') else 1)
 for command in compilers:assert all(a in command for a in ('-O2','-g3','-mips2','-o32'))
 (p.O/('actual-'+owner+'-'+label+'-commands.json')).write_bytes((json.dumps(commands,indent=2)+'\n').encode())
 mk=p.O/('actual-'+owner+'-'+label+'.mk');mk.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(a if a=='>' else shlex.quote(a) for a in row)+'\n' for row in commands)).encode())
 q=p.subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=p.C,capture_output=True,text=True);(p.O/('actual-'+owner+'-'+label+'-Make.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr[-3000:]
 expected=p.O/'selected-generated.o' if owner=='generated_B21B0' and label=='after' else p.B/key
 assert target.read_bytes()==expected.read_bytes(),(owner,label,'padded object')
 rawrows=[]
 for command in compilers:
  raw=p.C/command[command.index('-o')+1];profile='no-unroll' if '-Wo,-loopunroll,0' in command else 'normal'
  helper=p.O/('selected-owner.o' if label=='after' else 'before.o') if owner=='generated_B21B0' else p.O/('abi-'+owner+'-'+profile+'-'+label+'.o')
  count=same_functions(raw,helper);assert alloc_pools(raw)==alloc_pools(helper)
  rawrows.append(dict(profile=profile,all_functions_fixed=count))
 return dict(owner=owner,label=label,stages=len(commands),compiler_invocations=len(compilers),raw_profiles=rawrows,padded_SHA256=p.sha(target),complete_padded_object_equal=True)

def main():
 census=json.loads((p.O/'corrected-census.json').read_bytes());owners={row['owner']:row for row in census['original_full_callers']};report=[]
 for _,row in sorted(owners.items()):
  for label in ('before','after'):
   result=build(row,label);report.append(result);(p.O/'actual-Make-progress.json').write_bytes((json.dumps(report,indent=2)+'\n').encode());print(json.dumps(result),flush=True)
 out=dict(function=p.FN,affected_owners=10,recipes=report,compiler_invocations=sum(r['compiler_invocations'] for r in report),stages=sum(r['stages'] for r in report),both_mixed_profile_recipes_preserved=True,all_other_padded_owner_objects_fixed=True,matched_getter_linked_image_check_required=True,source_installed=False,matching_credit=0)
 (p.O/'actual-Make-screen.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
