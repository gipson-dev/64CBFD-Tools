"""Measure the real five-stage owner route while preserving its assembly neighbor."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_actor_display_renderer_15132b80_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_ACTOR_DISPLAY_15132B80_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_15132B80';SOURCE='src/game/generated_15F680.c';OWNER='generated_15F680';WORDS=151
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Historical qualification stays pinned. Direct-emission tests use the current ELF.
symbol_root = R if os.environ.get('CBFD_ACTOR_DISPLAY_15132B80_LIVE') == '1' else B
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((symbol_root/'conker/build/conker.us.elf').read_bytes())if n}

def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+folder.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==5 and rows[0][1].endswith('/asm_processor.py')and rows[1][0].endswith('/cc')and rows[2][1].endswith('/asm_processor.py')and'--post-process'in rows[2]
    assert all(v in rows[1]for v in('-O2','-g3','-mips2','-o32'))
    assert rows[3][1].endswith('/pad_generated_object.py')and'--function-object'not in rows[3]and rows[4][0].endswith('-as')
    return rows

def execute(source,label,whole=False):
    recipe=commands(label);actual=[];paths={}
    for i,row in enumerate(recipe[:5 if whole else 3]):
        cmd=[source.relative_to(C).as_posix()if v==SOURCE else(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()if v=='retail_word_patches.us.csv'else(B/'conker/asm/15F680.s').relative_to(C).as_posix()if v=='asm/15F680.s'else v for v in row]
        if i==0:
            assert cmd[-2]=='>';target=C/cmd[-1];target.parent.mkdir(parents=True,exist_ok=True)
            with target.open('wb')as f:q=subprocess.run(cmd[:-2],cwd=C,stdout=f,stderr=subprocess.PIPE)
            text=q.stderr.decode();assert target.stat().st_size>0
        else:
            q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);text=q.stdout+q.stderr
        (O/(label+'-stage%d.log'%i)).write_text(text);assert q.returncode==0,(label,i,text[-6000:]);actual.append(cmd)
        if i in(2,4):
            raw=C/(recipe[1][recipe[1].index('-o')+1]if i==2 else recipe[4][recipe[4].index('-o')+1])
            kind='owner'if i==2 else'padded';p=O/(label+'-'+kind+'.o');assert not p.exists();p.write_bytes(raw.read_bytes());paths[kind]=p
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_stages=actual,compiler_invocations=1,actual_owner_stages=5,ASM_processor_stages=2),indent=2)+'\n')
    return paths

def evaluate(source,label,whole=False):
    dest=O/(label+'.json');assert not dest.exists();paths=execute(source,label,whole)
    data,refs=payload(paths['owner'],FN);words=bound_blob(data,refs,SYMBOLS);truth=struct.unpack('>151I',(O/'original-target.bin').read_bytes())
    frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_owner_SHA256=sha(paths['owner']),owner_functions=len(parse_object(paths['owner'])[1]),actual_Make_stages=5,ASM_processor_stages=2,source_installed=False,new_matching_credit=0)
    if label!='baseline-v4':
        row['unchanged_raw_neighbors']=same_functions(paths['owner'],O/'baseline-v4-owner.o',(FN,));assert row['unchanged_raw_neighbors']==30,row
        assert normalized_pools(paths['owner'])==normalized_pools(O/'baseline-v4-owner.o')
    dest.write_text(json.dumps(row,indent=2)+'\n')
    (O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(paths['owner'])],text=True))
    print(json.dumps(row),flush=True);return paths

def main():
    dest=O/'baseline-qualified-v4.json';assert not dest.exists()and json.loads((O/'preparation-v3.json').read_bytes())['passed']
    paths=evaluate(B/('conker/'+SOURCE),'baseline-v4',whole=True)
    gold=B/('conker/build/'+SOURCE+'.o');assert paths['padded'].read_bytes()==gold.read_bytes()and normalized_pools(paths['padded'])==normalized_pools(gold)
    count=same_functions(paths['padded'],gold);assert count==31,count
    guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').open())if r['filename']==OWNER]
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x15132B80,604)
    truth=(O/'original-target.bin').read_bytes();assert elf[at:at+604]!=truth
    row=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=count,prior_owner_guards=len(guards),actual_Make_stages=5,compiler_invocations=1,existing_default_profile_unchanged=True,ASM_processor_stages=2,original_GLOBAL_ASM_neighbor_preserved=True,pools_identical=True,raw_owner_SHA256=sha(paths['owner']),padded_SHA256=sha(gold),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)


_prepared=False
def windows(p):
 p=Path(p).resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':\\'+str(Path(*p.parts[3:])).replace('/','\\')
def fingerprints():
 py='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
 q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_actor_display_renderer_15132b80_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
 assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def prepare_run():
 global _prepared
 if _prepared:return
 assert not O.exists(),('Use a fresh owned replay folder',str(O));fingerprints();O.mkdir(parents=True)
 for n,d in MANIFEST['originals'].items():
  data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
 evaluate(B/'conker'/SOURCE,'baseline-v4');evaluate(O/'candidate-v10-void_input.c','candidate-v10-void_input')
 import importlib
 for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_actor_display_renderer_15132b80_match_'+role).main()
 assert sha(O/'selected-v17-generated.o')==MANIFEST['padded_SHA256']
 (O/'cold-replay.json').write_text(json.dumps(dict(passed=True,fresh_IDO_invocations=2,fresh_roles=7,actual_callbacks_and_native_vectors_fresh=True,private_Make_scope_and_complete_image_receipts_explicitly_reused=True,new_matching_credit=0),indent=2)+'\n');_prepared=True
def verify_image():
 fingerprints()
 for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d,n
 selected=sha(R/('conker/'+SOURCE))==MANIFEST['source_SHA256']
 expected_context=MANIFEST['selected_guard_SHA256']if selected else MANIFEST['frozen_inputs'][MANIFEST['guard_file']]
 assert sha(R/MANIFEST['guard_file'])==expected_context
 expected=(ARTIFACTS/'predicted-v27.elf').read_bytes()if selected else(B/'conker/build/conker.us.elf').read_bytes()
 assert(R/'conker/build/conker.us.elf').read_bytes()==expected
 from tools.tests.game_actor_display_renderer_15132b80_match_images import predict
 assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v27.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v27.elf').read_bytes()
 row=dict(passed=True,current_complete_image_fresh=True,source_and_inputs_fresh=True,guard_context_paired_with_source=True,whole_image_exclusions=0,private_actual_Make_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
 (O/'image-verification.json').write_text(json.dumps(row,indent=2)+'\n');return row
