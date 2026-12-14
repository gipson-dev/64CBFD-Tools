"""Measure the actual three-stage plain-owner compiler and layout padder."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_display_list_interpreter_15040a78_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_DISPLAY_LIST_INTERPRETER_15040A78_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools,sections
from tools.pad_generated_object import parse_object
FN='func_15040A78';SOURCE='src/game_6D800.c';OWNER='game_6D800';WORDS=148
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+folder.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==3 and rows[0][0].endswith('/cc')and rows[1][1].endswith('/pad_c_object.py')and rows[2][0].endswith('-as'),rows
    assert all(v in rows[0]for v in('-O2','-g3','-mips2','-o32'))and'--function-object'not in rows[1]
    return rows
def execute(source,label,whole=False):
    recipe=commands(label);actual=[];paths={}
    for i,row in enumerate(recipe[:3 if whole else 1]):
        cmd=[source.relative_to(C).as_posix()if v==SOURCE else(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()if v=='retail_word_patches.us.csv'else(B/'conker/retail_layout.us.txt').relative_to(C).as_posix()if v=='retail_layout.us.txt'else v for v in row]
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);text=q.stdout+q.stderr;(O/(label+'-stage%d.log'%i)).write_text(text);assert q.returncode==0,(label,i,text[-6000:]);actual.append(cmd)
        if i in(0,2):
            raw=C/recipe[i][recipe[i].index('-o')+1];kind='owner'if i==0 else'padded';p=O/(label+'-'+kind+'.o');assert not p.exists();p.write_bytes(raw.read_bytes());paths[kind]=p
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_stages=actual,compiler_invocations=1,actual_owner_stages=3,ASM_processor_stages=0),indent=2)+'\n');return paths
def evaluate(source,label,whole=False):
    dest=O/(label+'.json');assert not dest.exists();paths=execute(source,label,whole)
    data,refs=payload(paths['owner'],FN);symbols=dict(SYMBOLS,**{'.rodata':0x80098A94});words=bound_blob(data,refs,symbols);truth=struct.unpack('>148I',(O/'original-target.bin').read_bytes())
    row=dict(function=FN,words=len(words),frame=max((65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000),default=0),provisional_bound_direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_owner_SHA256=sha(paths['owner']),owner_functions=len(parse_object(paths['owner'])[1]),actual_Make_stages=3,source_installed=False,new_matching_credit=0)
    if label!='baseline-v4':
        row['unchanged_raw_neighbors']=same_functions(paths['owner'],O/'baseline-v4-owner.o',(FN,));assert row['unchanged_raw_neighbors']==len(parse_object(O/'baseline-v4-owner.o')[1])-1
        row['raw_rodata_bytes']=len(sections(paths['owner']).get('.rodata',(None,b''))[1])
    dest.write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(paths['owner'])],text=True));print(json.dumps(row),flush=True);return paths

_prepared=False
def windows(p):
    p=Path(p).resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':\\'+str(Path(*p.parts[3:])).replace('/','\\')
def fingerprints():
    py='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
    q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_display_list_interpreter_15040a78_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
    assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def prepare_run():
    global _prepared
    if _prepared:return
    assert not O.exists(),('Use a fresh owned replay directory',str(O));fingerprints();O.mkdir(parents=True)
    for n,d in MANIFEST['originals'].items():
        data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
    paths=execute(B/('conker/'+SOURCE),'baseline-v4',whole=True)
    assert paths['padded'].read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
    evaluate(O/'candidate-v10-field-widths.c','candidate-v10-field-widths')
    import importlib
    for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_display_list_interpreter_15040a78_match_'+role).main()
    assert sha(O/'selected-v12-generic.o')==MANIFEST['padded_SHA256']
    assert sha(O/'proposed-guards-v12.csv')==MANIFEST['guard_SHA256']
    assert sha(O/'native-vectors-v13.c')==MANIFEST['native_vectors_SHA256']
    (O/'cold-replay.json').write_text(json.dumps(dict(passed=True,fresh_baseline_seed_and_selected_compiles=True,all_five_roles_fresh=True,private_Make_and_full_image_receipts_explicitly_reused=True,new_matching_credit=0),indent=2)+'\n');_prepared=True
def verify_image():
    fingerprints()
    for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d,n
    selected=sha(R/('conker/'+SOURCE))==MANIFEST['source_SHA256']
    expected=(ARTIFACTS/'predicted-v18.elf').read_bytes()if selected else(B/'conker/build/conker.us.elf').read_bytes()
    assert(R/'conker/build/conker.us.elf').read_bytes()==expected
    from tools.tests.game_display_list_interpreter_15040a78_match_images import predict
    assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v18.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v18.elf').read_bytes()
    row=dict(passed=True,fresh_canonical_image_and_source_inputs=True,whole_image_exclusions=0,private_Make_semantic_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
    (O/'image-verification.json').write_text(json.dumps(row,indent=2)+'\n');return row
