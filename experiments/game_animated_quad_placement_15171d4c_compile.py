from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-animated-quad-placement-15171d4c-n180-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_animated_quad_placement_15171d4c_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);q=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256']and q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert q['all_inputs_valid']and q['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_animated_quad_placement_15171d4c_manifest.json').read_bytes()).hexdigest()
LIVE=q['source_installed'];C=R/'conker';O=Path(tempfile.mkdtemp(prefix='replay-'+q['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d;(O/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,O/n)

BODY='extern u8 *D_8008CA4C[];\ns32 func_15172B20(Vtx *, f32, f32, f32, f32, s32, s32, u8);\nvoid func_1516972C(struct102 *);\n\n/* Create an animated quad and place it on the ground or in the XZ plane. */\nvoid func_15171D4C(f32 x, f32 y, f32 z, s16 lifetime, u16 color,\n                   u8 imageIndex, f32 angle, s32 radius, s32 scale,\n                   s32 flags, s32 frameStep, s32 alternate, u8 slot,\n                   s32 context) {\n    QuadEffect19F150 *record;\n    f32 extent;\n    s32 scaleValue;\n    u32 width;\n\n    record = func_15171CA0(lifetime, color, imageIndex, flags,\n                          frameStep, alternate, slot, context);\n    if (record != NULL) {\n        scaleValue = scale;\n        if ((flags & 2) == 0) {\n            if (func_15172B20(record->vertices, x, y, z, angle, radius, scaleValue,\n                             *(u16 *)(D_8008CA4C[record->imageIndex] + 6)) == 0) {\n                func_1516972C((struct102 *)record);\n            }\n        } else {\n            extent = (f32)scaleValue;\n            record->vertices[0].v.ob[1] = record->vertices[1].v.ob[1] =\n                record->vertices[2].v.ob[1] = record->vertices[3].v.ob[1] = (s32)y;\n            record->vertices[0].v.ob[0] = record->vertices[3].v.ob[0] = (s32)(x - extent);\n            record->vertices[3].v.tc[0] = 0x2000;\n            record->vertices[1].v.ob[0] = record->vertices[2].v.ob[0] = (s32)(extent + x);\n            record->vertices[0].v.tc[0] = record->vertices[3].v.tc[0];\n            record->vertices[0].v.ob[2] = record->vertices[1].v.ob[2] = (s32)(z - extent);\n            record->vertices[2].v.ob[2] = record->vertices[3].v.ob[2] = (s32)(extent + z);\n            width = *(u16 *)(D_8008CA4C[imageIndex] + 6);\n            record->vertices[1].v.tc[1] = 0x2000;\n            record->vertices[1].v.tc[0] = record->vertices[2].v.tc[0] =\n                (width + 0x100) << 5;\n            record->vertices[0].v.tc[1] = record->vertices[1].v.tc[1];\n            record->vertices[2].v.tc[1] = record->vertices[3].v.tc[1] =\n                (*(u16 *)(D_8008CA4C[imageIndex] + 8) + 0x100) << 5;\n        }\n    }\n}\n'
def source(body=BODY):
 before=(O/'before-source.c').read_text();old='s32 func_15171D4C() {\n    return 0;\n}';assert before.count(old)==1;return before.replace(old,body.rstrip())

"""Measure the untouched five-stage GLOBAL_ASM owner and private C candidates."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object

FN='func_15171D4C';SOURCE='src/game/generated_19F150.c'
def evaluate(label,body=BODY):
 p=O/(label+'-source.c');p.write_text((O/'before-source.c').read_text()if body is None else source(body));build=O/(label+'-make');target=build/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr;(O/(label+'-recipe.txt')).write_text(q.stdout+q.stderr)
 recipe=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(recipe)==3,recipe
 assert recipe[0][0]=='../ido/ido5.3_recomp/cc' and recipe[1][1]=='../tools/pad_generated_object.py' and recipe[2][0]=='mips-linux-gnu-as'
 assert all(x in recipe[0]for x in('-O2','-g3','-mips2','-o32'))
 recipe=[[p.relative_to(C).as_posix()if x==SOURCE else x for x in row]for row in recipe]
 prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
 recipe=[[prefix+x[len('../tools'):]if x.startswith('../tools/')else x for x in row]for row in recipe]
 commands=recipe if body is None else recipe[:1]
 mk=O/(label+'-actual.mk');rows=[]
 for row in commands:
  rows.append('\t'+' '.join(x if x=='>'else shlex.quote(x)for x in row)+'\n')
 mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join(rows));q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/(label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 raw=O/(label+'-owner.o');raw.write_bytes(Path(str(target)+'.compact').read_bytes());data,refs=payload(raw,FN);syms={n:f[1]for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n};words=tuple(bound_blob(data,refs,syms));truth=struct.unpack('>110I',(O/('original-'+FN+'.bin')).read_bytes())
 row=dict(function=FN,label=label,words=len(words),retail_words=110,slot_words=110,alignment_words=0,frame_allocations=[(i,0x10000-(w&65535))for i,w in enumerate(words)if w>>16==0x27BD and w&32768],direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],exact=words==truth,actual_Make_commands=len(commands),full_owner_stages=3,source_installed=False,matching_credit=0,source_SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
 if body is None:assert target.read_bytes()==(O/'before-owner.o').read_bytes();row['raw_functions']=len(parse_object(raw)[1])
 else:row['raw_neighbors_unchanged']=same_functions(O/'baseline-recipe-owner.o',raw,{FN});row['literal_pools_unchanged']=normalized_pools(O/'baseline-recipe-owner.o')==normalized_pools(raw)
 (O/(label+'.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-commands.json')).write_text(json.dumps(recipe,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps({k:v for k,v in row.items()if k!='differences'}),flush=True);return row
if __name__=='__main__':evaluate('baseline-recipe',None)if sys.argv[1]=='baseline'else evaluate(sys.argv[1])
