"""Compile the closed generated owner using actual pre/postprocessing and profile."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_entity_point_scan_150a64c8_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_POINT_SCAN_150A64C8_OUT',str(ARTIFACTS/'public-replay'))).resolve()
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_150A64C8';SOURCE='src/game/generated_D3040.c';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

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

def evaluate(source,label,has_asm=True):
    raw=compile_actual(source,label,has_asm);frozen=O/(label+'-owner.o');assert not frozen.exists();frozen.write_bytes(raw.read_bytes())
    if not has_asm:return frozen
    d,refs=payload(frozen,FN);symbols={n:0x15047d60 if n=='sinf'else 0x10022ec0 if n=='memcpy'else int(n.removesuffix('_game').rsplit('_',1)[1],16)for rows in refs.values()for _,n in rows};words=bound_blob(d,refs,symbols);truth=struct.unpack('>14I',(O/'original-target.bin').read_bytes())
    text,functions,relocs=parse_object(frozen)
    frames=[-(w&65535)+65536 for w in words if w>>16==0x27bd and w&0x8000]
    q=dict(words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],functions={n:v['size']//4 for n,v in functions.items()},pools=repr(normalized_pools(frozen)),source_SHA256=sha(source),raw_SHA256=sha(frozen),source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(frozen)],text=True));print(json.dumps({k:v for k,v in q.items()if k not in('differences','functions','pools')}),flush=True);return frozen

SOURCE_TEXT='#include <ultra64.h>\n\n/* Recovered visibility decoding and retained routines from asm/D3040.s. */\n\ns32 func_150A5B90() {\n    return 0;\n}\n\ns32 func_150A5C88() {\n    return 0;\n}\n\ntypedef struct {\n    f32 x, y, z;\n    s16 first, second, third;\n    u8 retained[2];\n} ClipVertex;\n\n/* ABI-only placeholder for the handwritten provider: matrix and limit are\n * pointer arguments, and the result is the output cursor. Body unrecovered. */\nClipVertex *func_150A5E44(s16 *indices, ClipVertex *out,\n                         f32 transform[4][4], ClipVertex *limit) {\n    return 0;\n}\n\ns32 func_150A5FA4() {\n    return 0;\n}\n\ns32 func_150A60C4() {\n    return 0;\n}\n\n/* Handwritten vertex transform/clip helper: T4 is the signed XYZ vertex;\n * F20..F31 hold the matrix, F16/F17 the projection scales, F18/F19 the\n * depth limits. Returns F13/F14/F15 and T3; updates the caller\'s S2 mask. */\n#pragma GLOBAL_ASM("asm/nonmatchings/generated_D3040/func_150A613C.s")\n\ns32 func_150A6210() {\n    return 0;\n}\n\n// Shared assembly epilogue entered by func_150A6210 with a non-linking jump.\n#pragma GLOBAL_ASM("asm/nonmatchings/generated_D3040/func_150A6354.s")\n\ns32 func_150A6360() {\n    return 0;\n}\n\n/* Shared return for the entity scans, including the empty-list path. */\n#pragma GLOBAL_ASM("asm/nonmatchings/generated_D3040/func_150A64B8.s")\n\ns32 func_150A6568(s32 x, s32 z, s32 *secondaryCount, s32 selector,\n                  s32 xEnd, s32 zEnd, s32 yMin, s32 yMax);\n\n/* Scan one X/Z point with a fixed lower bound and caller-supplied upper bound. */\ns32 func_150A64C8(s32 x, s32 z, s32 *secondaryCount, s32 yMax) {\n    return func_150A6568(x, z, secondaryCount, 0, x, z, -10000, yMax);\n}\n\ns32 func_150A6500(s32 arg0, s32 arg1, s32 *arg2, s32 arg3) {\n    return func_150A6568(arg0, arg1, arg2, arg3, arg0, arg1, -10000, 20000);\n}\n\n#pragma GLOBAL_ASM("asm/nonmatchings/generated_D3040/func_150A6538.s")\n\n/* Original register-save scan and its shared loop/cleanup entry. */\n#pragma GLOBAL_ASM("asm/nonmatchings/generated_D3040/func_150A6568.s")\n#pragma GLOBAL_ASM("asm/nonmatchings/generated_D3040/func_150A66FC.s")\n\n/* Per-category bitstream position: unsigned byte offset, signed bit count. */\ntypedef struct {\n    u16 byteOffset;\n    s16 remainingBits;\n} VisibilityBitCursor;\ntypedef struct VisibilityOutputNode {\n    s16 flags;\n    u8 unidentified02[2];\n    s16 alternateOffset;\n    u8 unidentified06[6];\n    s16 nextOffset;\n    u8 unidentified0E[2];\n} VisibilityOutputNode;\nextern u8 *D_800BE5D0;\nextern VisibilityBitCursor *D_800BE5D4;\nextern u8 *D_800BE5D8;\nextern s16 D_800DBE30[];\nextern VisibilityOutputNode *D_800DBE48;\n/* Decode one visibility plane across the signed-relative output-node chain. */\nvoid func_150A6760(s32 plane) {\n    u8 *stream;\n    VisibilityOutputNode *output;\n    u32 clearMask;\n    s32 bit, symbol;\n    u8 *tree, *cursor;\n    u32 current;\n    u32 remaining;\n    s32 offset, next, alternate;\n    VisibilityBitCursor *entry;\n\n    stream = D_800BE5D0;\n    if (stream == NULL) return;\n    clearMask = ~(1U << (plane & 31));\n    output = D_800DBE48;\n    bit = 0;\n    symbol = 0;\n    entry = D_800BE5D4 + D_800DBE30[plane];\n    offset = entry->byteOffset;\n    /* Preserve the R4300 decrement and shift behavior for every signed count. */\n    remaining = entry->remainingBits;\n    stream += offset;\n    current = *stream;\n    tree = D_800BE5D8;\n    if (output == NULL) return;\n\n/* Each decoded nonnegative leaf supplies the next eight output bits. */\nnext_node:\n    if (bit != 0) goto emit_bit;\n    cursor = tree;\ndecode_symbol:\n    symbol = *(s16 *)cursor;\n    if (symbol >= 0) goto emit_bit;\n    if (remaining-- == 0) {\n        stream++;\n        current = *stream;\n        remaining = 7;\n    }\n    offset = *(s16 *)(cursor + 2 + (((current >> (remaining & 31)) & 1) << 1));\n    cursor = tree + offset;\n    goto decode_symbol;\n\nemit_bit:\n    output->flags = (output->flags & clearMask) | ((((u32)symbol >> bit) & 1) << (plane & 31));\n    bit = (bit + 1) & 7;\n    /* Read both links and prefer the primary signed displacement. */\n    next = output->nextOffset;\n    alternate = output->alternateOffset;\n    if (next == 0) next = alternate;\n    if (next != 0) {\n        output = (VisibilityOutputNode *)((u8 *)output + next);\n        goto next_node;\n    }\n}\n\n/* The original loop export func_150A67D0 belongs to this complete decoder. */\n'

def prepare_run():
    from concurrent.futures import ThreadPoolExecutor
    assert not O.exists()and O.parent==ARTIFACTS.resolve(),('Need a new owned replay child',str(O))
    def tool(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools drift',name)
    def live(item):name,allowed=item;assert sha(R/name)in allowed,('Live drift',name)
    def frozen(item):name,digest=item;assert sha(B/name)==digest,('Frozen drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(frozen,MANIFEST['frozen_inputs'].items()):pass
        for name,digest in MANIFEST['Splat_provider_files'].items():
            assert sha(R/name)==sha(ARTIFACTS/'provider-fixtures-v14'/name)==digest,('Shared Splat provider drift',name)
    O.mkdir()
    for name,digest in MANIFEST['originals'].items():
        assert sha(ARTIFACTS/name)==digest;(O/name).write_bytes((ARTIFACTS/name).read_bytes())
    before=compile_actual(B/('conker/'+SOURCE),'before-public',True);(O/'before-owner.o').write_bytes(before.read_bytes())
    source=O/'base-candidate-v1.c';source.write_text(SOURCE_TEXT);assert sha(source)==MANIFEST['selected_source_SHA256']
    evaluate(source,'candidate-base-v3')
    from tools.tests import game_entity_point_scan_150a64c8_match_callers as callers,game_entity_point_scan_150a64c8_match_proof as proof,game_entity_point_scan_150a64c8_match_objects as objects
    callers.main();proof.main();objects.main()
    assert sha(O/'selected-v6-generated.o')==MANIFEST['padded_owner_SHA256']and sha(O/'selected-guards-v6.csv')==MANIFEST['guards_SHA256']
