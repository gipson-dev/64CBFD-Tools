"""Recover the complete randomized effect descriptor and its three-word ABI."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-random-effect-constructor-1514ad9c-n235-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_RANDOM_CONSTRUCTOR_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1514AD9C';SRC='conker/src/game/generated_176A00.c';ENTRY=0x1514ad9c;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='''extern f32 D_800A57CC, D_800A57D0, D_800A57D4, D_800A57D8, D_800A57DC;
extern f32 D_800A57E0, D_800A57E4, D_800A57E8, D_800A57EC, D_800A57F0;
extern f32 D_800A57F4, D_800A57F8, D_800A57FC, D_800A5800, D_800A5804;

typedef struct {
    struct17 position;
    f32 velocityX, accelerationX, velocityZ, accelerationY, accelerationZ;
    s16 resource0, resource1, lifetime;
    u8 red, green, blue, alpha;
    s16 flags;
    u8 shade, secondaryAlpha, option, variant;
    u32 extra;
    u8 category, retainedPadding[3];
    f32 rate, phase, coefficient0, coefficient1;
} RandomEffectParams1514AD9C;

'''
BODY='void *func_1514AD9C(struct17 *position, u8 opacity, s32 group) {\n    RandomEffectParams1514AD9C params;\n    f32 firstScale;\n    f32 secondScale;\n    f32 sample;\n\n    params.resource0 = 0x6231;\n    params.resource1 = 0x1A4D;\n    params.position = *position;\n    params.red = 0;\n    params.green = 0;\n    params.blue = 0;\n    params.alpha = 0xFF;\n    params.secondaryAlpha = 0xFF;\n    params.option = 0;\n    params.variant = 1;\n    params.extra = 0;\n    params.flags = 1;\n    params.category = 0x1C;\n    params.phase = 0.0f;\n    params.coefficient0 = D_800A57CC;\n    params.coefficient1 = D_800A57D0;\n    sample = func_150ADA68();\n    firstScale = (sample * D_800A57D4 + D_800A57D8) * D_800A57DC;\n    sample = func_150ADA68();\n    params.velocityX = D_800A57E0 * firstScale;\n    params.velocityZ = D_800A57E4 * firstScale;\n    secondScale = (sample * D_800A57E8 + D_800A57EC) * D_800A57F0;\n    params.accelerationX = D_800A57F4 * secondScale;\n    params.accelerationY = D_800A57F8 * secondScale;\n    params.accelerationZ = D_800A57FC * secondScale;\n    params.lifetime = (u32)func_150ADA20() % 17U + 16;\n    sample = func_150ADA68();\n    params.rate = (sample * D_800A5800 + 50.0f) * D_800A5804;\n    params.shade = (u32)func_150ADA20() % 156U + 100;\n    return func_15149550(&params, 10, 0, 0, opacity, group);\n}'
PROVIDER='/* ABI-only return recovery: this allocator body remains a placeholder. */\nvoid *func_15149550() {\n    return NULL;\n}'
SYMBOLS={name:int(name[2:],16)for name in re.findall(r'D_[0-9A-F]+',DECLS)}
SYMBOLS.update(func_150ADA68=0x150ada68,func_150ADA20=0x150ada20,func_15149550=0x15149550)

def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}';text=text[:a]+DECLS+body+text[b:]
    a,b=function_span(text,'func_15149550');assert text[a:b]=='s32 func_15149550() {\n    return 0;\n}';return text[:a]+PROVIDER+text[b:]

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
    path=O/(label+'-source.c');assert not path.exists();path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN);words=bound_blob(blob,refs,SYMBOLS);truth=struct.unpack('>118I',(O/'original-target.bin').read_bytes());changed=[]
    changed=[name for name in parse_object(O/'before-owner.o')[1] if name!=FN and payload(O/'before-owner.o',name)!=payload(raw,name)];neighbors=35-len(changed)
    row=dict(function=FN,label=label,body_words=len(words),retail_words=118,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),changed_raw_neighbors=changed,unchanged_raw_neighbors=neighbors,pools_unchanged=normalized_pools(O/'before-owner.o')==normalized_pools(raw),ABI_only_provider_stub_raw_bytes_unchanged=payload(O/'before-owner.o','func_15149550')==payload(raw,'func_15149550'),provider_matching_credit=0,source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row


def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_random_effect_constructor_1514ad9c_manifest.json').read_bytes())
    assert not O.exists()and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path)in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir();master=R/manifest['assembly'];assert sha(master)==manifest['assembly_sha256'];source=master.read_text();a=source.index('glabel '+FN+'\n');b=source.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_bytes((source[a:b]+'\n').encode())
    data=(R/'conker/conker.us.bin').read_bytes()[0x17824c:0x178424];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_176A00.c.o').read_bytes())
    raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes());screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_176A00.c.o.compact').read_bytes());assert sha(O/'selected-source.c')==manifest['selected_source_sha256']
    from tools.tests import game_random_effect_constructor_1514ad9c_objects as objects
    from tools.tests import game_random_effect_constructor_1514ad9c_caller_source as caller_source
    from tools.tests import game_random_effect_constructor_1514ad9c_caller_objects as caller_objects
    objects.main();caller_source.main();caller_objects.main()
    assert sha(O/'selected-generated.o')==manifest['padded_owner_sha256']and sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']and sha(O/'selected-caller-source.c')==manifest['selected_caller_source_sha256']and sha(O/'selected-caller-padded.o')==manifest['padded_caller_sha256']
if __name__=='__main__':prepare_run()
