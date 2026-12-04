"""Execute the actual pinned owner recipes in fresh private output directories."""
import json,shlex
from tools.experiments import game_sine_particle_stream_151c4820_match as p
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
C=p.R/'conker';SOURCE='src/game/generated_1EF500.c';OWNER='generated_1EF500'
def build(label,source,raw_expected,padded_expected):
 directory=p.O/('actual-'+label+'-make');target=directory/(SOURCE+'.o');assert not directory.exists();target.parent.mkdir(parents=True)
 copy=p.O/('actual-'+label+'-source.c');copy.write_bytes(source.read_bytes())
 args=['make','--no-print-directory','-f',str(p.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+directory.relative_to(C).as_posix(),target.relative_to(C).as_posix()]
 q=p.subprocess.run(args,cwd=C,capture_output=True,text=True);(p.O/('actual-'+label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 warnings=q.stderr.splitlines();assert len(warnings)==6 and all('warning:'in s and any(n in s for n in ('generated_12D630.c.o','generated_F44D0.c.o','generated_F5800.c.o'))for s in warnings)
 commands=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')]
 assert len(commands)==5,commands
 cc=[r for r in commands if r[0]=='../ido/ido5.3_recomp/cc'];assert len(cc)==1 and all(f in cc[0]for f in ('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in a for a in cc[0])
 guards=(p.B/'conker/retail_word_patches.us.csv')if label=='before'else(p.O/'selected-guards.csv');layout=p.B/'conker/retail_layout.us.txt';master=p.B/'conker/asm/1EF500.s'
 replacements={SOURCE:copy.relative_to(C).as_posix(),'retail_word_patches.us.csv':guards.relative_to(C).as_posix(),'retail_layout.us.txt':layout.relative_to(C).as_posix(),'asm/1EF500.s':master.relative_to(C).as_posix()}
 commands=[[replacements.get(a,a)for a in r]for r in commands]
 commands=[[p.os.path.relpath(p.TOOLROOT/a[len('../tools/'):],C)if a.startswith('../tools/')else a for a in r]for r in commands]
 (p.O/('actual-'+label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');mk=p.O/('actual-'+label+'.mk')
 mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(a if a=='>'else shlex.quote(a)for a in r)+'\n'for r in commands))
 q=p.subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(p.O/('actual-'+label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-2000:]
 compact=p.Path(str(target)+'.compact');assert target.read_bytes()==padded_expected.read_bytes()
 assert same_functions(raw_expected,compact,set())==19 and p.normalized_pools(raw_expected)==p.normalized_pools(compact)and alloc_pools(raw_expected)==alloc_pools(compact)
 expected=(p.O/('before-diagnostics.txt'if label=='before'else'candidate09-sine-first-products-diagnostics.txt')).read_text();assert q.stderr==expected
 return dict(label=label,actual_recipe_stages=len(commands),compiler_invocations=1,all19_raw_bodies_bindings_and_allocatable_sections_equal=True,complete_padded_object_equal=True,diagnostics_equal=True,diagnostic_bytes=len(q.stderr.encode()),padded_sha256=p.sha(target))
def main():
 rows=[build('before',p.B/p.SRC,p.O/'before.o',p.O/'before-padded-owner.o'),build('selected',p.O/'selected-source.c',p.O/'selected-owner.o',p.O/'screen-selected-generated.o')]
 report=dict(function=p.FN,recipes=rows,actual_recipe_stages=10,compiler_invocations=2,production_compiler_invocations_expected=1,source_owners=1,shared_headers_and_profile_unchanged=True,raw_byte_exact=False,raw_words=163,retail_words=164,guards=7,insertions=1,omissions=0,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'actual-Make-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
