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
MANIFEST=json.loads(Path(__file__).with_name('game_burst_factory_15107700_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_BURST_FACTORY_15107700_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_15107700';SRC='conker/src/game/generated_133190.c';ENTRY=0x15107700;OWNER='generated_133190'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1] for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if name}
BODY='typedef struct {u8 bytes[4];} TrailColor15107700;\n\ntypedef struct {\n    struct127 *actor;\n    u8 selector, reserved05;\n    s16 heading, pitch, reserved0A;\n} TrailActorLink15107700;\n\ntypedef struct {\n    u8 reserved00[8];\n    MapTrailPoint hitPoint;\n    u8 reserved14[0x45];\n    u8 hit;\n    u8 reserved5A[0xA];\n} TrailTrace15107700;\n\nvoid func_15107A20(struct127 *, s16, s16, vertex *, struct17 *);\nvoid func_15107AE0(const f32 *, const f32 *, f32 *, f32 *);\nvoid func_15081690(struct127 *, f32, f32, f32, f32, f32, f32,\n                  TrailTrace15107700 *, f32, s32, s32, s32, s32, s32, s32);\n\n/* Create an actor-linked trail ending at the traced collision point. */\nvoid *func_15107700(struct127 *actor, s16 heading, s16 pitch, s16 duration,\n                    s32 kind, f32 speed, f32 size, s16 mode, s16 count,\n                    u8 *color, u8 priority, s32 context) {\n    TrailActorLink15107700 link;\n    MapTrailRecord133190 *record;\n    MapTrailPacket packet;\n    TrailTrace15107700 trace;\n    struct17 origin;\n    s32 enabled;\n\n    if (actor->unk1D4 == NULL) return NULL;\n    link.actor = actor;\n    link.selector = actor->unique_id;\n    link.heading = heading;\n    link.pitch = pitch;\n    if (duration == -1) packet.duration = 300;\n    else packet.duration = duration;\n    enabled = duration == -1 ? 0 : 1;\n    packet.enabled = enabled;\n    packet.flag = 0;\n    packet.pieces = kind;\n    packet.width = speed;\n    packet.spread = size;\n    packet.minimum = mode;\n    packet.maximum = count;\n    /* Character aggregates retain the unaligned four-byte component copy. */\n    *(TrailColor15107700 *)&packet.red = *(TrailColor15107700 *)color;\n    packet.state = 2;\n    func_15107A20(actor, heading, pitch, (vertex *)&packet.points[0], &origin);\n    func_15081690(actor, packet.points[0].x, packet.points[0].y, packet.points[0].z,\n                  packet.points[0].x - origin.unk0,\n                  packet.points[0].y - origin.unk4,\n                  packet.points[0].z - origin.unk8,\n                  &trace, 0.0f, 0, 1, 1, -1, 0, 0);\n    if (trace.hit == 0) return NULL;\n    packet.points[3] = trace.hitPoint;\n    func_15107AE0((f32 *)&packet.points[0], (f32 *)&packet.points[3],\n                  (f32 *)&packet.points[1], (f32 *)&packet.points[2]);\n    record = func_15105CE0(&packet, 12, priority, context);\n    if (record != NULL) memcpy(record->extra, &link, 12);\n    return record;\n}\n'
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
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>121I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=121,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row

def hits(blob,w):
    value=struct.pack('>I',w);i=-1;result=[]
    while True:
        i=blob.find(value,i+1)
        if i<0:return result
        if i%4==0:result.append(i)

def span(master,name):
    text=(B/master).read_text();a=text.index('glabel '+name+'\n');b=text.index('endlabel '+name,a)+len('endlabel '+name);text=text[a:b]+'\n'
    rows=list(re.finditer(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',text));return text,int(rows[0][1],16),int(rows[0][2],16),struct.pack('>%dI'%len(rows),*[int(m[3],16) for m in rows])

def census():
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();jal=0x0c000000|((ENTRY>>2)&0x3ffffff)
    calls=hits(rom,jal);literals=hits(rom,ENTRY);jumps=hits(rom,0x08000000|((ENTRY>>2)&0x3ffffff));assert calls==[0x563cc,0xe2b48,0x10d674] and not jumps
    parents=[]
    for offset,master in zip(calls,('conker/asm/50D80.s','conker/asm/E2880.s','conker/asm/10CD70.s')):
        text=(B/master).read_text();at=text.index('/* '+format(offset,'X')+' ');before=text[:at];name=re.findall(r'^glabel (\w+)',before,re.M)[-1];source,base,entry,blob=span(master,name);assert base<=offset<base+len(blob) and rom[base:base+len(blob)]==blob
        path=O/('original-parent-'+name);assert not path.with_suffix('.s').exists();path.with_suffix('.s').write_text(source);path.with_suffix('.bin').write_bytes(blob);position=elf_slot_offset(elf,entry,len(blob));parents.append(dict(function=name,VA=hex(entry),ROM=hex(base),words=len(blob)//4,call_ROM=hex(offset),call_VA=hex(offset-0x2d4b0+0x15000000),return_PC=hex(offset-0x2d4b0+0x15000008),frozen_parent_ELF_exact=elf[position:position+len(blob)]==blob,sha256=hashlib.sha256(blob).hexdigest()))
    providers=[]
    for name,master in (('func_15107A20','conker/asm/133190.s'),('func_15081690','conker/asm/AEB40.s'),('func_15107AE0','conker/asm/133190.s'),('func_15105CE0','conker/asm/133190.s')):
        source,offset,entry,blob=span(master,name);assert rom[offset:offset+len(blob)]==blob;position=elf_slot_offset(elf,entry,len(blob));assert elf[position:position+len(blob)]==blob;path=O/('original-provider-'+name);assert not path.with_suffix('.s').exists();path.with_suffix('.s').write_text(source);path.with_suffix('.bin').write_bytes(blob);providers.append(dict(function=name,VA=hex(entry),ROM=hex(offset),words=len(blob)//4,frozen_ELF_exact=True,sha256=hashlib.sha256(blob).hexdigest()))
    entry=SYMBOLS['memcpy'];blob=rom[0x22ec0:0x22eec];position=elf_slot_offset(elf,entry,len(blob));assert len(blob)==44 and elf[position:position+44]==blob;(O/'original-memcpy.bin').write_bytes(blob)
    row=dict(function=FN,actual_ABI='void *(struct127 *, s16, s16, s16, s32, f32, f32, s16, s16, u8 *, u8, s32)',whole_aligned_ROM_JAL_offsets=[hex(n) for n in calls],whole_aligned_ROM_literal_offsets=[hex(n) for n in literals],whole_aligned_ROM_J_words=[],all_three_original_parents_pinned=parents,exact_providers=providers,memcpy_exact_words=11,trace_argument_words=15,trace_output_bytes=100,packet_bytes=80,packet_unwritten_offsets=[3,53,54,55,77,78,79],link_bytes=12,link_unwritten_offsets=[5,10,11],caller_execution_pending=True,guest_native_and_image_gates_pending=True,source_installed=False,matching_credit=0)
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
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x134bb0:0x134d94]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    census();before=compile_actual(B/SRC,'before',True);(O/'before-owner.o').write_bytes(before.read_bytes());screen(BODY,'selected')
    from tools.tests import game_burst_factory_15107700_normalize as normalize
    from tools.tests import game_burst_factory_15107700_proof as proof
    from tools.tests import game_burst_factory_15107700_objects as objects
    normalize.original();normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256'] and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256'] and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
