"""Complete matrix emitter and eight instruction-derived guards.

Replays require a prepared immutable local baseline and licensed ROM. Each run
writes a new owned child. Bounded providers do not establish gameplay acceptance.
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
MANIFEST=json.loads(Path(__file__).with_name('game_owner_matrix_emitter_15109fb8_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_OWNER_MATRIX_EMITTER_15109FB8_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_15109FB8';SRC='conker/src/game/generated_1368C0.c';ENTRY=0x15109FB8;OWNER='generated_1368C0';WORDS=227
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
BODY="extern f32 D_800A2568[][3];\nextern f32 D_800A25BC[][3];\nvoid func_1511490C(f32 matrix[4][4], u8 *owner);\nvoid func_150A7960(f32 matrix[4][4], f32 x, f32 y, f32 z,\n                   f32 *outX, f32 *outY, f32 *outZ);\n\n/* Emit weighted samples through the owner's rebuilt floating-point transform. */\nvoid func_15109FB8(u8 *effect) {\n    f32 remaining;\n    f32 matrix[4][4];\n    OwnerEffectVector1368C0 position;\n    OwnerEffectVector1368C0 start;\n    OwnerEffectVector1368C0 end;\n    OwnerEffectVector1368C0 reference;\n    OwnerEffectVector1368C0 direction;\n    f32 x, y, z;\n    f32 sample;\n    OwnerMatrixEmissionState1368C0 *state;\n    s32 segment;\n    f32 (*point)[3];\n\n    state = (OwnerMatrixEmissionState1368C0 *)(effect + 0x28);\n    state->phase += state->rate * D_800A251C * D_800BE9A4;\n    if (state->emitCallback != -1) {\n        while (state->phase > 1.0f) {\n            func_1511490C(matrix, state->owner);\n            remaining = func_150ADA68();\n            remaining = D_800A251C * remaining;\n            segment = 0;\n            while (D_800A2504[segment] < remaining) {\n                remaining -= D_800A2504[segment];\n                segment++;\n            }\n            sample = func_150ADA68();\n            point = &D_800A2568[segment];\n            x = point[0][0] + (point[1][0] - point[0][0]) * sample;\n            y = point[0][1] + (point[1][1] - point[0][1]) * sample;\n            z = point[0][2] + (point[1][2] - point[0][2]) * sample;\n            func_150A7960(matrix, x, y, z,\n                &position.xyz[0], &position.xyz[1], &position.xyz[2]);\n            func_150A7960(matrix, point[0][0], point[0][1], point[0][2],\n                &start.xyz[0], &start.xyz[1], &start.xyz[2]);\n            func_150A7960(matrix, point[1][0], point[1][1], point[1][2],\n                &end.xyz[0], &end.xyz[1], &end.xyz[2]);\n            func_150A7960(matrix, D_800A25BC[segment][0], D_800A25BC[segment][1], D_800A25BC[segment][2],\n                &reference.xyz[0], &reference.xyz[1], &reference.xyz[2]);\n            sample = func_150ADA68();\n            direction.xyz[0] = (reference.xyz[0] - end.xyz[0]) * sample + end.xyz[0] - start.xyz[0];\n            direction.xyz[1] = (reference.xyz[1] - end.xyz[1]) * sample + end.xyz[1] - start.xyz[1];\n            direction.xyz[2] = (reference.xyz[2] - end.xyz[2]) * sample + end.xyz[2] - start.xyz[2];\n            func_15145128(&direction.vector, &direction.vector, NULL, NULL);\n            D_80088C64[state->emitCallback](effect, &position, &start, &end, &reference, &direction);\n            state->phase -= 1.0f;\n        }\n    } else {\n        while (state->phase > 1.0f) {\n            state->phase -= 1.0f;\n        }\n    }\n    if (state->updateCallback != -1) {\n        D_80088C60[state->updateCallback](effect);\n    }\n}\n"
def recover(body):
    from tools.tests import game_owner_matrix_emitter_15109fb8_shared as shared
    return shared.recover_shared(body)
def compile_actual(source,label,complete=False):


    where=O/(label+'-make');target=where/'src/game/generated_1368C0.c.o';assert not where.exists();target.parent.mkdir(parents=True)


    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr


    rows=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]


    audit=json.loads((O/'owner-recipe-audit.json').read_text());old=audit['commands']


    assert len(rows)==3 and all([x.replace(audit['commands'][0][-2].split('/src/')[0],where.relative_to(C).as_posix()) for x in p]==q for p,q in zip(old,rows)),rows


    rows=[[source.relative_to(C).as_posix() if x=='src/game/generated_1368C0.c' else x for x in row] for row in rows];(O/(label+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')


    swaps={'asm/1368C0.s':(B/'conker/asm/1368C0.s').relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()}
    rows=[[Path(os.path.relpath(TOOLROOT/a[9:],C)).as_posix()if a.startswith('../tools/')else swaps.get(a,a)for a in row]for row in rows]
    for i,row in enumerate(rows if complete else rows[:1]):


        assert '>' not in row


        q=subprocess.run(row,cwd=C,capture_output=True,text=True);diagnostics=q.stdout+q.stderr


        (O/(label+'-'+str(i)+'-diagnostics.txt')).write_text(diagnostics);assert q.returncode==0,(label,i,diagnostics[-2500:])


    return Path(str(target)+'.compact')

def screen(body,label):


    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>'+str(WORDS)+'I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]


    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=WORDS,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists() and O.parent==(R/BUILD).resolve(),('Need a new owned task child',str(O))
    def live(item):n,allowed=item;assert sha(R/n) in allowed,('Live drift',n)
    def tool(item):n,d=item;assert sha(TOOLROOT/n)==d,('Tools drift',n)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for n,d in MANIFEST['required_frozen_inputs'].items():assert sha(B/n)==d,('Frozen drift',n)
    O.mkdir();master=(B/'conker/asm/1368C0.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x137468:0x1377f4]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    words=tuple(int(m[1],16)for m in re.finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',(O/'original-target.s').read_text()))
    assert len(words)==227 and struct.pack('>227I',*words)==blob
    geometry=rom[0x246fc4:0x2470cc];assert geometry.hex()==MANIFEST['geometry_hex'];(O/'original-geometry.bin').write_bytes(geometry)
    (O/'owner-recipe-audit.json').write_text(json.dumps(MANIFEST['owner_recipe'],indent=2)+'\n')
    image=(B/'conker/build/conker.us.elf').read_bytes()
    for row in MANIFEST['providers']:
        va=int(row['entry'],0);n=row['words']*4;data=rom[int(row['ROM'],0):int(row['ROM'],0)+n]
        assert hashlib.sha256(data).hexdigest()==row['sha256'];at=elf_slot_offset(image,va,n);assert image[at:at+n]==data
        (O/('original-'+row['role']+'-'+row['function']+'.bin')).write_bytes(data)
    at=elf_slot_offset(image,0x8008a554,4);assert struct.unpack_from('>I',image,at)[0]==ENTRY
    before=compile_actual(B/SRC,'before-v1',True);(O/'before-owner.o').write_bytes(before.read_bytes());assert before.with_suffix('').read_bytes()==(B/'conker/build/src/game/generated_1368C0.c.o').read_bytes()
    (O/'candidate-v10-named-state.txt').write_text(BODY);screen(BODY,'candidate-v10-named-state')
    from tools.tests import game_owner_matrix_emitter_15109fb8_normalize as normalize,game_owner_matrix_emitter_15109fb8_objects as objects
    normalize.main();objects.main()
    assert sha(O/'selected-source-v11.c')==MANIFEST['selected_source_sha256'] and sha(O/'selected-v13-generated.o')==MANIFEST['padded_owner_sha256'] and sha(O/'selected-guards-v13.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
