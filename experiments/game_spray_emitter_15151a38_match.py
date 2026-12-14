"""Qualify the existing five-stage owner, including unchanged ASM providers."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_spray_emitter_15151a38_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_SPRAY_EMITTER_15151A38_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
PEER='func_15152F70';FN='func_15151A38';SOURCE='src/game/generated_17CAF0.c';OWNER='generated_17CAF0';WORDS=205
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+folder.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==5 and rows[1][0].endswith('/cc')and all(v in rows[1]for v in('-O2','-g3','-mips2','-o32'))
    assert rows[0][1].endswith('/asm_processor.py') and rows[2][1].endswith('/asm_processor.py') and '--post-process' in rows[2]
    assert rows[3][1].endswith('/pad_generated_object.py')and rows[4][0].endswith('-as')
    return rows

def execute(source,label,whole=False):
    recipe=commands(label);paths={};actual=[]
    replace={SOURCE:source.relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix(),'asm/17CAF0.s':(B/'conker/asm/17CAF0.s').relative_to(C).as_posix()}
    if label!='baseline-v4':replace['retail_word_patches.us.csv']=(O/'selected-guards-v19.csv').relative_to(C).as_posix()
    for i,row in enumerate(recipe if whole else recipe[:3]):
        cmd=[replace.get(v,v)for v in row]
        if i==0:
            assert cmd[-2]=='>'
            target=C/cmd[-1]
            with target.open('wb') as output:
                q=subprocess.run(cmd[:-2],cwd=C,stdout=output,stderr=subprocess.PIPE)
            q.stdout='';q.stderr=q.stderr.decode('utf-8',errors='replace')
        else:
            q=subprocess.run(cmd,cwd=C,capture_output=True,text=True)
        (O/(label+'-stage%d.log'%i)).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,i,(q.stdout+q.stderr)[-3500:]);actual.append(cmd)
        if i in (1,2,4):
            if i==2:src=C/cmd[cmd.index('--post-process')+1]
            else:src=C/row[row.index('-o')+1]
            kind={1:'compiler',2:'owner',4:'padded'}[i];dst=O/(label+'-'+kind+'.o');assert not dst.exists();dst.write_bytes(src.read_bytes());paths[kind]=dst
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_stages=actual,compiler_invocations=1,actual_owner_stages=5,existing_ASM_processor_stages=2,new_ASM_providers=0),indent=2)+'\n');return paths


def evaluate(source,label,whole=False):
    dest=O/(label+'.json');assert not dest.exists();paths=execute(source,label,whole);data,refs=payload(paths['owner'],FN);words=bound_blob(data,refs,SYMBOLS);truth=struct.unpack('>205I',(O/'original-target.bin').read_bytes())
    frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_owner_SHA256=sha(paths['owner']),owner_functions=len(parse_object(paths['owner'])[1]),actual_Make_stages=5,ASM_processor_stages=2,source_installed=False,new_matching_credit=0)
    if label!='baseline-v4':
        row['unchanged_raw_neighbors']=same_functions(paths['owner'],O/'baseline-v4-owner.o',(FN,PEER));assert row['unchanged_raw_neighbors']==39 and normalized_pools(paths['owner'])==normalized_pools(O/'baseline-v4-owner.o')
    dest.write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(paths['owner'])],text=True));print(json.dumps(row),flush=True);return paths

def main():
    dest=O/'baseline-qualified-v4.json';assert not dest.exists()and json.loads((O/'preparation-v3.json').read_bytes())['passed']
    paths=evaluate(B/('conker/'+SOURCE),'baseline-v4',True);gold=B/('conker/build/'+SOURCE+'.o');assert paths['padded'].read_bytes()==gold.read_bytes()and same_functions(paths['padded'],gold)==41
    row=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=41,actual_Make_stages=5,ASM_processor_stages=2,compiler_invocations=1,profile_and_Makefile_fixed=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

_prepared=False
def windows(p):
 p=Path(p).resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':'+chr(92)+str(Path(*p.parts[3:])).replace('/',chr(92))
def fingerprints():
 py='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
 q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_spray_emitter_15151a38_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
 assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def prepare_run():
 global _prepared
 if _prepared:return
 assert not O.exists(),('Fresh replay directory required',str(O));fingerprints();O.mkdir(parents=True)
 for n,d in MANIFEST['originals'].items():
  data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
 main()
 import importlib
 for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_spray_emitter_15151a38_match_'+role).main()
 assert sha(O/'selected-v41-generated.o')==MANIFEST['padded_SHA256']
 (O/'cold-replay.json').write_text(json.dumps(dict(passed=True,fresh_IDO_invocations=2,fresh_roles=4,private_actual_Make_scope_and_complete_image_receipts_explicitly_reused=True,new_matching_credit=0),indent=2)+chr(10));_prepared=True
def verify_image():
 fingerprints()
 for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d,n
 selected=sha(R/('conker/'+SOURCE))==MANIFEST['source_SHA256']
 guard='conker/retail_word_patches.us.csv'
 assert sha(R/guard)==(MANIFEST['selected'][guard] if selected else MANIFEST['frozen_inputs'][guard])
 assert sha(R/MANIFEST['makefile'])==(MANIFEST['selected_make_SHA256'] if selected else MANIFEST['previous_make_SHA256'])
 expected=(ARTIFACTS/'predicted-v22.elf').read_bytes() if selected else (B/'conker/build/conker.us.elf').read_bytes()
 assert (R/'conker/build/conker.us.elf').read_bytes()==expected
 from tools.tests.game_spray_emitter_15151a38_match_images import predict
 assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v22.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v22.elf').read_bytes()
 row=dict(passed=True,current_complete_image_fresh=True,source_and_inputs_fresh=True,Makefile_paired_with_source=True,whole_image_exclusions=0,private_actual_Make_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
 (O/'image-verification.json').write_text(json.dumps(row,indent=2)+chr(10));return row
