"""Actor trail updater and repeatable three-stage complete-owner qualification.

Replay requires the pinned local baseline and licensed ROM. It writes only a
fresh task child; unrelated accepted helpers and neighbors receive no credit.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,os,re,shlex,struct,subprocess,sys
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
from tools.experiments.game_actor_state_tick_integration import symbol_rows
TOOLROOT=Path(__file__).resolve().parents[1]
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',TOOLROOT.parent)).resolve();C=R/'conker'
MANIFEST=json.loads(Path(__file__).with_name('game_actor_trail_update_151b65d4_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_ACTOR_TRAIL_UPDATE_151B65D4_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151B65D4';SRC='conker/src/game/generated_1E37D0.c';ENTRY=0x151b65d4;OWNER='generated_1E37D0'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
DECLS='\ntypedef struct {\n    u32 active;\n    u8 retained04[0x10];\n    ActorPosition151B6320 position;\n    u8 retained20[0x1B];\n    u8 identity;\n    f32 speed;\n} TrailActor151B65D4;\ntypedef struct {\n    TrailActor151B65D4 *actor;\n    u8 identity;\n    u8 retained05[3];\n    ActorPosition151B6320 position;\n    f32 fraction, age, textureEnd, texture, distance;\n    u32 retained28;\n} TrailPayload151B65D4;\ntypedef struct {\n    ActorPosition151B6320 position;\n    f32 lifetime;\n    u8 opacity, retained11[3];\n    f32 texture, distance;\n} TrailPoint151B65D4;\ntypedef struct {\n    u8 retained00[0x10];\n    ActorPosition151B6320 position;\n    u8 retained1C[2];\n    u16 flags;\n    u8 retained20[5], capacity, retained26[6];\n    s8 count, tail, head;\n    u8 retained2F, state, retained31[0x63];\n    TrailPoint151B65D4 *records;\n    TrailPayload151B65D4 *payload;\n} TrailOwner151B65D4;\nextern f32 D_800AA474, D_800AA478;\nf32 func_15143E64(f32 *);\n\n'
BODY='/* Add interpolated trail points while the linked actor remains valid and moving. */\ns32 func_151B65D4(TrailOwner151B65D4 *owner) {\n    TrailPayload151B65D4 *payload = owner->payload;\n    TrailPoint151B65D4 *records = owner->records;\n    TrailActor151B65D4 *actor = payload->actor;\n    f32 difference[3];\n    ActorPosition151B6320 point;\n    ActorPosition151B6320 step;\n    TrailPoint151B65D4 *record;\n    f32 distance, reciprocal, age, ageStep, texture, textureStep;\n    f32 emittedDistance, distanceStep, textureGap;\n\n    if (actor->active == 0 || actor->identity != payload->identity || actor->speed < 15.0f) {\n        owner->state = 0;\n        owner->flags |= 8;\n        return 1;\n    }\n    owner->position.x = actor->position.x;\n    owner->position.y = actor->position.y;\n    owner->position.z = actor->position.z;\n    difference[0] = owner->position.x - payload->position.x;\n    difference[1] = owner->position.y - payload->position.y;\n    difference[2] = owner->position.z - payload->position.z;\n    distance = func_15143E64(difference);\n    payload->fraction += distance * D_800AA474 * D_800BE9A4;\n    payload->textureEnd += distance * D_800AA478;\n    if (payload->fraction > 1.0f) {\n        reciprocal = 1.0f / payload->fraction;\n        point = payload->position;\n        age = payload->age + D_800BE9A4;\n        texture = payload->texture;\n        textureGap = payload->textureEnd - texture;\n        emittedDistance = payload->distance;\n        ageStep = -(age * reciprocal);\n        step.x = difference[0] * reciprocal;\n        step.y = difference[1] * reciprocal;\n        step.z = difference[2] * reciprocal;\n        textureStep = textureGap * reciprocal;\n        distanceStep = distance * reciprocal;\n        do {\n            record = &records[owner->head];\n            record->position = point;\n            record->opacity = 155;\n            record->texture = texture;\n            record->lifetime = 13.0f - age;\n            age += ageStep;\n            while (record->texture > 16384.0f) record->texture -= 32768.0f;\n            record->distance = emittedDistance;\n            owner->head++;\n            if (owner->head == owner->capacity) owner->head = 0;\n            owner->count++;\n            if (owner->tail == owner->head) {\n                owner->tail++;\n                if (owner->tail == owner->capacity) owner->tail = 0;\n                owner->count--;\n            }\n            point.x += step.x;\n            point.y += step.y;\n            point.z += step.z;\n            texture += textureStep;\n            emittedDistance += distanceStep;\n            payload->fraction -= 1.0f;\n        } while (payload->fraction > 1.0f);\n        payload->position = point;\n        payload->texture = texture;\n        payload->distance = emittedDistance;\n        payload->age = age;\n    }\n    return 1;\n}\n'
def original_body():
    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[a:b]

def recover(body):
    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[:a]+body+text[b:]

def compile_actual(source,label):
    where=O/(label+'-make');target=where/'src/game/generated_1E37D0.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    commands=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(commands)==3 and commands[0][0]=='../ido/ido5.3_recomp/cc',commands
    assert all(flag in commands[0]for flag in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in commands[0]);args=[source.relative_to(C).as_posix()if a=='src/game/generated_1E37D0.c'else a for a in commands[0]]
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,(q.returncode,q.stderr[-2000:]);(O/(label+'-commands.json')).write_text(json.dumps([args,*commands[1:]],indent=2)+'\n');return Path(str(target)+'.compact')

def screen(body,label):
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>213I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=213,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Output must be a new owned task child',str(O))
    def live(item):name,allowed=item;assert sha(R/name)in allowed,('Live input drift',name)
    def tool(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools input drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for name,digest in MANIFEST['required_frozen_inputs'].items():assert sha(B/name)==digest,('Frozen input drift',name)
    O.mkdir();master=(B/'conker/asm/1E37D0.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x1e3a84:0x1e3dd8];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes());screen(DECLS+BODY,'selected')
    from tools.tests import game_actor_trail_update_151b65d4_normalize as normalize
    from tools.tests import game_actor_trail_update_151b65d4_proof as proof
    from tools.tests import game_actor_trail_update_151b65d4_objects as objects
    objects.assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-qualified')
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
