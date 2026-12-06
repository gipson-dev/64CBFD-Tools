"""Complete sampled particle/composite callback and shared producer vector qualification.

Requires the prepared frozen local baseline and licensed ROM. Each replay
uses a fresh owned task child. Helpers are bounded contracts; no hardware or
gameplay acceptance is inferred. Native padding bytes are masked by observers.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,os,re,shlex,struct,subprocess,sys
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
from tools.experiments.game_actor_state_tick_integration import symbol_rows,elf_slot_offset
TOOLROOT=Path(__file__).resolve().parents[1]
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',TOOLROOT.parent)).resolve();C=R/'conker'
MANIFEST=json.loads(Path(__file__).with_name('game_sampled_burst_emitter_15109848_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_SAMPLED_BURST_EMITTER_15109848_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_15109848';SRC='conker/src/game/generated_1368C0.c';ENTRY=0x15109848;OWNER='generated_1368C0';WORDS=246
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
BODY='typedef struct {\n    f32 x, y, z;\n} CompositeEffectPosition;\n\ntypedef struct {\n    s32 baseCount;\n    s32 countRange;\n    CompositeEffectPosition position;\n    f32 field14Base;\n    f32 field18Range;\n    f32 field1CBase;\n    f32 field20Range;\n    f32 radiusBase;\n    f32 radiusRange;\n    s16 firstBase;\n    s16 firstRange;\n    s16 secondBase;\n    s16 secondRange;\n    s32 headerByteBase;\n    s32 headerByteRange;\n    s16 headerShortBase;\n    s16 headerShortRange;\n    u16 field40;\n    u8 fixed42;\n    u8 fixed43;\n    u8 fixed44;\n    u8 byteBase45;\n    u8 byteBase46;\n    u8 byteBase47;\n    u8 byteBase48;\n    u8 byteRange49;\n    u8 byteRange4A;\n    u8 byteRange4B;\n    u8 byteRange4C;\n    u8 byteBase4D;\n    u8 byteBase4E;\n    u8 byteBase4F;\n    u8 byteBase50;\n    u8 byteRange51;\n    u8 byteRange52;\n    u8 byteRange53;\n    u8 byteRange54;\n    u8 byteBase55;\n    u8 byteRange56;\n    u8 fixed57;\n    u8 fixed58;\n    u8 padding59[3];\n    s32 field5C;\n    s32 field60;\n    s16 field64;\n    s16 field66;\n    s16 field68;\n    u8 field6A;\n    u8 padding6B;\n    f32 field6C;\n    s8 field70;\n    s8 field71;\n    u8 privateTail72[2];\n} CompositeEffectInput;\n\nextern f32 D_800A2634, D_800A2638, D_800A263C;\nextern f32 D_800A2640, D_800A2644, D_800A2648, D_800A264C;\ns32 func_150ADA20(void);\nvoid *func_15130374(void *, u8, s32, u8, s32);\nvoid func_15152B38(CompositeEffectInput *, u8, s32);\n\ntypedef struct {\n    u32 flags00, flags04;\n    s16 code08, lifetime;\n    u32 zero0C, zero10;\n    u8 rgba14[4], rgba18[4];\n    u8 value1C, paletteIndex;\n    s16 value1E, value20, value22;\n    f32 scale, extentX, extentY;\n    CompositeEffectPosition position, velocity, acceleration;\n    f32 parameter;\n    u32 flags58, reserved5C;\n    u8 value60, value61;\n    s8 value62, value63, value64, value65;\n    u8 reserved66[2];\n    s16 reserved68;\n    u8 reserved6A[2];\n    f32 reserved6C;\n} SampledParticleDescriptor1368C0;\n\n/* Submit a particle and a composite burst at the sampled position. */\nvoid func_15109848(u8 *effect, OwnerEffectVector1368C0 *position,\n                   OwnerEffectVector1368C0 *start, OwnerEffectVector1368C0 *end,\n                   OwnerEffectVector1368C0 *reference, OwnerEffectVector1368C0 *direction) {\n    SampledParticleDescriptor1368C0 particle;\n    f32 speed;\n    CompositeEffectInput burst;\n    s32 secondFlag, firstFlag;\n\n    speed = (func_150ADA68() * D_800A2634 + D_800A2638) * D_800A263C;\n    particle.paletteIndex = 0x2B;\n    particle.code08 = 0x4401;\n    particle.flags00 = 0x200005;\n    particle.flags04 = 0x20000;\n    particle.lifetime = (func_150ADA20() & 15) + 10;\n    particle.zero0C = 0;\n    particle.zero10 = 0;\n    particle.rgba14[0] = 255;\n    particle.rgba14[1] = 255;\n    particle.rgba14[2] = 255;\n    particle.rgba14[3] = 255;\n    particle.rgba18[0] = 255;\n    particle.rgba18[1] = 255;\n    particle.rgba18[2] = 255;\n    particle.rgba18[3] = 255;\n    particle.value1C = 255;\n    particle.extentX = particle.extentY = func_150ADA68() * 25.0f + 35.0f;\n    particle.position = position->composite;\n    particle.velocity.x = 0.0f;\n    particle.velocity.y = 0.0f;\n    particle.velocity.z = 0.0f;\n    particle.acceleration.x = direction->xyz[0] * speed;\n    particle.acceleration.y = direction->xyz[1] * speed;\n    particle.acceleration.z = direction->xyz[2] * speed;\n    particle.value1E = 5;\n    particle.value20 = 51;\n    particle.value22 = 1;\n    particle.parameter = 0.0f;\n    particle.scale = 1.0f;\n    firstFlag = (func_150ADA20() & 1) ? 0x40 : 0;\n    secondFlag = (func_150ADA20() & 1) ? 0x80 : 0;\n    particle.flags58 = secondFlag | 5 | firstFlag | 0xC200;\n    particle.value60 = 6;\n    particle.value61 = 6;\n    particle.value62 = -1;\n    particle.value63 = -1;\n    particle.value64 = -1;\n    particle.value65 = 4;\n    func_15130374(&particle, 1, 0, effect[0xC], effect[1]);\n\n    burst.baseCount = 1;\n    burst.countRange = 4;\n    burst.position = position->composite;\n    burst.field14Base = D_800A2640;\n    burst.field18Range = D_800A2644;\n    burst.field1CBase = D_800A2648;\n    burst.field20Range = D_800A264C;\n    burst.radiusBase = 2.0f;\n    burst.radiusRange = 6.0f;\n    burst.firstBase = 0;\n    burst.firstRange = 255;\n    burst.secondBase = -64;\n    burst.secondRange = 46;\n    burst.headerByteBase = 4;\n    burst.headerByteRange = 3;\n    burst.headerShortBase = 20;\n    burst.headerShortRange = 15;\n    burst.field40 = 1;\n    burst.fixed42 = 12;\n    burst.fixed43 = 2;\n    burst.fixed44 = 3;\n    burst.byteBase45 = 255;\n    burst.byteBase46 = 255;\n    burst.byteBase47 = 255;\n    burst.byteBase48 = 255;\n    burst.byteRange49 = 0;\n    burst.byteRange4A = 0;\n    burst.byteRange4B = 0;\n    burst.byteRange4C = 0;\n    burst.byteBase4D = 255;\n    burst.byteBase4E = 255;\n    burst.byteBase4F = 255;\n    burst.byteBase50 = 255;\n    burst.byteRange51 = 0;\n    burst.byteRange52 = 0;\n    burst.byteRange53 = 0;\n    burst.byteRange54 = 0;\n    burst.byteBase55 = 255;\n    burst.byteRange56 = 0;\n    burst.fixed57 = 3;\n    burst.fixed58 = 36;\n    burst.field5C = 0x200005;\n    burst.field60 = 0x60600;\n    burst.field64 = 10;\n    burst.field66 = 25;\n    burst.field68 = 1;\n    burst.field6A = 0;\n    burst.field6C = 1.0f;\n    burst.field70 = -1;\n    burst.field71 = 0;\n    ((s8 *)burst.privateTail72)[0] = -1;\n    ((s8 *)burst.privateTail72)[1] = -1;\n    func_15152B38(&burst, effect[0xC], effect[1]);\n}\n'
def recover(body):
    from tools.tests import game_sampled_burst_emitter_15109848_shared as shared
    return shared.recover_vectors(body)
def compile_actual(source,label,complete=False):
    where=O/(label+'-make');target=where/'src/game/generated_1368C0.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
    audit=json.loads((O/'owner-recipe-audit.json').read_text());old=audit['commands']
    assert len(rows)==3 and all([x.replace(audit['commands'][0][-2].split('/src/')[0],where.relative_to(C).as_posix()) for x in p]==q for p,q in zip(old,rows)),rows
    rows=[[source.relative_to(C).as_posix() if x=='src/game/generated_1368C0.c' else x for x in row] for row in rows];(O/(label+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')
    swaps={'asm/1368C0.s':(B/'conker/asm/1368C0.s').relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()}
    rows=[[Path(os.path.relpath(TOOLROOT/a[9:],C)).as_posix()if a.startswith('../tools/')else swaps.get(a,a)for a in row]for row in rows]
    for i,row in enumerate(rows if complete else rows[:1]):
        assert '>' not in row
        q=subprocess.run(row,cwd=C,capture_output=True,text=True);diagnostics=q.stdout+q.stderr
        (O/(label+'-'+str(i)+'-diagnostics.txt')).write_text(diagnostics);assert q.returncode==0,(label,i,diagnostics[-2500:])
    return Path(str(target)+'.compact')

def screen(body,label):
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>'+str(WORDS)+'I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=WORDS,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Need a new owned task child',str(O))
    def live(item):n,allowed=item;assert sha(R/n)in allowed,('Live drift',n)
    def tool(item):n,d=item;assert sha(TOOLROOT/n)==d,('Tools drift',n)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for n,d in MANIFEST['required_frozen_inputs'].items():assert sha(B/n)==d,('Frozen drift',n)
    O.mkdir();master=(B/'conker/asm/1368C0.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x136cf8:0x1370d0]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    words=tuple(int(m[1],16)for m in re.finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',(O/'original-target.s').read_text()))
    assert len(words)==246 and struct.pack('>246I',*words)==blob
    constants=rom[0x2470f4:0x247110];assert hashlib.sha256(constants).hexdigest()==MANIFEST['constants_ROM_sha256']
    (O/'owner-recipe-audit.json').write_text(json.dumps(MANIFEST['owner_recipe'],indent=2)+'\n')
    image=(B/'conker/build/conker.us.elf').read_bytes()
    for row in MANIFEST['providers']:
        va=int(row['entry'],0);n=row['words']*4;data=rom[int(row['ROM'],0):int(row['ROM'],0)+n]
        assert hashlib.sha256(data).hexdigest()==row['sha256'];at=elf_slot_offset(image,va,n);assert image[at:at+n]==data
        (O/('original-'+row['role']+'-'+row['function']+'.bin')).write_bytes(data)
    at=elf_slot_offset(image,0x80088c60,12);assert struct.unpack_from('>3I',image,at)==(0,ENTRY,0x15109c20)
    before=compile_actual(B/SRC,'before-v1',True);(O/'before-owner.o').write_bytes(before.read_bytes());assert before.with_suffix('').read_bytes()==(B/'conker/build/src/game/generated_1368C0.c.o').read_bytes()
    (O/'candidate-v13-flag-order.txt').write_text(BODY);screen(BODY,'candidate-v13-flag-order')
    from tools.tests import game_sampled_burst_emitter_15109848_normalize as normalize
    from tools.tests import game_sampled_burst_emitter_15109848_objects as objects
    normalize.main();objects.main()
    assert sha(O/'selected-source-v17.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-v18-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards-v18.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
