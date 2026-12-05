"""Complete popup updater through its frozen actual mixed-owner compiler recipe."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-number-popup-update-151bf81c-n230-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_POPUP_UPDATE_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_151BF81C';SRC='conker/src/game/generated_1E73B0.c';ENTRY=0x151bf81c;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='''typedef struct {
    u8 retained00[0x0D];
    u8 flags;
    s16 lifetime;
    u8 retained10[0x18];
    NumberPopupState151BF340 popup;
} NumberPopupOwner151BF81C;

typedef struct {
    u8 retained00[0x54];
    f32 x, y;
} NumberPopupModelObject151BF81C;

typedef struct {
    u8 retained00[0x10];
    f32 x, y;
} NumberPopupGlyphObject151BF81C;

extern u8 D_800BEAC1, D_800BEAC0, D_800C35EA, D_800BE9B4;
extern f32 D_800AA918, D_800AA91C, D_800AA920;
extern f32 D_800AA924, D_800AA928, D_800AA92C, D_800BE9A4;
s32 func_15181CC8(s32);
s32 func_1517EF00(s32);

'''
BODY='/* Animate the popup after its gates open, then expire its resource. */\nvoid func_151BF81C(NumberPopupOwner151BF81C *owner) {\n    NumberPopupState151BF340 *state = &owner->popup;\n    f32 wave;\n\n    if (D_800BEAC1 || D_800BEAC0) {\n        owner->lifetime = -1;\n        owner->flags |= 1;\n    } else {\n        if (!(state->flags & 1)) {\n            if (D_800C35EA == 1) return;\n            if (!func_15181CC8(0)) return;\n            if (func_1517EF00(0)) return;\n            if (D_800BE9B4) return;\n            state->flags |= 1;\n        }\n        if (state->height < D_800AA918) {\n            wave = sinf((state->height * D_800AA91C) * D_800AA920);\n        } else if (D_800AA924 < state->height) {\n            wave = sinf(((110.0f - state->height) * D_800AA928) * D_800AA92C);\n        } else {\n            wave = state->wobble;\n        }\n        if (state->model != NULL) {\n            ((NumberPopupModelObject151BF81C *)state->model)->x = wave * -85.0f + 150.0f;\n            ((NumberPopupModelObject151BF81C *)state->model)->y = D_800D2458 ? 32.0f : 79.0f;\n        }\n        /* Preserve the retail coordinate normalization and its unit divisor. */\n        if (state->digits[0] != NULL) {\n            ((NumberPopupGlyphObject151BF81C *)state->digits[0])->x = (((wave * -85.0f + 150.0f) / 1.0f) + 48.0f) - 12.0f;\n            ((NumberPopupGlyphObject151BF81C *)state->digits[0])->y = D_800D2458 ? -15.0f : -62.0f;\n        }\n        if (state->digits[1] != NULL) {\n            ((NumberPopupGlyphObject151BF81C *)state->digits[1])->x = (((wave * -85.0f + 150.0f) / 1.0f) + 48.0f) + 12.0f;\n            ((NumberPopupGlyphObject151BF81C *)state->digits[1])->y = D_800D2458 ? -15.0f : -62.0f;\n        }\n        state->height -= D_800BE9A4;\n        if (state->height < 0.0f) {\n            owner->lifetime = -1;\n            owner->flags |= 1;\n        }\n    }\n}'
SYMBOLS={n:int(n.rsplit('_',1)[1],16)for n in('D_800BEAC1','D_800BEAC0','D_800C35EA','D_800BE9B4','D_800AA918','D_800AA91C','D_800AA920','D_800AA924','D_800AA928','D_800AA92C','D_800BE9A4','D_800D2458','func_15181CC8','func_1517EF00')};SYMBOLS['sinf']=0x15047d60
def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 func_151BF81C() {\n    return 0;\n}'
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
    path=O/(label+'-source.c');assert not path.exists();path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN);words=bound_blob(blob,refs,SYMBOLS);truth=struct.unpack('>196I',(O/'original-target.bin').read_bytes());changed=[]
    try:neighbors=same_functions(O/'before-owner.o',raw,{FN})
    except AssertionError:
        from tools.pad_generated_object import parse_object
        changed=[n for n in parse_object(O/'before-owner.o')[1]if n!=FN and payload(O/'before-owner.o',n)!=payload(raw,n)];neighbors=56-len(changed)
    row=dict(function=FN,label=label,body_words=len(words),retail_words=196,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),changed_raw_neighbors=changed,unchanged_raw_neighbors=neighbors,pools_unchanged=normalized_pools(O/'before-owner.o')==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row

def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_number_popup_update_151bf81c_manifest.json').read_bytes())
    assert not O.exists() and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path) in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir();master=R/manifest['assembly'];assert sha(master)==manifest['assembly_sha256'];source=master.read_text();a=source.index('glabel '+FN+'\n');b=source.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_bytes((source[a:b]+'\n').encode())
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0x1ecccc:0x1ecfdc];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_1E73B0.c.o').read_bytes())
    raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes());screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_1E73B0.c.o.compact').read_bytes())
    assert sha(O/'selected-source.c')==manifest['selected_source_sha256'] and (O/'before-normalized-diagnostics.txt').read_bytes()==(O/'selected-normalized-diagnostics.txt').read_bytes()
    from tools.tests import game_number_popup_update_151bf81c_objects as objects
    objects.main();assert sha(O/'selected-generated.o')==manifest['padded_owner_sha256'] and sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']
if __name__=='__main__':prepare_run()
