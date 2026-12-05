"""Menu resource renderer and repeatable five-stage owner qualification.

Replay needs the pinned local baseline and licensed ROM, writes a fresh owned
child and does not credit unchanged callees or neighbors. Fixed KSEG0 address
components remain pinned; the other ten symbols are independently rebased.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,os,re,shlex,struct,subprocess,sys
from tools.experiments.game_remaining_donor_candidates import function_span as scalar_function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
from tools.experiments.game_actor_state_tick_integration import symbol_rows
TOOLROOT=Path(__file__).resolve().parents[1]
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',TOOLROOT.parent)).resolve();C=R/'conker'
MANIFEST=json.loads(Path(__file__).with_name('game_menu_resource_render_151edbdc_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_MENU_RESOURCE_RENDER_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151EDBDC';SRC='conker/src/game/generated_215960.c';ENTRY=0x151edbdc
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
DECLS='void func_1503F4B0(u8 *);\ns32 func_150ADA20(void);\nextern Mtx D_80089470;\nextern Mtx D_800E0C38;\nextern Gfx D_80090110[];\nextern Gfx D_80090128[];\nextern s16 D_800E0C30;\n/* Each matrix-field store observes the live page byte again. */\n#define ResourcePage151EDBDC (*(volatile u8 *)&D_800BE9C0)\n\n'
GLOBAL_DECLS='u32 func_1510D0EC(s32, s32 *, s32, s32);\n'
BODY='Gfx *func_151EDBDC(Gfx *commands, ResourceOwner215960 *owner, f32 x, f32 y, f32 scale) {\n    /* Linker aliases encode the two fixed numeric texture IDs. */\n    extern u8 D_507;\n    extern u8 D_508;\n    s32 index;\n    Gfx *original;\n    u32 texture;\n    s32 countdown;\n\n    original = commands;\n    if (D_8008FE1C != 1.0f) {\n        x *= D_8008FE1C;\n        y *= D_8008FE20;\n        scale *= D_8008FE1C;\n    }\n    guMtxIdentF(owner->matrices[ResourcePage151EDBDC]);\n    owner->matrices[ResourcePage151EDBDC][3][0] = x;\n    owner->matrices[ResourcePage151EDBDC][3][1] = y;\n    owner->matrices[ResourcePage151EDBDC][3][2] = -100.0f;\n    owner->matrices[ResourcePage151EDBDC][0][0] = scale;\n    owner->matrices[ResourcePage151EDBDC][1][1] = scale;\n    owner->matrices[ResourcePage151EDBDC][2][2] = scale;\n    func_1503F4B0(owner->resource);\n\n    gSPMatrix(commands++, &D_80089470, G_MTX_MODELVIEW | G_MTX_LOAD | G_MTX_NOPUSH);\n    gSPMatrix(commands++, &D_800E0C38, G_MTX_PROJECTION | G_MTX_LOAD | G_MTX_NOPUSH);\n    gSPDisplayList(commands++, D_80090110);\n    gDPSetCombineLERP(commands++, TEXEL0, 0, ENVIRONMENT, 0, 0, 0, 0, ENVIRONMENT,\n        TEXEL0, 0, ENVIRONMENT, 0, 0, 0, 0, ENVIRONMENT);\n    gSPClearGeometryMode(commands++, 0xFFFFFFFF);\n    gSPSetGeometryMode(commands++, G_SHADE | G_SHADING_SMOOTH | G_CULL_BACK);\n    gDPSetPrimColor(commands++, 0, 0, 255, 255, 255, 255);\n    gDPSetEnvColor(commands++, 255, 255, 255, D_800E0C30);\n    gDPSetFogColor(commands++, 0, 0, 0, 255);\n    gSPSegment(commands++, 3, ((u8 **)(owner->resource + 0x3E8))[ResourcePage151EDBDC]);\n    gSPSegment(commands++, 1, owner->source);\n\n    if (owner == (ResourceOwner215960 *)D_80090058) {\n        countdown = (owner->textureCountdown = owner->textureCountdown - 1);\n        if (countdown == 0) {\n            countdown = (func_150ADA20() & 0x7F) + 15;\n            countdown = (owner->textureCountdown = countdown);\n        }\n        texture = func_1510D0EC(countdown < 7 ? (s32)(u32)&D_507 : (s32)(u32)&D_508, NULL, 3, 0);\n        /* Failure rolls the cursor back; the matrix/packet writes already happened. */\n        if (texture == 0x80000000) return original;\n        gSPSegment(commands++, 6, texture);\n        gSPSegment(commands++, 7, texture);\n    }\n\n    for (index = 0; index < owner->count; index++) {\n        gSPDisplayList(commands++, owner->entries[index]);\n    }\n    gSPDisplayList(commands++, D_80090128);\n    return commands;\n}'
def function_span(source,name):
    def view(m):return 'void*'+' '*(len(m[0])-5)
    text=re.sub(r'^(?:Gfx|ResourceOwner215960) \*(?='+re.escape(name)+r'\s*\()',view,source,flags=re.M);assert len(text)==len(source);return scalar_function_span(text,name)

def recover(body=BODY):
    text=(B/SRC).read_text();marker='#include "variables.h"\n';assert text.count(marker)==1;text=text.replace(marker,marker+GLOBAL_DECLS)
    assert text.count('func_1510D0EC(&D_D14,')==2 and text.count('func_1510D0EC(&D_D16 + 1,')==1
    text=text.replace('func_1510D0EC(&D_D14,','func_1510D0EC((s32)(u32)&D_D14,').replace('func_1510D0EC(&D_D16 + 1,','func_1510D0EC((s32)(u32)(&D_D16 + 1),')
    assert text.count('func_1510D0EC(resource,')==3
    text=text.replace('func_1510D0EC(resource,','func_1510D0EC((s32)(u32)resource,')
    a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}';text=text[:a]+DECLS+body+text[b:]
    assert text.count('    u8 active;')==1
    return text.replace('    u8 active;','    u8 textureCountdown;').replace('owner->active','owner->textureCountdown')

def compile_actual(source,label,extra=()):
    assert not extra;where=O/(label+'-make');target=where/'src/game/generated_215960.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(commands)==5 and commands[0][0]=='python3'and commands[1][0]=='../ido/ido5.3_recomp/cc'and '--post-process'in commands[2]
    assert commands[0][-2]=='>'and all(flag in commands[1]for flag in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in commands[1]);prefix=[[source.relative_to(C).as_posix()if a=='src/game/generated_215960.c'else a for a in row]for row in commands[:3]];logs=[]
    with(C/prefix[0][-1]).open('wb')as dst:q=subprocess.run(prefix[0][:-2],cwd=C,stdout=dst,stderr=subprocess.PIPE)
    logs.append(q.stderr.decode());assert q.returncode==0,logs[-1]
    for args in prefix[1:]:
        q=subprocess.run(args,cwd=C,capture_output=True,text=True);logs.append(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,(q.returncode,logs[-1][-2400:])
    diagnostics=''.join(logs);(O/(label+'-diagnostics.txt')).write_text(diagnostics);normalized=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',diagnostics);(O/(label+'-normalized-diagnostics.txt')).write_text(normalized);(O/(label+'-commands.json')).write_text(json.dumps([*prefix,*commands[3:]],indent=2)+'\n');return Path(str(target)+'.compact')

def screen(body,label):
    src=O/(label+'-source.c');assert not src.exists();src.write_text(recover(body));obj=compile_actual(src,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>220I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=220,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(src),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Output must be a new owned task child',str(O))
    def live(item):
        name,allowed=item;assert sha(R/name)in allowed,('Live input drift',name)
    def tool(item):
        name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools input drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for name,digest in MANIFEST['required_frozen_inputs'].items():assert sha(B/name)==digest,('Frozen input drift',name)
    O.mkdir();master=(B/'conker/asm/215960.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x21b08c:0x21b3fc];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes());screen(BODY,'selected')
    from tools.tests import game_menu_resource_render_151edbdc_normalize as normalize
    from tools.tests import game_menu_resource_render_151edbdc_proof as proof
    from tools.tests import game_menu_resource_render_151edbdc_objects as objects
    objects.assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-qualified')
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
