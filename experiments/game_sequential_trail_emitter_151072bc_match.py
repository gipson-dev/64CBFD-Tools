"""Complete actor-linked burst-trail factory and its five-stage owner route.

Requires the frozen local checkpoint and licensed ROM. Every replay writes
to a fresh owned child. Original caller windows are bounded, not full parents.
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
MANIFEST=json.loads(Path(__file__).with_name('game_sequential_trail_emitter_151072bc_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_SEQUENTIAL_TRAIL_EMITTER_151072BC_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151072BC';SRC='conker/src/game/generated_133190.c';ENTRY=0x151072bc;OWNER='generated_133190'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1] for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if name}
BODY='typedef struct {\n    f32 spreadBase, spreadRange, width, radiusBase, radiusRange;\n    s16 angleRange, minimum, maximum, durationBase, durationRange;\n    u8 reserved1E[2];\n    s32 piecesBase, piecesRange;\n    u8 red, green, blue, alphaBase, alphaRange;\n    u8 reserved2D[3];\n} TrailEmitterParameters151072BC;\n\ntypedef struct {\n    s32 pointCount, index;\n    MapTrailRecord133190 *active;\n    MapTrailPoint *points;\n    TrailEmitterParameters151072BC parameters;\n} TrailEmitterState151072BC;\n\nvoid func_15143794(s16, s16, f32, vertex *);\n\n/* Emit the next randomized trail between adjacent control points when idle. */\nvoid func_151072BC(u8 *owner) {\n    TrailEmitterState151072BC *state = (TrailEmitterState151072BC *)(owner + 0x28);\n    MapTrailPacket packet;\n    u8 *capturedOwner;\n    vertex direction;\n    TrailEmitterParameters151072BC *parameters;\n    f32 sample;\n    u32 second, first;\n\n    if (state->active != NULL) return;\n    if (state->index >= state->pointCount - 1) {\n        *(s16 *)(owner + 0xE) = -1;\n        owner[0xD] |= 1;\n        return;\n    }\n    capturedOwner = owner;\n    packet.enabled = 1;\n    packet.flag = -1;\n    parameters = &state->parameters;\n    packet.spread = func_150ADA68() * parameters->spreadRange + parameters->spreadBase;\n    packet.width = parameters->width;\n    packet.minimum = parameters->minimum;\n    packet.maximum = parameters->maximum;\n    packet.points[0] = state->points[state->index];\n    packet.points[3] = state->points[state->index + 1];\n    first = func_150ADA20();\n    second = func_150ADA20();\n    sample = func_150ADA68();\n    func_15143794((s16)(first & 255),\n                  (s16)(second % ((u32)parameters->angleRange + 1) -\n                        (parameters->angleRange >> 1) - 64),\n                  sample * parameters->radiusRange + parameters->radiusBase, &direction);\n    packet.points[1].x = packet.points[0].x + direction.x;\n    packet.points[1].y = packet.points[0].y + direction.y;\n    packet.points[1].z = packet.points[0].z + direction.z;\n    first = func_150ADA20();\n    second = func_150ADA20();\n    sample = func_150ADA68();\n    func_15143794((s16)(first & 255),\n                  (s16)(second % ((u32)parameters->angleRange + 1) -\n                        (parameters->angleRange >> 1) - 64),\n                  sample * parameters->radiusRange + parameters->radiusBase, &direction);\n    packet.points[2].x = packet.points[3].x + direction.x;\n    packet.points[2].y = packet.points[3].y + direction.y;\n    packet.points[2].z = packet.points[3].z + direction.z;\n    packet.red = parameters->red;\n    packet.green = parameters->green;\n    packet.blue = parameters->blue;\n    first = func_150ADA20();\n    packet.duration = first % ((u32)parameters->durationRange + 1) + parameters->durationBase;\n    first = func_150ADA20();\n    packet.alpha = first % ((u32)parameters->alphaRange + 1) + parameters->alphaBase;\n    packet.state = 1;\n    first = func_150ADA20();\n    packet.pieces = first % ((u32)parameters->piecesRange + 1) + parameters->piecesBase;\n    state->active = func_15105CE0(&packet, 4, owner[0xC], owner[1]);\n    if (state->active != NULL) memcpy(state->active->extra, &capturedOwner, 4);\n    state->index++;\n}\n'
def original_body():
    text=(B/SRC).read_text();a,b=function_span(text,FN);return text[a:b]

def recover(body):
    text=(B/SRC).read_text();a,b=function_span(text,FN);prefix=text[:a].replace('/* Unmatched factory body; preserve its recovered twelve-word input ABI. */','/* Actor-linked trail factory with its recovered twelve-word input ABI. */');return prefix+body+text[b:]

def compile_actual(source,label,complete=False):
    where=O/(label+'-make');target=where/'src/game/generated_133190.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
    assert len(rows)==5 and rows[1][0]=='../ido/ido5.3_recomp/cc' and all(x in rows[1] for x in ('-O2','-g3','-mips2','-o32')) and not any('-Wo,' in x for x in rows[1])
    rows=[[source.relative_to(C).as_posix() if x=='src/game/generated_133190.c' else x for x in row] for row in rows];(O/(label+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')
    swaps={'asm/133190.s':(B/'conker/asm/133190.s').relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()}
    rows=[[Path(os.path.relpath(TOOLROOT/a[9:],C)).as_posix() if a.startswith('../tools/') else swaps.get(a,a) for a in row] for row in rows]
    (O/(label+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')
    for i,row in enumerate(rows if complete else rows[:3]):
        if '>' in row:
            assert row[-2]=='>'
            with (C/row[-1]).open('wb') as output:q=subprocess.run(row[:-2],cwd=C,stdout=output,stderr=subprocess.PIPE)
            diagnostics=q.stderr.decode()
        else:q=subprocess.run(row,cwd=C,capture_output=True,text=True);diagnostics=q.stdout+q.stderr
        (O/(label+'-'+str(i)+'-diagnostics.txt')).write_text(diagnostics);assert q.returncode==0,(label,i,diagnostics[-2500:])
    return Path(str(target)+'.compact')

def screen(body,label):
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>210I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=210,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row

def hits(blob,w):
    data=struct.pack('>I',w);i=-1;result=[]
    while True:
        i=blob.find(data,i+1)
        if i<0:return result
        if i%4==0:result.append(i)

def census():
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes()
    calls=hits(rom,0x0c000000|((ENTRY>>2)&0x3ffffff));pointers=hits(rom,ENTRY);jumps=hits(rom,0x08000000|((ENTRY>>2)&0x3ffffff));assert calls==[] and pointers==[0x22f0a0] and not jumps
    registry=(R/'conker/asm/data/22EF80.rodata.s').read_text();block=registry.split('dlabel D_8008A4E8\n')[1].split('enddlabel D_8008A4E8')[0];entries=re.findall(r'\.word\s+(\w+)',block);assert entries[62]==FN and len(entries)==(SYMBOLS['D_8008A670']-SYMBOLS['D_8008A4E8'])//4==98
    at=elf_slot_offset(elf,0x8008a5e0,4);assert struct.unpack_from('>I',elf,at)[0]==ENTRY
    providers=[]
    for role,fn in(('dispatcher','func_15149264'),('provider','func_150ADA20'),('provider','func_150ADA68'),('provider','func_15143794'),('provider','func_15105CE0'),('consumer','func_15107604'),('provider','memcpy')):
        rows=[row for _,name,row,_ in symbol_rows(elf) if name==fn and row[2] and row[5]];assert len(rows)==1;entry,size=rows[0][1:3];offset=entry-0x15000000+0x2d4b0 if entry>=0x15000000 else entry-0x10000000
        blob=rom[offset:offset+size];position=elf_slot_offset(elf,entry,size);exact=blob==elf[position:position+size];assert exact,(fn,'frozen helper is not retail')
        out=O/('original-'+role+'-'+fn+'.bin')
        if out.exists():assert out.read_bytes()==blob
        else:out.write_bytes(blob)
        providers.append(dict(role=role,function=fn,VA=hex(entry),ROM=hex(offset),words=size//4,frozen_ELF_exact=True,sha256=hashlib.sha256(blob).hexdigest()))
    dispatcher=(O/'original-dispatcher-func_15149264.bin').read_bytes();words=struct.unpack('>%dI'%(len(dispatcher)//4),dispatcher);indirect=[hex(SYMBOLS['func_15149264']+4*j)for j,w in enumerate(words)if w&0xfc00003f==9];assert indirect==['0x151492b0','0x151492e8']
    row=dict(function=FN,ABI='void (u8 *owner)',argument_words=1,whole_aligned_ROM_JAL_offsets=[],whole_aligned_ROM_literal_offsets=['0x22f0a0'],whole_aligned_ROM_J_words=[],registry='D_8008A4E8[62]',registry_entries=len(entries),registry_VA='0x8008a5e0',registry_from_frozen_ELF_exact=True,dispatcher_indirect_sites=indirect,destructor_registry_is_separate_ten_entry_D_8008A4C0=True,windows=providers,cleanup_consumer='func_15107604 reads copied owner at record.extra and clears owner+0x30',packet_bytes=80,packet_unwritten_offsets=[3,53,54,55,77,78,79],extra_bytes=4,source_installed=False,matching_credit=0)
    (O/'caller-census.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)


def prepare_run():
    assert not O.exists() and O.parent==(R/BUILD).resolve(),('Output must be a new owned task child',str(O))
    def live(item):name,allowed=item;assert sha(R/name) in allowed,('Live input drift',name)
    def tool(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Tools input drift',name)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for name,digest in MANIFEST['required_frozen_inputs'].items():assert sha(B/name)==digest,('Frozen input drift',name)
    O.mkdir();master=(B/'conker/asm/133190.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x13476c:0x134ab4]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    census();before=compile_actual(B/SRC,'before',True);(O/'before-owner.o').write_bytes(before.read_bytes());screen(BODY,'emitter-04-sequenced')
    from tools.tests import game_sequential_trail_emitter_151072bc_objects as objects
    objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256'] and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256'] and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
