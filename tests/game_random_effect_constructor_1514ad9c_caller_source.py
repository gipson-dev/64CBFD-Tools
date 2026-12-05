"""Correct the caller's coordinate pointer without touching other functions."""
import json,re,shlex
from tools.experiments import game_random_effect_constructor_1514ad9c_match as p
SRC='conker/src/game_77AD0.c';FN='func_1505528C'
def recover():
    text=(p.B/SRC).read_text();a,b=p.function_span(text,FN);body=text[a:b]
    for before,after in (('s32 temp_a0;','struct17 *temp_a0;'),('temp_a0 = arg0->x_position;','temp_a0 = (struct17 *)&arg0->x_position;')):
        assert body.count(before)==1;body=body.replace(before,after)
    text=text[:a]+body+text[b:];marker='/* End generated placeholder declarations. */';assert text.count(marker)==1
    return text.replace(marker,marker+'\n\n/* The effect constructor receives the three adjacent actor coordinates. */\nvoid *func_1514AD9C(struct17 *, u8, s32);')
def compile_actual(source,label):
    where=p.O/(label+'-make');target=where/'src/game_77AD0.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=p.subprocess.run(['make','-f',str(p.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()],cwd=p.C,capture_output=True,text=True);(p.O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(commands)==5 and commands[1][0].endswith('/cc')
    commands=[[(str(p.TOOLROOT/a[len('../tools/'):])if a.startswith('../tools/')else a)for a in row]for row in commands]
    name='src/game_77AD0.c';pre=[source.relative_to(p.C).as_posix()if a==name else a for a in commands[0][:-2]]
    with(p.C/commands[0][-1]).open('w')as out:q=p.subprocess.run(pre,cwd=p.C,stdout=out,stderr=p.subprocess.PIPE,text=True)
    assert q.returncode==0 and not q.stderr,q.stderr
    args=commands[1];assert all(x in args for x in('-O2','-g3','-mips2','-o32'))
    q=p.subprocess.run(args,cwd=p.C,capture_output=True,text=True);(p.O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-2200:]
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);(p.O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    post=[source.relative_to(p.C).as_posix()if a==name else a for a in commands[2]];q=p.subprocess.run(post,cwd=p.C,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr
    (p.O/(label+'-commands.json')).write_text(json.dumps([pre,args,post,*commands[3:]],indent=2)+'\n');return p.C/args[args.index('-o')+1]
def main():
    path=p.O/'selected-caller-source.c';assert not path.exists();path.write_text(recover());before=compile_actual(p.B/SRC,'caller-before');after=compile_actual(path,'caller-selected')
    (p.O/'before-caller-owner.o').write_bytes(before.read_bytes());(p.O/'selected-caller-owner.o').write_bytes(after.read_bytes());count=p.same_functions(before,after,{FN});assert p.normalized_pools(before)==p.normalized_pools(after)
    row=dict(function=FN,source=SRC,unchanged_raw_neighbors=count,pools_unchanged=True,source_sha256=p.sha(path),before_raw_target_words=len(p.payload(before,FN)[0])//4,after_raw_target_words=len(p.payload(after,FN)[0])//4,source_installed=False,matching_credit=0)
    (p.O/'caller-source-screen.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
