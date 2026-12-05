"""Linked-emitter source, frozen-input qualification and scoped compiler entry."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import hashlib,json,os,re,shlex,struct,subprocess,sys
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
TOOLROOT=Path(__file__).resolve().parents[1]
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',TOOLROOT.parent)).resolve();C=R/'conker'
MANIFEST=json.loads(Path(__file__).with_name('game_linked_emitter_150faaec_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_LINKED_EMITTER_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_150FAAEC';SRC='conker/src/game/generated_126F60.c';ENTRY=0x150faaec
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={'D_80088B2C': 2148043564, 'D_80088B30': 2148043568, 'D_80088B34': 2148043572, 'D_800A1DB8': 2148146616, 'D_800A1DBC': 2148146620, 'D_800BE9A4': 2148264356, 'func_150ADA20': 353032736, 'func_150ADA68': 353032808, 'func_1514470C': 353650444, 'func_150F4570': 353322352}
DECLS='typedef struct {\n    void *first;\n    void *second;\n    f32 accumulator;\n} LinkedEmitterPayload150FAAEC;\n\ntypedef struct {\n    u8 count;\n    u8 reserved[3];\n    u16 *identifiers;\n    f32 *scales;\n} LinkedEmissionResources150FAAEC;\nextern LinkedEmissionResources150FAAEC D_80088B2C;\nextern f32 D_800A1DB8, D_800A1DBC, D_800BE9A4;\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\nvoid func_1514470C(void *, void *);\ns32 func_150F4570(f32 *, f32 *, u8, f32, f32, f32, u8, s32, u8, s32);\n\n'
BODY="void func_150FAAEC(struct260 *record) {\n    f32 variationUnit;\n    f32 firstPosition[3];\n    f32 secondPosition[3];\n    LinkedEmitterPayload150FAAEC *payload;\n    f32 duration;\n    f32 variation;\n    u8 selection;\n    u32 variants = 3;\n    u32 lifetime;\n\n    variation = func_150ADA68();\n    payload = (LinkedEmitterPayload150FAAEC *)((u8 *)record + 0x28);\n    payload->accumulator += (D_800A1DB8 + variation * D_800A1DBC) * D_800BE9A4;\n    if (payload->accumulator > 1.0f) {\n        variationUnit = 1;\n        do {\n            func_1514470C(payload->first, firstPosition);\n            func_1514470C(payload->second, secondPosition);\n            /* The draw can change the count: retain retail's post-call read. */\n            lifetime = (u32)func_150ADA20();\n            selection = lifetime % D_80088B2C.count;\n            duration = func_150ADA68() * 25.0f + 30.0f;\n            variation = func_150ADA68();\n            lifetime = (u32)func_150ADA20() % variants + 750;\n            func_150F4570(firstPosition, secondPosition, D_80088B2C.identifiers[selection],\n                duration, 1.0f / duration,\n                (variation * variationUnit + variationUnit) * D_80088B2C.scales[selection],\n                1, lifetime, ((u8 *)record)[0xC], ((u8 *)record)[1]);\n            payload->accumulator -= 1.0f;\n        } while (payload->accumulator > 1.0f);\n    }\n}"
def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}'
    return text[:a]+DECLS+body+text[b:]


def compile_actual(source,label,extra=(),owner='generated_126F60'):
    where=O/(label+'-make');target=where/('src/game/'+owner+'.c.o');assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(s) for s in q.stdout.replace('\\\n','').splitlines() if s and not s.startswith('rm ')]
    assert len(commands)==3 and commands[0][0].endswith('/cc')
    args=[source.relative_to(C).as_posix() if a=='src/game/'+owner+'.c' else a for a in commands[0]]
    assert all(x in args for x in ('-O2','-g3','-mips2','-o32')) and not any('-Wo,' in x for x in args)
    if '-O1' in extra:args.remove('-O2')
    args.extend(extra)
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr)
    assert q.returncode==0 and not q.stdout,q.stderr[-2200:]
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr)
    (O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    (O/(label+'-commands.json')).write_text(json.dumps([args,*commands[1:]],indent=2)+'\n')
    return C/args[args.index('-o')+1]


def screen(body,label,extra=()):
    path=O/(label+'-source.c');assert not path.exists();path.write_text(recover(body));raw=compile_actual(path,label,extra)
    blob,refs=payload(raw,FN);words=bound_blob(blob,refs,SYMBOLS);truth=struct.unpack('>126I',(O/'original-target.bin').read_bytes())
    before=O/'before-owner.o';names=parse_object(before)[1]
    changed=[name for name in names if name!=FN and payload(before,name)!=payload(raw,name)]
    row=dict(function=FN,label=label,extra_flags=list(extra),body_words=len(words),retail_words=126,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),changed_raw_neighbors=changed,unchanged_raw_neighbors=len(names)-1-len(changed),pools_unchanged=normalized_pools(before)==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n')
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]))
    print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Output must be a new owned task child',str(O))
    def check_live(item):
        name,allowed=item;assert sha(R/name)in allowed,('Live input drift',name)
    def check_tool(item):
        name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools input drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(check_live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(check_tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for name,digest in MANIFEST['required_frozen_inputs'].items():assert sha(B/name)==digest,('Frozen input drift',name)
    O.mkdir();source=(B/'conker/asm/126F60.s').read_text();a=source.index('glabel '+FN+'\n');b=source.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_text(source[a:b]+'\n')
    rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x127f9c:0x128194];assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    (O/'original-func_15149264.bin').write_bytes(rom[0x176714:0x176714+180])
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes());screen(BODY,'selected')
    (O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_126F60.c.o.compact').read_bytes());assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256']
    old=(B/'conker/src/game/generated_121A20.c').read_text();before='s32 func_150F4570() {';assert old.count(before)==1
    typed=O/'callee-typed-source.c';typed.write_text(old.replace(before,MANIFEST['typed_callee_signature']));assert sha(typed)==MANIFEST['typed_callee_source_sha256']
    for phase,src in(('before',B/'conker/src/game/generated_121A20.c'),('selected',typed)):
        obj=compile_actual(src,'callee-'+phase,owner='generated_121A20');(O/('callee-'+phase+'.o')).write_bytes(obj.read_bytes())
    from tools.tests import game_linked_emitter_150faaec_recipe as recipe
    from tools.tests import game_linked_emitter_150faaec_proof as proof
    from tools.tests import game_linked_emitter_150faaec_objects as objects
    from tools.tests import game_linked_emitter_150faaec_callee as callee
    recipe.main();proof.main();objects.main();callee.main()
    assert sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'adoption-guards.csv')==MANIFEST['adoption_guards_sha256']
if __name__=='__main__':prepare_run()
