"""Linked actor timer effects and the actual two-compiler, four-stage owner route.

Requires the frozen local baseline and licensed ROM; outputs go to a new
owned task child. Unchanged callers/providers receive no matching credit.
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
MANIFEST=json.loads(Path(__file__).with_name('game_linked_timer_150dfefc_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_LINKED_TIMER_150DFEFC_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_150DFEFC';SRC='conker/src/game/generated_10CD70.c';ENTRY=0x150dfefc;OWNER='generated_10CD70'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOL_ROOT = R if os.environ.get('CBFD_LINKED_TIMER_CURRENT') == '1' else B
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((SYMBOL_ROOT/'conker/build/conker.us.elf').read_bytes())if name}
BODY="typedef struct {\n    struct127 *actor;\n    u8 selector;\n    u8 reserved05;\n    s16 firstDelay;\n    s16 burstDelay;\n    s16 lastDelay;\n} LinkedEffectState150DFEFC;\n\ntypedef struct {\n    struct260 header;\n    u8 reserved24[4];\n    LinkedEffectState150DFEFC state;\n} LinkedEffect150DFEFC;\n\ns32 func_150ADA20(void);\nf32 func_150ADA68(void);\nstruct225 *func_151602C0(Header *, Header2 *, s32, s32, s32, s32,\n                       u8, u8, s32, u8, s32);\nvoid *func_15107700(struct127 *, s16, s16, s16, s32, f32, f32,\n                    s16, s16, u8 *, u8, s32);\nvoid func_15107B78(struct127 *, s16, s16, u8, s32);\n\n/* Update three effect countdowns while the attached actor/selector is valid. */\nvoid func_150DFEFC(struct260 *base) {\n    LinkedEffectState150DFEFC *state = &((LinkedEffect150DFEFC *)base)->state;\n    struct127 *actor = state->actor;\n    Header header;\n    Header2 position;\n    u32 random0;\n    u8 color[4];\n    u32 random1, random2;\n    f32 sample;\n    s8 count;\n\n    if (actor->interaction_state == 0 || actor->unique_id != state->selector) {\n        base->unkE = -1;\n        return;\n    }\n    state->firstDelay = (u32)state->firstDelay - (u32)D_800BE9E4;\n    if (state->firstDelay < 0) {\n        position.unk0 = (s32)actor->x_position;\n        position.unk4 = (s32)actor->y_position;\n        position.unk8 = (s32)actor->z_position;\n        header.unk0 = 3;\n        header.unk1 = -1;\n        header.unk2 = (u32)func_150ADA20() % 11U + 5;\n        header.unk4 = 0;\n        random0 = func_150ADA20();\n        /* Record header bytes 1 and C carry this record's context and priority. */\n        func_151602C0(&header, &position, random0 % 121U + 50,\n                      255, 255, 255, 255, 0, 0,\n                      base->pad0[0xC], base->pad0[1]);\n        state->firstDelay = (u32)func_150ADA20() % 81U + 69;\n    }\n    state->burstDelay = (u32)state->burstDelay - (u32)D_800BE9E4;\n    if (state->burstDelay < 0) {\n        count = (u32)func_150ADA20() % 3U + 2;\n        do {\n            color[0] = 174;\n            color[1] = 210;\n            color[2] = 255;\n            color[3] = (u32)func_150ADA20() % 61U + 150;\n            random0 = func_150ADA20();\n            random1 = func_150ADA20();\n            random2 = func_150ADA20();\n            sample = func_150ADA68();\n            func_15107700(actor, (s16)(random0 & 255),\n                          (s16)(random1 % 129U - 63),\n                          (s16)(random2 % 21U + 10), 4, 40.0f,\n                          sample * 20.0f + 25.0f, 0, 2, color,\n                          base->pad0[0xC], base->pad0[1]);\n            count--;\n        } while (count > 0);\n        state->burstDelay = (u32)func_150ADA20() % 141U + 25;\n    }\n    state->lastDelay = (u32)state->lastDelay - (u32)D_800BE9E4;\n    if (state->lastDelay < 0) {\n        random1 = func_150ADA20();\n        random2 = func_150ADA20();\n        func_15107B78(actor, (s16)(random1 & 255),\n                      (s16)((random2 & 127) - 64),\n                      base->pad0[0xC], base->pad0[1]);\n        state->lastDelay = (u32)func_150ADA20() % 26U + 15;\n    }\n}\n"
def original_body():
    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[a:b]

def recover(body):
    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[:a]+body+text[b:]

def compile_actual(source,label):
    where=O/(label+'-make');target=where/'src/game/generated_10CD70.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    commands=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(commands)==4 and all(row[0]=='../ido/ido5.3_recomp/cc'for row in commands[:2]),commands
    assert '-DRETAIL_FUNC_150DFCA8'not in commands[0]and '-DRETAIL_FUNC_150DFCA8'in commands[1]
    actual=[]
    for index,command in enumerate(commands[:2]):
        assert all(flag in command for flag in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in command);args=[source.relative_to(C).as_posix()if a=='src/game/generated_10CD70.c'else a for a in command]
        q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-'+str(index)+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,(q.returncode,q.stderr[-2000:]);actual.append(args)
    (O/(label+'-commands.json')).write_text(json.dumps([*actual,*commands[2:]],indent=2)+'\n');return Path(str(target)+'.compact')

def screen(body,label):
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>241I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=241,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row

def hits(blob,word):
    needle=struct.pack('>I',word);start=-1;out=[]
    while True:
        start=blob.find(needle,start+1)
        if start<0:return out
        if start%4==0:out.append(hex(start))

def census():
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();literal=hits(rom,ENTRY);jals=hits(rom,0x0c000000|((ENTRY>>2)&0x3ffffff));jumps=hits(rom,0x08000000|((ENTRY>>2)&0x3ffffff));assert literal==['0x22f0e8'] and not jals and not jumps
    rows=[]
    for name,va,length,exact in (('caller',0x15149264,180,True),('header-provider',0x151602c0,188,True),('header-copy',0x1516037c,128,True),('burst-provider',0x15107700,484,False),('last-provider',0x15107b78,164,True)):
        at=va-0x15000000+0x2d4b0;blob=rom[at:at+length];offset=elf_slot_offset(elf,va,length)
        if exact:assert elf[offset:offset+length]==blob,('Helper/caller is not exact',name)
        path=O/('original-'+name+'.bin');assert not path.exists();path.write_bytes(blob);rows.append(dict(role=name,VA=hex(va),ROM=hex(at),words=length//4,frozen_ELF_exact=elf[offset:offset+length]==blob,sha256=sha(path)))
        if name=='caller':
            q=subprocess.run(['mips-linux-gnu-objdump','-D','-b','binary','-EB','-m','mips:4300','--adjust-vma='+hex(va),str(path)],capture_output=True,text=True);assert q.returncode==0;(O/'original-caller-disassembly.txt').write_text(q.stdout)
    text=(B/'conker/asm/data/22EF80.rodata.s').read_text();a=text.index('dlabel D_8008A4E8\n');b=text.index('enddlabel D_8008A4E8',a);words=tuple(int(m[1],16) for m in __import__('re').finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',text[a:b]));assert words[80]==ENTRY
    table=struct.pack('>%dI'%len(words),*words);offset=elf_slot_offset(elf,0x8008a4e8,len(table));assert elf[offset:offset+len(table)]==table;assert not (O/'original-table.bin').exists();(O/'original-table.bin').write_bytes(table)
    row=dict(function=FN,actual_ABI='void(struct260 *base)',source_view='52-byte record with struct260 initial header and state at +0x28',whole_aligned_ROM_literal_offsets=literal,direct_JAL_words=jals,direct_J_words=jumps,callback_table='D_8008A4E8',callback_index=80,callback_literal_VA='0x8008a628',complete_original_caller='func_15149264',caller_words=45,callback_result_ignored=True,header_bytes_copied=6,header_uninitialized_byte=5,coordinate_words=3,burst_words=12,burst_color_bytes=4,typed_burst_placeholder_still_unmatched=True,windows=rows,source_installed=False,matching_credit=0)
    (O/'caller-census.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Output must be a new owned task child',str(O))
    def live(item):name,allowed=item;assert sha(R/name)in allowed,('Live input drift',name)
    def tool(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools input drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for name,digest in MANIFEST['required_frozen_inputs'].items():assert sha(B/name)==digest,('Frozen input drift',name)
    O.mkdir();master=(B/'conker/asm/10CD70.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x10d3ac:0x10d770]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    census()
    before=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(before.read_bytes())
    (O/'before-owner-motion.o').write_bytes(Path(str(before).replace('.o.compact','.o.motion.compact')).read_bytes())
    screen(BODY,'selected')
    from tools.tests import game_linked_timer_150dfefc_normalize as normalize
    from tools.tests import game_linked_timer_150dfefc_proof as proof
    from tools.tests import game_linked_timer_150dfefc_objects as objects
    objects.original();normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
