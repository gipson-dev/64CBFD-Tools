"""Recover the complete actor-hit constructor in its actual mixed-owner profile."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-actor-hit-provider-151beee0-n231-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_ACTOR_HIT_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_151BEEE0';SRC='conker/src/game/generated_1E73B0.c';ENTRY=0x151beee0;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='''typedef struct { u8 entries[3]; } ActorHitKinds151BEEE0;
typedef struct {
    f32 scaleX, scaleY, shape0, shape1;
    struct17 angle, scale, position;
    f32 field34, field38, field3C, field40, field44, field48, field4C;
    u32 flags;
    s16 lifetime, type;
    u8 resource, retained59[3];
    s32 value;
    u8 field60, field61, field62, field63;
    u8 field64, field65, field66, field67;
    u8 field68, retained69, field6A, retained6B;
    s32 field6C;
    u8 field70, retained71;
    s16 field72, field74;
    u8 retained76[2];
    u32 retained78;
} ActorHitDescriptor151BEEE0;
extern ActorHitKinds151BEEE0 D_8008FBC0;
extern f32 D_800AA8E4;
extern s32 D_800BE9F0;
void *func_15132A4C(void *, s32, s32, s32, u8, s32);
s32 func_15133760(u8 *, u8 *);

'''
BODY='/* Create the selected actor-hit effect and initialize both matrix buffers. */\nvoid *func_151BEEE0(f32 value, struct17 *position, s32 fieldFC, u8 field11B, u8 mode, u8 flag, s32 field60, u8 field0C, s32 field01) {\n    u8 *created;\n    ActorHitKinds151BEEE0 kinds = D_8008FBC0;\n    ActorHitDescriptor151BEEE0 descriptor;\n    u8 *matrix;\n    s32 offset;\n\n    if (mode >= 3) return NULL;\n    descriptor.scaleX = 1.0f;\n    descriptor.scaleY = 1.0f;\n    descriptor.shape1 = D_800AA8E4;\n    descriptor.shape0 = D_800AA8E4;\n    descriptor.angle.unk0 = 0.0f;\n    descriptor.angle.unk4 = value;\n    descriptor.angle.unk8 = 0.0f;\n    descriptor.scale.unk0 = 1.0f;\n    descriptor.scale.unk4 = 1.0f;\n    descriptor.scale.unk8 = 1.0f;\n    descriptor.position = *position;\n    descriptor.field34 = 0.0f;\n    descriptor.field38 = 0.0f;\n    descriptor.field3C = 0.0f;\n    descriptor.field40 = 0.0f;\n    descriptor.field44 = 0.0f;\n    descriptor.field48 = 0.0f;\n    descriptor.field4C = 0.0f;\n    descriptor.flags = (flag ? 0x4000 : 0) | 0x1D00 | 0x80000 | 0x40000;\n    descriptor.lifetime = 300;\n    descriptor.type = 0x26;\n    descriptor.resource = kinds.entries[mode];\n    descriptor.value = field60;\n    descriptor.field60 = 255;\n    descriptor.field61 = D_800BE9F0 == 7 ? 24 : 0;\n    descriptor.field62 = 0;\n    descriptor.field63 = 0;\n    descriptor.field64 = 0;\n    descriptor.field65 = 0;\n    descriptor.field66 = 0;\n    descriptor.field67 = 0;\n    descriptor.field68 = 2;\n    descriptor.field6A = 0;\n    descriptor.field6C = 0;\n    descriptor.field70 = 0;\n    descriptor.field72 = 1;\n    descriptor.field74 = 255;\n    created = func_15132A4C(&descriptor, fieldFC, field11B, 0, field0C, field01);\n    if (created != NULL) {\n        offset = 0;\n        matrix = created + 0x90;\n        do {\n            func_15133760(matrix, created);\n            offset += 0x40;\n            matrix += 0x40;\n        } while (offset != 0x80);\n    }\n    return created;\n}'
SYMBOLS=dict(D_8008FBC0=0x8008fbc0,D_800AA8E4=0x800aa8e4,D_800BE9F0=0x800be9f0,func_15132A4C=0x15132a4c,func_15133760=0x15133760)
def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b].endswith('{\n    return 0;\n}')and text[a:b].startswith('void *'+FN+'(f32 value, struct17 *position,')
    comment='/* ABI-only placeholder: provider behavior is not reconstructed here. */\n';assert text[:a].endswith(comment)
    return text[:a-len(comment)]+DECLS+body+text[b:]
def compile_actual(source,label):
    where=O/(label+'-make');target=where/'src/game/generated_1E73B0.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(commands)==5 and commands[1][0].endswith('/cc')
    commands=[[(str(TOOLROOT/a[len('../tools/'):])if a.startswith('../tools/')else a)for a in row]for row in commands]
    name='src/game/generated_1E73B0.c';pre=commands[0];assert pre[-2]=='>';pre=[source.relative_to(C).as_posix()if a==name else a for a in pre[:-2]]
    with(C/commands[0][-1]).open('w')as out:q=subprocess.run(pre,cwd=C,stdout=out,stderr=subprocess.PIPE,text=True)
    assert q.returncode==0 and not q.stderr,q.stderr
    args=commands[1];assert all(x in args for x in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in args)
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,q.stderr[-2200:]
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);(O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    post=[source.relative_to(C).as_posix()if a==name else a for a in commands[2]];q=subprocess.run(post,cwd=C,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr
    (O/(label+'-commands.json')).write_text(json.dumps([pre,args,post,*commands[3:]],indent=2)+'\n');return C/args[args.index('-o')+1]
def screen(body,label):
    path=O/(label+'-source.c');assert not path.exists();path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN);words=bound_blob(blob,refs,SYMBOLS);truth=struct.unpack('>122I',(O/'original-target.bin').read_bytes());changed=[]
    try:neighbors=same_functions(O/'before-owner.o',raw,{FN})
    except AssertionError:
        from tools.pad_generated_object import parse_object
        changed=[n for n in parse_object(O/'before-owner.o')[1]if n!=FN and payload(O/'before-owner.o',n)!=payload(raw,n)];neighbors=56-len(changed)
    row=dict(function=FN,label=label,body_words=len(words),retail_words=122,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),changed_raw_neighbors=changed,unchanged_raw_neighbors=neighbors,pools_unchanged=normalized_pools(O/'before-owner.o')==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row

def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_actor_hit_provider_151beee0_manifest.json').read_bytes())
    assert not O.exists() and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path) in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir();master=R/manifest['assembly'];assert sha(master)==manifest['assembly_sha256'];source=master.read_text();a=source.index('glabel '+FN+'\n');b=source.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_bytes((source[a:b]+'\n').encode())
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0x1ec390:0x1ec578];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_1E73B0.c.o').read_bytes())
    raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes());screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_1E73B0.c.o.compact').read_bytes())
    assert sha(O/'selected-source.c')==manifest['selected_source_sha256'] and (O/'before-normalized-diagnostics.txt').read_bytes()==(O/'selected-normalized-diagnostics.txt').read_bytes()
    (O/'projection-recipe.json').write_bytes((TOOLROOT/'experiments/game_actor_hit_provider_151beee0_recipe.json').read_bytes())
    from tools.tests import game_actor_hit_provider_151beee0_objects as objects
    objects.main();assert sha(O/'selected-generated.o')==manifest['padded_owner_sha256'] and sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']
if __name__=='__main__':prepare_run()
