"""Fresh actual caller recipes using the exact old/new header in each namespace."""
import json,os,shlex,re
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
def main():
 deps=json.loads((p.O/'header-dependency-audit.json').read_bytes());caller=next(r for r in deps['consumers'] if r['caller_owner']);results=[];diagnostics=[]
 for phase,source,header in [('before',p.B/'conker/src/game_45B80.c',p.B/'conker/include/functions.h'),('after',p.O/'selected-caller-source.c',p.O/'proposed-headers/functions.h')]:
  work=p.O/('actual-caller-'+phase+'-make');assert not work.exists();target=work/'src/game_45B80.c.o';target.parent.mkdir(parents=True)
  overlay=p.O/('caller-'+phase+'-header');overlay.mkdir();(overlay/'functions.h').write_bytes(header.read_bytes());copy=p.O/('actual-caller-'+phase+'-source.c');copy.write_bytes(source.read_bytes())
  r=p.subprocess.run(['make','--no-print-directory','-f',str(p.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+work.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()],cwd=p.C,capture_output=True,text=True);assert r.returncode==0,r.stderr
  (p.O/('actual-caller-'+phase+'-dry-run.log')).write_text(r.stdout+r.stderr)
  commands=[shlex.split(line) for line in r.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')];assert len(commands)==3
  toolroot=getattr(p,'TOOLROOT',p.R/'tools');relative=os.path.relpath(toolroot,p.C).replace('\\','/');edited=[]
  for command in commands:
   command=[copy.relative_to(p.C).as_posix() if a=='src/game_45B80.c' else (p.O/'retail_word_patches.us.csv').relative_to(p.C).as_posix() if a=='retail_word_patches.us.csv' else relative+'/'+a[len('../tools/'):] if a.startswith('../tools/') else a for a in command]
   if command[0]=='../ido/ido5.3_recomp/cc':command=command[:1]+['-I',overlay.relative_to(p.C).as_posix()]+command[1:]
   edited.append(command)
  (p.O/('actual-caller-'+phase+'-commands.json')).write_text(json.dumps(edited,indent=2)+'\n');mk=p.O/('actual-caller-'+phase+'.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(a if a=='>' else shlex.quote(a) for a in command)+'\n' for command in edited))
  r=p.subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=p.C,capture_output=True,text=True);(p.O/('actual-caller-'+phase+'-Make.log')).write_text(r.stdout+r.stderr);assert r.returncode==0,r.stderr[-2000:]
  compact=p.Path(str(target)+'.compact');reference=p.R/caller[phase+'_object'];rawref=p.Path(str(reference)+'.compact')
  assert target.read_bytes()==reference.read_bytes()==(p.B/'conker/build/src/game_45B80.c.o').read_bytes()
  assert same_functions(compact,rawref,set())==16 and alloc_pools(compact)==alloc_pools(rawref)
  # Compare the complete inherited warning stream after exact source-path and
  # the measured two-line comment movement. Do not suppress new diagnostics.
  text=r.stderr.replace(copy.relative_to(p.C).as_posix(),'CALLER.c')
  if phase=='after':
   text=re.sub(r'CALLER.c, line (\d+):',lambda m:'CALLER.c, line '+str(int(m[1])-2 if int(m[1])>=454 else int(m[1]))+':',text)
  diagnostics.append(text)
  results.append(dict(phase=phase,recipe_stages=3,compiler_invocations=1,all16_raw_functions_bindings_and_pools_fixed=True,complete_padded_object_equal=True,padded_sha256=p.sha(target)))
 assert diagnostics[0]==diagnostics[1]
 report=dict(function=p.FN,actual_Make_stages=6,compiler_invocations=2,shared_pointer_prototype_and_four_word_conversion_boundaries_qualified=True,diagnostics_equal_after_exact_filename_and_comment_line_mapping=True,namespace_CLI_tools_routed=True,recipes=results,source_installed=False,matching_credit=0)
 (p.O/'actual-caller-Make-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
