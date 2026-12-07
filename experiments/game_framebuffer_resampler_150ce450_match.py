"""Compile the closed generated owner using actual pre/postprocessing and profile."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_framebuffer_resampler_150ce450_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_FRAME_REMAP_150CE450_OUT',str(ARTIFACTS/'public-replay'))).resolve()
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_150CE450';SOURCE='src/game/generated_FB600.c';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def commands(label,has_asm):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    args=['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix()]
    if has_asm:args.append('GLOBAL_ASM_C_FILES='+SOURCE)
    args.append(target.relative_to(C).as_posix());q=subprocess.run(args,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    result=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(result)==(5 if has_asm else 3),(q.stdout,q.stderr)
    return result

def compile_actual(source,label,has_asm):
    recipe=commands(label,has_asm);args=recipe[1 if has_asm else 0];assert args[0].endswith('/cc')and '-O2'in args and '-g3'in args and '-mips2'in args and '-o32'in args
    executed=[];log=''
    for step in recipe[:3 if has_asm else 1]:
        step=[source.relative_to(C).as_posix()if x==SOURCE else x for x in step];executed.append(step)
        if '>'in step:
            assert step[-2]=='>'
            with(C/step[-1]).open('wb')as output:q=subprocess.run(step[:-2],cwd=C,stdout=output,stderr=subprocess.PIPE)
            log+=q.stderr.decode();assert q.returncode==0,log
        else:
            q=subprocess.run(step,cwd=C,capture_output=True,text=True);log+=q.stdout+q.stderr;assert q.returncode==0,log
    (O/(label+'-diagnostics.txt')).write_text(log);(O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=executed),indent=2)+'\n')
    raw=C/args[args.index('-o')+1];return raw

def evaluate(source,label,has_asm=False):
    raw=compile_actual(source,label,has_asm);frozen=O/(label+'-owner.o');assert not frozen.exists();frozen.write_bytes(raw.read_bytes())
    d,refs=payload(frozen,FN);symbols={n:SYMBOLS[n]for rows in refs.values()for _,n in rows};words=bound_blob(d,refs,symbols);truth=struct.unpack('>145I',(O/'original-target.bin').read_bytes())
    text,functions,relocs=parse_object(frozen)
    frames=[-(w&65535)+65536 for w in words if w>>16==0x27bd and w&0x8000]
    q=dict(words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],functions={n:v['size']//4 for n,v in functions.items()},pools=repr(normalized_pools(frozen)),source_SHA256=sha(source),raw_SHA256=sha(frozen),source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(frozen)],text=True));print(json.dumps({k:v for k,v in q.items()if k not in('differences','functions','pools')}),flush=True);return frozen

from tools.experiments.game_actor_state_tick_integration import symbol_rows
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

SOURCE_TEXT='#include <ultra64.h>\n#include <string.h>\n#include "structs.h"\n\ntypedef struct { u8 *owner; u8 identity; u8 opaque5[3]; } EmbeddedOwnerLink;\ntypedef struct { u8 *before; u8 *after; u8 before_identity; u8 after_identity; u8 opaqueA[2]; } OwnerLinkEvent;\n\nvoid func_1516972C(struct102 *);\n\n/* Non-matching placeholders for the text-only asm slice asm/FB600.s. */\n\ntypedef struct {\n    u8 active, callback, flags, reserved3;\n    s16 duration;\n    u8 category, reserved7;\n} OwnerPayloadHeaderFB600;\n\ntypedef struct {\n    u8 *owner;\n    u8 identity, reserved5[3];\n    f32 first, second;\n    s32 limit;\n    u8 enabled, reserved15[0x8DB];\n} LargeOwnerPayloadFB600;\n\nextern f32 D_800A07FC;\nvoid *func_1515FF74(void *, s32, u8, s32);\n\n/* Allocate an owner-linked record and copy its partially initialized payload. */\nvoid *func_150CE150(u8 *owner, s16 duration, u8 selector, s32 category) {\n    OwnerPayloadHeaderFB600 header;\n    LargeOwnerPayloadFB600 payload;\n    void *record;\n\n    if (owner == NULL) {\n        return NULL;\n    }\n    header.active = 1;\n    header.callback = 1;\n    header.flags = 0;\n    header.duration = duration;\n    header.category = 2;\n    payload.first = D_800A07FC;\n    payload.second = D_800A07FC;\n    payload.limit = 10000;\n    payload.enabled = 0;\n    payload.owner = owner;\n    payload.identity = owner[0x3B];\n    record = func_1515FF74(&header, sizeof(payload), selector, category);\n    if (record != NULL) {\n        record = memcpy((u8 *)record + 0x18, &payload, sizeof(payload));\n    }\n    return record;\n}\n\ns32 func_150CE200() {\n    return 0;\n}\n\ntypedef struct {\n    u8 retained00[0x10];\n    u32 step;\n    u8 enabled;\n    u8 retained15[3];\n    s32 firstX;\n    s32 firstY;\n    s32 lastX;\n    s32 lastY;\n    u8 retained28[8];\n    s16 sourceX[640];\n    s16 sourceY[480];\n} FrameRemapPayload150CE450;\n\nstruct FrameEffectNode1515FDA0;\nextern s32 D_800BE620;\n\n/* Build the fixed-point source maps, then resample the framebuffer backwards. */\nvoid func_150CE450(struct FrameEffectNode1515FDA0 *record, void *framebuffer) {\n    FrameRemapPayload150CE450 *payload =\n        (FrameRemapPayload150CE450 *)((u8 *)record + 0x18);\n    u16 *pixels = (u16 *)framebuffer;\n    u32 fraction;\n    u32 sample;\n    u32 index;\n    s32 row;\n    s32 column;\n    s16 *xMap;\n    s16 *yMap;\n\n    if ((payload->enabled & 1) == 0) {\n        return;\n    }\n    xMap = payload->sourceX;\n    yMap = payload->sourceY;\n    fraction = 0;\n    sample = payload->firstX;\n    for (index = payload->firstX; index <= (u32)payload->lastX; index++) {\n        xMap[index] = sample;\n        fraction += payload->step;\n        if (fraction >= 0x10000) {\n            sample = index;\n            fraction -= 0x10000;\n        }\n    }\n    fraction = 0;\n    sample = payload->firstY;\n    for (index = payload->firstY; index <= (u32)payload->lastY; index++) {\n        yMap[index] = sample;\n        fraction += payload->step;\n        if (fraction >= 0x10000) {\n            sample = index;\n            fraction -= 0x10000;\n        }\n    }\n    for (row = payload->lastY; row >= payload->firstY; row--) {\n        if (row != payload->lastY &&\n            yMap[row + 1] == yMap[row]) {\n            memcpy((u8 *)framebuffer + (row * D_800BE620 + payload->firstX) * 2,\n                   (u8 *)framebuffer + ((row + 1) * D_800BE620 + payload->firstX) * 2,\n                   (payload->lastX - payload->firstX) * 2 + 2);\n        } else {\n            for (column = payload->lastX; column >= payload->firstX; column--) {\n                pixels[row * D_800BE620 + column] =\n                    pixels[yMap[row] * D_800BE620 +\n                           xMap[column]];\n            }\n        }\n    }\n}\n\n/* Retarget an embedded owner reference or release a matching reference. */\nvoid func_150CE694(u8 *owner, s32 eventAddress, u8 command) {\n    EmbeddedOwnerLink *link = (EmbeddedOwnerLink *)(owner + 0x18);\n    OwnerLinkEvent *event = (OwnerLinkEvent *)eventAddress;\n\n    if (command == 0x2D) {\n        u8 *current = link->owner;\n        if (current == event->before) {\n            link->owner = event->after;\n            link->identity = event->after_identity;\n        } else if (current == event->after) {\n            link->owner = event->before;\n            link->identity = event->before_identity;\n        }\n    } else if (command == 0) {\n        u8 *first = event->before;\n        if (first == link->owner || link->identity == ((u8 *)event)[4]) {\n            func_1516972C((struct102 *)owner);\n        }\n    }\n}\n\n#pragma GLOBAL_ASM("asm/nonmatchings/game_FB600/func_150CE740.s")\n'

def prepare_run():
    from concurrent.futures import ThreadPoolExecutor
    assert not O.exists()and O.parent==ARTIFACTS.resolve(),('Need a fresh owned replay child',str(O))
    def tool(item):n,d=item;assert sha(TOOLROOT/n)==d,('Tools drift',n)
    def live(item):n,allowed=item;assert sha(R/n)in allowed,('Live drift',n)
    def frozen(item):n,d=item;assert sha(B/n)==d,('Frozen drift',n)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(frozen,MANIFEST['frozen_inputs'].items()):pass
    O.mkdir()
    for n,d in MANIFEST['originals'].items():
        assert sha(ARTIFACTS/n)==d;dst=O/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((ARTIFACTS/n).read_bytes())
    evaluate(B/('conker/'+SOURCE),'before-v2',True)
    selected=O/'operand-v5-byte-addresses.c';selected.write_text(SOURCE_TEXT);assert sha(selected)==MANIFEST['selected_source_SHA256']
    evaluate(selected,'operand-v5-byte-addresses',True)
