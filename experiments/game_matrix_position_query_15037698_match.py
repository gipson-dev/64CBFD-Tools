"""Recover the complete matrix mutation, angle query and coordinate acceptance."""
from pathlib import Path
import hashlib,json,os,re,shlex,struct,subprocess,sys
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();BUILD='conker/build/game-matrix-position-query-15037698-n236-private';B=R/BUILD/'baseline';O=Path(os.environ['CBFD_MATRIX_QUERY_OUT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.experiments.game_remaining_donor_candidates import function_span
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_15037698';SRC='conker/src/game/generated_64120.c';ENTRY=0x15037698;sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
DECLS='''typedef struct {
    f32 (*matrices)[4][4];
    u8 retained04[0x328];
} MatrixQueryActorSlot15037698;
extern MatrixQueryActorSlot15037698 D_800CC4A4[];

'''
BODY='/* Publish the original point only when its matrix-derived angle is accepted. */\ns32 func_15037698(s32 actorIndex, s32 sourceIndex, s32 basisIndex,\n                  f32 x, f32 y, f32 z, f32 *output,\n                  f32 limit, s32 bypass, s32 mode) {\n    f32 (*source)[4];\n    f32 (*basis)[4];\n    f32 work[10]; /* Angle result, retained orientation and position delta. */\n    f32 secondAngle;\n    s32 *actorIndexAddress = &actorIndex;\n    f32 unusedScratch[2]; /* Retain the retail scratch-frame extent. */\n\n    if (bypass) {\n        output[0] = x;\n        output[1] = y;\n        output[2] = z;\n        return 1;\n    }\n    basis = (f32 (*)[4])D_800CC4A4[(u32)*actorIndexAddress].matrices;\n    if (basis != NULL) {\n        source = basis + ((u32)sourceIndex << 2);\n        basis += (u32)basisIndex << 2;\n        basis[0][3] = basis[1][3] = basis[2][3] = 0.0f;\n        source[0][3] = 0.0f;\n        source[1][3] = 0.0f;\n        source[2][3] = 0.0f;\n        basis[3][3] = 1.0f;\n        source[3][3] = 1.0f;\n        work[4] = source[1][0];\n        work[5] = source[1][1];\n        work[6] = source[1][2];\n        work[7] = x - source[3][0];\n        work[8] = y - source[3][1];\n        work[9] = z - source[3][2];\n        func_15038468(&work[0], &secondAngle,\n            (work[7] * basis[0][0] + work[8] * basis[0][1]) + basis[0][2] * work[9],\n            (work[7] * basis[1][0] + work[8] * basis[1][1]) + basis[1][2] * work[9],\n            (work[7] * basis[2][0] + work[8] * basis[2][1]) + basis[2][2] * work[9], mode);\n        if (work[0] < limit && -limit < work[0]) {\n            output[0] = x;\n            output[1] = y;\n            output[2] = z;\n            return 1;\n        }\n    }\n    return 0;\n}'
SYMBOLS=dict(D_800CC4A4=0x800cc4a4,func_15038468=0x15038468)
def recover(body=BODY):
    text=(B/SRC).read_text();a,b=function_span(text,FN);assert text[a:b]=='s32 '+FN+'() {\n    return 0;\n}';return text[:a]+DECLS+body+text[b:]

def compile_actual(source,label):
    where=O/(label+'-make');target=where/'src/game/generated_64120.c.o';assert not where.exists();target.parent.mkdir(parents=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-dry-run.log')).write_text(q.stdout+q.stderr);assert q.returncode==0
    commands=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(commands)==3 and commands[0][0].endswith('/cc')
    name='src/game/generated_64120.c';args=[source.relative_to(C).as_posix()if a==name else a for a in commands[0]];assert all(x in args for x in('-O2','-g3','-mips2','-o32'))and not any('-Wo,'in x for x in args)
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);(O/(label+'-diagnostics.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stdout,q.stderr[-2200:]
    norm=re.sub(r'(?m)^(cfe: (?:Warning|Error) \d+:).*?, line \d+:',r'\1 <source-line>:',q.stderr);(O/(label+'-normalized-diagnostics.txt')).write_text(norm)
    (O/(label+'-commands.json')).write_text(json.dumps([args,*commands[1:]],indent=2)+'\n');return C/args[args.index('-o')+1]
def screen(body,label):
    path=O/(label+'-source.c');assert not path.exists();path.write_text(recover(body));raw=compile_actual(path,label);blob,refs=payload(raw,FN);words=bound_blob(blob,refs,SYMBOLS);truth=struct.unpack('>122I',(O/'original-target.bin').read_bytes())
    before=O/'before-owner.o';names=parse_object(before)[1];changed=[name for name in names if name!=FN and payload(before,name)!=payload(raw,name)];neighbors=len(names)-1-len(changed)
    row=dict(function=FN,label=label,body_words=len(words),retail_words=122,frame=(-words[0])&65535,direct_same_index_words=sum(a==b for a,b in zip(words,truth)),changed_raw_neighbors=changed,unchanged_raw_neighbors=neighbors,pools_unchanged=normalized_pools(before)==normalized_pools(raw),source_sha256=sha(path),raw_owner_sha256=sha(raw),raw_object=str(raw.relative_to(R)),source_installed=False,matching_credit=0)
    (O/(label+'-report.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disassembly.txt')).write_bytes(subprocess.check_output(['mips-linux-gnu-objdump','-dr','--disassemble='+FN,str(raw)]));print(json.dumps(row),flush=True);return row

def prepare_run():
    manifest=json.loads(Path(__file__).with_name('game_matrix_position_query_15037698_manifest.json').read_bytes())
    assert not O.exists()and O.parent==(R/BUILD).resolve()
    for path,allowed in manifest['live_inputs'].items():assert sha(R/path)in allowed,('Live input drift',path)
    for path,digest in manifest['task_files'].items():assert sha(TOOLROOT/path)==digest,('Task drift',path)
    for path,digest in manifest['fixture_files'].items():assert sha(TOOLROOT/path)==digest,('Fixture drift',path)
    O.mkdir();master=R/manifest['assembly'];source=master.read_text();a=source.index('glabel '+FN+'\n');b=source.index('endlabel '+FN,a)+len('endlabel '+FN);(O/'original-target.s').write_bytes((source[a:b]+'\n').encode())
    data=(R/'conker/conker.us.bin').read_bytes()[0x64b48:0x64d30];assert hashlib.sha256(data).hexdigest()==manifest['original_body_sha256'];(O/'original-target.bin').write_bytes(data)
    (O/'before-padded-owner.o').write_bytes((B/'conker/build/src/game/generated_64120.c.o').read_bytes())
    raw=compile_actual(B/SRC,'before');(O/'before-owner.o').write_bytes(raw.read_bytes())
    screen(BODY,'selected');(O/'selected-owner.o').write_bytes((O/'selected-make/src/game/generated_64120.c.o.compact').read_bytes());assert sha(O/'selected-source.c')==manifest['selected_source_sha256']
    from tools.tests import game_matrix_position_query_15037698_models as models
    from tools.tests import game_matrix_position_query_15037698_proof as proof
    from tools.tests import game_matrix_position_query_15037698_objects as objects
    models.prepare_fp();proof.main();objects.main()
    assert sha(O/'selected-generated.o')==manifest['padded_owner_sha256']and sha(O/'selected-guards.csv')==manifest['selected_guards_sha256']
if __name__=='__main__':prepare_run()
