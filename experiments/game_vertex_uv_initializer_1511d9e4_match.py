"""Vertex UV initialization with certified integer register lifetime guards.

Requires an immutable prepared baseline and licensed retail ROM. The complete
normalized object is literal retail. Raw equivalence uses the actual callee
incoming demand and complete caller liveness, not all volatile return GPRs.
Masked SSE and bounded providers do not establish console gameplay acceptance.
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
MANIFEST=json.loads(Path(__file__).with_name('game_vertex_uv_initializer_1511d9e4_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_VERTEX_UV_INITIALIZER_1511D9E4_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_1511D9E4';SRC='conker/src/game/generated_142560.c';ENTRY=0x1511D9E4;OWNER='generated_142560';WORDS=120
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
BODY='extern f64 D_800A3208;\ns32 allocate_memory(s32, s32, s32, s32);\nvoid func_15094AB8(Vtx *, s16 *, s32, f32, s32, s32);\n\n/* Retain original UV pairs, initialize both vertex banks, and advance their phase. */\nvoid func_1511D9E4(u8 *record) {\n    s16 *coordinates;\n    f32 angularSpeed;\n    s32 packed;\n    s32 textureSpanT;\n    s32 textureSpanS;\n    s32 index;\n    s32 uvOffset;\n    s32 positionOffset;\n    u8 *existing;\n    u8 *created;\n    u8 *cursor;\n\n    existing = *(u8 **)(record + 0x7C);\n    if (existing == NULL) {\n        created = (u8 *)allocate_memory(*(u16 *)(record + 0x16) * 4, 1, 0, 0);\n        *(u8 **)(record + 0x7C) = created;\n        coordinates = (s16 *)created;\n        index = 0;\n        uvOffset = 0;\n        cursor = created;\n        if (*(u16 *)(record + 0x16) > 0) {\n            do {\n                index++;\n                cursor += 4;\n                *(s16 *)(cursor - 4) = *(s16 *)((u8 *)*(Vtx **)(record + 0x28) + uvOffset + 8) - 0x2000;\n                *(s16 *)(cursor - 2) = *(s16 *)((u8 *)*(Vtx **)(record + 0x28) + uvOffset + 10) - 0x2000;\n                uvOffset += 16;\n            } while (index < *(u16 *)(record + 0x16));\n            index = 0;\n        }\n        positionOffset = 0;\n        if (*(u16 *)(record + 0x16) > 0) {\n            do {\n                index++;\n                *(s16 *)((u8 *)*(Vtx **)(record + 0x20) + positionOffset) =\n                    *(s16 *)((u8 *)*(Vtx **)(record + 0x24) + positionOffset) = *(s16 *)((u8 *)*(Vtx **)(record + 0x28) + positionOffset) + *(s16 *)(record + 0x10);\n                *(s16 *)((u8 *)*(Vtx **)(record + 0x20) + positionOffset + 2) =\n                    *(s16 *)((u8 *)*(Vtx **)(record + 0x24) + positionOffset + 2) = *(s16 *)((u8 *)*(Vtx **)(record + 0x28) + positionOffset + 2) + *(s16 *)(record + 0x12);\n                *(s16 *)((u8 *)*(Vtx **)(record + 0x20) + positionOffset + 4) =\n                    *(s16 *)((u8 *)*(Vtx **)(record + 0x24) + positionOffset + 4) = *(s16 *)((u8 *)*(Vtx **)(record + 0x28) + positionOffset + 4) + *(s16 *)(record + 0x14);\n                positionOffset += 16;\n            } while (index < *(u16 *)(record + 0x16));\n        }\n    } else {\n        coordinates = (s16 *)existing;\n    }\n    packed = *(s32 *)(record + 0x3C);\n    textureSpanT = packed >> 16;\n    textureSpanS = packed >> 24;\n    angularSpeed = (f32)((f64)(f32)(s16)packed * D_800A3208);\n    *(f32 *)(record + 0x80) = *(f32 *)(record + 0x80) + angularSpeed * (f32)D_800BE9E4;\n    func_15094AB8(*(Vtx **)(record + 0x20 + D_800BE9C0 * 4), coordinates,\n                  *(u16 *)(record + 0x16), *(f32 *)(record + 0x80), textureSpanS, textureSpanT & 0xFF);\n}'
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
    blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>120I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1]
    changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]))
    row=dict(function=FN,label=label,raw_words=len(words),retail_words=WORDS,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,raw_relocation_sites=len(refs),unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Need a fresh owned child',str(O))
    def live(item):n,allowed=item;assert sha(R/n)in allowed,('Live drift',n)
    def tool(item):n,d=item;assert sha(TOOLROOT/n)==d,('Tools drift',n)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for n,d in MANIFEST['required_frozen_inputs'].items():assert sha(B/n)==d,('Frozen drift',n)
    O.mkdir();master=(B/'conker/asm/142560.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x14ae94:0x14b074]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    words=tuple(int(m[1],16)for m in re.finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',(O/'original-target.s').read_text()));assert len(words)==120 and struct.pack('>120I',*words)==blob
    image=(B/'conker/build/conker.us.elf').read_bytes()
    for row in MANIFEST['providers']:
        va=int(row['entry'],0);n=row['words']*4;offset=int(row['ROM'],0);data=rom[offset:offset+n];assert hashlib.sha256(data).hexdigest()==row['sha256']
        at=elf_slot_offset(image,va,n);assert(image[at:at+n]==data)==row['complete_current_ELF_slot_equals_retail']
        (O/('original-'+row['role']+'-'+row['function']+'.bin')).write_bytes(data)
    assert struct.unpack_from('>3I',image,elf_slot_offset(image,0x80088f78,12))==(ENTRY,0,0)
    assert rom[0x247cc8:0x247cd0]==bytes.fromhex('3f847ae147ae147b')
    (O/'owner-recipe-audit.json').write_text(json.dumps(MANIFEST['owner_recipe'],indent=2)+'\n')
    before=compile_actual(B/SRC,'before-v2',True);(O/'before-owner.o').write_bytes(before.read_bytes());assert before.with_suffix('').read_bytes()==(B/'conker/build/src/game/generated_142560.c.o').read_bytes()
    screen(BODY,'candidate-v27-pointer-types')
    from tools.tests import game_vertex_uv_initializer_1511d9e4_demands as demands,game_vertex_uv_initializer_1511d9e4_proof as proof,game_vertex_uv_initializer_1511d9e4_boundary as boundary
    from tools.tests import game_vertex_uv_initializer_1511d9e4_normalize as normalize,game_vertex_uv_initializer_1511d9e4_objects as objects
    demands.main();proof.main();boundary.main();normalize.main();objects.main()
    assert sha(O/'selected-source-v29.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-v30-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards-v30.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
