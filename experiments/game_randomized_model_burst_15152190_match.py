"""Execute the frozen generated owner's actual five-stage GLOBAL_ASM recipe."""
from pathlib import Path
import ast,csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_randomized_model_burst_15152190_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_RANDOMIZED_MODEL_BURST_15152190_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_15152190';SOURCE='src/game/generated_17CAF0.c';OWNER='generated_17CAF0';WORDS=228
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

def commands(label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==5 and rows[1][0].endswith('/cc')and all(f in rows[1]for f in('-O2','-g3','-mips2','-o32')),q.stdout
    assert rows[0][1].endswith('/asm_processor.py')and rows[2][1].endswith('/asm_processor.py')and '--post-process'in rows[2]
    assert rows[3][1].endswith('/pad_generated_object.py')and rows[4][0].endswith('-as')and rows[3][rows[3].index('--filename')+1]==OWNER
    return rows

def compile_actual(source,label):
    recipe=commands(label);actual=[]
    for i,row in enumerate(recipe[:3]):
        args=[source.relative_to(C).as_posix()if v==SOURCE else v for v in row];output=None
        if i==0:
            at=args.index('>');output=C/args[at+1];assert not output.exists();args=args[:at]
        q=subprocess.run(args,cwd=C,capture_output=True,text=True)
        (O/(label+'-stage%d.log'%i)).write_text(q.stderr if i==0 else q.stdout+q.stderr);assert q.returncode==0,q.stdout+q.stderr
        if output is not None:output.write_text(q.stdout)
        actual.append(args)
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=actual,compiler_invocations=1),indent=2)+'\n')
    return C/recipe[1][recipe[1].index('-o')+1]

def evaluate(source,label):
    dest=O/(label+'.json');assert not dest.exists();generated=compile_actual(source,label);raw=O/(label+'-owner.o');assert not raw.exists();raw.write_bytes(generated.read_bytes())
    data,refs=payload(raw,FN);words=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>228I',(O/'original-target.bin').read_bytes());_,functions,_=parse_object(raw)
    frames=[65536-(w&65535)for w in words if w>>16==0x27bd and w&0x8000]
    result=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],source_SHA256=sha(source),raw_SHA256=sha(raw),owner_functions=len(functions),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True))
    print(json.dumps({k:v for k,v in result.items()if k!='differences'}),flush=True);return raw

def qualify_baseline():
    dest=O/'baseline-qualified-v2.json';assert not dest.exists();raw=evaluate(B/('conker/'+SOURCE),'baseline-v2')
    recipe=json.loads((O/'baseline-v2-commands.json').read_bytes())['expanded_frozen_recipe']
    frozen=(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix();assert sum(r.count('retail_word_patches.us.csv')for r in recipe[3:])==1
    for row in recipe[3:]:
        q=subprocess.run([frozen if v=='retail_word_patches.us.csv'else v for v in row],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr
    padded=O/'baseline-padded-v2.o';assert not padded.exists();padded.write_bytes((C/recipe[-1][recipe[-1].index('-o')+1]).read_bytes());gold=B/('conker/build/'+SOURCE+'.o')
    assert padded.read_bytes()==gold.read_bytes()and normalized_pools(padded)==normalized_pools(gold)
    count=same_functions(padded,gold);guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').open())if r['filename']==OWNER]
    result=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=count,prior_owner_guards=len(guards),actual_Make_stages=5,compiler_invocations=1,pools_identical=True,raw_SHA256=sha(raw),padded_SHA256=sha(padded),source_installed=False,candidate_compiles=0,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


from tools.experiments.game_actor_classifier_candidates import sections as runtime_sections
def identity(path):
    blob,functions,refs=parse_object(path)
    return dict(text_SHA256=hashlib.sha256(blob).hexdigest(),functions=functions,relocations={str(at):[list(v)for v in vs]for at,vs in refs.items()},non_debug_sections={n:[a,hashlib.sha256(b).hexdigest()]for n,(a,b)in runtime_sections(path).items()if n!='.mdebug'})

def prepare_run():
    assert not O.exists()and O.parent==ARTIFACTS.resolve(),('Fresh owned replay child required',str(O))
    helper=TOOLROOT/'tests/game_randomized_model_burst_15152190_match_fingerprints_native.py'
    if os.name=='nt':cmd=[sys.executable,'-I','-B','-X','utf8',str(helper),str(R)]
    else:
        native='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
        windows=lambda p:subprocess.check_output(['wslpath','-w',str(p)],text=True).strip()
        cmd=[native,'-I','-B','-X','utf8',windows(helper),windows(R)]
    q=subprocess.run(cmd,capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr
    fingerprints=json.loads(q.stdout);assert fingerprints['passed'];O.mkdir();(O/'fingerprints.json').write_text(json.dumps(fingerprints,indent=2)+'\n')
    for name,d in MANIFEST['originals'].items():
        p=ARTIFACTS/name;assert sha(p)==d;target=O/name;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
    qualify_baseline();assert identity(O/'baseline-v2-owner.o')==MANIFEST['baseline_raw_runtime_identity']
    raw=evaluate(O/'candidate-v10.c','candidate-v10');assert identity(raw)==MANIFEST['raw_runtime_identity']
    assert len(parse_object(raw)[1])==41 and same_functions(O/'baseline-v2-owner.o',raw,(FN,))==40
    assert normalized_pools(O/'baseline-v2-owner.o')==normalized_pools(raw)
    (O/'neighbors-v8.json').write_text(json.dumps(dict(passed=True,all40_neighbors_and_pools_fixed=True))+'\n')
    from tools.tests.game_randomized_model_burst_15152190_match_inventory import main as inventory
    from tools.tests.game_randomized_model_burst_15152190_match_interfaces import main as interfaces
    from tools.tests.game_randomized_model_burst_15152190_match_selection import main as selection
    from tools.tests.game_randomized_model_burst_15152190_match_sections import main as sections
    inventory();selection();interfaces();sections()
    assert sha(O/'inventory-v3.json')==MANIFEST['original_inventory_SHA256']
    assert sha(O/'selected-v11-generated.o')==sha(O/'selected-v11-generic.o')==MANIFEST['padded_owner_SHA256']
    assert (O/'selected-guards-v9.csv').read_bytes()==(O/'guard-reference-v26.csv').read_bytes()
def verify_image():
    from tools.tests.game_randomized_model_burst_15152190_match_images import predict
    p=ARTIFACTS/'predicted-v24.elf';assert sha(p)==MANIFEST['predicted_ELF_SHA256']
    expected,moved=predict((B/'conker/build/conker.us.elf').read_bytes(),p.read_bytes());assert expected==p.read_bytes()and moved==MANIFEST['symbol_permutations']
    for name,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/name)==d and json.loads((ARTIFACTS/name).read_bytes())['passed'],name
    result=dict(passed=True,whole_ELF_prediction_recomputed=True,actual_five_stage_one_IDO_Make_and_fresh1454_input_reference_link_explicitly_reused=True,
      all1455_objects_and189088_protected_bytes_qualified=True,all40_neighbors417_prior_guards_fixed=True,
      actual177_word_caller_and15_word_model_wrapper_qualified=True,root228_words_including_preserved_break_traps_qualified=True,
      unmatched256_word_constructor_and_other_services_bounded=True,whole_image_exclusions=0,matching_credit=0)
    (O/'image-reuse.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
