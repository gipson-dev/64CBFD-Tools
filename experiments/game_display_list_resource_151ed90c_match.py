"""Display-list resource constructor and repeatable five-stage owner qualification.

Replay requires a pinned local frozen baseline and licensed retail input. It
writes only a fresh owned child; no helper or neighbor receives matching credit.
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
MANIFEST=json.loads(Path(__file__).with_name('game_display_list_resource_151ed90c_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_DISPLAY_LIST_RESOURCE_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151ED90C';SRC='conker/src/game/generated_215960.c';ENTRY=0x151ed90c
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
OLD_TYPE='typedef struct {\n    s32 pad0;\n    s32 entries[4];\n    u8 count;\n    u8 pad15[0xF];\n    u8 *resource;\n} ResourceOwner215960;'
NEW_TYPE='typedef struct {\n    u8 *sourceLists;\n    u32 *entries[4];\n    u8 count;\n    u8 active;\n    u8 pad16[6];\n    u8 *source;\n    u8 *transform;\n    u8 *resource;\n    f32 matrices[2][4][4];\n} ResourceOwner215960;'
DECLS='void *allocate_memory(s32, s32, s32, s32);\nvoid func_10004074(void *);\ns32 func_1503F62C(s32, s32, u8 **, u8 *, u8 **, u8 **, u8 **);\ns32 func_1503F5B8(u8 *, s32, s32, f32, f32, s32);\n\n'
BODY="/* Copy a loaded resource's display lists into privately patched buffers. */\nResourceOwner215960 *func_151ED90C(s32 kind, s32 selector, s32 mode, f32 scale) {\n    ResourceOwner215960 *owner;\n    u32 *source;\n    u32 *destination;\n    s32 index;\n    s32 bytes;\n    u32 command;\n    u8 opcode;\n\n    owner = allocate_memory(0xA8, 1, 0, 1);\n    if (owner == NULL) return NULL;\n    owner->active = 1;\n    if (func_1503F62C(kind, selector, &owner->sourceLists, &owner->count,\n            &owner->source, &owner->transform, &owner->resource) != 0) {\n        func_10004074(owner);\n        return NULL;\n    }\n    guMtxIdentF(owner->matrices[0]);\n    guMtxIdentF(owner->matrices[1]);\n    *(void **)(owner->resource + 0x3E0) = owner->matrices[0];\n    *(void **)(owner->resource + 0x3E4) = owner->matrices[1];\n    func_1503F5B8(owner->resource, 1, mode, scale, 0.0f, 0);\n\n    /* Allocate every destination before copying any list. The count stays live. */\n    for (index = 0; index < owner->count; index++) {\n        source = ((u32 **)owner->sourceLists)[index];\n        bytes = 0;\n        do {\n            opcode = *source >> 24;\n            source += 2;\n            bytes = (s32)((u32)bytes + 8u);\n        } while (opcode != 0xDF);\n        owner->entries[index] = allocate_memory(bytes, 1, 1, 1);\n        if (owner->entries[index] == NULL) {\n            for (bytes = 0; bytes < index; bytes++) {\n                func_10004074(owner->entries[bytes]);\n            }\n            func_10004074(owner);\n            return NULL;\n        }\n    }\n\n    for (index = 0; index < owner->count; index++) {\n        source = ((u32 **)owner->sourceLists)[index];\n        destination = owner->entries[index];\n        do {\n            command = source[0];\n            destination[0] = command;\n            destination[1] = source[1];\n            opcode = command >> 24;\n            if (opcode == 0xEF) {\n                destination[0] = command & 0xFFFEFFFF;\n                destination[1] = 0x005041C8;\n            }\n            if (opcode == 0xFC) destination[0] = 0;\n            source += 2;\n            destination += 2;\n        } while (opcode != 0xDF);\n    }\n    return owner;\n}"
def function_span(source,name):
    def view(m):return 'void*'+' '*(len(m[0])-5)
    text=re.sub(r'^(?:Gfx|ResourceOwner215960) \*(?='+re.escape(name)+r'\s*\()',view,source,flags=re.M);assert len(text)==len(source);return scalar_function_span(text,name)

def recover(body=BODY):
    text=(B/SRC).read_text();assert text.count(OLD_TYPE)==1;text=text.replace(OLD_TYPE,NEW_TYPE);a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}';return text[:a]+DECLS+body+text[b:]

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
    src=O/(label+'-source.c');assert not src.exists();src.write_text(recover(body));obj=compile_actual(src,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>147I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=147,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(src),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0)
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
    O.mkdir();master=(B/'conker/asm/215960.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x21adbc:0x21b008];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes());screen(BODY,'selected')
    from tools.tests import game_display_list_resource_151ed90c_normalize as normalize
    from tools.tests import game_display_list_resource_151ed90c_proof as proof
    from tools.tests import game_display_list_resource_151ed90c_objects as objects
    objects.assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN),'original-qualified')
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
