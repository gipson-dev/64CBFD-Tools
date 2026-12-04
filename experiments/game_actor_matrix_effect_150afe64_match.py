"""Complete typed actor matrix effect, using the real mixed-owner compile path."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-actor-matrix-effect-150afe64-n227-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_MATRIX_EFFECT_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_150AFE64';SRC='conker/src/game/generated_DC6B0.c';ENTRY=0x150afe64;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='''extern struct127 *D_800D154C;
void func_150A7960(f32 *, f32, f32, f32, f32 *, f32 *, f32 *);
void func_150E1AB0(s32, f32, f32, f32, f32, f32, f32, f32, f32, f32, f32,
    s16, u16, s8, s16, s16, void *, u8, u8, s32, u8, u8,
    f32, f32, f32, f32, f32, f32);
void func_150E2DB4(void *, u8, s16, s32, f32, f32, f32, f32, f32, f32,
    s16, s16, u16, u8);

'''
BODY='/* Transform two points from the selected actor matrix and submit both effects. */\nvoid func_150AFE64(s32 selector) {\n    f32 firstX;\n    f32 firstY;\n    f32 firstZ;\n    f32 secondX;\n    f32 secondY;\n    f32 secondZ;\n    s32 matrixIndex;\n    f32 *matrix;\n    f32 zero;\n\n    if (D_800D154C->unk1D4 != NULL) {\n        if (selector == 0) {\n            matrixIndex = 3;\n        } else {\n            matrixIndex = 2;\n        }\n        zero = 0.0f;\n        /* Keep this selected matrix across both transform callbacks. */\n        matrix = (f32 *)((u8 *)D_800D154C->unk1D4 + matrixIndex * 64);\n        firstX = zero;\n        firstY = zero;\n        firstZ = -20.0f;\n        func_150A7960(matrix, firstX, firstY, firstZ, &firstX, &firstY, &firstZ);\n        secondX = zero;\n        secondY = zero;\n        secondZ = -150.0f;\n        func_150A7960(matrix, secondX, secondY, secondZ, &secondX, &secondY, &secondZ);\n        func_150E1AB0(0, firstX, firstY, firstZ, secondX, secondY, secondZ,\n            40.0f, zero, 2.0f, 120.0f, 60, 35, 0, 0, 0, NULL,\n            0, 0, 0, 0, 0, zero, zero, zero, zero, zero, zero);\n        /* The factory callback may replace the current actor. */\n        func_150E2DB4(D_800D154C, D_800D154C->unique_id, (s16)matrixIndex, -1,\n            zero, zero, -39.0f, zero, zero, -150.0f, 3, 255, 4, 0);\n    }\n}'
def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}';return text[:a]+DECLS+body+text[b:]
def compile_actual(source,label):
    where=O/(label+'-make');target=where/'src/game/generated_DC6B0.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(commands)==5 and commands[1][0].endswith('/cc'),commands
    commands=[[(str(TOOLROOT/a[len('../tools/'):])if a.startswith('../tools/')else a)for a in row]for row in commands]
    source_name='src/game/generated_DC6B0.c';pre=commands[0];assert pre[-2]=='>';pre=[source.relative_to(C).as_posix()if a==source_name else a for a in pre[:-2]]
    with(C/commands[0][-1]).open('w')as out:q=subprocess.run(pre,cwd=C,stdout=out,stderr=subprocess.PIPE,text=True)
    assert q.returncode==0 and not q.stderr,q.stderr
    args=commands[1];assert all(x in args for x in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in args)
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,q.stderr[-1500:]
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);(O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    post=[source.relative_to(C).as_posix()if a==source_name else a for a in commands[2]];q=subprocess.run(post,cwd=C,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr
    (O/(label+'-commands.json')).write_text(json.dumps([pre,args,post,*commands[3:]],indent=2)+'\n');return C/args[args.index('-o')+1]
def screen(body,label):
    path=O/(label+'-source.c');path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN);symbols={n:int(n.rsplit('_',1)[1],16)for rr in refs.values()for _,n in rr};words=bound_blob(blob,refs,symbols);truth=struct.unpack('>118I',(O/'original-target.bin').read_bytes())
    row=dict(function=FN,label=label,body_words=len(words),retail_words=118,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),other_raw_functions_unchanged=same_functions(O/'before-owner.o',raw,{FN}),pools_unchanged=normalized_pools(O/'before-owner.o')==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row
def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_actor_matrix_effect_150afe64_manifest.json').read_bytes())
    assert not O.exists()and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path)in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir();master=R/manifest['assembly'];assert sha(master)==manifest['assembly_sha256'];text=master.read_text();a=text.index('glabel '+FN+'\n');b=text.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(text[a:b]+'\n')
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0xdd314:0xdd4ec];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_DC6B0.c.o').read_bytes());raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes());screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_DC6B0.c.o.compact').read_bytes())
    assert sha(O/'selected-source.c')==manifest['selected_source_sha256']and(O/'before-normalized-diagnostics.txt').read_bytes()==(O/'selected-normalized-diagnostics.txt').read_bytes()
    from tools.tests import game_actor_matrix_effect_150afe64_objects as objects
    objects.main();assert sha(O/'selected-generated.o')==manifest['padded_owner_sha256']
if __name__=='__main__':prepare_run()
