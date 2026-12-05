"""Recover both complete position-effect descriptors in the actual owner profile."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-position-effect-provider-151bf0c8-n232-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_POSITION_EFFECT_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
FN='func_151BF0C8';SRC='conker/src/game/generated_1E73B0.c';ENTRY=0x151bf0c8;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='''typedef struct {
    s32 countBase, countRange;
    struct17 position;
    f32 field14, field18;
    s16 minimum1C, range1E, minimum20, range22;
    f32 field24, field28, field2C, field30, field34, field38;
    u8 mode, retained3D;
    s16 value3E, value40;
    u8 retained42[2];
} PositionPointEffect151BF0C8;
typedef struct {
    s16 count, countRange;
    u8 kind, retained05;
    u16 field06;
    u32 header, field0C;
    s16 field10, field12;
    u32 field14, field18;
    u8 field1C, field1D, field1E, field1F;
    u8 field20, field21, field22, field23, field24, field25;
    s16 field26, field28, field2A;
    f32 field2C, field30, field34;
    struct17 position;
    s16 field44, field46, field48, field4A;
    f32 field4C, field50, field54, field58;
    u32 flags;
    s8 field60, field61;
    u8 field62, field63, field64;
    u8 retained65[3];
    f32 payloadValue;
} PositionEmission151BF0C8;
extern f32 D_800AA8E8, D_800AA8EC, D_800AA8F0, D_800AA8F4, D_800AA8F8, D_800AA8FC;
extern f32 D_800AA900, D_800AA904, D_800AA908, D_800AA90C;
void func_15150F90(PositionPointEffect151BF0C8 *, u8, u8, s32);
void func_15153634(PositionEmission151BF0C8 *, u8, u8, s32);

'''
BODY='/* Submit the point effect, then reread the position for the emission preset. */\nvoid func_151BF0C8(struct17 *position) {\n    PositionPointEffect151BF0C8 point;\n    PositionEmission151BF0C8 emission;\n\n    point.countBase = 24;\n    point.countRange = 10;\n    point.position = *position;\n    point.field14 = D_800AA8E8;\n    point.field18 = D_800AA8EC;\n    point.minimum1C = 0;\n    point.range1E = 255;\n    point.minimum20 = -50;\n    point.range22 = 60;\n    point.field24 = 13.0f;\n    point.field28 = 13.0f;\n    point.mode = 3;\n    point.value3E = 65;\n    point.value40 = 30;\n    point.field2C = D_800AA8F0;\n    point.field30 = D_800AA8F4;\n    point.field34 = D_800AA8F8;\n    point.field38 = D_800AA8FC;\n    func_15150F90(&point, 1, 255, 1);\n\n    emission.field2C = D_800AA900;\n    emission.count = 20;\n    emission.countRange = 8;\n    emission.kind = 108;\n    emission.field06 = 0x5103;\n    emission.header = 0x200005;\n    emission.field10 = 40;\n    emission.field12 = 40;\n    emission.field1F = 255;\n    emission.field1C = 255;\n    emission.field0C = 0;\n    emission.field14 = 0;\n    emission.field18 = 0;\n    emission.field1D = 145;\n    emission.field1E = 6;\n    emission.field20 = 255;\n    emission.field21 = 255;\n    emission.field22 = 0;\n    emission.field23 = 20;\n    emission.field24 = 200;\n    emission.field25 = 255;\n    emission.field26 = 50;\n    emission.field28 = 5;\n    emission.field2A = 50;\n    emission.field30 = 175.0f;\n    emission.field34 = 160.0f;\n    emission.position = *position;\n    emission.field44 = 0;\n    emission.field46 = -51;\n    emission.field48 = 255;\n    emission.field4A = 80;\n    emission.flags = 0x840E07;\n    emission.field60 = 16;\n    emission.field61 = -1;\n    emission.field62 = 8;\n    emission.field63 = 6;\n    emission.field64 = 1;\n    emission.field4C = 4.0f;\n    emission.field50 = 13.0f;\n    emission.field54 = D_800AA904;\n    emission.field58 = D_800AA908;\n    emission.payloadValue = D_800AA90C;\n    func_15153634(&emission, 255, 255, 1);\n}'
SYMBOLS={f'D_{a:08X}':a for a in range(0x800aa8e8,0x800aa910,4)};SYMBOLS.update(func_15150F90=0x15150f90,func_15153634=0x15153634)
def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'(struct17 *position) {\n    return 0;\n}'
    comment='/* ABI-only placeholder: provider behavior is not reconstructed here. */\n';assert text[:a].endswith(comment)
    result=text[:a-len(comment)]+DECLS+body+text[b:];assert result.count('s32 '+FN+'(struct17 *);')==1
    return result.replace('s32 '+FN+'(struct17 *);','void '+FN+'(struct17 *);')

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
    path=O/(label+'-source.c');assert not path.exists();path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN);words=bound_blob(blob,refs,SYMBOLS);truth=struct.unpack('>158I',(O/'original-target.bin').read_bytes());changed=[]
    try:neighbors=same_functions(O/'before-owner.o',raw,{FN})
    except (AssertionError,ValueError):
        from tools.pad_generated_object import parse_object
        changed=[n for n in parse_object(O/'before-owner.o')[1]if n!=FN and payload(O/'before-owner.o',n)!=payload(raw,n)];neighbors=56-len(changed)
    row=dict(function=FN,label=label,body_words=len(words),retail_words=158,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),changed_raw_neighbors=changed,unchanged_raw_neighbors=neighbors,pools_unchanged=normalized_pools(O/'before-owner.o')==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row


def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_position_effect_provider_151bf0c8_manifest.json').read_bytes())
    assert not O.exists() and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path) in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir();master=R/manifest['assembly'];assert sha(master)==manifest['assembly_sha256'];source=master.read_text();a=source.index('glabel '+FN+'\n');b=source.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_bytes((source[a:b]+'\n').encode())
    rom=(R/'conker/conker.us.bin').read_bytes();data=rom[0x1ec578:0x1ec7f0];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_1E73B0.c.o').read_bytes())
    raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes());screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_1E73B0.c.o.compact').read_bytes())
    assert sha(O/'selected-source.c')==manifest['selected_source_sha256'] and (O/'before-normalized-diagnostics.txt').read_bytes()==(O/'selected-normalized-diagnostics.txt').read_bytes()
    from tools.tests import game_position_effect_provider_151bf0c8_objects as objects
    objects.main();assert sha(O/'selected-generated.o')==manifest['padded_owner_sha256'] and sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']
if __name__=='__main__':prepare_run()
