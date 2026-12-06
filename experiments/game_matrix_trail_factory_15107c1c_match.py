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
MANIFEST=json.loads(Path(__file__).with_name('game_matrix_trail_factory_15107c1c_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_MATRIX_TRAIL_FACTORY_15107C1C_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_15107C1C';SRC='conker/src/game/generated_133190.c';ENTRY=0x15107c1c;OWNER='generated_133190'
sha=lambda f:hashlib.sha256(f.read_bytes()).hexdigest()
SYMBOLS={name:row[1] for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if name}
BODY='typedef struct {\n    struct127 *actor;\n    u8 selector;\n    u8 reserved05[3];\n    MapTrailPoint point;\n    u8 attachment;\n    u8 reserved15[3];\n} MatrixTrailLink15107C1C;\n\nvoid func_15107F54(u8 *, u8, u8 *, u8 *);\n\n/* Create an attachment-linked trail, keeping a full-range endpoint on a miss. */\nvoid *func_15107C1C(struct127 *actor, u8 attachment, MapTrailPoint *point,\n                    s16 heading, s16 pitch, s16 duration, s32 pieces,\n                    f32 width, f32 spread, s16 minimum, s16 maximum,\n                    u8 *color, u8 priority, s32 context) {\n    MatrixTrailLink15107C1C link;\n    MapTrailRecord133190 *record;\n    MapTrailPacket packet;\n    TrailTrace15107700 trace;\n    vertex direction;\n    s32 enabled;\n\n    if (actor->unk1D4 == NULL) return NULL;\n    link.actor = actor;\n    link.selector = actor->unique_id;\n    link.point = *point;\n    link.attachment = attachment;\n    if (duration == -1) packet.duration = 300;\n    else packet.duration = duration;\n    enabled = duration == -1 ? 0 : 1;\n    packet.enabled = enabled;\n    packet.flag = 1;\n    packet.pieces = pieces;\n    packet.width = width;\n    packet.spread = spread;\n    packet.minimum = minimum;\n    packet.maximum = maximum;\n    *(TrailColor15107700 *)&packet.red = *(TrailColor15107700 *)color;\n    packet.state = 3;\n    func_15107F54((u8 *)actor, attachment, (u8 *)point, (u8 *)&packet.points[0]);\n    func_15143794(heading, pitch, 1.0f, &direction);\n    func_15081690(actor, packet.points[0].x, packet.points[0].y, packet.points[0].z,\n                  direction.x, direction.y, direction.z, &trace,\n                  300.0f, 0, 1, 1, -1, 0, 0);\n    if (trace.hit == 0) {\n        packet.points[3].x = packet.points[0].x + direction.x * 300.0f;\n        packet.points[3].y = packet.points[0].y + direction.y * 300.0f;\n        packet.points[3].z = packet.points[0].z + direction.z * 300.0f;\n    } else {\n        packet.points[3] = trace.hitPoint;\n    }\n    func_15107AE0((f32 *)&packet.points[0], (f32 *)&packet.points[3],\n                  (f32 *)&packet.points[1], (f32 *)&packet.points[2]);\n    record = func_15105CE0(&packet, 24, priority, context);\n    if (record != NULL) memcpy(record->extra, &link, 24);\n    return record;\n}\n'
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
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>139I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=139,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row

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
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes()
    calls=hits(rom,0x0c000000|((ENTRY>>2)&0x3ffffff));literals=hits(rom,ENTRY);jumps=hits(rom,0x08000000|((ENTRY>>2)&0x3ffffff));assert calls==[0x123c88] and not jumps and not literals
    master='conker/asm/1228D0.s';text=(B/master).read_text();at=text.index('/* 123C88 ');name=re.findall(r'^glabel (\w+)',text[:at],re.M)[-1]
    providers=[]
    specs=[('parent',name,master),('provider','func_15107F54','conker/asm/133190.s'),('consumer','func_15107E48','conker/asm/133190.s'),('provider','func_15143794',None),('provider','func_15081690','conker/asm/AEB40.s'),('provider','func_15107AE0','conker/asm/133190.s'),('provider','func_15105CE0','conker/asm/133190.s')]
    for i,(role,fn,owner) in enumerate(specs):
        if owner is None:
            rows=[row for _,n,row,_ in symbol_rows(elf) if n==fn and row[2] and row[5]];assert len(rows)==1;entry,size=rows[0][1:3];offset=entry-0x15000000+0x2d4b0;blob=rom[offset:offset+size]
            owner='conker/src/game_16EE20.c';source='/* Independently extracted licensed ROM body; C owner '+owner+' */\n'
        else:source,offset,entry,blob=span(owner,fn)
        assert rom[offset:offset+len(blob)]==blob;position=elf_slot_offset(elf,entry,len(blob));exact=elf[position:position+len(blob)]==blob
        assert role=='parent' or exact,(fn,'provider drift');path=O/('original-'+role+'-'+fn)
        if path.with_suffix('.s').exists():assert path.with_suffix('.s').read_text()==source and path.with_suffix('.bin').read_bytes()==blob
        else:path.with_suffix('.s').write_text(source);path.with_suffix('.bin').write_bytes(blob)
        providers.append(dict(role=role,function=fn,master=owner,VA=hex(entry),ROM=hex(offset),words=len(blob)//4,frozen_ELF_exact=exact,sha256=hashlib.sha256(blob).hexdigest()))
    entry=SYMBOLS['memcpy'];blob=rom[0x22ec0:0x22eec];position=elf_slot_offset(elf,entry,len(blob));assert elf[position:position+44]==blob;(O/'original-memcpy.bin').write_bytes(blob)
    row=dict(function=FN,actual_ABI='void *(struct127 *, u8, MapTrailPoint *, s16, s16, s16, s32, f32, f32, s16, s16, u8 *, u8, s32)',argument_words=14,whole_aligned_ROM_JAL_offsets=[hex(n) for n in calls],whole_aligned_ROM_literal_offsets=[],whole_aligned_ROM_J_words=[],windows=providers,memcpy_exact_words=11,trace_argument_words=15,trace_output_bytes=100,packet_bytes=80,packet_unwritten_offsets=[3,53,54,55,77,78,79],link_bytes=24,link_unwritten_offsets=[5,6,7,21,22,23],source_installed=False,matching_credit=0)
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
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x1350cc:0x1352f8]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    census();before=compile_actual(B/SRC,'before',True);(O/'before-owner.o').write_bytes(before.read_bytes());screen(BODY,'matrix-packet-00')
    from tools.tests import game_matrix_trail_factory_15107c1c_objects as objects
    objects.main()
    assert sha(O/'selected-source.c')==MANIFEST['selected_source_sha256'] and sha(O/'selected-generated.o')==MANIFEST['padded_owner_sha256'] and sha(O/'selected-guards.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
