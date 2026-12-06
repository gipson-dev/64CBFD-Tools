"""Staged coordinate transition with complete leaf and initialized private-frame proof.

Raw fault-prefix and volatile return-register identity are not claimed.
Guest/native qualification does not establish console gameplay acceptance.
"""
from pathlib import Path
import hashlib,json,re,shlex,struct,subprocess,sys
import os
from concurrent.futures import ThreadPoolExecutor
TOOLROOT=Path(__file__).resolve().parents[1]
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',TOOLROOT.parent)).resolve();C=R/'conker'
MANIFEST=json.loads(Path(__file__).with_name('game_staged_coordinate_transition_1511f4d0_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_STAGED_COORDINATE_1511F4D0_OUT',str(R/BUILD/'public-replay'))).resolve()
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
from tools.experiments.game_actor_state_tick_integration import symbol_rows
FN='func_1511F4D0';SRC='conker/src/game/generated_142560.c';ENTRY=0x1511F4D0;OWNER='generated_142560';WORDS=166
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={n:row[1]for _,n,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
def recover(body):
    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[:a]+body+text[b:]
def compile_actual(source,label,complete=False):
    where=O/(label+'-make');target=where/'src/game/generated_142560.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')]
    old=json.loads((O/'owner-recipe-audit.json').read_bytes())['commands'];origin=old[0][-1].split('/src/')[0]
    assert len(rows)==5 and rows==[[x.replace(origin,where.relative_to(C).as_posix())for x in row]for row in old]
    rows=[[source.relative_to(C).as_posix()if x=='src/game/generated_142560.c'else x for x in row]for row in rows]
    (O/(label+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')
    swaps={'asm/142560.s':(B/'conker/asm/142560.s').relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()}
    rows=[[Path(os.path.relpath(TOOLROOT/a[9:],C)).as_posix()if a.startswith('../tools/')else swaps.get(a,a)for a in row]for row in rows]
    for i,row in enumerate(rows if complete else rows[:3]):
        if '>'in row:
            assert i==0 and row[-2]=='>'and row.count('>')==1
            dst=C/row[-1];assert dst.resolve().is_relative_to(O.resolve())and not dst.exists()
            with dst.open('wb')as out:q=subprocess.run(row[:-2],cwd=C,stdout=out,stderr=subprocess.PIPE)
            diagnostics=q.stderr.decode(errors='replace')
        else:
            q=subprocess.run(row,cwd=C,capture_output=True,text=True);diagnostics=q.stdout+q.stderr
        (O/(label+'-'+str(i)+'-diagnostics.txt')).write_text(diagnostics);assert q.returncode==0,(label,i,diagnostics[-3000:])
        if i==1:(O/(label+'-before-asm-merge.o')).write_bytes(Path(str(target)+'.compact').read_bytes())
    return Path(str(target)+'.compact')
def screen(body,label):
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label)
    blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>166I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1]
    changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]))
    row=dict(function=FN,label=label,raw_words=len(words),retail_words=WORDS,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,raw_relocation_sites=len(refs),unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row

BODY='/* Advance two staged coordinate offsets for four linked records. */\nvoid func_1511F4D0(u8 *record) {\n    s32 mode;\n    s32 span;\n    s32 first;\n    s32 second;\n    s32 packed;\n    s32 existing;\n    s32 base[2];\n    s32 next;\n    s32 divisor;\n    s32 quotient;\n\n    mode = record[0x73] & 3;\n    if ((record[0x73] & 4) == 4) {\n        if (mode == 2) {\n            mode = 0;\n        } else if (mode == 1) {\n            mode = 3;\n        }\n    }\n    span = (s32)(*(f32 *)(record + 0x30) * (f32)*(s32 *)(record + 0x3C));\n    packed = *(s32 *)(record + 0x84);\n    first = packed & 0xFFFF;\n    second = (packed >> 16) & 0xFFFF;\n    existing = *(s32 *)(record + 0x7C);\n    if (existing == 0) {\n        packed = ((u32)*(s16 *)(record + 0x12) << 16) | (*(s16 *)(record + 0x10) & 0xFFFF);\n        *(s32 *)(record + 0x7C) = packed;\n        if (mode == 3) {\n            first = 13;\n            second = 13;\n            existing = packed;\n        } else {\n            first = 0;\n            second = 0;\n            existing = *(s32 *)(record + 0x7C);\n        }\n    }\n    base[0] = (s16)existing;\n    base[1] = (s16)((*(s32 *)(record + 0x7C) >> 16) & 0xFFFF);\n    if (mode == 2) {\n        next = (s32)((u32)first + (u32)D_800BE9E4);\n        first = next < 13 ? next : 13;\n        if (first >= 9) {\n            next = (s32)((u32)second + (u32)D_800BE9E4);\n            second = 13;\n            if (next < 13) {\n                second = next;\n            } else {\n                mode = 3;\n            }\n        }\n    } else if (mode == 1) {\n        next = (s32)((u32)second - (u32)D_800BE9E4);\n        second = next > 0 ? next : 0;\n        if (second < 4) {\n            next = (s32)((u32)first - (u32)D_800BE9E4);\n            first = 0;\n            if (next > 0) {\n                first = next;\n            } else {\n                mode = 0;\n            }\n        }\n    }\n    divisor = 13;\n    quotient = (s32)((u32)first * (u32)span) / divisor;\n    *(s16 *)(record + 0x12) = (s32)((u32)base[1] + (u32)quotient);\n    quotient = (s32)(((u32)span + 1) * (u32)first) / divisor;\n    *(s16 *)(record + 0xB2) = (s32)((u32)base[1] - (u32)quotient);\n    quotient = (s32)((u32)second * (u32)span) / divisor;\n    *(s16 *)(record + 0x150) = (s32)((u32)base[0] - (u32)quotient);\n    record[0x73] &= ~3;\n    *(s16 *)(record + 0x1F0) = (s32)((u32)base[0] + (u32)quotient);\n    *(u32 *)(record + 0x84) = ((u32)first & 0xFFFF) | (((u32)second & 0xFFFF) << 16);\n    record[0x73] |= mode;\n}'

def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Need a fresh owned child',str(O))
    def live(item):n,allowed=item;assert sha(R/n)in allowed,('Live drift',n)
    def tool(item):n,d=item;assert sha(TOOLROOT/n)==d,('Tools drift',n)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for n,d in MANIFEST['required_frozen_inputs'].items():assert sha(B/n)==d,('Frozen drift',n)
    O.mkdir();master=(B/'conker/asm/142560.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(master[a:b]+'\n')
    rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x14c980:0x14cc18];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    words=tuple(int(m[1],16)for m in re.finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',(O/'original-target.s').read_text()));assert len(words)==166 and struct.pack('>166I',*words)==blob
    (O/'owner-recipe-audit.json').write_text(json.dumps(MANIFEST['owner_recipe'],indent=2)+'\n')
    before=compile_actual(B/SRC,'before-v2',True);(O/'before-owner.o').write_bytes(before.read_bytes());assert before.with_suffix('').read_bytes()==(B/'conker/build/src/game/generated_142560.c.o').read_bytes();screen(BODY,'candidate-v9-progress-extraction-order')
    from tools.tests import game_staged_coordinate_transition_1511f4d0_interfaces as interfaces,game_staged_coordinate_transition_1511f4d0_proof as proof,game_staged_coordinate_transition_1511f4d0_controls as controls
    from tools.tests import game_staged_coordinate_transition_1511f4d0_normalize as normalize,game_staged_coordinate_transition_1511f4d0_objects as objects
    objects.assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.text\n.type '+FN+',@function\n'+(O/'original-target.s').read_text()+'.size '+FN+', .-'+FN+'\n','original-qualified-v12')
    proof.main();interfaces.main();controls.main();normalize.main();objects.main()
    assert sha(O/'selected-source-v17.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-v18-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards-v18.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
