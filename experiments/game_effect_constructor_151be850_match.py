"""Recover the complete resource/fallback constructor and its overlapping payload."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-effect-constructor-151be850-n233-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_EFFECT_CONSTRUCTOR_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_151BE850';SRC='conker/src/game/generated_1E73B0.c';ENTRY=0x151be850;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='typedef struct { u8 entries[3]; } EffectKinds151BE850;\ntypedef struct {\n    u8 flags, callback, kind, material;\n    s8 field04;\n    u8 retained05;\n    s16 lifetime;\n    s32 resource, field0C, zero10, flags14, flags18;\n    s32 mode, width, alpha, count;\n    u8 field2C, field2D, retained2E[2];\n    u8 colors[8];\n    u8 effectKind, retained39[3];\n    s32 zero3C;\n    u8 zero40, zero41, retained42[2];\n    struct17 position;\n    u8 *surface;\n    u32 retained54;\n} EffectResourceDescriptor151BE850;\ntypedef struct {\n    f32 angle;\n    struct17 launchPosition;\n    u8 field10, retained11[3];\n    EffectResourceDescriptor151BE850 descriptor;\n} EffectConstruction151BE850;\nextern EffectKinds151BE850 D_800AA8B0;\nextern f32 D_800AA8DC;\nextern u8 *D_800D2E4C;\nextern s32 D_800BE9F0;\nvoid func_1510F800(s32);\nu8 *func_1510FD20(s32, s32);\nvoid func_151436B4(f32, f32, f32, struct17 *);\ns32 func_15157010(s32, s32, f32, s32, s32, s32, u8, s32);\nvoid *func_151BEEE0(f32, struct17 *, s32, u8, u8, u8, s32, u8, s32);\nvoid *memcpy(void *, const void *, unsigned int);\n\n'
BODY='/* Select the surface effect and preserve its overlapping construction payload. */\nvoid *func_151BE850(struct17 *position, f32 angle, u8 field64, u8 flag, u8 mode, u8 unused5, u8 unused6) {\n    u8 *created;\n    u8 *surface;\n    EffectConstruction151BE850 context;\n\n    func_1510F800(0);\n    surface = func_1510FD20((s32)position->unk0, (s32)position->unk8);\n    if (mode >= 3) return NULL;\n    if ((D_800D2E4C[0x19] & 4) || mode == 2) {\n        EffectKinds151BE850 kinds = D_800AA8B0;\n        struct17 offset;\n        context.angle = angle;\n        context.descriptor.zero3C = 0;\n        context.descriptor.zero40 = 0;\n        context.descriptor.zero41 = 0;\n        context.descriptor.position = *position;\n        context.field10 = field64;\n        func_151436B4(angle * D_800AA8DC, 0.0f, 39.0f, &offset);\n        context.launchPosition.unk0 = position->unk0 + offset.unk0;\n        context.launchPosition.unk4 = (position->unk4 + offset.unk4) - 40.0f;\n        context.launchPosition.unk8 = position->unk8 + offset.unk8;\n        context.descriptor.effectKind = kinds.entries[mode];\n        context.descriptor.flags = (flag ? 0x10 : 0) | 0xE;\n        context.descriptor.callback = 1;\n        context.descriptor.kind = D_800BE9F0 == 7 ? 6 : 2;\n        context.descriptor.material = 0;\n        context.descriptor.field04 = -1;\n        context.descriptor.lifetime = 300;\n        context.descriptor.resource = 162;\n        context.descriptor.field0C = 8;\n        context.descriptor.flags14 = 0x620405;\n        context.descriptor.flags18 = 0x40200;\n        context.descriptor.mode = 20;\n        context.descriptor.width = 55;\n        context.descriptor.alpha = 128;\n        context.descriptor.count = 32;\n        context.descriptor.field2D = 8;\n        context.descriptor.colors[0] = 255;\n        context.descriptor.colors[2] = 255;\n        context.descriptor.zero10 = 0;\n        context.descriptor.field2C = 0;\n        context.descriptor.colors[1] = 255;\n        context.descriptor.colors[3] = 255;\n        context.descriptor.colors[4] = 255;\n        context.descriptor.colors[5] = 255;\n        context.descriptor.colors[6] = 255;\n        context.descriptor.colors[7] = 255;\n        context.descriptor.surface = surface;\n        created = (u8 *)func_15157010((s32)&context.descriptor, 0, 1.0f, 3, 255, 24, 255, 1);\n        if (created != NULL) memcpy(created + 0x120, &context, 24);\n    } else {\n        created = func_151BEEE0(angle, position, 3, 255, mode, flag, (s32)surface, 255, 1);\n    }\n    return created;\n}'
SYMBOLS=dict(D_800AA8B0=0x800aa8b0,D_800AA8DC=0x800aa8dc,D_800D2E4C=0x800d2e4c,D_800BE9F0=0x800be9f0,func_1510F800=0x1510f800,func_1510FD20=0x1510fd20,func_151436B4=0x151436b4,func_15157010=0x15157010,func_151BEEE0=0x151beee0,memcpy=0x10022ec0)
def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}'
    return text[:a]+DECLS+body+text[b:]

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
    path=O/(label+'-source.c');assert not path.exists();path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN);words=bound_blob(blob,refs,SYMBOLS);truth=struct.unpack('>180I',(O/'original-target.bin').read_bytes());changed=[]
    try:neighbors=same_functions(O/'before-owner.o',raw,{FN})
    except (AssertionError,ValueError):
        from tools.pad_generated_object import parse_object
        changed=[n for n in parse_object(O/'before-owner.o')[1]if n!=FN and payload(O/'before-owner.o',n)!=payload(raw,n)];neighbors=56-len(changed)
    row=dict(function=FN,label=label,body_words=len(words),retail_words=180,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),changed_raw_neighbors=changed,unchanged_raw_neighbors=neighbors,pools_unchanged=normalized_pools(O/'before-owner.o')==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row

def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_effect_constructor_151be850_manifest.json').read_bytes())
    assert not O.exists() and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path) in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir();master=R/manifest['assembly'];assert sha(master)==manifest['assembly_sha256'];source=master.read_text();a=source.index('glabel '+FN+'\n');b=source.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_bytes((source[a:b]+'\n').encode())
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0x1ebd00:0x1ebfd0];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'projection-recipe.json').write_bytes((json.dumps(manifest['projection_recipe'],indent=2)+'\n').encode())
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_1E73B0.c.o').read_bytes())
    raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes());screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_1E73B0.c.o.compact').read_bytes())
    assert sha(O/'selected-source.c')==manifest['selected_source_sha256']
    from tools.experiments import game_effect_constructor_151be850_caller_source as caller
    path=O/'selected-caller-source-v2.c';path.write_bytes(caller.recover().encode());assert sha(path)==manifest['caller_source_sha256']
    for phase,src in(('before',B/'conker/src/game_40490.c'),('selected-v2',path)):
        obj=caller.compile_actual(src,'caller-'+phase);(O/('before-caller-owner.o'if phase=='before'else'selected-caller-owner.o')).write_bytes(obj.read_bytes())
    from tools.tests import game_effect_constructor_151be850_objects as objects
    asm='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN)
    objects.assemble(asm,'inventory-original');objects.main()
    assert sha(O/'selected-generated.o')==manifest['padded_owner_sha256']and sha(O/'selected-caller-padded.o')==manifest['padded_caller_owner_sha256']and sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']
if __name__=='__main__':prepare_run()
