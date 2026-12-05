"""Selected-record HUD source and repeatable five-stage owner qualification.

Replay requires the pinned local frozen baseline and licensed ROM, and writes
only a fresh task child. Typed service placeholders receive no match credit.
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
MANIFEST=json.loads(Path(__file__).with_name('game_record_hud_151ec3e8_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_RECORD_HUD_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151EC3E8';SRC='conker/src/game/generated_215960.c';ENTRY=0x151ec3e8
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
DECLS='typedef struct {\n    f32 phase;\n    u8 pad04[4];\n    f32 progress;\n    u8 pad0C[0x20];\n    s8 style;\n    u8 pad2D[0x11];\n    s8 state;\n} HudPanelState151EC3E8;\n\ntypedef struct {\n    u32 resource;\n    u8 remaining[8];\n} HudPanelImage151EC3E8;\n\nextern u8 D_800900D4, D_800E0A95;\nextern s8 D_8008FEF8;\nextern u32 D_800900BC[];\nextern HudPanelImage151EC3E8 D_80090060;\nGfx *func_151EC648(Gfx *);\nGfx *func_151EE184(Gfx *);\nGfx *func_151EEBE8(Gfx *, s32);\n\n'
BODY="/* Render the selected record's HUD and append its active menu indicator. */\nGfx *func_151EC3E8(Gfx *commands) {\n    HudPanelState151EC3E8 *record;\n    s32 alpha;\n    s32 style;\n    u8 *selection;\n\n    if (D_800C35EA == 1) {\n        D_800900D4 = 0;\n        return commands;\n    }\n    alpha = (s32)((u32)D_800900D4 + ((u32)D_800BE9E4 << 2));\n    if (alpha >= 256) alpha = 255;\n    D_800900D4 = alpha;\n    gSPDisplayList(commands++, &D_80090028);\n    record = (HudPanelState151EC3E8 *)D_8008FDD4;\n    if (record->state == 1) {\n        return func_151EC648(commands);\n    }\n    if (record->state == 0) {\n        style = record->style;\n        if (style == 1 && D_8008FEF8 != 0) {\n            commands = func_151EE184(commands);\n        } else {\n            alpha = (s32)((record->phase - 0.5f) * 512.0f);\n            if (alpha < 0) alpha = (s32)(0u - (u32)alpha);\n            if (alpha >= 256) alpha = 255;\n            if (D_800900D4 < alpha) alpha = D_800900D4;\n            if (style == 1) {\n                alpha = (s32)((u32)D_800E0A95 * (u32)alpha) >> 8;\n                if (alpha >= 254) alpha = 255;\n            }\n            gDPSetEnvColor(commands++, 255, 255, 255, alpha);\n            gDPSetOtherMode(commands++, 0x00002C3F, 0x00504244);\n            D_80090060.resource = D_800900BC[((HudPanelState151EC3E8 *)D_8008FDD4)->style];\n            commands = func_151ED430(commands, (u8 *)&D_80090060, 148, 30, 3, 1, 1.0f, 0);\n        }\n        /* A renderer may replace the selected record; reload it afterward. */\n        record = (HudPanelState151EC3E8 *)D_8008FDD4;\n        if (record->progress >= 0.5f) {\n            style = record->style;\n            if (style >= 3) {\n                /* Three 16-byte selection slots have status at +8 and icon at +12. */\n                selection = (u8 *)&D_800BE3F8 + ((style - 3) * 16);\n                if (*(s32 *)(selection + 8) != -1) {\n                    commands = func_151EEBE8(commands, selection[12]);\n                }\n            }\n        }\n    }\n    return commands;\n}"
def function_span(source,name):
    view=re.sub(r'^Gfx \*(?='+re.escape(name)+r'\s*\()', 'void*', source,flags=re.M);assert len(view)==len(source);return scalar_function_span(view,name)

def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}';text=text[:a]+DECLS+body+text[b:]
    for name,args in(('func_151EE184','Gfx *commands'),('func_151EEBE8','Gfx *commands, s32 icon')):
        old='s32 '+name+'() {';assert text.count(old)==1;text=text.replace(old,'Gfx *'+name+'('+args+') {')
    return text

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
    src=O/(label+'-source.c');assert not src.exists();src.write_text(recover(body));obj=compile_actual(src,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>152I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=152,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(src),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0)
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
    O.mkdir();master=(B/'conker/asm/215960.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x219898:0x219af8];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes());screen(BODY,'selected')
    from tools.tests import game_record_hud_151ec3e8_normalize as normalize
    from tools.tests import game_record_hud_151ec3e8_proof as proof
    from tools.tests import game_record_hud_151ec3e8_objects as objects
    objects.assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-qualified')
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
