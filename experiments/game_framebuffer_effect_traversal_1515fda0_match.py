"""Compile the closed generated owner using actual pre/postprocessing and profile."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_framebuffer_effect_traversal_1515fda0_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_FRAME_EFFECT_1515FDA0_OUT',str(ARTIFACTS/'public-replay'))).resolve()
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1515FDA0';SOURCE='src/game/generated_18D250.c';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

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
    d,refs=payload(frozen,FN);symbols={n:0x15047d60 if n=='sinf'else 0x10022ec0 if n=='memcpy'else int(n.removesuffix('_game').rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};words=bound_blob(d,refs,symbols);truth=struct.unpack('>117I',(O/'original-target.bin').read_bytes())
    text,functions,relocs=parse_object(frozen)
    frames=[-(w&65535)+65536 for w in words if w>>16==0x27bd and w&0x8000]
    q=dict(words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],functions={n:v['size']//4 for n,v in functions.items()},pools=repr(normalized_pools(frozen)),source_SHA256=sha(source),raw_SHA256=sha(frozen),source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(frozen)],text=True));print(json.dumps({k:v for k,v in q.items()if k not in('differences','functions','pools')}),flush=True);return frozen

SOURCE_TEXT='#include <ultra64.h>\nvoid func_15169260(void *, s32, s32, u8);\nextern u8 D_800A6670[];\nextern s32 D_800BE9E4;\nextern s32 (*D_8008B0D0[])();\nvoid func_1516972C(u8 *arg0);\n\ntypedef struct { s32 val; } OneWord18D250;\n\n/* Recovered effect setup and remaining placeholders from asm/18D250.s. */\n\nextern void (*D_8008B0E4[])(u8 *, s32, u8);\nvoid *func_15167A68(s32, s32, s32, s32, u8, u8);\n\ntypedef struct FrameEffectNode1515FDA0 FrameEffectNode1515FDA0;\nstruct FrameEffectNode1515FDA0 {\n    u8 retained00[8];\n    FrameEffectNode1515FDA0 *next;\n    u8 retained0C[2];\n    u8 flags;\n    u8 retained0F;\n    s8 callbackIndex;\n};\ntypedef struct {\n    FrameEffectNode1515FDA0 *head;\n    u8 retained04[0x19C];\n} FrameEffectList1515FDA0;\nextern FrameEffectList1515FDA0 D_800DCF20[];\nextern s8 D_800DD190;\nextern void *D_800DD198[];\nextern u8 D_800C35EA;\nextern void (*D_8008B0D8[])(FrameEffectNode1515FDA0 *, void *);\ns32 func_15181CC8(s32);\ns32 func_1517EF00(s32);\n\n/* Run both framebuffer effect lists through their shared traversal cursors.\n * The byte callback index uses -1 as its sole sentinel. Incrementing and\n * narrowing it makes that sentinel zero without narrowing the table index. */\nvoid func_1515FDA0(void *framebuffer) {\n    u8 group;\n    FrameEffectNode1515FDA0 *node;\n    s32 run;\n    void **cursor;\n\n    for (group = 0; group < 2; group++) {\n        node = D_800DCF20[group].head;\n        D_800DD190++;\n        if (node != NULL) {\n            cursor = &D_800DD198[D_800DD190];\n            do {\n                *cursor = node->next;\n                if ((node->flags & 4) != 0) {\n                    /* Bit 2 is set here: toggle it off and defer this node. */\n                    node->flags ^= 4;\n                    cursor = &D_800DD198[D_800DD190];\n                } else if ((u8)(node->callbackIndex + 1) != 0) {\n                    run = 1;\n                    if ((node->flags & 2) != 0 && D_800C35EA == 1) {\n                        run = 0;\n                    }\n                    if ((node->flags & 8) != 0) {\n                        if (func_15181CC8(0) == 0 || func_1517EF00(0) != 0) {\n                            run = 0;\n                        }\n                    }\n                    if (run != 0) {\n                        D_8008B0D8[node->callbackIndex](node, framebuffer);\n                    }\n                    cursor = &D_800DD198[D_800DD190];\n                }\n                node = *cursor;\n            } while (node != NULL);\n        }\n        D_800DD190--;\n    }\n}\n\nvoid *func_1515FF74(void *source, s32 offset, u8 selector, s32 category) {\n    u8 *record = func_15167A68(0x34, category, offset + 0x18, 1, selector, 1);\n\n    if (record == NULL) {\n        return NULL;\n    }\n\n    memcpy(record + 0xE, source, 8);\n    return record;\n}\n\nvoid func_1515FFEC(u8 *arg0) {\n    s32 remove = 0;\n    s8 callbackIndex;\n\n    if ((arg0[0xE] & 1) != 0) {\n        *(s16 *)(arg0 + 0x12) -= D_800BE9E4;\n        if (*(s16 *)(arg0 + 0x12) < 0) {\n            remove = 1;\n        }\n    }\n    if (remove == 0) {\n        callbackIndex = *(s8 *)(arg0 + 0xF);\n        if ((callbackIndex != -1) && (D_8008B0D0[callbackIndex](arg0) == 0)) {\n            remove = 1;\n        }\n    }\n    if (remove != 0) {\n        func_1516972C(arg0);\n    }\n}\n\nvoid func_15160090(u8 *arg0, s32 arg1, u8 arg2) {\n    void (*callback)(u8 *, s32, u8) = D_8008B0E4[arg0[0x14]];\n\n    if (callback != NULL) {\n        callback(arg0, arg1, arg2);\n    }\n}\n\ntypedef struct {\n    f32 positionS, positionT;\n    f32 sizeS, sizeT;\n    s32 pixelation;\n} ColourFrameBufferSettings151600D8;\n\ntypedef struct {\n    u8 retained00[0xE];\n    u8 flags;\n    s8 callbackIndex;\n    u8 retained10[2];\n    s16 remainingTicks;\n    u8 retained14[4];\n    ColourFrameBufferSettings151600D8 settings;\n} ColourFrameBufferOwner151600D8;\n\ns32 func_151422DC(s32, s32, s32, s32, s32, s32, s32);\nextern u8 D_800A6540[], D_800A6548[], D_800A657C[], D_800A6584[];\nextern u8 D_800A65B8[], D_800A65C0[], D_800A65F4[], D_800A65FC[];\nextern u8 D_800A6630[], D_800A663C[];\nextern f32 D_800A6674, D_800A6678, D_800A667C, D_800A6680;\n\n/* Read the retail colour-framebuffer position, size and pixelation settings. */\ns32 func_151600D8(u8 *owner) {\n    s32 index = 0;\n    ColourFrameBufferSettings151600D8 *settings = &((ColourFrameBufferOwner151600D8 *)owner)->settings;\n\n    settings->positionS =\n        (f32)func_151422DC(index++, (s32)D_800A6540, -2000, 2000, 0,\n                         (s32)D_800A6548, 452) * D_800A6674;\n    settings->positionT =\n        (f32)func_151422DC(index++, (s32)D_800A657C, -2000, 2000, 0,\n                         (s32)D_800A6584, 457) * D_800A6678;\n    settings->sizeS =\n        (f32)func_151422DC(index++, (s32)D_800A65B8, 0, 2000, 500,\n                         (s32)D_800A65C0, 462) * D_800A667C;\n    settings->sizeT =\n        (f32)func_151422DC(index++, (s32)D_800A65F4, 0, 2000, 500,\n                         (s32)D_800A65FC, 467) * D_800A6680;\n    settings->pixelation =\n        func_151422DC(index++, (s32)D_800A6630, 0, 65536, 65536,\n                     (s32)D_800A663C, 473);\n    return 1;\n}\n\n\nvoid func_15160274(s32 arg0, u8 arg1) {\n    OneWord18D250 tmp;\n\n    tmp = *(OneWord18D250 *) D_800A6670;\n    func_15169260(&tmp, 1, arg0, arg1);\n}\n'

def prepare_run():
    from concurrent.futures import ThreadPoolExecutor
    assert not O.exists()and O.parent==ARTIFACTS.resolve(),('Need a fresh owned replay child',str(O))
    def tool(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools drift',name)
    def live(item):name,allowed=item;assert sha(R/name)in allowed,('Live drift',name)
    def frozen(item):name,digest=item;assert sha(B/name)==digest,('Frozen drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(frozen,MANIFEST['frozen_inputs'].items()):pass
    O.mkdir()
    for name,digest in MANIFEST['originals'].items():
        assert sha(ARTIFACTS/name)==digest;(O/name).write_bytes((ARTIFACTS/name).read_bytes())
    before=compile_actual(B/('conker/'+SOURCE),'before-public',False);(O/'before-owner.o').write_bytes(before.read_bytes())
    source=O/'selected-source-v23.c';source.write_text(SOURCE_TEXT);assert sha(source)==MANIFEST['selected_source_SHA256']
    evaluate(source,'selected-v23')
