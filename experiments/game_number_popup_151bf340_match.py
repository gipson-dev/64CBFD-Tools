"""Recover the complete number-popup provider through its actual mixed-owner profile."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-number-popup-151bf340-n229-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_NUMBER_POPUP_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_151BF340';SRC='conker/src/game/generated_1E73B0.c';ENTRY=0x151bf340;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
EARLY_DECLS='''void func_151494E0(s32, u8);
void *memcpy(void *, const void *, unsigned int);
'''
DECLS='''typedef struct {
    void *model;
    void *digits[2];
    f32 height, wobble;
    u8 flags;
} NumberPopupState151BF340;

typedef struct {
    u8 flags;
    s8 callback;
    u8 kind, material, field04;
    u8 retained05;
    s16 lifetime;
    s32 resource, field0C, flags10, flags14, flags18;
    s32 mode, width, alpha, count;
    u8 field2C, field2D;
    u8 retained2E[2];
    u8 firstColor[4], secondColor[4];
    u8 field38, retained39[3];
    s32 field3C;
    u8 field40, field41, retained42[2];
    struct17 position;
    f32 retained50;
    s16 field54, field56;
} NumberPopupModel151BF340;

typedef struct {
    f32 x, y, width, height;
    u8 resource, retained11;
    s16 lifetime;
    u16 flags;
    s16 field16, field18;
    u8 enabled, field1B, field1C, field1D;
    u8 color1E, color1F, color20, color21, color22, color23;
    s32 field24, flags28, flags2C, field30, field34, field38, field3C;
    u8 field40, field41, retained42[2];
    u8 field44, retained45[3];
    f32 scaleX, scaleY, velocityX, velocityY;
} NumberPopupGlyph151BF340;

typedef struct { s32 digits[10]; } NumberPopupDigitTable151BF340;
typedef struct { struct17 position; f32 first, second; } NumberPopupTransform151BF340;
extern NumberPopupDigitTable151BF340 D_800AA8B4;
extern struct17 D_800A5480;
extern f32 D_800AA910, D_800AA914;
extern u8 D_800D2458;
s32 func_150859AC(s16, s16);
f32 sinf(f32);
u8 *func_15149130(s16, s8, s8, s8, u8, u8, s32, u8, s32);
s32 func_15157010(s32, s32, f32, s32, s32, s32, u8, s32);
void *func_1515548C(u8 *, s32, s32 *, s32, s32, u8, s32);

'''
BODY='/* Create the model and one or two decimal digits for the status popup. */\nvoid func_151BF340(u8 selector, s32 owner) {\n    NumberPopupState151BF340 initial;\n    u8 *created;\n    u8 *child;\n    s32 digits[2];\n    s32 value;\n    NumberPopupModel151BF340 model;\n    NumberPopupTransform151BF340 transform;\n    u8 index;\n    NumberPopupGlyph151BF340 glyph;\n    NumberPopupDigitTable151BF340 table;\n    NumberPopupState151BF340 *state;\n\n    func_151494E0(0, 0x57);\n    value = func_150859AC(0, 3);\n    if (value != 0) value = (s32)((u32)value - 1);\n    if (value >= 100) value = 99;\n    digits[0] = value / 10;\n    digits[1] = value % 10;\n    initial.model = NULL;\n    bzero(initial.digits, 8);\n    initial.height = 110.0f;\n    initial.wobble = sinf(D_800AA910);\n    initial.flags = 0;\n    created = func_15149130(300, -1, 0x60, -1, 0, 0x49, 24, selector, owner);\n    if (created != NULL) {\n        state = (NumberPopupState151BF340 *)(created + 0x28);\n        memcpy(state, &initial, 24);\n        /* Preserve retail descriptor writes and its untouched padding. */\n        model.resource = 0xA3;\n        model.flags = 0xC0;\n        model.callback = -1;\n        model.kind = 5;\n        model.material = 3;\n        model.firstColor[1] = 255;\n        model.lifetime = 300;\n        model.field0C = 8;\n        model.flags10 = 0x100000;\n        model.flags18 = 0x60601;\n        model.field2D = 8;\n        model.mode = 1;\n        model.width = 0x38;\n        model.alpha = 0x80;\n        model.count = 0x20;\n        model.field38 = 0;\n        model.field04 = 0;\n        model.flags14 = 0x200004;\n        model.field2C = 0;\n        model.firstColor[0] = 255;\n        model.firstColor[2] = 255;\n        model.firstColor[3] = 255;\n        model.secondColor[0] = 255;\n        model.secondColor[1] = 255;\n        model.secondColor[2] = 255;\n        model.secondColor[3] = 255;\n        model.field3C = 0;\n        model.field40 = 0;\n        model.field41 = 1;\n        model.field54 = 1;\n        model.field56 = 255;\n        model.position.unk0 = 300.0f;\n        model.position.unk4 = D_800D2458 ? 32.0f : 79.0f;\n        model.position.unk8 = 0.0f;\n        /* Capture the scale before the three shared vector reads. */\n        transform.first = D_800AA914;\n        transform.position = D_800A5480;\n        transform.second = D_800AA914;\n        child = (u8 *)func_15157010((s32)&model, 0, 1.0f, 0, 0, 20, selector, owner);\n        state->model = child;\n        if (child != NULL) memcpy(child + 0x120, &transform, 20);\n        /* Keep this local table snapshot across both digit callbacks. */\n        table = D_800AA8B4;\n        glyph.x = -500.0f;\n        /* Reload the viewport byte after model creation. */\n        glyph.y = D_800D2458 ? -15.0f : -62.0f;\n        glyph.width = glyph.height = 16.0f;\n        glyph.lifetime = 300;\n        glyph.flags = 0x20;\n        glyph.field16 = 1;\n        glyph.field18 = 255;\n        glyph.enabled = 0;\n        glyph.field1B = 255;\n        glyph.field1C = 255;\n        glyph.field1D = 255;\n        glyph.color1E = 255;\n        glyph.color1F = 255;\n        glyph.color20 = 255;\n        glyph.color21 = 255;\n        glyph.color22 = 255;\n        glyph.color23 = 255;\n        glyph.field24 = 0;\n        glyph.flags28 = 0x200004;\n        glyph.flags2C = 0x9F0601;\n        glyph.field30 = 0x19;\n        glyph.field34 = 0x13;\n        glyph.field38 = 0x80;\n        glyph.field3C = 0x20;\n        glyph.field40 = 0;\n        glyph.field41 = 0;\n        glyph.field44 = 0;\n        glyph.scaleX = glyph.scaleY = 1.0f;\n        glyph.velocityX = glyph.velocityY = 0.0f;\n        if (digits[0] == 0) {\n            glyph.resource = table.digits[digits[1]];\n            state->digits[0] = func_1515548C((u8 *)&glyph, 0, NULL, 0, 0, selector, owner);\n            state->digits[1] = NULL;\n        } else {\n            index = 0;\n            do {\n                glyph.resource = table.digits[digits[index]];\n                state->digits[index] = func_1515548C((u8 *)&glyph, 0, NULL, 0, 0, selector, owner);\n                index++;\n            } while (index < 2);\n        }\n    }\n}'

def recover(body=BODY):
    text=(B/SRC).read_text();old='s32 func_151BF340(u8, s32);';assert text.count(old)==1;text=text.replace(old,'void func_151BF340(u8, s32);')
    include='#include "structs.h"\n';assert text.count(include)==1;text=text.replace(include,include+'\n'+EARLY_DECLS,1)
    old_call='func_151494E0(&temp, 0x3B);';assert text.count(old_call)==1;text=text.replace(old_call,'func_151494E0((s32)&temp, 0x3B);')
    a,b=function_span(text,FN);assert text[a:b]=='s32 func_151BF340(u8 selector, s32 value) {\n    return 0;\n}'
    comment='/* ABI-only placeholder: provider behavior is not reconstructed here. */\n';assert text[:a].endswith(comment)
    return text[:a-len(comment)]+DECLS+body+text[b:]

def compile_actual(source,label):
    where=O/(label+'-make');target=where/'src/game/generated_1E73B0.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(s) for s in q.stdout.replace('\\\n','').splitlines() if s and not s.startswith('rm ')];assert len(commands)==5 and commands[1][0].endswith('/cc')
    commands=[[(str(TOOLROOT/a[len('../tools/'):])if a.startswith('../tools/')else a)for a in row]for row in commands]
    name='src/game/generated_1E73B0.c';pre=commands[0];assert pre[-2]=='>';pre=[source.relative_to(C).as_posix() if a==name else a for a in pre[:-2]]
    with(C/commands[0][-1]).open('w') as out:q=subprocess.run(pre,cwd=C,stdout=out,stderr=subprocess.PIPE,text=True)
    assert q.returncode==0 and not q.stderr,q.stderr
    args=commands[1];assert all(x in args for x in ('-O2','-g3','-mips2','-o32')) and not any('-Wo,' in x for x in args)
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,q.stderr[-2200:]
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);(O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    post=[source.relative_to(C).as_posix() if a==name else a for a in commands[2]];q=subprocess.run(post,cwd=C,capture_output=True,text=True);assert q.returncode==0 and not q.stderr,q.stderr
    (O/(label+'-commands.json')).write_text(json.dumps([pre,args,post,*commands[3:]],indent=2)+'\n');return C/args[args.index('-o')+1]

def screen(body,label):
    path=O/(label+'-source.c');path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN)
    words=bound_blob(blob,refs,{n:int(n.rsplit('_',1)[1],16) for r in refs.values() for _,n in r if n.startswith(('D_','func_'))}|{'bzero':0x100226f0,'memcpy':0x10022ec0,'sinf':0x15047d60})
    truth=struct.unpack('>311I',(O/'original-target.bin').read_bytes());changed=[]
    try:neighbors=same_functions(O/'before-owner.o',raw,{FN})
    except AssertionError:
        from tools.pad_generated_object import parse_object
        changed=[n for n in parse_object(O/'before-owner.o')[1] if n!=FN and payload(O/'before-owner.o',n)!=payload(raw,n)];neighbors=56-len(changed)
    row=dict(function=FN,label=label,body_words=len(words),retail_words=311,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),changed_raw_neighbors=changed,unchanged_raw_neighbors=neighbors,pools_unchanged=normalized_pools(O/'before-owner.o')==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row


def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_number_popup_151bf340_manifest.json').read_bytes())
    assert not O.exists() and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path) in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir();master=R/manifest['assembly'];assert sha(master)==manifest['assembly_sha256'];source=master.read_text();a=source.index('glabel '+FN+'\n');b=source.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_bytes((source[a:b]+'\n').encode())
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0x1ec7f0:0x1ecccc];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_1E73B0.c.o').read_bytes())
    raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes());screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_1E73B0.c.o.compact').read_bytes())
    assert sha(O/'selected-source.c')==manifest['selected_source_sha256'] and (O/'before-normalized-diagnostics.txt').read_bytes()==(O/'selected-normalized-diagnostics.txt').read_bytes()
    (O/'projection-recipe.json').write_bytes((TOOLROOT/'experiments/game_number_popup_151bf340_recipe.json').read_bytes())
    from tools.tests import game_number_popup_151bf340_objects as objects
    objects.main();assert sha(O/'selected-generated.o')==manifest['padded_owner_sha256'] and sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']
if __name__=='__main__':prepare_run()
