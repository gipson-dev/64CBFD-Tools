"""Menu resource initializer and repeatable five-stage owner qualification.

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
MANIFEST=json.loads(Path(__file__).with_name('game_menu_resource_init_151edf4c_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_MENU_RESOURCE_INIT_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151EDF4C';SRC='conker/src/game/generated_215960.c';ENTRY=0x151edf4c
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
# The installed-source verifier supplies its own ELF. Historical replays use the pinned one.
SYMBOL_ELF = Path(os.environ.get('CBFD_MENU_RESOURCE_SYMBOL_ELF', B/'conker/build/conker.us.elf'))
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows(SYMBOL_ELF.read_bytes())if name}
DECLS='typedef struct {\n    u32 *commands;\n    u32 *allocation;\n    s32 textures;\n} MenuResource151EDF4C;\nextern MenuResource151EDF4C *D_80090138;\nextern u8 *D_800E0C7C;\nextern u8 D_800E0C80;\nextern u8 D_800E0C81;\nextern u8 D_800E0C82;\nextern u8 D_800E0C83;\nextern u8 D_800E0C84;\nvoid *func_1502B6BC(s32 *, s32, s32 *, s32, ...);\ns32 func_1510CE60(void *, s32, s32, s32, s32 *);\n\n'
BODY='void func_151EDF4C(void) {\n    u32 *resource;\n    volatile u32 *command;\n    u8 *vertices;\n    u32 word;\n    u8 opcode;\n    u32 otherMode;\n    u32 vertexFlag;\n    s32 resourceId;\n\n    D_80090138 = NULL;\n    D_800E0C7C = allocate_memory(0x1A8, 1, 0, 0);\n    if (D_800E0C7C != NULL) {\n        D_80090138 = (MenuResource151EDF4C *)(D_800E0C7C + 0x40);\n        vertexFlag = 0x00100000;\n        for (resourceId = 0x1C5; resourceId < 0x1E3; resourceId++) {\n            resource = func_1502B6BC(NULL, 1, NULL, 2, 9, resourceId);\n            D_80090138[resourceId - 0x1C5].allocation = resource;\n            D_80090138[resourceId - 0x1C5].commands = (u32 *)resource[0];\n            func_1510CE60(D_80090138[resourceId - 0x1C5].commands,\n                0, 1, 0x3E,\n                &D_80090138[resourceId - 0x1C5].textures);\n            otherMode = 0x0F0A4000;\n            command = D_80090138[resourceId - 0x1C5].commands;\n            do {\n                opcode = *command >> 24;\n                if (opcode == 1) {\n                    command[1] += (u32)resource;\n                    /* Retail reads the relocated word back before vertex writes. */\n                    vertices = (u8 *)(command[1] | 0x80000000);\n                    vertices[12] = 0;\n                    vertices[13] = 0;\n                    vertices[14] = 0;\n                    vertices[15] = 0xFF;\n                    vertices += 0x10;\n                    vertices[12] = 0;\n                    vertices[13] = 0;\n                    vertices[14] = 0;\n                    vertices[15] = 0xFF;\n                }\n                if (opcode == 0xFC) {\n                    command[0] = 0xFC127E05;\n                    command[1] = 0xFFFFF3F8;\n                }\n                if (opcode == 0xEF) {\n                    word = command[0];\n                    command[1] = otherMode;\n                    command[0] = word | vertexFlag;\n                }\n                command += 2;\n            } while (opcode != 0xDF);\n        }\n        D_800E0C80 = 0;\n        D_800E0C81 = 0;\n        D_800E0C82 = 0;\n        D_800E0C83 = 0;\n        D_800E0C7C[0] = 0;\n        D_800E0C7C[0x20] = 0;\n        D_800E0C84 = 0;\n    }\n}'
def function_span(source,name):
    def view(m):return 'void*'+' '*(len(m[0])-5)
    text=re.sub(r'^(?:Gfx|ResourceOwner215960) \*(?='+re.escape(name)+r'\s*\()',view,source,flags=re.M);assert len(text)==len(source);return scalar_function_span(text,name)

def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}';return text[:a]+DECLS+body+text[b:]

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
    src=O/(label+'-source.c');assert not src.exists();src.write_text(recover(body));obj=compile_actual(src,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>142I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=142,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(src),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0)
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
    O.mkdir();master=(B/'conker/asm/215960.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x21b3fc:0x21b634];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes());screen(BODY,'selected')
    from tools.tests import game_menu_resource_init_151edf4c_normalize as normalize
    from tools.tests import game_menu_resource_init_151edf4c_proof as proof
    from tools.tests import game_menu_resource_init_151edf4c_objects as objects
    objects.assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-qualified')
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
