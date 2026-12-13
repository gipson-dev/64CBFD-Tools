from tools.experiments.game_actor_channel_apply_1502178c_match import *
from concurrent.futures import ThreadPoolExecutor
SOURCES=('src/game/generated_DE5A0.c','src/game/generated_10DD20.c','src/game_77AD0.c')
def one(source):
    name=Path(source).stem;label='caller-v20-'+name;folder=O/(label+'-make');target=folder/(source+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(folder),relative(target)],cwd=C,capture_output=True,text=True)
    (O/(label+'-dry.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert rows and any(any('pad_'in arg and arg.endswith('.py')for arg in row)for row in rows),q.stdout
    old=(B/('conker/'+source)).read_text()
    forms={'generated_DE5A0':'s32 func_1502178C();','generated_10DD20':'extern s32 func_1502178C(TimedMotionActor *, s32, s32);','game_77AD0':'s32 func_1502178C(struct127 *, s32, s32);'}
    a=forms[name];assert old.count(a)==1,(name,a)
    s=old.replace(a,'void func_1502178C(void *, s32, s32);');p=O/(label+'-selected.c');assert not p.exists();p.write_text(s)
    recipe=O/(label+'-recipe.json');assert not recipe.exists();recipe.write_text(json.dumps(dict(source=source,selected=str(p),argv=rows),indent=2)+'\n')
    print(name,json.dumps(rows),flush=True)
with ThreadPoolExecutor(max_workers=3)as ex:list(ex.map(one,SOURCES))
