from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-interpolated-vertex-emitter-1500b1f4-n182-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_interpolated_vertex_emitter_1500b1f4_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);q=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256']and q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert q['all_inputs_valid']and q['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_interpolated_vertex_emitter_1500b1f4_manifest.json').read_bytes()).hexdigest()
LIVE=q['source_installed'];C=R/'conker';O=Path(tempfile.mkdtemp(prefix='replay-'+q['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d;(O/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,O/n)

TYPES='typedef struct {\n    const s16 *first;\n    const s16 *second;\n    const s16 *third;\n} InterpolationPoints36680;\nextern const f32 D_80095C64[12][2];\n'
BODY='/* Emit weighted vertices from three points, advancing the vertex index.\n * The callback descriptor supplies count (0..12) and three signed xyz points.\n * Preserve the retail nonzero/equality loop and reload points after each emit.\n * The existing unprototyped publisher takes nine promoted argument words; its\n * x coordinate is canonical signed16, while y/z travel as full truncations.\n */\ns32 func_1500B1F4(s16 count, u8 flags, s32 channel, s32 texture,\n                   s32 vertexIndex, const InterpolationPoints36680 *points) {\n    u32 index = 0;\n    const f32 (*weights)[2];\n    const s16 *first;\n    const s16 *second;\n    const s16 *third;\n    f32 edge, blend;\n    f32 baseX, baseY, baseZ;\n    s16 x;\n    s32 y, z;\n\n    if (count != 0) {\n        weights = D_80095C64;\n        do {\n            first = points->first;\n            second = points->second;\n            third = points->third;\n            edge = (*weights)[0];\n            blend = (*weights)[1];\n            baseX = (f32)(second[0] - first[0]) * edge + (f32)first[0];\n            baseY = (f32)(second[1] - first[1]) * edge + (f32)first[1];\n            x = (s32)(((f32)third[0] - baseX) * blend + baseX);\n            y = (s32)(((f32)third[1] - baseY) * blend + baseY);\n            baseZ = (f32)(second[2] - first[2]) * edge + (f32)first[2];\n            z = (s32)(((f32)third[2] - baseZ) * blend + baseZ);\n            vertexIndex = func_1500AF08(vertexIndex, channel, texture,\n                                      x, y, z, 128, flags, vertexIndex);\n            index++;\n            weights++;\n        } while (index != (u32)(s32)count);\n    }\n    return vertexIndex;\n}\n'
def source(body=BODY):
 before=(O/'before-source.c').read_text()
 old='/* Non-matching C placeholders for asm/nonmatchings/game_36680/func_1500B1F4.s. */\ns32 func_1500B1F4() {\n    return 0;\n}';assert before.count(old)==1
 before=before.replace('s32 func_1500B1F4();\n','',1)
 before=before.replace('/* Generated placeholder declarations. */',TYPES+'\n/* Generated placeholder declarations. */',1)
 return before.replace(old,body.rstrip())

"""Measure the untouched five-stage GLOBAL_ASM owner and private C candidates."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object

FN='func_1500B1F4';SOURCE='src/game_36680.c'
def evaluate(label,body=BODY):
 p=O/(label+'-source.c');p.write_text((O/'before-source.c').read_text()if body is None else source(body));build=O/(label+'-make');target=build/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr;(O/(label+'-recipe.txt')).write_text(q.stdout+q.stderr)
 recipe=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(recipe)==5,recipe
 assert recipe[0][:2]==['python3','../tools/asm-processor/asm_processor.py'] and recipe[1][0]=='../ido/ido5.3_recomp/cc' and '--post-process'in recipe[2] and recipe[3][1]=='../tools/pad_c_object.py' and recipe[4][0]=='mips-linux-gnu-as'
 assert all(x in recipe[1]for x in('-O2','-g3','-mips2','-o32'))
 recipe=[[p.relative_to(C).as_posix()if x==SOURCE else x for x in row]for row in recipe]
 prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
 recipe=[[prefix+x[len('../tools'):]if x.startswith('../tools/')else x for x in row]for row in recipe]
 commands=recipe if body is None else recipe[:3]
 mk=O/(label+'-actual.mk');rows=[]
 for row in commands:
  rows.append('\t'+' '.join(x if x=='>'else shlex.quote(x)for x in row)+'\n')
 mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join(rows));q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/(label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 raw=O/(label+'-owner.o');raw.write_bytes(Path(str(target)+'.compact').read_bytes());data,refs=payload(raw,FN);syms={n:f[1]for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n};words=tuple(bound_blob(data,refs,syms));truth=struct.unpack('>111I',(O/('original-'+FN+'.bin')).read_bytes())
 row=dict(function=FN,label=label,words=len(words),retail_words=111,slot_words=111,alignment_words=0,frame_allocations=[(i,0x10000-(w&65535))for i,w in enumerate(words)if w>>16==0x27BD and w&32768],direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],exact=words==truth,actual_Make_commands=len(commands),full_owner_stages=5,source_installed=False,matching_credit=0,source_SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
 if body is None:assert target.read_bytes()==(O/'before-owner.o').read_bytes();row['raw_functions']=len(parse_object(raw)[1])
 else:row['raw_neighbors_unchanged']=same_functions(O/'baseline-recipe-owner.o',raw,{FN});row['literal_pools_unchanged']=normalized_pools(O/'baseline-recipe-owner.o')==normalized_pools(raw)
 (O/(label+'.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-commands.json')).write_text(json.dumps(recipe,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps({k:v for k,v in row.items()if k!='differences'}),flush=True);return row
if __name__=='__main__':evaluate('baseline-recipe',None)if sys.argv[1]=='baseline'else evaluate(sys.argv[1])
