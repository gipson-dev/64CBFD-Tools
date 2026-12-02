from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-record-actor-mask-dispatch-15114188-n178-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_record_actor_mask_dispatch_15114188_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);q=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256']and q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert q['all_inputs_valid']and q['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_record_actor_mask_dispatch_15114188_manifest.json').read_bytes()).hexdigest()
LIVE=q['source_installed'];C=R/'conker';O=Path(tempfile.mkdtemp(prefix='replay-'+q['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d;shutil.copyfile(src,O/n)

BODY="typedef void (*RecordActorCallback13D350)(u8 *, u8 *, u8 *);\nextern u8 D_800CC2D0[];\nvoid func_1511473C(u8 *, s32);\n\n/* Consume pending actor bits and synchronize each selected actor.\n * Keep the live record base in the optional callback's third argument. */\nvoid func_15114188(void) {\n    s32 recordIndex = 0;\n    s32 actorIndex;\n    u8 *record;\n    RecordActorCallback13D350 callback;\n\n    if (D_800DBEF0 > 0) {\n        do {\n            if (D_800DBF94[recordIndex] != 0) {\n                for (actorIndex = 0;\n                     actorIndex < 25 && D_800DBF94[recordIndex] != 0;\n                     actorIndex++) {\n                    if (D_800DBF94[recordIndex] & (1U << actorIndex)) {\n                        D_800DBF94[recordIndex] ^= 1U << actorIndex;\n                        record = D_800DBEF4 + recordIndex * 0xA0;\n                        callback = *(RecordActorCallback13D350 *)(record + 0x78);\n                        if (callback != 0 && (record[0x92] != 0 ||\n                            D_800CC2D0[actorIndex * 0x32C + 0x127] != 0xFF)) {\n                            callback(record, D_800CC2D0 + actorIndex * 0x32C, D_800DBEF4);\n                        }\n                        record = D_800DBEF4 + recordIndex * 0xA0;\n                        if ((record[0x4F] & 4) == 4 && !(record[0x4F] & 8)) {\n                            func_1511473C(D_800CC2D0 + actorIndex * 0x32C, recordIndex);\n                        }\n                    }\n                }\n                record = D_800DBEF4 + recordIndex * 0xA0;\n                record[0x4F] &= ~0x8C;\n            }\n            recordIndex++;\n        } while (recordIndex < D_800DBEF0);\n    }\n}\n"
def source(body=BODY):
 old=(O/'before-source.c').read_text();needle='s32 func_15114188() {\n    return 0;\n}';assert old.count(needle)==1;return old.replace(needle,body.rstrip())

"""Measure the untouched five-stage GLOBAL_ASM owner and private C candidates."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object

FN='func_15114188';SOURCE='src/game/generated_13D350.c'
def evaluate(label,body=BODY):
 p=O/(label+'-source.c');p.write_text((O/'before-source.c').read_text()if body is None else source(body));build=O/(label+'-make');target=build/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr;(O/(label+'-recipe.txt')).write_text(q.stdout+q.stderr)
 recipe=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')];assert len(recipe)==5,recipe
 assert recipe[0][:2]==['python3','../tools/asm-processor/asm_processor.py'] and recipe[1][0]=='../ido/ido5.3_recomp/cc' and '--post-process'in recipe[2] and recipe[3][1]=='../tools/pad_generated_object.py' and recipe[4][0]=='mips-linux-gnu-as'
 assert all(x in recipe[1]for x in('-O2','-g3','-mips2','-o32'))
 recipe=[[p.relative_to(C).as_posix()if x==SOURCE else x for x in row]for row in recipe]
 prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
 recipe=[[prefix+x[len('../tools'):]if x.startswith('../tools/')else x for x in row]for row in recipe]
 commands=recipe if body is None else recipe[:3]
 mk=O/(label+'-actual.mk');rows=[]
 for row in commands:
  rows.append('\t'+' '.join(x if x=='>'else shlex.quote(x)for x in row)+'\n')
 mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join(rows));q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/(label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 raw=O/(label+'-owner.o');raw.write_bytes(Path(str(target)+'.compact').read_bytes());data,refs=payload(raw,FN);syms={n:f[1]for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n};words=tuple(bound_blob(data,refs,syms));truth=struct.unpack('>112I',(O/('original-'+FN+'.bin')).read_bytes())
 row=dict(function=FN,label=label,words=len(words),retail_words=112,slot_words=112,alignment_words=0,frame_allocations=[(i,0x10000-(w&65535))for i,w in enumerate(words)if w>>16==0x27BD and w&32768],direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],exact=words==truth,actual_Make_commands=len(commands),full_owner_stages=5,source_installed=False,matching_credit=0,source_SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
 if body is None:assert target.read_bytes()==(O/'before-owner.o').read_bytes();row['raw_functions']=len(parse_object(raw)[1])
 else:row['raw_neighbors_unchanged']=same_functions(O/'baseline-recipe-owner.o',raw,{FN});row['literal_pools_unchanged']=normalized_pools(O/'baseline-recipe-owner.o')==normalized_pools(raw)
 (O/(label+'.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-commands.json')).write_text(json.dumps(recipe,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps({k:v for k,v in row.items()if k!='differences'}),flush=True);return row
if __name__=='__main__':evaluate('baseline-recipe',None)if sys.argv[1]=='baseline'else evaluate(sys.argv[1])
