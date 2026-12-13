"""Measure the real five-stage owner route while preserving its assembly neighbor."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_radial_burst_1514ab5c_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_RADIAL_BURST_1514AB5C_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1514AB5C';SOURCE='src/game/generated_176A00.c';OWNER='generated_176A00';WORDS=144
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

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
        cmd=[source.relative_to(C).as_posix()if v==SOURCE else(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()if v=='retail_word_patches.us.csv'else(B/'conker/asm/176A00.s').relative_to(C).as_posix()if v=='asm/176A00.s'else v for v in row]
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
    data,refs=payload(paths['owner'],FN);words=bound_blob(data,refs,SYMBOLS);truth=struct.unpack('>144I',(O/'original-target.bin').read_bytes())
    frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_owner_SHA256=sha(paths['owner']),owner_functions=len(parse_object(paths['owner'])[1]),actual_Make_stages=5,ASM_processor_stages=2,source_installed=False,new_matching_credit=0)
    if label!='baseline-v4':
        row['unchanged_raw_neighbors']=same_functions(paths['owner'],O/'baseline-v4-owner.o',(FN,));assert row['unchanged_raw_neighbors']==35,row
        assert normalized_pools(paths['owner'])==normalized_pools(O/'baseline-v4-owner.o')
    dest.write_text(json.dumps(row,indent=2)+'\n')
    (O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(paths['owner'])],text=True))
    print(json.dumps(row),flush=True);return paths


_prepared=False
def windows(p):
    p=Path(p).resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':\\'+str(Path(*p.parts[3:])).replace('/','\\')
def fingerprints():
    py='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
    q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_radial_burst_1514ab5c_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
    assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def compile_caller(source,label):
    src='src/game/generated_1D43B0.c';folder=O/(label+'-make');target=folder/(src+'.o');target.parent.mkdir(parents=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+folder.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(rows)==3
    cmd=[source.relative_to(C).as_posix()if v==src else v for v in rows[0]]
    q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);(O/(label+'-compile.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    (O/(label+'-owner.o')).write_bytes((C/cmd[cmd.index('-o')+1]).read_bytes())
def prepare_run():
    global _prepared
    if _prepared:return
    assert not O.exists(),('Use a fresh owned replay directory',str(O));fingerprints();O.mkdir(parents=True)
    for n,d in MANIFEST['originals'].items():
        data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
    paths=execute(B/('conker/'+SOURCE),'baseline-v4',whole=True)
    assert paths['padded'].read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
    compile_caller(B/'conker/src/game/generated_1D43B0.c','caller-baseline-v8')
    compile_caller(O/'caller-float-API-v8b.c','caller-float-API-v8b')
    import importlib
    for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_radial_burst_1514ab5c_match_'+role).main()
    assert sha(O/'selected-v11-generated.o')==MANIFEST['padded_SHA256']
    assert sha(O/'proposed-guards-v11.csv')==MANIFEST['guard_SHA256']
    assert sha(O/'native-vectors-v14.c')==MANIFEST['native_vectors_SHA256']
    (O/'cold-replay.json').write_text(json.dumps(dict(passed=True,fresh_target_baseline_and_selected_and_two_caller_compiles=True,all_six_roles_fresh=True,private_Make_and_full_image_receipts_explicitly_reused=True,new_matching_credit=0),indent=2)+'\n');_prepared=True
def verify_image():
    fingerprints()
    for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d,n
    selected=sha(R/('conker/'+SOURCE))==MANIFEST['source_SHA256']
    expected=(ARTIFACTS/'predicted-v18.elf').read_bytes()if selected else(B/'conker/build/conker.us.elf').read_bytes()
    assert(R/'conker/build/conker.us.elf').read_bytes()==expected
    from tools.tests.game_radial_burst_1514ab5c_match_images import predict
    assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v18.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v18.elf').read_bytes()
    row=dict(passed=True,fresh_canonical_image_and_source_inputs=True,whole_image_exclusions=0,private_Make_semantic_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
    (O/'image-verification.json').write_text(json.dumps(row,indent=2)+'\n');return row
