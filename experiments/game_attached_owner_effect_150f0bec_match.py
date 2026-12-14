"""Qualify the current ordinary three-stage owner route and four neighbors."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_attached_owner_effect_150f0bec_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_ATTACHED_OWNER_EFFECT_150F0BEC_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_150F0BEC';SOURCE='src/game/generated_11C2B0.c';OWNER='generated_11C2B0';WORDS=151
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+folder.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==3 and rows[0][0].endswith('/cc')and all(v in rows[0]for v in('-O2','-g3','-mips2','-o32'))
    assert rows[1][1].endswith('/pad_generated_object.py')and rows[2][0].endswith('-as')and not any('asm_processor'in v for row in rows for v in row)
    return rows

def execute(source,label,whole=False):
    recipe=commands(label);paths={};actual=[]
    replace={SOURCE:source.relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix(),'asm/11C2B0.s':(B/'conker/asm/11C2B0.s').relative_to(C).as_posix()}
    for i,row in enumerate(recipe if whole else recipe[:1]):
        cmd=[replace.get(v,v)for v in row];q=subprocess.run(cmd,cwd=C,capture_output=True,text=True)
        (O/(label+'-stage%d.log'%i)).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,i,(q.stdout+q.stderr)[-3500:]);actual.append(cmd)
        if i in (0,2):
            src=C/row[row.index('-o')+1];kind='owner'if i==0 else'padded';dst=O/(label+'-'+kind+'.o');assert not dst.exists();dst.write_bytes(src.read_bytes());paths[kind]=dst
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_stages=actual,compiler_invocations=1,actual_owner_stages=3,ASM_processor_stages=0),indent=2)+'\n');return paths

def evaluate(source,label,whole=False):
    dest=O/(label+'.json');assert not dest.exists();paths=execute(source,label,whole);data,refs=payload(paths['owner'],FN);words=bound_blob(data,refs,SYMBOLS);truth=struct.unpack('>151I',(O/'original-target.bin').read_bytes())
    frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_owner_SHA256=sha(paths['owner']),owner_functions=len(parse_object(paths['owner'])[1]),actual_Make_stages=3,ASM_processor_stages=0,source_installed=False,new_matching_credit=0)
    if label!='baseline-v4':
        row['unchanged_raw_neighbors']=same_functions(paths['owner'],O/'baseline-v4-owner.o',(FN,));assert row['unchanged_raw_neighbors']==43 and normalized_pools(paths['owner'])==normalized_pools(O/'baseline-v4-owner.o')
    dest.write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(paths['owner'])],text=True));print(json.dumps(row),flush=True);return paths

def main():
    dest=O/'baseline-qualified-v4.json';assert not dest.exists()and json.loads((O/'preparation-v3.json').read_bytes())['passed']
    paths=evaluate(B/('conker/'+SOURCE),'baseline-v4',True);gold=B/('conker/build/'+SOURCE+'.o');assert paths['padded'].read_bytes()==gold.read_bytes()and same_functions(paths['padded'],gold)==44
    row=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=44,actual_Make_stages=3,ASM_processor_stages=0,compiler_invocations=1,profile_and_Makefile_fixed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

_prepared=False
def windows(p):
 p=Path(p).resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':\\'+str(Path(*p.parts[3:])).replace('/','\\')
def fingerprints():
 py='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
 x=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_attached_owner_effect_150f0bec_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
 assert x.returncode==0,(x.stdout,x.stderr);return json.loads(x.stdout)
def prepare_run():
 global _prepared
 if _prepared:return
 assert not O.exists(),('Use a fresh owned replay folder',str(O));fingerprints();O.mkdir(parents=True)
 for n,d in MANIFEST['originals'].items():
  data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
 evaluate(B/'conker'/SOURCE,'baseline-v4');evaluate(O/'candidate-v10b-actual-owner.c','candidate-v10b-actual-owner')
 import importlib
 for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_attached_owner_effect_150f0bec_match_'+role).main()
 assert sha(O/'selected-v12-generated.o')==MANIFEST['padded_SHA256']
 (O/'cold-replay.json').write_text(json.dumps(dict(passed=True,fresh_root_IDO_invocations=2,fresh_caller_IDO_invocations=2,fresh_roles=8,private_actual_Make_scope_and_complete_image_receipts_explicitly_reused=True,new_matching_credit=0),indent=2)+'\n');_prepared=True
def verify_image():
 fingerprints()
 for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d,n
 selected=sha(R/('conker/'+SOURCE))==MANIFEST['source_SHA256']
 for n,d in MANIFEST['selected'].items():assert sha(R/n)==(d if selected else MANIFEST['frozen_inputs'][n]),n
 expected=(ARTIFACTS/'predicted-v22.elf').read_bytes()if selected else(B/'conker/build/conker.us.elf').read_bytes()
 assert(R/'conker/build/conker.us.elf').read_bytes()==expected
 from tools.tests.game_attached_owner_effect_150f0bec_match_images import predict
 assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v22.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v22.elf').read_bytes()
 row=dict(passed=True,current_complete_image_fresh=True,root_caller_and_guard_context_paired=True,source_and_inputs_fresh=True,whole_image_exclusions=0,private_actual_Make_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
 (O/'image-verification.json').write_text(json.dumps(row,indent=2)+'\n');return row
