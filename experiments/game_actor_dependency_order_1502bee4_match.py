"""Actual preprocess/IDO/ASM-postprocess/generated-padder/assembler owner recipe."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_actor_dependency_order_1502bee4_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve()
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline';C=ARTIFACTS/'compiler-context-v28/conker'
O=Path(os.environ.get('CBFD_ACTOR_DEPENDENCY_ORDER_1502BEE4_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
def relative(p):return Path(os.path.relpath(p,C)).as_posix()

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1502BEE4';SOURCE='src/game/generated_58F80.c';OWNER='generated_58F80';WORDS=176
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(folder),relative(target)],cwd=C,capture_output=True,text=True);(O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(rows)==5 and rows[0][1].endswith('asm_processor.py')and rows[1][0].endswith('/cc')and'--post-process'in rows[2]
    assert all(v in rows[1]for v in('-O2','-g3','-mips2','-o32'))and'-Wo,-loopunroll,0'not in rows[1]
    assert rows[3][1].endswith('/pad_generated_object.py')and rows[3][-1]=='jtbl_80096DF8_game'and'--function-object'not in rows[3]and rows[4][0].endswith('-as')
    return rows
def execute(source,label,whole=False):
    recipe=commands(label);actual=[];paths={};limit=5 if whole else 3
    for i,row in enumerate(recipe[:limit]):
        cmd=[relative(source)if v==SOURCE else relative(B/'conker/retail_word_patches.us.csv')if v=='retail_word_patches.us.csv'else relative(B/'conker/asm/58F80.s')if v=='asm/58F80.s'else v for v in row]
        if i==0:
            at=cmd.index('>');out=C/cmd[at+1];assert at+2==len(cmd)
            with out.open('w')as f:q=subprocess.run(cmd[:at],cwd=C,stdout=f,stderr=subprocess.PIPE,text=True)
            text=q.stderr
        else:
            q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);text=q.stdout+q.stderr
        (O/(label+'-stage%d.log'%i)).write_text(text);assert q.returncode==0,(label,i,text[-5000:]);actual.append(cmd)
        if i in(1,2,4):
            raw=C/recipe[1][recipe[1].index('-o')+1]if i in(1,2)else C/recipe[4][recipe[4].index('-o')+1]
            kind='pre-owner'if i==1 else'owner'if i==2 else'padded';p=O/(label+'-'+kind+'.o');assert not p.exists();p.write_bytes(raw.read_bytes());paths[kind]=p
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_stages=actual,compiler_invocations=1,original_ASM_postprocessor_retained=True),indent=2)+'\n')
    a,b=payload(paths['pre-owner'],FN),payload(paths['owner'],FN);assert a==b,('Root C changed during ASM insertion',label)
    return paths
def evaluate(source,label,whole=False):
    dest=O/(label+'.json');assert not dest.exists();paths=execute(source,label,whole);data,refs=payload(paths['owner'],FN);words=bound_blob(data,refs,SYMBOLS);truth=struct.unpack('>176I',(O/'original-target.bin').read_bytes());frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),pre_ASM_raw_SHA256=sha(paths['pre-owner']),post_ASM_raw_SHA256=sha(paths['owner']),owner_functions=len(parse_object(paths['owner'])[1]),root_pre_and_post_ASM_payload_bindings_equal=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(paths['owner'])],text=True));print(json.dumps(row),flush=True);return paths
def qualify_baseline():
    dest=O/'baseline-qualified-v4b.json';assert not dest.exists();paths=evaluate(B/('conker/'+SOURCE),'baseline-v4',whole=True);gold=B/('conker/build/'+SOURCE+'.o');assert paths['padded'].read_bytes()==gold.read_bytes()and normalized_pools(paths['padded'])==normalized_pools(gold);count=same_functions(paths['padded'],gold)
    guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').read_text().splitlines())if r['filename']==OWNER];elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x1502BEE4,704);body=struct.unpack('>176I',elf[at:at+704]);truth=struct.unpack('>176I',(O/'original-target.bin').read_bytes());assert sum(a!=b for a,b in zip(body,truth))==109
    row=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=count,prior_owner_guards=len(guards),actual_Make_stages=5,compiler_invocations=1,root_from_default_profile=True,both_original_ASM_processor_stages_retained=True,rodata_symbol='jtbl_80096DF8_game',pools_identical=True,pre_ASM_raw_SHA256=sha(paths['pre-owner']),post_ASM_raw_SHA256=sha(paths['owner']),padded_SHA256=sha(gold),padded_target_real_word_differences=109,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)


from tools.experiments.game_actor_classifier_candidates import sections
import os
def identity(path):
    text,fns,refs=parse_object(path)
    return dict(text_SHA256=hashlib.sha256(text).hexdigest(),functions=fns,relocations={str(at):[list(v)for v in vs]for at,vs in refs.items()},non_debug_sections={n:[a,hashlib.sha256(b).hexdigest()]for n,(a,b)in sections(path).items()if n!='.mdebug'})

def prepare_run():
    assert not O.exists()and O.parent==ARTIFACTS.resolve(),('Fresh owned replay child required',str(O))
    helper=TOOLROOT/'tests/game_actor_dependency_order_1502bee4_match_fingerprints_native.py';native='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
    windows=lambda p:subprocess.check_output(['wslpath','-w',str(p)],text=True).strip()
    cmd=[sys.executable,'-I','-B','-X','utf8',str(helper),str(R)]if os.name=='nt'else[native,'-I','-B','-X','utf8',windows(helper),windows(R)]
    q=subprocess.run(cmd,capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr;checked=json.loads(q.stdout);assert checked['passed'];O.mkdir();(O/'fingerprints.json').write_text(json.dumps(checked,indent=2)+'\n')
    for n,d in MANIFEST['originals'].items():
        p=ARTIFACTS/n;assert sha(p)==d;(O/n).write_bytes(p.read_bytes())
    qualify_baseline()
    evaluate(O/'candidate-v7.c','candidate-v7')
    evaluate(O/'candidate-v5.c','candidate-v5')
    for path,key in(('baseline-v4-owner.o','baseline'),('baseline-v4-pre-owner.o','baseline_pre'),('candidate-v7-owner.o','selected'),('candidate-v7-pre-owner.o','selected_pre')):assert identity(O/path)==MANIFEST['runtime_identities'][key]
    measured=json.loads((O/'candidate-v7.json').read_bytes());assert(measured['words'],measured['frame'])==(175,136)
    assert same_functions(O/'candidate-v7-owner.o',O/'baseline-v4-owner.o',(FN,))==37
    (O/'selected-source-v7.json').write_text(json.dumps(dict(passed=True,source_SHA256=sha(O/'candidate-v7.c'),raw_words=175,retail_words=176,frame=136,both_ASM_processor_stages_fresh=True,all37_raw_neighbors_fixed=True,source_installed=False,new_matching_credit=0),indent=2)+'\n')
    for role in('sdk','model','proof','caller_pre','native','normalization','objects','literal','callers','inventory','extra_references'):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_actor_dependency_order_1502bee4_match_'+role],cwd=TOOLROOT.parent,capture_output=True,text=True)
        (O/('role-'+role+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(role,q.stdout[-1500:]+q.stderr[-6500:]);print('Fresh replay role passed: '+role,flush=True)
    for n,d in MANIFEST['derived_guards'].items():assert sha(O/n)==d,n
    assert sha(O/'native-vectors-v16.bin')==MANIFEST['native_vectors_SHA256']
    row=dict(passed=True,eleven_real_qualification_roles_fresh=True,single_default_profile_all38_functions_both_ASM_stages_recompiled=True,new_guards=88,prior1913_owner_rows_preserved=True,insertions=1,frame=136,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n')

def verify_image():
    from tools.tests.game_actor_dependency_order_1502bee4_match_images import predict
    p=ARTIFACTS/'predicted-v26.elf';assert sha(p)==MANIFEST['predicted_ELF_SHA256'];expected,moved=predict((B/'conker/build/conker.us.elf').read_bytes(),p.read_bytes());assert expected==p.read_bytes()and moved==MANIFEST['symbol_permutations']
    for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d and json.loads((ARTIFACTS/n).read_bytes())['passed'],n
    if sha(R/'conker/src/game/generated_58F80.c')==MANIFEST['selected_source_SHA256']:
        for n,d in MANIFEST['selected_sources'].items():assert sha(R/n)==d,n
        assert sha(R/'conker/build/conker.us.elf')==MANIFEST['predicted_ELF_SHA256']
    row=dict(passed=True,complete_image_prediction_freshly_recomputed=True,private_actual_one_IDO_five_stage_Make_and_all1455_object_audit_explicitly_reused=True,whole_image_exclusions=0,protected_bytes=189088,raw_words=175,retail_words=176,frame=136,guard_rows=88,insertions=1,matching_credit=0)
    (O/'image-reuse.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
