"""Callback particle constructor and repeatable three-stage complete-owner qualification.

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
MANIFEST=json.loads(Path(__file__).with_name('game_callback_particle_151b7328_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_CALLBACK_PARTICLE_151B7328_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151B7328';SRC='conker/src/game/generated_1E37D0.c';ENTRY=0x151b7328;OWNER='generated_1E37D0'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
DECLS='\ntypedef struct {\n    ActorPosition151B6320 position;\n    s16 duration;\n    u16 flags;\n    s32 kind;\n    u8 mode, count;\n    u8 retained16[6]; /* The factory copies all 28 request bytes. */\n} CallbackRequest151B7328;\ntypedef struct {\n    void *particle;\n    void *payload;\n    u8 callback;\n    u8 retained09[7]; /* Payload data begins after the 16-byte prefix. */\n} CallbackPayload151B7328;\ntypedef struct { s32 entries[4]; } ParticlePalette151B7328;\nextern ActorPosition151B6320 D_800A5480;\nextern ParticlePalette151B7328 D_800AA460;\nextern f32 D_800AA480;\nextern s32 (*D_8008FB90[])(void *, void *);\nvoid func_1516972C(u8 *);\n\n'
BODY='/* Create a callback-owned record and attach its randomized particle. */\nu8 *func_151B7328(const void *payload, u8 callbackIndex, s32 payloadBytes,\n    u8 priority, s32 context) {\n    CallbackRequest151B7328 request;\n    CallbackPayload151B7328 initial;\n    CallbackPayload151B7328 *saved;\n    ParticleDefinition151B7144 packet;\n    ParticlePalette151B7328 palette;\n    u32 firstFlag;\n    u8 *record;\n\n    initial.particle = NULL;\n    initial.payload = NULL;\n    initial.callback = callbackIndex;\n    request.count = 20;\n    request.position = D_800A5480;\n    request.duration = 300;\n    request.flags = 20;\n    request.kind = 16;\n    request.mode = 2;\n    record = func_15147A80(&request, (u32)payloadBytes + 16U, 20,\n        0, 14, 14, 0, 0, NULL, priority, context);\n    if (record != NULL) {\n        saved = *(CallbackPayload151B7328 **)(record + 0x98);\n        memcpy(saved, &initial, 12);\n        saved->payload = (u8 *)saved + 16;\n        memcpy(saved->payload, payload, payloadBytes);\n        if (D_8008FB90[callbackIndex](record,\n                (ActorPosition151B6320 *)(record + 0x10)) == 0) {\n            func_1516972C(record);\n            return NULL;\n        }\n        palette = D_800AA460;\n        packet.paletteIndex = palette.entries[func_150ADA20() & 3];\n        packet.code08 = 0x1303;\n        packet.flags00 = 0x200005;\n        packet.zero04 = 0;\n        packet.lifetime = 300;\n        packet.zero0C = 0;\n        packet.zero10 = 0;\n        packet.rgba14[0] = 255;\n        packet.rgba14[1] = 255;\n        packet.rgba14[2] = 255;\n        packet.rgba14[3] = 255;\n        packet.rgba18[0] = 255;\n        packet.rgba18[1] = 255;\n        packet.rgba18[2] = 255;\n        packet.rgba18[3] = 255;\n        packet.value1C = 255;\n        packet.extentX = packet.extentY = func_150ADA68() * 800.0f + D_800AA480;\n        packet.position = request.position;\n        packet.velocity = D_800A5480;\n        packet.acceleration = D_800A5480;\n        packet.value1E = 1;\n        packet.value20 = 255;\n        packet.value22 = 1;\n        packet.parameter = 0.0f;\n        packet.scale = 1.0f;\n        firstFlag = (func_150ADA20() & 1) ? 0x40 : 0;\n        packet.flags58 = ((func_150ADA20() & 1) ? 0x80 : 0) | firstFlag | 0x4C000;\n        packet.value60 = 6;\n        packet.value61 = 5;\n        packet.value62 = -1;\n        packet.value63 = -1;\n        packet.value64 = -1;\n        packet.value65 = 0;\n        packet.retained5C = 0;\n        packet.retained66[0] = 255;\n        saved->particle = func_15130280(&packet, 1, NULL, 0, priority, context);\n    }\n    return record;\n}\n'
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
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>212I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=212,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Output must be a new owned task child',str(O))
    def live(item):name,allowed=item;assert sha(R/name)in allowed,('Live input drift',name)
    def tool(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools input drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for name,digest in MANIFEST['required_frozen_inputs'].items():assert sha(B/name)==digest,('Frozen input drift',name)
    O.mkdir();master=(B/'conker/asm/1E37D0.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x1e47d8:0x1e4b28];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes());screen(DECLS+BODY,'selected')
    from tools.tests import game_callback_particle_151b7328_normalize as normalize
    from tools.tests import game_callback_particle_151b7328_proof as proof
    from tools.tests import game_callback_particle_151b7328_objects as objects
    objects.assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-qualified')
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
