"""Complete two-segment particle emitter and four instruction-derived guards.

Replay writes a fresh owned child and requires its immutable prepared baseline
and licensed ROM. Raw null-matrix A1 is an explicitly proved o32 dead clobber;
the normalized object is literal retail. Bounded providers are not gameplay.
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
MANIFEST=json.loads(Path(__file__).with_name('game_two_segment_particle_emitter_1510a40c_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_TWO_SEGMENT_PARTICLE_EMITTER_1510A40C_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_1510A40C';SRC='conker/src/game/generated_1368C0.c';ENTRY=0x1510A40C;OWNER='generated_1368C0';WORDS=281
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
BODY="extern f32 D_800A2604[3], D_800A2610[3];\nextern f32 D_800A261C[3], D_800A2628[3];\nextern f32 D_800A268C, D_800A2690, D_800A2694;\n\n/* Emit particles from two cached transforms while consuming the owner's phase. */\nvoid func_1510A40C(u8 *effect) {\n    f32 speedScale;\n    f32 sample;\n    OwnerEffectVector1368C0 origins[2];\n    OwnerEffectVector1368C0 directions[2];\n    f32 speed;\n    SampledParticleDescriptor1368C0 particle;\n    f32 extra;\n    OwnerParticleEmissionState1368C0 *state;\n    u8 *owner;\n    u8 *matrix;\n    u8 *created;\n    u32 selected;\n\n    state = (OwnerParticleEmissionState1368C0 *)(effect + 0x28);\n    owner = state->owner;\n    if (*(s32 *)owner == 0 || state->ownerId != owner[0x3B]) {\n        *(s16 *)(effect + 0x0E) = -1;\n        return;\n    }\n    sample = func_150ADA68();\n    state->phase += (state->baseRate + sample * state->rateRange) * D_800BE9A4;\n    if (state->phase > 1.0f && (matrix = *(u8 **)(owner + 0x1D4)) != NULL) {\n        owner = matrix + 0x240;\n        func_15143134(D_800A2604, origins[0].xyz, owner);\n        func_15143134(D_800A2610, origins[1].xyz, owner);\n        func_15143134(D_800A261C, directions[0].xyz, owner);\n        func_15143134(D_800A2628, directions[1].xyz, owner);\n        directions[0].xyz[0] -= origins[0].xyz[0];\n        directions[0].xyz[1] -= origins[0].xyz[1];\n        directions[0].xyz[2] -= origins[0].xyz[2];\n        directions[1].xyz[0] -= origins[1].xyz[0];\n        directions[1].xyz[1] -= origins[1].xyz[1];\n        directions[1].xyz[2] -= origins[1].xyz[2];\n        extra = D_800A268C;\n        particle.paletteIndex = 0x29;\n        particle.code08 = 0xE03;\n        particle.flags00 = 0x200005;\n        particle.value1E = 25;\n        particle.value20 = 10;\n        particle.flags58 = 0xCE05;\n        particle.value60 = 3;\n        particle.value61 = 3;\n        particle.value62 = 16;\n        particle.value63 = -1;\n        particle.value64 = -1;\n        particle.flags04 = 0;\n        particle.zero0C = 0;\n        particle.zero10 = 0;\n        particle.value65 = 0;\n        particle.value22 = 25;\n        particle.rgba14[0] = 221;\n        particle.rgba14[1] = 211;\n        particle.rgba14[2] = 205;\n        particle.rgba14[3] = 255;\n        particle.rgba18[0] = 87;\n        particle.rgba18[1] = 85;\n        particle.rgba18[2] = 90;\n        particle.rgba18[3] = 255;\n        particle.value1C = 255;\n        particle.scale = D_800A2690;\n        speedScale = D_800A2694;\n        particle.velocity.x = 0.0f;\n        particle.velocity.y = 0.0f;\n        particle.velocity.z = 0.0f;\n        particle.parameter = 0.0f;\n        do {\n            if (func_150ADA20() & 1) {\n                particle.flags58 |= 0x40;\n            } else {\n                particle.flags58 &= ~0x40;\n            }\n            if (func_150ADA20() & 1) {\n                particle.flags58 |= 0x80;\n            } else {\n                particle.flags58 &= ~0x80;\n            }\n            selected = (func_150ADA20() & 1) != 0;\n            speed = (func_150ADA68() * 203.0f + 96.0f) * speedScale;\n            particle.lifetime = (func_150ADA20() & 15) + 20;\n            particle.extentX = particle.extentY = func_150ADA68() * 60.0f + 60.0f;\n            particle.position = origins[selected].composite;\n            particle.acceleration.x = directions[selected].xyz[0] * speed;\n            particle.acceleration.y = directions[selected].xyz[1] * speed;\n            particle.acceleration.z = directions[selected].xyz[2] * speed;\n            created = (u8 *)func_15130374(&particle, 1, 4, effect[0xC], effect[1]);\n            if (created != NULL) {\n                memcpy(created + 0xA8, &extra, sizeof(extra));\n            }\n            state->phase -= 1.0f;\n        } while (state->phase > 1.0f);\n    } else {\n        while (state->phase > 1.0f) {\n            state->phase -= 1.0f;\n        }\n    }\n}"
def recover(body):
    from tools.tests import game_two_segment_particle_emitter_1510a40c_shared as shared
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
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Need a fresh owned task child',str(O))
    def live(item):n,allowed=item;assert sha(R/n)in allowed,('Live drift',n)
    def tool(item):n,d=item;assert sha(TOOLROOT/n)==d,('Tools drift',n)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for n,d in MANIFEST['required_frozen_inputs'].items():assert sha(B/n)==d,('Frozen drift',n)
    O.mkdir();master=(B/'conker/asm/1368C0.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x1378bc:0x137d20]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    words=tuple(int(m[1],16)for m in re.finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',(O/'original-target.s').read_text()));assert len(words)==281 and struct.pack('>281I',*words)==blob
    geometry=rom[0x2470c4:0x247158];assert geometry.hex()==MANIFEST['geometry_hex'];(O/'original-geometry.bin').write_bytes(geometry)
    (O/'owner-recipe-audit.json').write_text(json.dumps(MANIFEST['owner_recipe'],indent=2)+'\n');image=(B/'conker/build/conker.us.elf').read_bytes()
    for row in MANIFEST['providers']:
        va=int(row['entry'],0);n=row['words']*4;offset=int(row['ROM'],0);data=rom[offset:offset+n];assert hashlib.sha256(data).hexdigest()==row['sha256'];at=elf_slot_offset(image,va,n);assert image[at:at+n]==data
        (O/('original-'+row['role']+'-'+row['function']+'.bin')).write_bytes(data)
    assert struct.unpack_from('>I',image,elf_slot_offset(image,0x8008a558,4))[0]==ENTRY
    before=compile_actual(B/SRC,'before-v1',True);(O/'before-owner.o').write_bytes(before.read_bytes());assert before.with_suffix('').read_bytes()==(B/'conker/build/src/game/generated_1368C0.c.o').read_bytes()
    screen(BODY,'candidate-v14-named-state')
    from tools.tests import game_two_segment_particle_emitter_1510a40c_normalize as normalize,game_two_segment_particle_emitter_1510a40c_objects as objects
    normalize.main();objects.main()
    assert sha(O/'selected-source-v16.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-v17-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards-v17.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
