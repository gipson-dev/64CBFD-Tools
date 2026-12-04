"""Replay the unchanged default owner recipe for all three functions."""
import json,shlex
from tools.experiments import game_framebuffer_texture_strips_151d6418_match as p
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_player_status_accessor_match import alloc_pools
def build(label,source,expected):
    directory=p.O/('actual-'+label+'-make');target=directory/'src/game/generated_203340.c.o';assert not directory.exists();target.parent.mkdir(parents=True)
    copy=p.O/('actual-'+label+'-source.c');copy.write_bytes(source.read_bytes())
    args=['make','--no-print-directory','-f',str(p.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+directory.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()]
    q=p.subprocess.run(args,cwd=p.C,capture_output=True,text=True);(p.O/('actual-'+label+'-dry-run.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0,q.stderr
    commands=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
    assert len(commands)==3;cc=[row for row in commands if row[0]=='../ido/ido5.3_recomp/cc'];assert len(cc)==1
    assert all(flag in cc[0] for flag in ('-O2','-g3','-mips2','-o32')) and not any('-Wo,' in a for a in cc[0])
    guards=p.B/'conker/retail_word_patches.us.csv'
    commands=[[copy.relative_to(p.C).as_posix() if a=='src/game/generated_203340.c' else guards.relative_to(p.C).as_posix() if a=='retail_word_patches.us.csv' else a for a in row] for row in commands]
    (p.O/('actual-'+label+'-commands.json')).write_bytes((json.dumps(commands,indent=2)+'\n').encode())
    makefile=p.O/('actual-'+label+'.mk');makefile.write_bytes(('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(a if a=='>' else shlex.quote(a) for a in row)+'\n' for row in commands)).encode())
    q=p.subprocess.run(['make','--no-print-directory','-f',str(makefile),'all'],cwd=p.C,capture_output=True,text=True);(p.O/('actual-'+label+'-Make.log')).write_bytes((q.stdout+q.stderr).encode());assert q.returncode==0 and q.stderr=='',q.stderr[-3000:]
    assert target.read_bytes()==expected.read_bytes()
    sources=[('compact','before.o' if label=='before' else 'selected-owner.o')]
    for suffix,helper in sources:
        raw=p.Path(str(target)+'.'+suffix);assert same_functions(p.O/helper,raw,set())==5 and p.normalized_pools(p.O/helper)==p.normalized_pools(raw) and alloc_pools(p.O/helper)==alloc_pools(raw)
    return dict(label=label,actual_recipe_stages=3,compiler_invocations=1,existing_default_profile_preserved=True,all5_raw_functions_fixed=True,complete_padded_object_equal=True,source_sha256=p.sha(copy),padded_sha256=p.sha(target))
def main():
    rows=[build('before',p.B/p.SRC,p.B/'conker/build/src/game/generated_203340.c.o'),build('selected',p.O/'selected-source.c',p.O/'selected-generated.o')]
    out=dict(function=p.FN,recipes=rows,stages=6,compiler_invocations=2,raw_byte_exact=True,retail_padded_words=182,guards=0,omissions=0,insertions=0,source_installed=False,matching_credit=0)
    (p.O/'actual-Make-screen.json').write_bytes((json.dumps(out,indent=2)+'\n').encode());print(json.dumps(out),flush=True)
if __name__=='__main__':main()
