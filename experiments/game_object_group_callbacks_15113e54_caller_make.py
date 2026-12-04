"""Audit the complete dependent caller through both real three-stage recipes."""
import json,shlex
from tools.experiments import game_object_group_callbacks_15113e54_match as p
SOURCE='src/game_45B80.c';OBJECT='src/game_45B80.c.o'
def build(phase):
 stem='actual-caller-'+phase+'-v2';directory=p.O/(stem+'-make');target=directory/OBJECT;assert not directory.exists();target.parent.mkdir(parents=True)
 source=p.B/'conker/src/game_45B80.c' if phase=='before' else p.O/'caller-selected-source.c';copy=p.O/(stem+'-source.c');copy.write_bytes(source.read_bytes())
 q=p.subprocess.run(['make','--no-print-directory','-f',str(p.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+directory.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()],cwd=p.C,capture_output=True,text=True)
 (p.O/(stem+'-dry-run.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr[-2000:]
 commands=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')];assert len(commands)==3 and commands[1][:2]==['python3','../tools/pad_c_object.py'] and commands[2][0]=='mips-linux-gnu-as',commands
 cc=[row for row in commands if row[0]=='../ido/ido5.3_recomp/cc'];assert len(cc)==1 and all(flag in cc[0] for flag in ('-O2','-g3','-mips2','-o32')) and not any('-Wo,' in value for value in cc[0])
 guards=p.B/'conker/retail_word_patches.us.csv' if phase=='before' else p.O/'proposed-guards.csv'
 commands=[[copy.relative_to(p.C).as_posix() if word==SOURCE else guards.relative_to(p.C).as_posix() if word=='retail_word_patches.us.csv' else word for word in row] for row in commands]
 (p.O/(stem+'-commands.json')).write_bytes((json.dumps(commands,indent=2)+'\n').encode());mk=p.O/(stem+'.mk');mk.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(word if word=='>' else shlex.quote(word) for word in row)+'\n' for row in commands)).encode())
 q=p.subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=p.C,capture_output=True,text=True);(p.O/(stem+'-Make.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr[-2000:]
 expected_diag=(p.O/('caller-'+('before' if phase=='before' else 'selected')+'-diagnostics.txt')).read_text();actual_name=copy.relative_to(p.C).as_posix();helper_name='build/'+p.PACKET.name+'/caller-'+('before' if phase=='before' else 'selected')+'.c'
 assert q.stderr.count(actual_name)==expected_diag.count(helper_name)==3 and q.stderr.replace(actual_name,SOURCE)==expected_diag.replace(helper_name,SOURCE),'Inspect exact existing Warning712 source-path differences'
 expected=p.B/'conker/build/src/game_45B80.c.o';assert target.read_bytes()==expected.read_bytes(),'Dependent padded object changed; inspect all sections before any installation'
 raw=p.Path(str(target)+'.compact');helper=p.O/('caller-'+('before' if phase=='before' else 'selected')+'.o');assert p.same_functions(helper,raw,set())==16 and p.normalized_pools(helper)==p.normalized_pools(raw)
 return dict(phase=phase,compiler_invocations=1,actual_recipe_stages=len(commands),profile=['-O2','-g3','-mips2','-o32'],all16_raw_functions_bindings_and_pools_fixed=True,complete_padded_object_identical_to_baseline=True,padded_sha256=p.sha(target),raw_sha256=p.sha(raw),source_sha256=p.sha(copy),exact_three_temporary_warning_filename_rebases=True,all_other_diagnostics_unchanged=True)
def main():
 rows=[build(phase) for phase in ('before','selected')];out=dict(function=p.FN,caller_owner='game_45B80',recipes=rows,compiler_invocations=2,actual_recipe_stages=6,dependent_object_excluded=False,source_installed=False,matching_credit=0)
 (p.O/'actual-caller-Make-screen.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
