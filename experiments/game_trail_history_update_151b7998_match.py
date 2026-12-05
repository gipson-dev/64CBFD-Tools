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
MANIFEST=json.loads(Path(__file__).with_name('game_trail_history_update_151b7998_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_TRAIL_HISTORY_UPDATE_151B7998_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151B7998';SRC='conker/src/game/generated_1E37D0.c';ENTRY=0x151b7998;OWNER='generated_1E37D0'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
DECLS=''
BODY="extern f32 D_800AA484;\n\n/* Limit the trail's accumulated distance and fade its remaining ring points. */\ns32 func_151B7998(TrailOwner151B77F4 *owner) {\n    TrailRecord151B77F4 *records = owner->records;\n    s32 index, previous;\n    f32 total, reciprocal, remaining, opacityScale;\n    f32 distance, ratio, limit;\n    f32 x0, y0, z0, x1, y1, z1;\n    f32 dx, dy, dz;\n\n    if (owner->count >= 2) {\n        total = 0.0f;\n        index = owner->head - 1;\n        if (index < 0) index = owner->capacity - 1;\n        if (index != owner->tail) {\n            limit = D_800AA484;\n            do {\n            previous = index;\n            index--;\n            if (index < 0) index = owner->capacity - 1;\n            distance = records[previous].distance;\n            total += distance;\n            if (total > limit) {\n                if (distance != 0.0f) {\n                    ratio = (total - limit) / distance;\n                    x0 = records[previous].position.x;\n                    y0 = records[previous].position.y;\n                    z0 = records[previous].position.z;\n                    x1 = records[index].position.x;\n                    y1 = records[index].position.y;\n                    z1 = records[index].position.z;\n                    dx = x1 - x0;\n                    dy = y1 - y0;\n                    dz = z1 - z0;\n                    records[index].position.x = x1 - dx * ratio;\n                    records[index].position.y = y1 - dy * ratio;\n                    records[index].position.z = z1 - dz * ratio;\n                    records[previous].distance *= 1.0f - ratio;\n                }\n                total = limit;\n                while (index != owner->tail) {\n                    owner->tail++;\n                    if (owner->tail == owner->capacity) owner->tail = 0;\n                    owner->count--;\n                }\n            }\n            } while (index != owner->tail);\n        }\n        if (total != 0.0f) reciprocal = 1.0f / total;\n        else reciprocal = 0.0f;\n    }\n    if (owner->count >= 2) {\n        remaining = total;\n        opacityScale = 255.0f * reciprocal;\n        index = owner->head - 1;\n        do {\n            distance = remaining * opacityScale;\n            if (index < 0) index = owner->capacity - 1;\n            records[index].opacity = (u32)distance;\n            remaining -= records[index].distance;\n            if (index == owner->tail) break;\n            index--;\n        } while (1);\n    }\n    return 1;\n}\n"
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
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>168I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=168,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Output must be a new owned task child',str(O))
    def live(item):name,allowed=item;assert sha(R/name)in allowed,('Live input drift',name)
    def tool(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools input drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for name,digest in MANIFEST['required_frozen_inputs'].items():assert sha(B/name)==digest,('Frozen input drift',name)
    O.mkdir();master=(B/'conker/asm/1E37D0.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x1e4e48:0x1e50e8];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes());screen(DECLS+BODY,'selected')
    from tools.tests import game_trail_history_update_151b7998_normalize as normalize
    from tools.tests import game_trail_history_update_151b7998_proof as proof
    from tools.tests import game_trail_history_update_151b7998_objects as objects
    objects.assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-qualified')
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
