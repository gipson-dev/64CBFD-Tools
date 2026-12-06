"""Complete owner-weighted emitter, its actual owner recipe and frozen replay gates.

Requires the prepared local frozen baseline and licensed retail ROM. Replays
write only to a fresh task child. Six guards have a closed address-alias proof;
native/caller helper providers are bounded contracts, not full game emulation.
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
MANIFEST=json.loads(Path(__file__).with_name('game_owner_weighted_emitter_151094fc_manifest.json').read_bytes())
BUILD=MANIFEST['build'];B=R/BUILD/'baseline'
O=Path(os.environ.get('CBFD_OWNER_WEIGHTED_EMITTER_151094FC_OUT',str(R/BUILD/'public-replay'))).resolve()
FN='func_151094FC';SRC='conker/src/game/generated_1368C0.c';ENTRY=0x151094fc;OWNER='generated_1368C0';WORDS=211
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}
BODY="\nextern f32 D_800A24B0[][3];\nextern f32 D_800A2504[];\nextern f32 D_800A251C;\nextern f32 D_800A2520[][3];\nextern f32 D_800BE9A4;\nextern void (*D_80088C60[])(u8 *);\nextern void (*D_80088C64[])(u8 *, f32 *, f32 *, f32 *, f32 *, f32 *);\nf32 func_150ADA68(void);\nvoid func_15143134(f32 *, f32 *, u8 *);\ns32 func_15145128(struct17 *, struct17 *, f32 *, f32 *);\n\n/* Emit weighted samples along the owner's transformed segment chain. */\nvoid func_151094FC(u8 *effect) {\n    f32 remaining;\n    u8 *owner;\n    f32 position[3];\n    f32 start[3];\n    f32 end[3];\n    f32 reference[3];\n    union { struct17 vector; f32 xyz[3]; } direction;\n    f32 local[3];\n    OwnerEmissionState1368C0 *state;\n    s32 segment;\n    f32 sample;\n    f32 (*point)[3];\n    u8 *matrix;\n\n    state = (OwnerEmissionState1368C0 *)(effect + 0x28);\n    owner = state->owner;\n    if (*(s32 *)owner == 0 || state->ownerId != owner[0x3B]) {\n        *(s16 *)(effect + 0x0E) = -1;\n        return;\n    }\n    state->phase += state->rate * D_800A251C * D_800BE9A4;\n    if (state->emitCallback != -1 && *(u8 **)(owner + 0x1D4) != NULL) {\n        while (state->phase > 1.0f) {\n            remaining = func_150ADA68() * D_800A251C;\n            segment = 0;\n            while (D_800A2504[segment] < remaining) {\n                remaining -= D_800A2504[segment];\n                segment++;\n            }\n            sample = func_150ADA68();\n            point = &D_800A24B0[segment];\n            local[0] = point[0][0] + (point[1][0] - point[0][0]) * sample;\n            local[1] = point[0][1] + (point[1][1] - point[0][1]) * sample;\n            local[2] = point[0][2] + (point[1][2] - point[0][2]) * sample;\n            matrix = *(u8 **)(owner + 0x1D4) + 0x240;\n            func_15143134(local, position, matrix);\n            func_15143134(point[0], start, matrix);\n            func_15143134(point[1], end, matrix);\n            func_15143134(D_800A2520[segment], reference, matrix);\n            sample = func_150ADA68();\n            direction.xyz[0] = (reference[0] - end[0]) * sample + end[0] - start[0];\n            direction.xyz[1] = (reference[1] - end[1]) * sample + end[1] - start[1];\n            direction.xyz[2] = (reference[2] - end[2]) * sample + end[2] - start[2];\n            func_15145128(&direction.vector, &direction.vector, NULL, NULL);\n            D_80088C64[state->emitCallback](effect, position, start, end, reference, direction.xyz);\n            state->phase -= 1.0f;\n        }\n    } else {\n        while (state->phase > 1.0f) {\n            state->phase -= 1.0f;\n        }\n    }\n    if (state->updateCallback != -1) {\n        D_80088C60[state->updateCallback](effect);\n    }\n}\n"
SOURCE_STATE='typedef struct {\n    u8 *owner;\n    u8 ownerId;\n    f32 phase;\n    f32 rate;\n    s8 updateCallback;\n    s8 emitCallback;\n} OwnerEmissionState1368C0;'
ORIGINAL_STATE='typedef struct {\n    u8 *owner;\n    u8 ownerId;\n    f32 zero;\n    f32 value;\n    s8 first, second;\n} OwnerStateValuePayload1368C0;'
def recover(body):
    text=(B/SRC).read_text();a,b=function_span(text,FN);prefix=text[:a]
    assert prefix.count(ORIGINAL_STATE)==1;prefix=prefix.replace(ORIGINAL_STATE,SOURCE_STATE)
    prefix=prefix.replace('OwnerStateValuePayload1368C0 payload;','OwnerEmissionState1368C0 payload;')
    for old,new in(('payload.zero','payload.phase'),('payload.value','payload.rate'),('payload.first','payload.updateCallback'),('payload.second','payload.emitCallback')):prefix=prefix.replace(old,new)
    return prefix+body+text[b:]

def compile_actual(source,label,complete=False):
    where=O/(label+'-make');target=where/'src/game/generated_1368C0.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','--no-print-directory','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(line) for line in q.stdout.replace('\\\n','').splitlines() if line and not line.startswith('rm ')]
    audit=json.loads((O/'owner-recipe-audit.json').read_text());old=audit['commands']
    assert len(rows)==3 and all([x.replace(audit['commands'][0][-2].split('/src/')[0],where.relative_to(C).as_posix()) for x in p]==q for p,q in zip(old,rows)),rows
    rows=[[source.relative_to(C).as_posix() if x=='src/game/generated_1368C0.c' else x for x in row] for row in rows];(O/(label+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')
    swaps={'asm/1368C0.s':(B/'conker/asm/1368C0.s').relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()}
    rows=[[Path(os.path.relpath(TOOLROOT/a[9:],C)).as_posix()if a.startswith('../tools/')else swaps.get(a,a)for a in row]for row in rows]
    (O/(label+'-commands.json')).write_text(json.dumps(rows,indent=2)+'\n')
    for i,row in enumerate(rows if complete else rows[:1]):
        assert '>' not in row
        q=subprocess.run(row,cwd=C,capture_output=True,text=True);diagnostics=q.stdout+q.stderr
        (O/(label+'-'+str(i)+'-diagnostics.txt')).write_text(diagnostics);assert q.returncode==0,(label,i,diagnostics[-2500:])
    return Path(str(target)+'.compact')

def screen(body,label):
    source=O/(label+'-source.c');assert not source.exists();source.write_text(recover(body));obj=compile_actual(source,label);blob,refs=payload(obj,FN);words=tuple(bound_blob(blob,refs,SYMBOLS));truth=struct.unpack('>'+str(WORDS)+'I',(O/'original-target.bin').read_bytes());before=O/'before-owner.o';names=parse_object(before)[1];changed=[n for n in names if n!=FN and payload(before,n)!=payload(obj,n)]
    (O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(obj)]));row=dict(function=FN,label=label,raw_words=len(words),retail_words=WORDS,frame=(-words[0])&65535,same_index_words=sum(a==b for a,b in zip(words,truth)),raw_byte_exact=words==truth,unchanged_raw_neighbors=len(names)-1-len(changed),changed_raw_neighbors=changed,pools_unchanged=normalized_pools(before)==normalized_pools(obj),raw_object=obj.relative_to(R).as_posix(),source_sha256=sha(source),raw_owner_sha256=sha(obj),source_installed=False,matching_credit=0);(O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True);return row


def prepare_run():
    assert not O.exists()and O.parent==(R/BUILD).resolve(),('Need a new owned task child',str(O))
    def live(item):n,allowed=item;assert sha(R/n)in allowed,('Live input drift',n)
    def tool(item):n,d=item;assert sha(TOOLROOT/n)==d,('Tools input drift',n)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    for n,d in MANIFEST['required_frozen_inputs'].items():assert sha(B/n)==d,('Frozen input drift',n)
    O.mkdir();master=(B/'conker/asm/1368C0.s').read_text();a=master.index('glabel '+FN+'\n');b=master.index('endlabel '+FN,a)+len('endlabel '+FN)
    (O/'original-target.s').write_text(master[a:b]+'\n');rom=(R/'conker/conker.us.bin').read_bytes();blob=rom[0x1369ac:0x136cf8]
    assert hashlib.sha256(blob).hexdigest()==MANIFEST['original_body_sha256'];(O/'original-target.bin').write_bytes(blob)
    from tools.tests import game_owner_weighted_emitter_151094fc_models as model
    geometry=rom[0x246f70:0x247028];seed=model.fixture(model.Case());assert geometry==bytes(seed[model.POINTS+j]for j in range(184))and hashlib.sha256(geometry).hexdigest()==MANIFEST['geometry_ROM_sha256']
    (O/'owner-recipe-audit.json').write_text(json.dumps(MANIFEST['owner_recipe'],indent=2)+'\n')
    image=(B/'conker/build/conker.us.elf').read_bytes()
    for name,row in MANIFEST['providers'].items():
        va=int(row['entry'],0);n=row['words']*4;at=int(row['ROM'],0);data=rom[at:at+n]
        assert hashlib.sha256(data).hexdigest()==row['retail_sha256'];slot=elf_slot_offset(image,va,n);assert image[slot:slot+n]==data
        (O/('original-provider-'+name+'.bin')).write_bytes(data)
    assert SYMBOLS['D_800A251C']==SYMBOLS['D_800A2504']+24 and SYMBOLS['D_80088C64']==SYMBOLS['D_80088C60']+4
    registry=elf_slot_offset(image,0x8008a550,4);assert int.from_bytes(image[registry:registry+4],'big')==ENTRY
    before=compile_actual(B/SRC,'before-v1',True);(O/'before-owner.o').write_bytes(before.read_bytes());assert before.with_suffix('').read_bytes()==(B/'conker/build/src/game/generated_1368C0.c.o').read_bytes()
    (O/'candidate-v14.txt').write_text(BODY);screen(BODY,'candidate-v14')
    from tools.tests import game_owner_weighted_emitter_151094fc_normalize as normalize
    from tools.tests import game_owner_weighted_emitter_151094fc_proof as proof
    from tools.tests import game_owner_weighted_emitter_151094fc_objects as objects
    normalize.main();proof.main();objects.main()
    assert sha(O/'selected-source-v3.c')==MANIFEST['selected_source_sha256']and sha(O/'selected-v2-generated.o')==MANIFEST['padded_owner_sha256']and sha(O/'selected-guards-v2.csv')==MANIFEST['guards_sha256']
if __name__=='__main__':prepare_run()
