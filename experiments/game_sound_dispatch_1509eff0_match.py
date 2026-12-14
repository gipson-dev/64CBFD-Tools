"""Use existing compiler and relocation helpers for frozen complete-owner screens."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_sound_dispatch_1509eff0_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve()
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_SOUND_DISPATCH_1509EFF0_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_remaining_donor_candidates import compile_owner
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import symbol_rows,same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1509EFF0';SOURCE='src/game/generated_CBDB0.c'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
SYMBOLS['.rodata']=0x8009F480
def evaluate(source,label):
    assert not (O/(label+'.json')).exists()
    raw,diag=compile_owner(R,O,source.read_text(),label+'-owner')
    data,refs=payload(raw,FN);words=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>150I',(O/'original-target.bin').read_bytes())
    frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    report=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],source_SHA256=sha(source),raw_SHA256=sha(raw),diagnostics=diag,source_installed=False,new_matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(report,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True))
    print(json.dumps({k:v for k,v in report.items()if k!='differences'}),flush=True);return raw

_prepared=False
def windows(p):
 p=Path(p).resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':\\'+str(Path(*p.parts[3:])).replace('/','\\')
def fingerprints():
 py='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
 q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_sound_dispatch_1509eff0_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
 assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def prepare_run():
 global _prepared
 if _prepared:return
 assert not O.exists(),('Use a fresh owned replay folder',str(O));fingerprints();O.mkdir(parents=True)
 for n,d in MANIFEST['originals'].items():
  data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
 evaluate(B/'conker'/SOURCE,'baseline-v4');evaluate(O/'candidate-v9.c','candidate-v9')
 import importlib
 for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_sound_dispatch_1509eff0_match_'+role).main()
 assert sha(O/'selected-v10-generated.o')==MANIFEST['padded_SHA256']
 (O/'cold-replay.json').write_text(json.dumps(dict(passed=True,fresh_IDO_invocations=2,fresh_roles=5,actual_wrappers_and_native_vectors_fresh=True,private_Make_scope_and_complete_image_receipts_explicitly_reused=True,new_matching_credit=0),indent=2)+'\n');_prepared=True
def verify_image():
 fingerprints()
 for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d,n
 selected=sha(R/('conker/'+SOURCE))==MANIFEST['source_SHA256']
 expected=(ARTIFACTS/'predicted-v17.elf').read_bytes()if selected else(B/'conker/build/conker.us.elf').read_bytes()
 assert(R/'conker/build/conker.us.elf').read_bytes()==expected
 from tools.tests.game_sound_dispatch_1509eff0_match_images import predict
 assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v17.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v17.elf').read_bytes()
 row=dict(passed=True,current_complete_image_fresh=True,source_and_inputs_fresh=True,whole_image_exclusions=0,private_actual_Make_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
 (O/'image-verification.json').write_text(json.dumps(row,indent=2)+'\n');return row
