"""Qualify the existing C caller's local declaration and angle bit load."""
import json,re,shlex
from tools.experiments import game_effect_constructor_151be850_match as p
SRC='conker/src/game_40490.c';FN='func_15013D38'
def recover():
    text=(p.B/SRC).read_text();needle='s32 func_151BE850(struct17 *arg0, s32 arg1, u8 arg2, u8 arg3, u8 arg4, u8 arg5, u8 arg6);';assert text.count(needle)==1
    text=text.replace(needle,'void *func_151BE850(struct17 *arg0, f32 arg1, u8 arg2, u8 arg3, u8 arg4, u8 arg5, u8 arg6);')
    old='func_151BE850(&tmp, *(s32 *)(arg0 + 0x10), value, arg0[0x1F], 1, 0xFF, 1);';assert text.count(old)==1
    return text.replace(old,old.replace('*(s32 *)','*(f32 *)'))
def compile_actual(source,label):
    where=p.O/(label+'-make');target=where/'src/game_40490.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=p.subprocess.run(['make','-f',str(p.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()],cwd=p.C,capture_output=True,text=True);(p.O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(commands)==5 and commands[1][0].endswith('/cc')
    commands=[[(str(p.TOOLROOT/a[len('../tools/'):])if a.startswith('../tools/')else a)for a in row]for row in commands]
    name='src/game_40490.c';pre=[source.relative_to(p.C).as_posix()if a==name else a for a in commands[0][:-2]]
    with(p.C/commands[0][-1]).open('w')as out:q=p.subprocess.run(pre,cwd=p.C,stdout=out,stderr=p.subprocess.PIPE,text=True)
    assert q.returncode==0 and not q.stderr,q.stderr
    args=commands[1];assert all(x in args for x in('-O2','-g3','-mips2','-o32'))
    q=p.subprocess.run(args,cwd=p.C,capture_output=True,text=True);(p.O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-2200:]
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);(p.O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    post=[source.relative_to(p.C).as_posix()if a==name else a for a in commands[2]];q=p.subprocess.run(post,cwd=p.C,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr
    (p.O/(label+'-commands.json')).write_text(json.dumps([pre,args,post,*commands[3:]],indent=2)+'\n');return p.C/args[args.index('-o')+1]
