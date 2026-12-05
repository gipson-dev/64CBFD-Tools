"""Timed HUD source and repeatable GLOBAL_ASM owner qualification.

Requires the local licensed ROM and the immutable task baseline. No input is
downloaded or regenerated, and replay output must be a fresh owned child.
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
MANIFEST=json.loads(Path(__file__).with_name('game_timed_hud_151ec1f0_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_TIMED_HUD_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151EC1F0';SRC='conker/src/game/generated_215960.c';ENTRY=0x151ec1f0
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
p=sys.modules[__name__]
DECLS='extern u8 D_800917F8[], D_80091804[], D_80091810[];\nextern s32 D_800E0A74;\nextern u8 D_800E0B96, D_800E0B97;\nGfx *func_151ED430(Gfx *, u8 *, s32, s32, s32, s32, f32, s32);\nu8 *func_15096934(u8 *);\n\n'
BODY='/* Draw the timed HUD panels and update the following fade after submission. */\nGfx *func_151EC1F0(Gfx *commands) {\n    s32 alpha;\n    s32 timer;\n\n    if (D_800BE9F0 == 0x21) {\n        return commands;\n    }\n    gSPDisplayList(commands++, &D_80090028);\n    timer = D_800E0A90;\n    if (timer >= 301) {\n        alpha = (s32)((428u - (u32)timer) << 1);\n        if (alpha < 0) alpha = 0;\n    } else {\n        alpha = (s32)((u32)timer << 3);\n        if (alpha >= 256) alpha = 255;\n    }\n    if (alpha != 0) {\n        gDPSetEnvColor(commands++, 255, 255, 255, alpha);\n        commands = func_151ED430(commands, D_800917F8, 146, 99, 5, 6, 1.0f, 0);\n    }\n    gDPSetEnvColor(commands++, 255, 255, 255, 255);\n    commands = func_151ED430(commands, D_80091804, 146, 203, 5, 2, 1.0f, 0);\n    gDPSetCombine(commands++, 0xFFD3FF, 0xFFA6FF7F);\n    gDPSetEnvColor(commands++, 32, 255, 32, D_800E0B97);\n    commands = func_151ED430(commands, D_80091810, 146, 203, 5, 2, 1.0f, 0);\n    commands = (Gfx *)func_15096934((u8 *)commands);\n    alpha = (s32)(490u - (u32)D_800E0A74);\n    if (alpha < 0) {\n        alpha = 0;\n    } else {\n        alpha = (s32)((u32)alpha << 4);\n        if (alpha >= 256) alpha = 255;\n    }\n    D_800E0B96 = 255u - (u32)alpha;\n    return commands;\n}'
def function_span(source,name):
    # Reuse the shared balanced C lexer with an equal-length pointer spelling.
    # This is a parsing view only; source bytes and offsets stay unchanged.
    view=re.sub(r'^Gfx \*(?='+re.escape(name)+r'\s*\()', 'void*', source,flags=re.M)
    assert len(view)==len(source)
    return scalar_function_span(view,name)

def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}'
    return text[:a]+DECLS+body+text[b:]

def compile_actual(source,label,extra=()):
    assert not extra;where=p.O/(label+'-make');target=where/'src/game/generated_215960.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(p.B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(p.C).as_posix(),target.relative_to(p.C).as_posix()],cwd=p.C,capture_output=True,text=True);(p.O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(commands)==5 and commands[0][0]=='python3'and commands[1][0]=='../ido/ido5.3_recomp/cc'and '--post-process'in commands[2]
    assert commands[0][-2]=='>'and all(flag in commands[1]for flag in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in commands[1])
    prefix=[[source.relative_to(p.C).as_posix()if a=='src/game/generated_215960.c'else a for a in row]for row in commands[:3]];logs=[]
    with(p.C/prefix[0][-1]).open('wb')as dst:q=subprocess.run(prefix[0][:-2],cwd=p.C,stdout=dst,stderr=subprocess.PIPE)
    logs.append(q.stderr.decode());assert q.returncode==0,logs[-1]
    for args in prefix[1:]:
        q=subprocess.run(args,cwd=p.C,capture_output=True,text=True);logs.append(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,(q.returncode,logs[-1][-2400:])
    diagnostics=''.join(logs);(p.O/(label+'-diagnostics.txt')).write_text(diagnostics);normalized=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',diagnostics);(p.O/(label+'-normalized-diagnostics.txt')).write_text(normalized);(p.O/(label+'-commands.json')).write_text(json.dumps([*prefix,*commands[3:]],indent=2)+'\n')
    return Path(str(target)+'.compact')

def screen(body,label):
    src=O/(label+'-source.c');assert not src.exists();src.write_text(recover(body));obj=compile_actual(src,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>126I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]))
    row=dict(function=FN,label=label,raw_words=len(words),retail_words=126,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(src),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0)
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
    O.mkdir();master=(B/'conker/asm/215960.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(master[a:b]+'\n')
    rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x2196a0:0x219898];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes());screen(BODY,'selected')
    from tools.tests import game_timed_hud_151ec1f0_normalize as normalize
    from tools.tests import game_timed_hud_151ec1f0_proof as proof
    from tools.tests import game_timed_hud_151ec1f0_objects as objects
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
