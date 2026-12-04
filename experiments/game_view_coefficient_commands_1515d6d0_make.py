"""Replay the actual owner-specific five-stage Make recipe before and after."""
import json,shlex,os
from tools.experiments import game_view_coefficient_commands_1515d6d0_match as p
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
def build(phase,source,raw,padded,guards,diagnostics):
 work=p.O/('actual-target-'+phase+'-make');target=work/'src/game/generated_18A8F0.c.o';assert not target.exists();target.parent.mkdir(parents=True,exist_ok=True)
 copy=p.O/('actual-target-'+phase+'-source.c');copy.write_bytes(source.read_bytes());normal='src/game/generated_18A8F0.c'
 q=p.subprocess.run(['make','--no-print-directory','-f',str(p.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+work.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()],cwd=p.C,capture_output=True,text=True)
 (p.O/('actual-target-'+phase+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 commands=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
 assert len(commands)==5;cc=[row for row in commands if row[0]=='../ido/ido5.3_recomp/cc'];assert len(cc)==1
 assert all(flag in cc[0] for flag in ('-O2','-g3','-Wo,-loopunroll,0','-mips2','-o32'))
 commands=[[copy.relative_to(p.C).as_posix() if a==normal else guards.relative_to(p.C).as_posix() if a=='retail_word_patches.us.csv' else a for a in row] for row in commands]
 toolroot=getattr(p,'TOOLROOT',p.R/'tools');relative=os.path.relpath(toolroot,p.C).replace('\\','/')
 commands=[[relative+'/'+a[len('../tools/'):] if a.startswith('../tools/') else a for a in row] for row in commands]
 (p.O/('actual-target-'+phase+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n')
 mk=p.O/('actual-target-'+phase+'.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(a if a=='>' else shlex.quote(a) for a in row)+'\n' for row in commands))
 q=p.subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=p.C,capture_output=True,text=True);(p.O/('actual-target-'+phase+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-1600:]
 expected=diagnostics.read_text();packet=getattr(p,'PACKET',p.O);old=(packet/('before-retail-profile.c' if phase=='before' else 'candidate13-final-readable.c')).relative_to(p.C).as_posix()
 assert q.stderr.replace(copy.relative_to(p.C).as_posix(),'OWNER.c')==expected.replace(old,'OWNER.c')
 compact=p.Path(str(target)+'.compact');assert same_functions(compact,raw,set())==35
 assert p.normalized_pools(compact)==p.normalized_pools(raw) and alloc_pools(compact)==alloc_pools(raw)
 assert target.read_bytes()==padded.read_bytes()
 return dict(phase=phase,recipe_stages=5,compiler_invocations=1,all35_raw_functions_and_bindings_fixed=True,all_allocatable_sections_and_pools_fixed=True,complete_padded_object_equal=True,exact_source_filename_normalized_diagnostics_equal=True,raw_sha256=p.sha(compact),padded_sha256=p.sha(target))
def main():
 rows=[]
 for phase,source,raw,padded,guards,diagnostics in [('before',p.B/p.SRC,p.O/p.BEFORE,p.B/'conker/build/src/game/generated_18A8F0.c.o',p.B/'conker/retail_word_patches.us.csv',p.O/p.DIAGNOSTICS),('after',p.O/'selected-source.c',p.O/'selected-owner.o',p.O/'selected-generated.o',p.O/'retail_word_patches.us.csv',p.O/'candidate13-final-readable-diagnostics.txt')]:
  rows.append(build(phase,source,raw,padded,guards,diagnostics))
 report=dict(function=p.FN,actual_Make_stages=10,compiler_invocations=2,existing_no_unroll_override_preserved=True,Makefile_unchanged=True,recipes=rows,source_installed=False,matching_credit=0)
 (p.O/'actual-Make-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
