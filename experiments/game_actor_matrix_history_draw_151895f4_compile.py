from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-actor-matrix-history-draw-151895f4-n179-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_actor_matrix_history_draw_151895f4_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);q=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256']and q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert q['all_inputs_valid']and q['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_actor_matrix_history_draw_151895f4_manifest.json').read_bytes()).hexdigest()
LIVE=q['source_installed'];C=R/'conker';O=Path(tempfile.mkdtemp(prefix='replay-'+q['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d;shutil.copyfile(src,O/n)

BODY="extern u8 D_800CC2D0[];\nextern Mtx *D_800DF7C0;\nextern u8 D_800DF7C4;\ns32 func_150849CC(u8 *, s32 *);\ns32 func_1503DA9C(u8 *, s32, s32, s32);\nGfx *func_1502C974(Gfx *, s32, s32, s32, s32);\n\n/* Draw the owner's matrix history with a temporary actor-state override. */\nGfx *func_151895F4(Gfx *cursor, ListNode15188A58 *draw, s16 view) {\n    s32 index;\n    s32 opacity;\n    u32 current;\n    s32 count;\n    s32 increment;\n    Gfx *next;\n    u8 step;\n    u8 stride;\n    s32 matrices;\n    s32 actorIndex;\n    s32 savedFlags;\n    s32 resolved;\n    s32 result;\n    s32 initialCount;\n    u32 page;\n    u32 start;\n\n    initialCount = draw->cleared;\n    if (initialCount == 0) {\n        return cursor;\n    }\n    result = func_150849CC(((u8 *)draw->key), &resolved);\n    func_1503DA9C(((u8 *)draw->key), result, resolved, 1);\n    stride = draw->kind;\n    step = draw->opacity;\n    matrices = func_1502DB20(((u8 *)draw->key)[4]);\n    page = D_800BE9C0;\n    start = page * (u32)matrices * stride;\n    actorIndex = (s32)((u32)((u8 *)draw->key) - (u32)D_800CC2D0) / 0x32C;\n    count = draw->cleared;\n    if (actorIndex >= 0 && actorIndex < 25) {\n        savedFlags = *(s32 *)(((u8 *)draw->key) + 0x94);\n        opacity = step * 96;\n        *(s32 *)(((u8 *)draw->key) + 0x94) = ((OwnerBufferNode15188810 *)draw)->cleared14;\n        index = 0;\n        increment = step << 5;\n        if (count > 0) {\n            current = start;\n            do {\n                D_800DF7C0 = (Mtx *)((u8 *)draw->buffer + (current << 6));\n                D_800DF7C4 = opacity >> 8;\n                next = func_1502C974(cursor, actorIndex, view, 4, 1);\n                index++;\n                opacity += increment;\n                current += matrices;\n                cursor = next;\n            } while (index != count);\n        }\n        *(s32 *)(((u8 *)draw->key) + 0x94) = savedFlags;\n    }\n    return cursor;\n}\n"
def source(body=BODY):
 before=(O/'before-source.c').read_text()
 old='s32 func_151895F4() {\n    return 0;\n}'
 assert before.count(old)==1
 return before.replace(old,body.rstrip())

"""Measure the untouched five-stage GLOBAL_ASM owner and private C candidates."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object

FN='func_151895F4';SOURCE='src/game/generated_1B5CC0.c'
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
 raw=O/(label+'-owner.o');raw.write_bytes(Path(str(target)+'.compact').read_bytes());data,refs=payload(raw,FN);syms={n:f[1]for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n};words=tuple(bound_blob(data,refs,syms));truth=struct.unpack('>108I',(O/('original-'+FN+'.bin')).read_bytes())
 row=dict(function=FN,label=label,words=len(words),retail_words=108,slot_words=108,alignment_words=0,frame_allocations=[(i,0x10000-(w&65535))for i,w in enumerate(words)if w>>16==0x27BD and w&32768],direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],exact=words==truth,actual_Make_commands=len(commands),full_owner_stages=3,source_installed=False,matching_credit=0,source_SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
 if body is None:assert target.read_bytes()==(O/'before-owner.o').read_bytes();row['raw_functions']=len(parse_object(raw)[1])
 else:row['raw_neighbors_unchanged']=same_functions(O/'baseline-recipe-owner.o',raw,{FN});row['literal_pools_unchanged']=normalized_pools(O/'baseline-recipe-owner.o')==normalized_pools(raw)
 (O/(label+'.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-commands.json')).write_text(json.dumps(recipe,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps({k:v for k,v in row.items()if k!='differences'}),flush=True);return row
if __name__=='__main__':evaluate('baseline-recipe',None)if sys.argv[1]=='baseline'else evaluate(sys.argv[1])
