"""Recover timer-driven random targets, live callback inputs and ordered smoothing."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-actor-random-target-1514bc08-n234-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_RANDOM_TARGET_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1514BC08';SRC='conker/src/game/generated_176A00.c';ENTRY=0x1514bc08;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='''extern f32 D_800A5888, D_800A588C, D_800A5890;

'''
BODY='/* Refresh expired random targets, then smooth the actor fields in order. */\ns32 func_1514BC08(u8 *actor, u8 *state) {\n    f32 sample;\n    *(f32 *)(state + 0x1C) -= D_800BE9A4;\n    if (*(f32 *)(state + 0x1C) < 0.0f) {\n        *(f32 *)(state + 0x1C) = func_150ADA68() * 4.0f;\n        sample = func_150ADA68();\n        *(f32 *)(state + 0x10) = *(f32 *)(state + 0) + *(f32 *)(state + 8) * sample;\n    }\n    *(f32 *)(actor + 0x2C) += (*(f32 *)(state + 0x10) - *(f32 *)(actor + 0x2C)) * D_800A5888;\n    *(f32 *)(state + 0x20) -= D_800BE9A4;\n    if (*(f32 *)(state + 0x20) < 0.0f) {\n        *(f32 *)(state + 0x20) = func_150ADA68() * 9.0f;\n        if (func_150ADA20() & 1) {\n            sample = func_150ADA68();\n            *(f32 *)(state + 0x14) = *(f32 *)(state + 4) + *(f32 *)(state + 0xC) * sample;\n        } else {\n            sample = func_150ADA68();\n            *(f32 *)(state + 0x14) = *(f32 *)(state + 4) + *(f32 *)(state + 0x18) * sample;\n        }\n    }\n    *(f32 *)(actor + 0x30) += (*(f32 *)(state + 0x14) - *(f32 *)(actor + 0x30)) * D_800A588C;\n    *(f32 *)(state + 0x30) -= D_800BE9A4;\n    if (*(f32 *)(state + 0x30) < 0.0f) {\n        *(f32 *)(state + 0x30) = func_150ADA68() * 7.0f;\n        sample = func_150ADA68();\n        *(f32 *)(state + 0x2C) = *(f32 *)(state + 0x24) + *(f32 *)(state + 0x28) * sample;\n    }\n    *(f32 *)(state + 0x34) += (*(f32 *)(state + 0x2C) - *(f32 *)(state + 0x34)) * D_800A5890;\n    *(s32 *)(actor + 0x24) = (s32)*(f32 *)(state + 0x34);\n    return 1;\n}'
SYMBOLS=dict(D_800BE9A4=0x800be9a4,D_800A5888=0x800a5888,D_800A588C=0x800a588c,D_800A5890=0x800a5890,func_150ADA68=0x150ada68,func_150ADA20=0x150ada20)
def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}'
    text=text[:a]+DECLS+body+text[b:];old='s32 func_1514BC08();';assert text.count(old)==1;return text.replace(old,'s32 func_1514BC08(u8 *, u8 *);')
def compile_actual(source,label):
    where=O/(label+'-make');target=where/'src/game/generated_176A00.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(commands)==5 and commands[1][0].endswith('/cc')
    commands=[[(str(TOOLROOT/a[len('../tools/'):])if a.startswith('../tools/')else a)for a in row]for row in commands]
    name='src/game/generated_176A00.c';pre=commands[0];assert pre[-2]=='>';pre=[source.relative_to(C).as_posix()if a==name else a for a in pre[:-2]]
    with(C/commands[0][-1]).open('w')as out:q=subprocess.run(pre,cwd=C,stdout=out,stderr=subprocess.PIPE,text=True)
    assert q.returncode==0 and not q.stderr,q.stderr
    args=commands[1];assert all(x in args for x in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in args)
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,q.stderr[-2200:]
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);(O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    post=[source.relative_to(C).as_posix()if a==name else a for a in commands[2]];q=subprocess.run(post,cwd=C,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr
    (O/(label+'-commands.json')).write_text(json.dumps([pre,args,post,*commands[3:]],indent=2)+'\n');return C/args[args.index('-o')+1]
def screen(body,label):
    path=O/(label+'-source.c');assert not path.exists();path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN);words=bound_blob(blob,refs,SYMBOLS);truth=struct.unpack('>126I',(O/'original-target.bin').read_bytes());changed=[]
    total=len(parse_object(O/'before-owner.o')[1])-1
    try:neighbors=same_functions(O/'before-owner.o',raw,{FN})
    except(AssertionError,ValueError):
        changed=[n for n in parse_object(O/'before-owner.o')[1]if n!=FN and payload(O/'before-owner.o',n)!=payload(raw,n)];neighbors=total-len(changed)
    row=dict(function=FN,label=label,body_words=len(words),retail_words=126,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),changed_raw_neighbors=changed,unchanged_raw_neighbors=neighbors,pools_unchanged=normalized_pools(O/'before-owner.o')==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row

def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_actor_random_target_1514bc08_manifest.json').read_bytes())
    assert not O.exists()and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path)in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir();master=R/manifest['assembly'];assert sha(master)==manifest['assembly_sha256'];source=master.read_text();a=source.index('glabel '+FN+'\n');b=source.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_bytes((source[a:b]+'\n').encode())
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0x1790b8:0x1792b0];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'candidate04-range-before-random-source.c').write_bytes((manifest['unsequenced_direct_body']+'\n').encode())
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_176A00.c.o').read_bytes())
    raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes());screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_176A00.c.o.compact').read_bytes());assert sha(O/'selected-source.c')==manifest['selected_source_sha256']
    from tools.tests import game_actor_random_target_1514bc08_objects as objects
    objects.main();assert sha(O/'selected-generated.o')==manifest['padded_owner_sha256']and sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']
if __name__=='__main__':prepare_run()
