"""Complete projected-position callback and its three-stage owner route.

Requires the frozen local checkpoint and licensed ROM. Every replay writes
to a fresh owned child. The complete original dispatcher uses bounded helper providers.
"""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor
import csv,hashlib,json,os,re,shlex,struct,subprocess,sys
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
from tools.experiments.game_actor_state_tick_integration import symbol_rows,elf_slot_offset
TOOLROOT=Path(__file__).resolve().parents[1]
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',TOOLROOT.parent)).resolve();C=R/'conker'
MANIFEST=json.loads(Path(__file__).with_name('game_projected_position_15108e10_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_PROJECTED_POSITION_15108E10_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_15108E10';SRC='conker/src/game/generated_135D00.c';ENTRY=0x15108e10;OWNER='generated_135D00'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1] for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if name}
BODY="typedef struct { f32 x, y, z; } ProjectedPoint15108E10;\nextern f32 D_800A2494;\nvoid func_150A7960(f32 matrix[4][4], f32 x, f32 y, f32 z,\n                  f32 *outX, f32 *outY, f32 *outZ);\ns32 func_150AC9C0(f32, f32, f32, f32, f32, f32, s32, void *,\n                  f32 *, f32 *, f32 *, f32 *, s32 *, s32, f32);\n\n/* Project the state offset, resolve its collision position and publish the mode. */\ns32 func_15108E10(u8 *owner) {\n    u8 *state;\n    u8 *model;\n    f32 height;\n    ProjectedPoint15108E10 projected;\n    f32 matrix[4][4];\n    /* Preserve retail's unused automatic storage before the ray temporaries. */\n    u8 reservedMatrixTail[8];\n    f32 deltaY;\n    ProjectedPoint15108E10 position;\n\n    model = *(u8 **)(owner + 0x18);\n    state = model + *(s32 *)(model + 0x50) + 0xF8;\n    func_150A8050(matrix, *(f32 *)state, 0.0f, *(f32 *)(state + 4));\n    matrix[3][1] = *(f32 *)(state + 0x10);\n    matrix[0][0] *= D_800A2494;\n    matrix[0][1] *= D_800A2494;\n    matrix[0][2] *= D_800A2494;\n    matrix[1][0] *= D_800A2494;\n    matrix[1][1] *= D_800A2494;\n    matrix[1][2] *= D_800A2494;\n    matrix[2][0] *= D_800A2494;\n    matrix[2][1] *= D_800A2494;\n    matrix[2][2] *= D_800A2494;\n    func_150A7960(matrix, 0.0f, -1108.0f, 0.0f,\n                  &projected.x, &projected.y, &projected.z);\n    height = *(f32 *)(state + 0x10);\n    deltaY = projected.y - height;\n    if (func_150AC9C0(0.0f, height, 0.0f,\n                      projected.x, deltaY, projected.z,\n                      0, NULL, &position.x, &position.y, &position.z,\n                      NULL, NULL, 0, 0.0f) == 0) {\n        position = projected;\n    }\n    *(s16 *)(*(u8 **)(owner + 0x14) + 0xE) = (s32)position.x;\n    *(s16 *)(*(u8 **)(owner + 0x14) + 0x10) = (s32)position.y;\n    *(s16 *)(*(u8 **)(owner + 0x14) + 0x12) = (s32)position.z;\n    if (state[0x20] != 0) {\n        (*(u8 **)(owner + 0x14))[9] = 0;\n    } else {\n        (*(u8 **)(owner + 0x14))[9] = 1;\n    }\n    return 1;\n}\n"
def original_body():
    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[a:b]

def recover(body):
    text=(B/SRC).read_text();a,b=function_span(text,FN);prefix=text[:a].replace('/* Unmatched factory body; preserve its recovered twelve-word input ABI. */','/* Actor-linked trail factory with its recovered twelve-word input ABI. */');return prefix+body+text[b:]

def compile_actual(source,label,complete=False):
    where=O/(label+'-make');target=where/'src/game/generated_135D00.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
    assert len(rows)==3 and rows[0][0]=='../ido/ido5.3_recomp/cc' and all(x in rows[0] for x in ('-O2','-g3','-mips2','-o32')) and not any('-Wo,' in x for x in rows[0])
    rows=[[source.relative_to(C).as_posix() if x=='src/game/generated_135D00.c' else x for x in row] for row in rows];(O/(label+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')
    swaps={'asm/135D00.s':(B/'conker/asm/135D00.s').relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()}
    rows=[[Path(os.path.relpath(TOOLROOT/a[9:],C)).as_posix() if a.startswith('../tools/') else swaps.get(a,a) for a in row] for row in rows]
    (O/(label+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')
    for i,row in enumerate(rows if complete else rows[:1]):
        if '>' in row:
            assert row[-2]=='>'
            with (C/row[-1]).open('wb') as output:q=subprocess.run(row[:-2],cwd=C,stdout=output,stderr=subprocess.PIPE)
            diagnostics=q.stderr.decode()
        else:q=subprocess.run(row,cwd=C,capture_output=True,text=True);diagnostics=q.stdout+q.stderr
        (O/(label+'-'+str(i)+'-diagnostics.txt')).write_text(diagnostics);assert q.returncode==0,(label,i,diagnostics[-2500:])
    return Path(str(target)+'.compact')

def screen(body,label):
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>123I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=123,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row

def hits(blob,w):
    value=struct.pack('>I',w);i=-1;out=[]
    while True:
        i=blob.find(value,i+1)
        if i<0:return out
        if i%4==0:out.append(i)

def census():
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs']
    calls=hits(rom,0x0c000000|((ENTRY>>2)&0x3ffffff));literals=hits(rom,ENTRY);jumps=hits(rom,0x08000000|((ENTRY>>2)&0x3ffffff));assert calls==[] and literals==[0x22fbd0]and not jumps
    name='conker/asm/data/22FB90.rodata.s';assert sha(R/name)==pins[name];text=(R/name).read_text();block=text.split('dlabel D_8008B0F0\n')[1].split('enddlabel D_8008B0F0')[0];entries=re.findall(r'\.word\s+(\w+)',block);assert entries[8]==FN and len(entries)==(SYMBOLS['D_8008B150']-SYMBOLS['D_8008B0F0'])//4==24
    pos=elf_slot_offset(elf,0x8008b110,4);assert struct.unpack_from('>I',elf,pos)[0]==ENTRY
    rows=list(csv.reader((B/'conker/retail_layout.us.txt').read_text().splitlines()));providers=[]
    for role,fn in(('dispatcher','func_151603FC'),('provider','func_150A8050'),('provider','func_150A7960'),('provider','func_150AC9C0')):
        entryrows=[row for row in rows if len(row)==5 and row[2]==fn];assert len(entryrows)==1;section,owner,_,first,last=entryrows[0];entry,end=int(first,16),int(last,16);offset=entry-0x15000000+0x2d4b0;blob=rom[offset:offset+end-entry];position=elf_slot_offset(elf,entry,len(blob));same=elf[position:position+len(blob)]==blob
        syms=[row for _,n,row,_ in symbol_rows(elf)if n==fn and row[2]and row[5]];assert len(syms)==1
        path=O/('original-'+role+'-'+fn);assert not path.with_suffix('.bin').exists();path.with_suffix('.bin').write_bytes(blob)
        q=subprocess.run(['mips-linux-gnu-objdump','-D','-b','binary','-m','mips:4300','-EB','--adjust-vma='+hex(entry),str(path.with_suffix('.bin'))],capture_output=True,text=True);assert q.returncode==0;path.with_suffix('.txt').write_text(q.stdout+q.stderr)
        providers.append(dict(role=role,function=fn,owner=owner,VA=hex(entry),ROM=hex(offset),retail_slot_words=len(blob)//4,current_symbol_words=syms[0][2]//4,frozen_ELF_slot_exact=same,sha256=hashlib.sha256(blob).hexdigest()))
    constant=(B/'conker/build/conker.us.elf').read_bytes()[elf_slot_offset(elf,0x800a2494,4):][:4];assert constant==rom[0x246f54:0x246f58]==bytes.fromhex('3e20c49c')
    dispatcher=(O/'original-dispatcher-func_151603FC.bin').read_bytes();dw=struct.unpack('>%dI'%(len(dispatcher)//4),dispatcher);indirect=[hex(SYMBOLS['func_151603FC']+4*j)for j,w in enumerate(dw)if w&0xfc00003f==9];assert len(indirect)==1
    row=dict(function=FN,ABI='s32 (u8 *owner)',consumed_argument_words=1,whole_aligned_ROM_JAL_offsets=[],whole_aligned_ROM_literal_offsets=['0x22fbd0'],whole_aligned_ROM_J_words=[],registry='D_8008B0F0[8]',registry_entries=24,registry_VA='0x8008b110',registry_frozen_ELF_exact=True,original_dispatcher_indirect_sites=indirect,callback_return_is_observed=True,windows=providers,rotation_argument_words=4,transform_argument_words=7,ray_argument_words=15,ray_leading_float_registers=['F12','F14'],matrix_bytes=64,projected_bytes=12,position_bytes=12,scale_constant='0x3E20C49C',scale_VA='0x800a2494',scale_ROM='0x246f54',all_providers_are_bounded_contracts_in_target_tests=True,unmatched_provider_not_replaced=True,source_installed=False,matching_credit=0)
    (O/'caller-census.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)


def prepare_run():
    assert not O.exists() and O.parent==(R/BUILD).resolve(),('Output must be a new owned task child',str(O))
    def live(item):name,allowed=item;assert sha(R/name) in allowed,('Live input drift',name)
    def tool(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools input drift',name)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for name,digest in MANIFEST['required_frozen_inputs'].items():assert sha(B/name)==digest,('Frozen input drift',name)
    O.mkdir();master=(B/'conker/asm/135D00.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x1362c0:0x1364ac]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    original=O/'original-qualified.s';original.write_text('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text().replace('endlabel '+FN,'.size '+FN+',.-'+FN))
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(O/'original-qualified.o'),str(original)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    census();before=compile_actual(B/SRC,'before-v2',True);(O/'before-owner.o').write_bytes(before.read_bytes());screen(BODY,'projected-position-02-reserved-layout')
    from tools.tests import game_projected_position_15108e10_normalize as normalize
    from tools.tests import game_projected_position_15108e10_proof as proof
    from tools.tests import game_projected_position_15108e10_objects as objects
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256'] and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256'] and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
