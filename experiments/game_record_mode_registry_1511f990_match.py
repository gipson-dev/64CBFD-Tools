"""Actual three-stage owner screens for the two-function, no-GLOBAL_ASM slice."""
from pathlib import Path
import hashlib,json,re,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_record_mode_registry_1511f990_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',TOOLROOT.parent)).resolve();C=R/'conker'
B=R/MANIFEST['build']/'baseline'
O=Path(os.environ.get('CBFD_RECORD_MODE_1511F990_OUT',str(R/MANIFEST['build']/'public-replay'))).resolve()
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
from tools.experiments.game_actor_state_tick_integration import symbol_rows
FN='func_1511F990';SRC='conker/src/game/generated_14CE30.c';ENTRY=0x1511F990;OWNER='generated_14CE30';WORDS=162
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
def recover(body):
    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[:a]+body+text[b:]
def compile_actual(source,label,complete=False):
    where=O/(label+'-make');target=where/'src/game/generated_14CE30.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')]
    assert len(rows)==3 and rows[0][0]=='../ido/ido5.3_recomp/cc'and rows[1][1]=='../tools/pad_generated_object.py'and rows[2][0]=='mips-linux-gnu-as'
    assert all(x in rows[0]for x in('-O2','-g3','-mips2','-o32'))
    swaps={'src/game/generated_14CE30.c':source.relative_to(C).as_posix(),'asm/14CE30.s':(B/'conker/asm/14CE30.s').relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()}
    rows=[[Path(os.path.relpath(TOOLROOT/x[9:],C)).as_posix()if x.startswith('../tools/')else swaps.get(x,x)for x in row]for row in rows];(O/(label+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')
    for i,row in enumerate(rows if complete else rows[:1]):
        q=subprocess.run(row,cwd=C,capture_output=True,text=True);(O/(label+'-'+str(i)+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,i,q.stderr[-3000:])
    return Path(str(target)+'.compact')
def screen(body,label):
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);b,r=payload(obj,FN);words=tuple(bound_blob(b,r,SYMBOLS));truth=struct.unpack('>162I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]))
    sp=[i for i,w in enumerate(words)if w>>16==0x27bd];assert not sp or sp[0]==0
    frame=((-words[0])&65535)if sp else 0
    row=dict(function=FN,label=label,raw_words=len(words),retail_words=162,layout_slot_words=164,frame=frame,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,raw_relocation_sites=len(r),unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row

BODY='typedef struct {\n    u8 *record;\n    s32 category;\n} RecordModeRegistration1511F990;\n\nextern RecordModeRegistration1511F990 D_800DBFC8[];\nextern u8 *D_800CC5EC;\n\n/* Register this record once, then propagate its staged transition to peers. */\nvoid func_1511F990(u8 *record, s32 action) {\n    s32 category;\n    s32 flags;\n    s32 mode;\n    s32 shared;\n    s32 inserted;\n    s32 index;\n    s32 count;\n    s32 other;\n    s32 otherMode;\n    u8 *peer;\n\n    category = (s8)(*(s32 *)(record + 0x3C) >> 16);\n    flags = record[0x73];\n    count = D_800DBFC0;\n    inserted = 0;\n    mode = flags & 3;\n    shared = flags & 4;\n    for (index = 0; index < count; index++) {\n        if (D_800DBFC8[index].record == record) {\n            break;\n        }\n    }\n    if (index == count) {\n        if (index >= 4) {\n            return;\n        }\n        D_800DBFC8[index].record = record;\n        D_800DBFC8[index].category = category;\n        D_800DBFC0 = (s32)((u32)count + 1);\n        inserted = 1;\n    }\n    if (category >= 0) {\n        if (inserted != 0) {\n            if (category == D_800CC5EC[0x11B]) {\n                if (action == 0) {\n                    if (mode != 0 && mode != 1) {\n                        mode = 1;\n                    }\n                    *(f32 *)(record + 4) = (f32)((s32)((u32)*(s32 *)(record + 0x3C) << 22) >> 22);\n                } else if (action == 1) {\n                    mode = 3;\n                } else if (action == 2) {\n                    mode = 2;\n                } else if (action == 3) {\n                    if (mode == 0 || mode == 1) {\n                        if (shared == 0) {\n                            mode = 3;\n                        }\n                    } else if (shared != 0) {\n                        mode = 1;\n                    }\n                    *(f32 *)(record + 4) = (f32)((s32)((u32)*(s32 *)(record + 0x3C) << 22) >> 22);\n                }\n            } else if (action == 0 || action == 2 || action == 3) {\n                if (action == 3 && shared == 0) {\n                    mode = 3;\n                } else {\n                    mode = 0;\n                }\n            }\n        } else if (mode == 1 || mode == 2) {\n            for (other = 0; other < count; other++) {\n                if (other != index && D_800DBFC8[other].category == category) {\n                    if (shared != 0 || (D_800DBFC8[other].record[0x73] & 4) == 0) {\n                        peer = D_800DBFC8[other].record;\n                        flags = peer[0x73];\n                        otherMode = flags & 3;\n                        if (otherMode == 3 && mode == 2) {\n                            continue;\n                        }\n                        if (otherMode == 0 && mode == 1) {\n                            continue;\n                        }\n                        peer[0x73] &= 0xFC;\n                        D_800DBFC8[other].record[0x73] |= mode;\n                        count = D_800DBFC0;\n                    }\n                }\n            }\n        }\n    }\n    record[0x73] &= 0xFC;\n    record[0x73] |= mode;\n}'

def prepare_run():
    from concurrent.futures import ThreadPoolExecutor
    assert not O.exists()and O.parent==(R/MANIFEST['build']).resolve(),('Need a new owned replay child',str(O))
    def tool(item):n,d=item;assert sha(TOOLROOT/n)==d,('Tools drift',n)
    def live(item):n,allowed=item;assert sha(R/n)in allowed,('Live input drift',n)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
    O.mkdir()
    for name in('original-target.s','original-target.bin'):
        data=(R/MANIFEST['build']/name).read_bytes();assert hashlib.sha256(data).hexdigest()==MANIFEST['originals'][name];(O/name).write_bytes(data)
    before=compile_actual(B/SRC,'before-v5',True);(O/'before-owner.o').write_bytes(before.read_bytes());assert before.with_suffix('').read_bytes()==(B/'conker/build/src/game/generated_14CE30.c.o').read_bytes()
    screen(BODY,'candidate-v55-cached-count-compound-flags')
    from tools.tests import game_record_mode_registry_1511f990_inventory as inventory,game_record_mode_registry_1511f990_interfaces as interfaces,game_record_mode_registry_1511f990_proof as proof,game_record_mode_registry_1511f990_controls as controls,game_record_mode_registry_1511f990_normalize as normalize,game_record_mode_registry_1511f990_objects as objects
    inventory.main();interfaces.main();proof.main();controls.main();normalize.main();objects.main()
    assert sha(O/'selected-source-v70.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-guards-v73.csv')==MANIFEST['guards_sha256']and sha(O/'selected-v73-generated.o')==MANIFEST['padded_owner_sha256']
