"""Actor particle emitter and repeatable three-stage complete-owner qualification.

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
MANIFEST=json.loads(Path(__file__).with_name('game_particle_packet_151b7144_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_PARTICLE_PACKET_151B7144_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151B7144';SRC='conker/src/game/generated_1E37D0.c';ENTRY=0x151b7144;OWNER='generated_1E37D0'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
DECLS='\ntypedef struct { u8 retained00[0x14]; ActorPosition151B6320 position; } ParticleActor151B7144;\ntypedef struct {\n    u32 flags00, zero04;\n    s16 code08, lifetime;\n    u32 zero0C, zero10;\n    u8 rgba14[4], rgba18[4];\n    u8 value1C, paletteIndex;\n    s16 value1E, value20, value22;\n    f32 scale, extentX, extentY;\n    ActorPosition151B6320 position, velocity, acceleration;\n    f32 parameter;\n    u32 flags58, retained5C;\n    u8 value60, value61;\n    s8 value62, value63, value64, value65;\n    u8 retained66[2];\n    s16 retained68;\n    u8 retained6A[2];\n    f32 retained6C;\n} ParticleDefinition151B7144;\nextern f32 D_800AA47C;\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\nvoid *func_15130280(ParticleDefinition151B7144 *, u8, void *, s32, u8, s32);\n\n'
BODY="/* Submit one randomized particle at the actor's current position. */\nvoid func_151B7144(ParticleActor151B7144 *actor, u8 priority, s32 context) {\n    ParticleDefinition151B7144 packet;\n    u32 firstFlag;\n\n    packet.paletteIndex = 0x29;\n    packet.code08 = 0x0E03;\n    packet.flags00 = 0x200005;\n    packet.zero04 = 0;\n    packet.zero0C = 0;\n    packet.zero10 = 0;\n    packet.value1E = 0x12;\n    packet.value20 = 0x0E;\n    firstFlag = (func_150ADA20() & 1) ? 0x40 : 0;\n    packet.flags58 = ((func_150ADA20() & 1) ? 0x80 : 0) | 1 | firstFlag | 0x1CE00;\n    packet.value60 = 3;\n    packet.value61 = 3;\n    packet.value62 = -1;\n    packet.value63 = -1;\n    packet.value64 = -1;\n    packet.value65 = 0;\n    packet.value22 = 0x28;\n    packet.rgba14[0] = 0xDD;\n    packet.rgba14[1] = 0xD3;\n    packet.rgba14[2] = 0xCD;\n    packet.rgba14[3] = 0xFF;\n    packet.rgba18[0] = 0x57;\n    packet.rgba18[1] = 0x55;\n    packet.rgba18[2] = 0x5A;\n    packet.value1C = 0xFF;\n    packet.parameter = 0.0f;\n    packet.scale = D_800AA47C;\n    packet.position.x = actor->position.x;\n    packet.position.y = actor->position.y;\n    packet.position.z = actor->position.z;\n    packet.velocity.x = 0.0f;\n    packet.velocity.y = 0.0f;\n    packet.velocity.z = 0.0f;\n    packet.rgba18[3] = (u32)func_150ADA20() % 56U + 200;\n    packet.lifetime = (u32)func_150ADA20() % 10U + 30;\n    packet.extentX = packet.extentY = func_150ADA68() * 50.0f + 89.0f;\n    packet.acceleration.x = 0.0f;\n    packet.acceleration.y = 0.0f;\n    packet.acceleration.z = 0.0f;\n    func_15130280(&packet, 1, NULL, 0, priority, context);\n}"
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
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>121I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=121,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Output must be a new owned task child',str(O))
    def live(item):name,allowed=item;assert sha(R/name)in allowed,('Live input drift',name)
    def tool(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools input drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for name,digest in MANIFEST['required_frozen_inputs'].items():assert sha(B/name)==digest,('Frozen input drift',name)
    O.mkdir();master=(B/'conker/asm/1E37D0.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x1e45f4:0x1e47d8];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes());screen(DECLS+BODY,'selected')
    from tools.tests import game_particle_packet_151b7144_normalize as normalize
    from tools.tests import game_particle_packet_151b7144_proof as proof
    from tools.tests import game_particle_packet_151b7144_objects as objects
    objects.assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-qualified')
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
