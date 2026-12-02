from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-actor-effect-sound-15138120-n177-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_actor_effect_sound_15138120_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);q=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert q['all_inputs_valid'] and q['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_actor_effect_sound_15138120_manifest.json').read_bytes()).hexdigest()
LIVE=q['source_installed'];C=R/'conker'
O=Path(tempfile.mkdtemp(prefix='replay-'+q['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d;shutil.copyfile(src,O/n)

BODY='typedef struct {\n    u8 ownerTag;\n    u8 pad01[3];\n    u8 *owner;\n    u8 attachment;\n    u8 pad09[3];\n    f32 parameters[6];\n    u8 mode;\n    u8 pad25;\n    s16 activeFrames;\n    s16 restartDelay;\n    s16 lifetime;\n    s16 soundHandle;\n    s8 startCallback;\n    s8 transformCallback;\n    s8 updateCallback;\n    u8 pad31[3];\n    f32 rate;\n    u8 flags;\n    s8 finishCallback;\n} ActorSoundEffect161520;\nextern u8 D_800A4058[], D_800A4068[];\n\n/* Attach the selected actor effect and keep its positional sound handle.\n * Category 2 has no attached effect; special descriptors use actor lifetime flags.\n * Unassigned packet padding retains its original guest stack contents. */\nvoid func_15138120(struct102 *actor, s32 type, u8 attached) {\n    ActorSoundEffect161520 packet;\n    u8 *descriptor = (u8 *)&D_800A3FD8 + type * 16;\n    s32 category = descriptor[0xE];\n\n    if (category == 2) {\n        return;\n    }\n    packet.ownerTag = ((u8 *)actor)[0x3B];\n    packet.owner = (u8 *)actor;\n    if (attached != 0) {\n        packet.attachment = 12;\n    } else {\n        packet.attachment = 1;\n    }\n    packet.parameters[0] = 0.0f;\n    packet.parameters[1] = 0.0f;\n    packet.parameters[2] = 0.0f;\n    packet.parameters[3] = 0.0f;\n    packet.parameters[5] = 0.0f;\n    packet.parameters[4] = 20.0f;\n    packet.mode = 2;\n    packet.activeFrames = 40;\n    packet.restartDelay = 16;\n    if (descriptor == D_800A4058 || descriptor == D_800A4068) {\n        if (*(u32 *)((u8 *)actor + 0x94) & 0xE) {\n            packet.lifetime = 120;\n        } else {\n            packet.lifetime = 240;\n        }\n    } else {\n        packet.lifetime = 600;\n    }\n    packet.startCallback = 5;\n    if (category == 0) {\n        packet.transformCallback = 5;\n    } else {\n        packet.transformCallback = 6;\n    }\n    packet.updateCallback = -1;\n    packet.flags = 0;\n    packet.finishCallback = -1;\n    packet.rate = 1.0f;\n    packet.soundHandle = func_1000FA64(0x4FE,\n        (s16)(s32)*(f32 *)((u8 *)actor + 0x14),\n        (s16)(s32)*(f32 *)((u8 *)actor + 0x18),\n        (s16)(s32)*(f32 *)((u8 *)actor + 0x1C),\n        24000, 600, 300, (s32)func_1000EBC4, (void *)120, 0, 0, 0);\n    func_15134DAC((s32)&packet, 0);\n}\n\n/* Point effect descriptor passed to the trail factory. */\n'
def source(body=BODY):
 old=(O/'before-source.c').read_text();needle='s32 func_15138120() {\n    return 0;\n}'
 assert old.count(needle)==1
 return old.replace('s32 func_15138120();','void func_15138120(struct102 *, s32, u8);').replace(needle,body.rstrip()).replace('/* Non-matching C placeholders for asm/nonmatchings/game_161520/func_15138120.s. */','/* Actor-attached effect and positional sound packet. */')

"""Measure actual six-stage split owner without changing production."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object

FN='func_15138120';SOURCE='src/game_161520.c'
def evaluate(label,body=BODY):
 p=O/(label+'-source.c');p.write_text((O/'before-source.c').read_text()if body is None else source(body))
 build=O/(label+'-make');target=build/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
 assert q.returncode==0,q.stderr;(O/(label+'-recipe.txt')).write_text(q.stdout+q.stderr)
 recipe=[shlex.split(line)for line in q.stdout.replace('\\\n','').splitlines()if line and not line.startswith('rm ')]
 assert len(recipe)==6,recipe
 assert recipe[0][:2]==['python3','../tools/asm-processor/asm_processor.py'] and recipe[1][0]=='../ido/ido5.3_recomp/cc' and '--post-process'in recipe[2]
 assert recipe[3][0]=='../ido/ido5.3_recomp/cc' and recipe[4][1]=='../tools/pad_c_object.py' and recipe[5][0]=='mips-linux-gnu-as'
 assert all(x in recipe[1]for x in('-O2','-g3','-mips2','-o32'))
 effects=O/'proposed-effects.c'if body is not None and(O/'proposed-effects.c').exists()else B/'conker/src/game/translation_units/161520_actor_point_effects.c'
 recipe=[[p.relative_to(C).as_posix()if x==SOURCE else effects.relative_to(C).as_posix()if x=='src/game/translation_units/161520_actor_point_effects.c'else x for x in row]for row in recipe]
 prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
 recipe=[[prefix+x[len('../tools'):]if x.startswith('../tools/')else x for x in row]for row in recipe]
 commands=recipe if body is None else recipe[:4]
 mk=O/(label+'-actual.mk');rows=['\t'+' '.join(x if x=='>'else shlex.quote(x)for x in row)+'\n'for row in commands]
 mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join(rows))
 q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/(label+'-Make.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
 raw=O/(label+'-owner.o');raw.write_bytes(Path(str(target)+'.compact').read_bytes())
 (O/(label+'-effects.o')).write_bytes(Path(str(target)+'.effects.compact').read_bytes())
 data,refs=payload(raw,FN);syms={n:f[1]for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
 words=tuple(bound_blob(data,refs,syms));truth=struct.unpack('>112I',(O/('original-'+FN+'.bin')).read_bytes())
 row=dict(function=FN,label=label,words=len(words),retail_words=112,slot_words=112,alignment_words=0,frame_allocations=[(i,0x10000-(w&65535))for i,w in enumerate(words)if w>>16==0x27BD and w&32768],direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],exact=words==truth,actual_Make_commands=len(commands),full_owner_stages=6,source_installed=False,matching_credit=0,source_SHA256=hashlib.sha256(p.read_bytes()).hexdigest())
 if body is None:
  assert target.read_bytes()==(O/'before-owner.o').read_bytes();row['raw_functions']=len(parse_object(raw)[1])
 else:
  row['raw_neighbors_unchanged']=same_functions(O/'baseline-recipe-owner.o',raw,{FN})
  row['effect_functions_unchanged']=same_functions(O/'baseline-recipe-effects.o',O/(label+'-effects.o'))
  row['literal_pools_unchanged']=normalized_pools(O/'baseline-recipe-owner.o')==normalized_pools(raw)
 (O/(label+'.json')).write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-commands.json')).write_text(json.dumps(recipe,indent=2)+'\n')
 (O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True))
 print(json.dumps({k:v for k,v in row.items()if k!='differences'}),flush=True);return row
if __name__=='__main__':evaluate('baseline-recipe',None)if sys.argv[1]=='baseline'else evaluate(sys.argv[1])
