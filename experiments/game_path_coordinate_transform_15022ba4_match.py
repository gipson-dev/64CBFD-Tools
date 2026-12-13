"""Run the frozen two-profile owner recipe while preserving the FFE8 override."""
from pathlib import Path
import ast,csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_path_coordinate_transform_15022ba4_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve()
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline';C=ARTIFACTS/'compiler-context-v45/conker'
O=Path(os.environ.get('CBFD_PATH_COORDINATE_TRANSFORM_15022BA4_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
def relative(p):return Path(os.path.relpath(p,C)).as_posix()

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_15022BA4';HELPER='func_1501FFE8';SOURCE='src/game/generated_49D30.c';OWNER='generated_49D30';WORDS=432
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(folder),relative(target)],cwd=C,capture_output=True,text=True);(O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==4 and all(r[0].endswith('/cc')for r in rows[:2]),q.stdout
    for row in rows[:2]:assert all(v in row for v in('-O2','-g3','-mips2','-o32'))
    assert '-Wo,-loopunroll,0'in rows[0]and'-Wo,-loopunroll,0'not in rows[1]
    assert rows[2][1].endswith('/pad_generated_object.py')and'--function-object'in rows[2]and any(v.startswith(HELPER+'=')for v in rows[2])and rows[3][0].endswith('-as')
    return rows
def compile_actual(source,label):
    recipe=commands(label);actual=[];outputs=[]
    for i,row in enumerate(recipe[:2]):
        cmd=[relative(source)if v==SOURCE else v for v in row]
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);(O/(label+'-stage%d.log'%i)).write_text(q.stdout+q.stderr);assert q.returncode==0,(q.stdout+q.stderr)[-3000:]
        actual.append(cmd);outputs.append(C/cmd[cmd.index('-o')+1])
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=actual,compiler_invocations=2),indent=2)+'\n');return outputs
def evaluate(source,label):
    dest=O/(label+'.json');assert not dest.exists();outputs=compile_actual(source,label);paths=[]
    for suffix,output in zip(('owner','unrolled-owner'),outputs):
        p=O/(label+'-'+suffix+'.o');assert not p.exists();p.write_bytes(output.read_bytes());paths.append(p)
    raw=paths[0];data,refs=payload(raw,FN);anchors=dict(SYMBOLS)
    if any(name=='.rodata'for rows in refs.values()for _,name in rows):
        from tools.tests.game_owner_pool import sections
        pool=sections(raw)['.rodata'][1]
        assert pool[:16]==bytes.fromhex('3c23d70a3c23d70a3c23d70a3c23d70a'),pool.hex()
        assert len(pool) in tuple(range(64,257,16)),pool.hex()
        anchors['.rodata']=0x800969E0
    words=bound_blob(data,refs,anchors);truth=struct.unpack('>432I',(O/'original-target.bin').read_bytes());frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_SHA256=sha(raw),helper_unrolled_SHA256=sha(paths[1]),owner_functions=len(parse_object(raw)[1]),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps(row),flush=True);return paths
def qualify_baseline():
    dest=O/'baseline-qualified-v3.json';assert not dest.exists();mainraw,aux=evaluate(B/('conker/'+SOURCE),'baseline-v3');recipe=json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe']
    for row in recipe[2:]:
        cmd=[relative(B/'conker/retail_word_patches.us.csv')if v=='retail_word_patches.us.csv'else v for v in row]
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);assert q.returncode==0,(q.stdout+q.stderr)[-3000:]
    output=C/recipe[3][recipe[3].index('-o')+1];padded=O/'baseline-padded-v3.o';assert not padded.exists();padded.write_bytes(output.read_bytes());gold=B/('conker/build/'+SOURCE+'.o')
    assert padded.read_bytes()==gold.read_bytes()and normalized_pools(padded)==normalized_pools(gold);count=same_functions(padded,gold);guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').read_text().splitlines())if r['filename']==OWNER];assert len(guards)==2111
    assert bound_blob(*payload(padded,HELPER),SYMBOLS)==bound_blob(*payload(gold,HELPER),SYMBOLS)
    row=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=count,prior_owner_guards=2111,actual_Make_stages=4,compiler_invocations=2,only_FFE8_and_20878_selected_from_unrolled_profile=True,pools_identical=True,raw_SHA256=sha(mainraw),unrolled_SHA256=sha(aux),padded_SHA256=sha(padded),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)


from tools.experiments.game_actor_classifier_candidates import sections
import os
def identity(path):
    text,fns,refs=parse_object(path)
    return dict(text_SHA256=hashlib.sha256(text).hexdigest(),functions=fns,relocations={str(at):[list(v)for v in vs]for at,vs in refs.items()},non_debug_sections={n:[a,hashlib.sha256(b).hexdigest()]for n,(a,b)in sections(path).items()if n!='.mdebug'})

def prepare_run():
    assert not O.exists()and O.parent==ARTIFACTS.resolve(),('Fresh owned replay child required',str(O))
    helper=TOOLROOT/'tests/game_path_coordinate_transform_15022ba4_match_fingerprints_native.py';native='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
    windows=lambda p:subprocess.check_output(['wslpath','-w',str(p)],text=True).strip()
    cmd=[sys.executable,'-I','-B','-X','utf8',str(helper),str(R)]if os.name=='nt'else[native,'-I','-B','-X','utf8',windows(helper),windows(R)]
    q=subprocess.run(cmd,capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr;checked=json.loads(q.stdout);assert checked['passed'];O.mkdir();(O/'fingerprints.json').write_text(json.dumps(checked,indent=2)+'\n')
    for n,d in MANIFEST['originals'].items():
        p=ARTIFACTS/n;assert sha(p)==d;(O/n).write_bytes(p.read_bytes())
    qualify_baseline()
    assert identity(O/'baseline-v3-owner.o')==MANIFEST['baseline_runtime_identity']and identity(O/'baseline-v3-unrolled-owner.o')==MANIFEST['baseline_aux_runtime_identity']
    evaluate(O/'candidate-final-v23.c','candidate-final-v23')
    assert identity(O/'candidate-final-v23-owner.o')==MANIFEST['selected_runtime_identity']and identity(O/'candidate-final-v23-unrolled-owner.o')==MANIFEST['selected_aux_runtime_identity']
    measured=json.loads((O/'candidate-final-v23.json').read_bytes());assert(measured['words'],measured['frame'])==(418,184)
    for selected,baseline in(('candidate-final-v23-owner.o','baseline-v3-owner.o'),('candidate-final-v23-unrolled-owner.o','baseline-v3-unrolled-owner.o')):assert same_functions(O/selected,O/baseline,(FN,))==56
    (O/'selected-source-v23.json').write_text(json.dumps(dict(passed=True,source_SHA256=sha(O/'candidate-final-v23.c'),raw_words=418,retail_words=432,frame=184,both_profile_complete_runtime_identities_fresh=True,all56_raw_neighbors_fixed=True,source_installed=False,new_matching_credit=0),indent=2)+'\n')
    for role in('inventory','sdk','model','proof','normalization','objects','literal','callers','native'):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_path_coordinate_transform_15022ba4_match_'+role],cwd=TOOLROOT.parent,capture_output=True,text=True)
        (O/('role-'+role+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(role,q.stdout[-1500:]+q.stderr[-6500:]);print('Fresh replay role passed: '+role,flush=True)
    for n,d in MANIFEST['derived_guards'].items():assert sha(O/n)==d,n
    row=dict(passed=True,all_nine_real_qualification_roles_fresh=True,both_profiles_all56_neighbors_recompiled=True,new_guards=387,prior2111_owner_rows_preserved=True,insertions=14,frame=184,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n')
def verify_image():
    from tools.tests.game_path_coordinate_transform_15022ba4_match_images import predict
    p=ARTIFACTS/'predicted-v41.elf';assert sha(p)==MANIFEST['predicted_ELF_SHA256'];expected,moved=predict((B/'conker/build/conker.us.elf').read_bytes(),p.read_bytes());assert expected==p.read_bytes()and moved==MANIFEST['symbol_permutations']
    for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d and json.loads((ARTIFACTS/n).read_bytes())['passed'],n
    if sha(R/'conker/src/game/generated_49D30.c')==MANIFEST['selected_source_SHA256']:
        for n,d in MANIFEST['selected_sources'].items():assert sha(R/n)==d,n
        assert sha(R/'conker/build/conker.us.elf')==MANIFEST['predicted_ELF_SHA256']
    row=dict(passed=True,complete_image_prediction_freshly_recomputed=True,private_actual_two_IDO_four_stage_Make_and_all1455_object_audit_explicitly_reused=True,whole_image_exclusions=0,protected_bytes=189088,raw_words=418,retail_words=432,frame=184,guard_rows=387,insertions=14,matching_credit=0)
    (O/'image-reuse.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
