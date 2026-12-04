"""Replay actual unchanged Make recipes for the renderer and ABI caller owner."""
import json,shlex
from tools.experiments import game_view_actor_display_pass_151135c4_match as p
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
def build(label,owner,source,raw_expected,padded_expected,guards):
 directory=p.O/('actual-'+label+'-make-v2');target=directory/('src/'+('game/' if owner.startswith('generated_') else '')+owner+'.c.o');assert not directory.exists();target.parent.mkdir(parents=True)
 copy=p.O/('actual-'+label+'-source.c');copy.write_bytes(source.read_bytes());src='src/'+('game/' if owner.startswith('generated_') else '')+owner+'.c'
 args=['make','--no-print-directory','-f',str(p.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+directory.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()]
 q=p.subprocess.run(args,cwd=p.C,capture_output=True,text=True);(p.O/('actual-'+label+'-dry-run.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr
 lines=q.stderr.splitlines();assert len(lines)==6 and all('warning:' in line and any(name in line for name in ('generated_12D630.c.o','generated_F44D0.c.o','generated_F5800.c.o')) for line in lines)
 commands=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')];assert len(commands)==(5 if owner=='generated_13D350' else 3)
 cc=[row for row in commands if row[0]=='../ido/ido5.3_recomp/cc'];assert len(cc)==1 and all(flag in cc[0] for flag in ('-O2','-g3','-mips2','-o32')) and not any('-Wo,' in a for a in cc[0])
 commands=[[copy.relative_to(p.C).as_posix() if a==src else guards.relative_to(p.C).as_posix() if a=='retail_word_patches.us.csv' else a for a in row] for row in commands]
 (p.O/('actual-'+label+'-commands.json')).write_bytes((json.dumps(commands,indent=2)+'\n').encode());mk=p.O/('actual-'+label+'.mk');mk.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(a if a=='>' else shlex.quote(a) for a in row)+'\n' for row in commands)).encode())
 q=p.subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=p.C,capture_output=True,text=True);(p.O/('actual-'+label+'-Make.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr[-2000:]
 if owner=='game_45B80':
  original='caller-before' if label.endswith('before') else 'caller-selected';expected=(p.O/(original+'-diagnostics.txt')).read_text();old=(p.O/(original+'.c')).relative_to(p.C).as_posix();assert q.stderr.replace(copy.relative_to(p.C).as_posix(),'CANONICAL.c')==expected.replace(old,'CANONICAL.c')
 else:
  expected=(p.O/'before-diagnostics.txt').read_text();assert q.stderr==expected
 compact=p.Path(str(target)+'.compact');n=16 if owner=='game_45B80' else 34
 assert target.read_bytes()==padded_expected.read_bytes() and same_functions(raw_expected,compact,set())==n and p.normalized_pools(raw_expected)==p.normalized_pools(compact) and alloc_pools(raw_expected)==alloc_pools(compact)
 return dict(label=label,owner=owner,actual_recipe_stages=len(commands),compiler_invocations=1,default_profile_preserved=True,all_raw_functions_and_bindings_fixed=n,pools_and_all_allocatable_sections_fixed=True,complete_padded_object_equal=True,source_sha256=p.sha(copy),padded_sha256=p.sha(target),diagnostic_bytes=len(q.stderr.encode()),diagnostics_equal_to_same_source_private_compile=True)
def main():
 old=p.B/'conker/retail_word_patches.us.csv';new=p.O/'retail_word_patches.us.csv';rows=[]
 for label,source,raw,padded,guards in [('target-before',p.B/p.SRC,p.O/'before.o',p.B/'conker/build/src/game/generated_13D350.c.o',old),('target-selected',p.O/'selected-source.c',p.O/'selected-owner.o',p.O/'selected-generated.o',new)]:rows.append(build(label,'generated_13D350',source,raw,padded,guards))
 for label,source,raw,guards in [('caller-before',p.B/'conker/src/game_45B80.c',p.O/'caller-before.o',old),('caller-selected',p.O/'selected-caller-source.c',p.O/'caller-selected.o',new)]:rows.append(build(label,'game_45B80',source,raw,p.B/'conker/build/src/game_45B80.c.o',guards))
 out=dict(function=p.FN,recipes=rows,stages=16,compiler_invocations=4,source_owners=2,production_compiler_invocations_expected=2,raw_byte_exact=False,retail_body_words=132,retail_slot_words=132,retained_alignment_words=0,guards=9,omissions=0,insertions=0,caller_padded_object_unchanged=True,source_installed=False,matching_credit=0)
 (p.O/'actual-Make-screen.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
