"""Sampled sprite callback: literal C match, complete owner and bounded semantic qualification.

Replays require the prepared frozen local baseline and licensed ROM. Each run
writes a fresh owned child. No host gameplay or hardware acceptance is inferred.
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
MANIFEST=json.loads(Path(__file__).with_name('game_sampled_sprite_emitter_15109c20_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_SAMPLED_SPRITE_EMITTER_15109C20_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_15109C20';SRC='conker/src/game/generated_1368C0.c';ENTRY=0x15109C20;OWNER='generated_1368C0';WORDS=173
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
BODY='typedef struct {\n    f32 field00, field04, sizeStart, sizeEnd;\n    CompositeEffectPosition rotation, scale, position, direction;\n    f32 field40, field44, field48, field4C;\n    u32 flags50;\n    s16 lifetime, style;\n    u8 field58, padding59[3];\n    u32 field5C;\n    u8 rgba60[4], rgba64[4], field68, padding69, kind, padding6B;\n    u8 *owner;\n    u8 ownerId, padding71;\n    s16 field72, field74;\n    u8 padding76[6];\n} SampledSpriteDescriptor1368C0;\n\nextern f32 D_800A2650, D_800A2654, D_800A2658;\nextern f32 D_800A265C, D_800A2660, D_800A2664;\nextern f32 D_800A2668, D_800A266C, D_800A2670;\nextern f32 D_800A2674, D_800A2678, D_800A267C, D_800A2680;\nvoid *func_15132A4C(void *, s32, s32, s32, u8, s32);\n\n/* Emit a randomized sprite from the sampled position and direction. */\nvoid func_15109C20(u8 *effect, OwnerEffectVector1368C0 *position,\n                   OwnerEffectVector1368C0 *start, OwnerEffectVector1368C0 *end,\n                   OwnerEffectVector1368C0 *reference, OwnerEffectVector1368C0 *direction) {\n    OwnerEmissionState1368C0 *state;\n    u8 *owner;\n    f32 speed;\n    SampledSpriteDescriptor1368C0 sprite;\n\n    state = (OwnerEmissionState1368C0 *)(effect + 0x28);\n    owner = state->owner;\n    speed = (func_150ADA68() * D_800A2650 + D_800A2654) * D_800A2658;\n    sprite.field00 = 1.0f;\n    sprite.field04 = 1.0f;\n    sprite.sizeStart = sprite.sizeEnd =\n        (func_150ADA68() * D_800A265C + D_800A2660) * D_800A2664;\n    sprite.rotation.x = func_150ADA68() * 360.0f;\n    sprite.rotation.y = func_150ADA68() * 360.0f;\n    sprite.rotation.z = func_150ADA68() * 360.0f;\n    sprite.scale.x = 1.0f;\n    sprite.scale.y = 1.0f;\n    sprite.scale.z = 1.0f;\n    sprite.position = position->composite;\n    sprite.direction.x = direction->xyz[0] * speed;\n    sprite.direction.y = direction->xyz[1] * speed;\n    sprite.direction.z = direction->xyz[2] * speed;\n    sprite.field40 = (func_150ADA68() * D_800A2668 + D_800A266C) * D_800A2670;\n    sprite.field44 = 0.0f;\n    sprite.field48 = (func_150ADA68() * D_800A2674 + D_800A2678) * D_800A267C;\n    sprite.field4C = (func_150ADA68() * 124.0f + -231.0f) * D_800A2680;\n    sprite.flags50 = 0x29E8;\n    sprite.lifetime = (u32)func_150ADA20() % 15U + 20;\n    sprite.style = (func_150ADA20() & 1) ? 35 : 36;\n    sprite.field58 = 0;\n    sprite.field5C = 0;\n    sprite.rgba60[0] = 255;\n    sprite.rgba60[1] = 8;\n    sprite.rgba60[2] = 0;\n    sprite.rgba60[3] = 0;\n    sprite.rgba64[0] = 0;\n    sprite.rgba64[1] = 0;\n    sprite.rgba64[2] = 0;\n    sprite.rgba64[3] = 0;\n    sprite.field68 = 2;\n    sprite.kind = effect[0x13] == 0x1A ? 1 : 2;\n    sprite.owner = owner;\n    sprite.ownerId = owner[0x3B];\n    sprite.field72 = 10;\n    sprite.field74 = 25;\n    func_15132A4C(&sprite, 3, 255, 0, effect[0xC], effect[1]);\n}\n'
def recover(body):

    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[:a]+body+text[b:]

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
    assert not O.exists() and O.parent==(R/BUILD).resolve(),('Need a new owned task child',str(O))
    def live(item): n,allowed=item; assert sha(R/n) in allowed,('Live drift',n)
    def tool(item): n,d=item; assert sha(TOOLROOT/n)==d,('Tools drift',n)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()): pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()): pass
    for n,d in MANIFEST['required_frozen_inputs'].items(): assert sha(B/n)==d,('Frozen drift',n)
    O.mkdir();master=(B/'conker/asm/1368C0.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x1370d0:0x137384]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    words=tuple(int(m[1],16)for m in re.finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',(O/'original-target.s').read_text()))
    assert len(words)==173 and struct.pack('>173I',*words)==blob
    constants=rom[0x247110:0x247144];assert constants.hex()==MANIFEST['constants_hex'];(O/'original-constants.bin').write_bytes(constants)
    (O/'owner-recipe-audit.json').write_text(json.dumps(MANIFEST['owner_recipe'],indent=2)+'\n')
    image=(B/'conker/build/conker.us.elf').read_bytes()
    for row in MANIFEST['providers']:
        va=int(row['entry'],0);n=row['words']*4;data=rom[int(row['ROM'],0):int(row['ROM'],0)+n]
        assert hashlib.sha256(data).hexdigest()==row['sha256'];at=elf_slot_offset(image,va,n);assert image[at:at+n]==data
        (O/('original-'+row['role']+'-'+row['function']+'.bin')).write_bytes(data)
    second=rom[0x137468:0x1377f4];assert hashlib.sha256(second).hexdigest()==MANIFEST['second_caller_sha256'];(O/'original-second-caller.bin').write_bytes(second)
    at=elf_slot_offset(image,0x80088c60,12);assert struct.unpack_from('>3I',image,at)==(0,0x15109848,ENTRY)
    before=compile_actual(B/SRC,'before-v1',True);(O/'before-owner.o').write_bytes(before.read_bytes());assert before.with_suffix('').read_bytes()==(B/'conker/build/src/game/generated_1368C0.c.o').read_bytes()
    (O/'candidate-v6.txt').write_text(BODY);screen(BODY,'candidate-v6')
    from tools.tests import game_sampled_sprite_emitter_15109c20_objects as objects
    objects.main()
    assert sha(O/'selected-source-v9.c')==MANIFEST['selected_source_sha256'] and sha(O/'selected-v9-generated.o')==MANIFEST['padded_owner_sha256']
if __name__=='__main__': prepare_run()
