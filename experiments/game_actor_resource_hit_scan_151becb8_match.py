"""Complete semantic actor/resource hit callback through actual mixed-owner Make."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-actor-resource-hit-scan-151becb8-n228-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_RESOURCE_HIT_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_151BECB8';SRC='conker/src/game/generated_1E73B0.c';ENTRY=0x151becb8;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='''typedef struct {
    f32 value;
    struct17 position;
    u8 tag;
} ResourceHitVolume151BECB8;
typedef struct
#ifdef __GNUC__
__attribute__((__may_alias__))
#endif
{
    u8 field00, field01;
    u8 retained02[0xA];
    u8 field0C;
    u8 retained0D[3];
    u8 flags;
    u8 retained11[0x37];
    u8 mode;
    u8 retained49[0xB];
    struct17 position;
    s32 field60;
    u8 retained64[0x98];
    s32 fieldFC;
    u8 retained100[0x1B];
    u8 field11B;
    u8 retained11C[4];
    ResourceHitVolume151BECB8 volume;
} ResourceHitOwner151BECB8;
extern MaskEffectOwner1E73B0 D_800D1548[];
s32 func_151BEE94(u8 *);
void func_1515C1A0(struct127 *, struct17 *, f32 *, f32 *);
f32 func_15143E64(f32 *);
void func_15085710(s16, s16, s32);
u16 func_10010F30(s32, u16, u8, s16, u8);
s32 func_151BF340(u8, s32);
s32 func_151BF0C8(struct17 *);
void *func_151BEEE0(f32, struct17 *, s32, u8, u8, u8, s32, u8, s32);

'''
PROVIDERS={'func_151BF340': '/* ABI-only placeholder: provider behavior is not reconstructed here. */\ns32 func_151BF340(u8 selector, s32 value)', 'func_151BF0C8': '/* ABI-only placeholder: provider behavior is not reconstructed here. */\ns32 func_151BF0C8(struct17 *position)', 'func_151BEEE0': '/* ABI-only placeholder: provider behavior is not reconstructed here. */\nvoid *func_151BEEE0(f32 value, struct17 *position, s32 fieldFC, u8 field11B, u8 mode, u8 flag, s32 field60, u8 field0C, s32 field01)'}
BODY='/* Return zero after any actor hit, retaining all ordered hit effects. */\ns32 func_151BECB8(u8 *object) {\n    ResourceHitOwner151BECB8 *owner = (ResourceHitOwner151BECB8 *)object;\n    MaskEffectOwner1E73B0 *actor;\n    ResourceHitVolume151BECB8 *volume;\n    struct17 *hitPosition;\n    f32 radius;\n    f32 height;\n    struct17 position;\n    f32 delta[3];\n    s32 noHit = 1;\n    s32 mode;\n    struct17 *effectPosition;\n\n    /* The volume address is fixed; its fields remain callback-live. */\n    volume = &owner->volume;\n    actor = D_800CC2D0;\n    do {\n        if (func_151BEE94((u8 *)actor)) {\n            func_1515C1A0((struct127 *)actor, &position, &radius, &height);\n            delta[0] = position.unk0 - volume->position.unk0;\n            delta[1] = position.unk4 - volume->position.unk4;\n            delta[2] = position.unk8 - volume->position.unk8;\n            if (func_15143E64(delta) - radius < 43.0f) {\n                hitPosition = &volume->position;\n                effectPosition = &owner->position;\n                noHit = 0;\n                func_15085710(((u8 *)actor)[0x127], 3, volume->tag);\n                func_10010F30(0x511, 32000, 64, 0, 0);\n                func_151BF340(owner->field0C, owner->field01);\n                func_151BF0C8(hitPosition);\n                switch (owner->mode) {\n                    case 1: mode = 1; break;\n                    case 2: mode = 2; break;\n                    case 0:\n                    case 3: mode = 0; break;\n                    default: mode = 0; break;\n                }\n                func_151BEEE0(volume->value, effectPosition, owner->fieldFC,\n                    owner->field11B, mode, owner->flags & 0x10, owner->field60,\n                    owner->field0C, owner->field01);\n            }\n        }\n        actor++;\n    } while (actor != D_800D1548);\n    return noHit;\n}'
def recover(body=BODY):
    text=(B/SRC).read_text()
    for name,signature in PROVIDERS.items():
        a,b=function_span(text,name);assert text[a:b]=='s32 '+name+'() {\n    return 0;\n}';text=text[:a]+signature+' {\n    return 0;\n}'+text[b:]
    a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}';return text[:a]+DECLS+body+text[b:]
def compile_actual(source,label):
    where=O/(label+'-make');target=where/'src/game/generated_1E73B0.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(commands)==5 and commands[1][0].endswith('/cc'),commands
    commands=[[(str(TOOLROOT/a[len('../tools/'):])if a.startswith('../tools/')else a)for a in row]for row in commands]
    name='src/game/generated_1E73B0.c';pre=commands[0];assert pre[-2]=='>';pre=[source.relative_to(C).as_posix()if a==name else a for a in pre[:-2]]
    with(C/commands[0][-1]).open('w')as out:q=subprocess.run(pre,cwd=C,stdout=out,stderr=subprocess.PIPE,text=True)
    assert q.returncode==0 and not q.stderr,q.stderr
    args=commands[1];assert all(x in args for x in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in args)
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,q.stderr[-1800:]
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);(O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    post=[source.relative_to(C).as_posix()if a==name else a for a in commands[2]];q=subprocess.run(post,cwd=C,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr
    (O/(label+'-commands.json')).write_text(json.dumps([pre,args,post,*commands[3:]],indent=2)+'\n');return C/args[args.index('-o')+1]
def screen(body,label):
    from tools.pad_generated_object import parse_object
    path=O/(label+'-source.c');path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN);words=bound_blob(blob,refs,{n:int(n.rsplit('_',1)[1],16)for r in refs.values()for _,n in r});truth=struct.unpack('>119I',(O/'original-target.bin').read_bytes());names=parse_object(O/'before-owner.o')[1];changed=[n for n in names if n!=FN and payload(O/'before-owner.o',n)!=payload(raw,n)];row=dict(function=FN,label=label,body_words=len(words),retail_words=119,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),changed_raw_neighbors=changed,other_raw_functions_unchanged=len(names)-1-len(changed),pools_unchanged=normalized_pools(O/'before-owner.o')==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row

def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_actor_resource_hit_scan_151becb8_manifest.json').read_bytes())
    assert not O.exists() and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path) in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir();master=R/manifest['assembly'];assert sha(master)==manifest['assembly_sha256'];source=master.read_text();a=source.index('glabel '+FN+'\n');b=source.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_bytes((source[a:b]+'\n').encode())
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0x1ec168:0x1ec344];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_1E73B0.c.o').read_bytes())
    raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes());screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_1E73B0.c.o.compact').read_bytes())
    assert sha(O/'selected-source.c')==manifest['selected_source_sha256'] and (O/'before-normalized-diagnostics.txt').read_bytes()==(O/'selected-normalized-diagnostics.txt').read_bytes()
    from tools.tests import game_actor_resource_hit_scan_151becb8_objects as objects
    objects.main();assert sha(O/'selected-generated.o')==manifest['padded_owner_sha256'] and sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']
if __name__=='__main__':prepare_run()
