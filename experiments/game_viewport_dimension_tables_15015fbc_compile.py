from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-viewport-dimension-tables-15015fbc-n181-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_viewport_dimension_tables_15015fbc_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);q=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256']and q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert q['all_inputs_valid']and q['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_viewport_dimension_tables_15015fbc_manifest.json').read_bytes()).hexdigest()
LIVE=q['source_installed'];C=R/'conker';O=Path(tempfile.mkdtemp(prefix='replay-'+q['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d;(O/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,O/n)

BODY='extern s32 D_800BE658, D_800BE65C, D_800BE660;\nextern s16 D_800BE668[];\n\n/* Set the screen dimensions, subview dimensions and viewport center table. */\ns32 func_15015FBC(s32 width, s32 height) {\n    s32 *widths;\n    s32 *heights;\n    s32 halfWidth, halfHeight, quarterWidth, quarterHeight;\n    s16 threeQuarterWidth, threeQuarterHeight;\n    s16 *points;\n\n    D_800BE638 = width;\n    D_800BE650 = height;\n    widths = D_800BE63C;\n    heights = D_800BE654;\n    do {\n        widths[0] = width;\n        heights[0] = height;\n        if ((u32)heights < (u32)&D_800BE660) {\n            if ((u32)heights >= (u32)&D_800BE658) {\n                widths[0] = width >> 1;\n            }\n            if ((u32)heights >= (u32)D_800BE654) {\n                heights[0] >>= 1;\n            }\n        }\n        widths[1] = width;\n        heights[1] = height;\n        if ((u32)heights < (u32)&D_800BE65C) {\n            if ((u32)heights >= (u32)D_800BE654) {\n                widths[1] = width >> 1;\n            }\n            if ((u32)heights >= (u32)&D_800BE650) {\n                heights[1] >>= 1;\n            }\n        }\n        heights += 2;\n        widths += 2;\n    } while (heights != D_800BE654 + 4);\n\n    quarterHeight = height >> 2;\n    threeQuarterHeight = quarterHeight * 3;\n    quarterWidth = width >> 2;\n    halfWidth = width >> 1;\n    halfHeight = height >> 1;\n    points = D_800BE668;\n    points[0] = halfWidth; points[1] = halfHeight;\n    points[2] = halfWidth; points[3] = halfHeight;\n    points[4] = halfWidth; points[5] = halfHeight;\n    points[6] = halfWidth; points[7] = halfHeight;\n    threeQuarterWidth = quarterWidth * 3;\n    points[8] = halfWidth; points[9] = halfHeight;\n    points[10] = halfWidth; points[11] = quarterHeight;\n    points[12] = halfWidth; points[13] = threeQuarterHeight;\n    points[14] = halfWidth; points[15] = halfHeight;\n    points[16] = 0; points[17] = 0;\n    points[18] = 0; points[19] = 0;\n    points[20] = quarterWidth; points[21] = quarterHeight;\n    points[22] = threeQuarterWidth; points[23] = quarterHeight;\n    points[24] = halfWidth; points[25] = threeQuarterHeight;\n    points[26] = halfWidth; points[27] = halfHeight;\n    points[28] = 0; points[29] = 0;\n    points[30] = quarterWidth; points[31] = quarterHeight;\n    points[32] = threeQuarterWidth; points[33] = quarterHeight;\n    points[34] = quarterWidth; points[35] = threeQuarterHeight;\n    points[36] = threeQuarterWidth; points[37] = threeQuarterHeight;\n    points[38] = halfWidth; points[39] = halfHeight;\n    return halfWidth;\n}\n'
def source(body=BODY):
 before=(O/'before-source.c').read_text();at=before.index('/* Non-matching C placeholders for asm/nonmatchings/game_433F0/func_15015FBC.s. */')
 prefix=before[:at].replace('/* Generated placeholder declarations. */\ns32 func_15015FBC();\n/* End generated placeholder declarations. */\n\n','')
 return prefix+body.rstrip()+'\n'

"""Measure the two-function viewport owner through its stock three-stage recipe."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object

FN='func_15015FBC';SOURCE='src/game_433F0.c'
def evaluate(label,body=BODY):
 p=O/(label+'-source.c');p.write_text((O/'before-source.c').read_text()if body is None else source(body));build=O/(label+'-make');target=build/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr;(O/(label+'-recipe.txt')).write_text(q.stdout+q.stderr)
 recipe=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(recipe)==3,recipe
 assert recipe[0][0]=='../ido/ido5.3_recomp/cc' and recipe[1][1]=='../tools/pad_c_object.py' and recipe[2][0]=='mips-linux-gnu-as'
 assert all(x in recipe[0]for x in('-O2','-g3','-mips2','-o32'))
 recipe=[[p.relative_to(C).as_posix()if x==SOURCE else x for x in row]for row in recipe]
 prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
 recipe=[[prefix+x[len('../tools'):]if x.startswith('../tools/')else x for x in row]for row in recipe]
 commands=recipe if body is None else recipe[:1]
 mk=O/(label+'-actual.mk');rows=[]
 for row in commands:
  rows.append('\t'+' '.join(x if x=='>'else shlex.quote(x)for x in row)+'\n')
 mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join(rows));q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/(label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 raw=O/(label+'-owner.o');raw.write_bytes(Path(str(target)+'.compact').read_bytes());data,refs=payload(raw,FN);syms={n:f[1]for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n};words=tuple(bound_blob(data,refs,syms));truth=struct.unpack('>106I',(O/('original-'+FN+'.bin')).read_bytes())
 row=dict(function=FN,label=label,words=len(words),retail_words=106,slot_words=109,alignment_words=3,frame_allocations=[(i,0x10000-(w&65535))for i,w in enumerate(words)if w>>16==0x27BD and w&32768],direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],exact=words==truth,actual_Make_commands=len(commands),full_owner_stages=3,source_installed=False,matching_credit=0,source_SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
 if body is None:assert target.read_bytes()==(O/'before-owner.o').read_bytes();row['raw_functions']=len(parse_object(raw)[1])
 else:row['raw_neighbors_unchanged']=same_functions(O/'baseline-recipe-owner.o',raw,{FN});row['literal_pools_unchanged']=normalized_pools(O/'baseline-recipe-owner.o')==normalized_pools(raw)
 (O/(label+'.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-commands.json')).write_text(json.dumps(recipe,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps({k:v for k,v in row.items()if k!='differences'}),flush=True);return row
if __name__=='__main__':evaluate('baseline-recipe',None)if sys.argv[1]=='baseline'else evaluate(sys.argv[1])
