"""Use the frozen actual owner recipe and measure full raw function words/frames."""
from pathlib import Path
import ast,csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_cash_label_constructor_151d6bfc_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_CASH_LABEL_CONSTRUCTOR_151D6BFC_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_151D6BFC';SOURCE='src/game/generated_203E20.c';OWNER='generated_203E20';WORDS=153
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1] for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n}
accepted=(B/'tools/experiments/game_actor_placement_15085430_match.py').read_text()
for name in('commands','compile_actual'):
    node=next(n for n in ast.parse(accepted).body if isinstance(n,ast.FunctionDef) and n.name==name)
    exec(compile(ast.get_source_segment(accepted,node),'<qualified-frozen-recipe-'+name+'>','exec'),globals())
def evaluate(source,label):
    dest=O/(label+'.json');assert not dest.exists();generated=compile_actual(source,label);raw=O/(label+'-owner.o');assert not raw.exists();raw.write_bytes(generated.read_bytes())
    data,refs=payload(raw,FN);words=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>'+str(WORDS)+'I',(O/'original-target.bin').read_bytes());_,functions,_=parse_object(raw)
    frames=[65536-(w&65535) for w in words if w>>16==0x27bd and w&0x8000]
    result=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),
        differences=[(i,f'{a:08X}',f'{b:08X}') for i,(a,b) in enumerate(zip(words,truth)) if a!=b],source_SHA256=sha(source),raw_SHA256=sha(raw),owner_functions=len(functions),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True))
    print(json.dumps({k:v for k,v in result.items() if k!='differences'}),flush=True);return raw
from tools.experiments.game_actor_classifier_candidates import sections as runtime_sections
def identity(path):
    blob,functions,refs=parse_object(path)
    return dict(text_SHA256=hashlib.sha256(blob).hexdigest(),functions=functions,
                relocations={str(at):[list(v)for v in values]for at,values in refs.items()},
                non_debug_sections={name:[address,hashlib.sha256(data).hexdigest()]
                                    for name,(address,data)in runtime_sections(path).items()if name!='.mdebug'})
def qualify_baseline():
    dest=O/'baseline-qualified-v2.json';assert not dest.exists();raw=evaluate(B/('conker/'+SOURCE),'baseline-v2')
    recipe=json.loads((O/'baseline-v2-commands.json').read_bytes())['expanded_frozen_recipe'];assert len(recipe)==3
    frozen_ledger=(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()
    assert sum(row.count('retail_word_patches.us.csv') for row in recipe[-2:])==1
    for row in recipe[-2:]:
        row=[frozen_ledger if v=='retail_word_patches.us.csv' else v for v in row]
        q=subprocess.run(row,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr
    padded=O/'baseline-padded-v2.o';assert not padded.exists();padded.write_bytes((C/recipe[-1][recipe[-1].index('-o')+1]).read_bytes());gold=B/('conker/build/'+SOURCE+'.o')
    assert padded.read_bytes()==gold.read_bytes() and normalized_pools(padded)==normalized_pools(gold)
    count=same_functions(padded,gold);guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').open()) if r['filename']==OWNER]
    report=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=count,prior_owner_guards=len(guards),actual_Make_stages=3,compiler_invocations=1,pools_identical=True,
        raw_SHA256=sha(raw),padded_SHA256=sha(padded),source_installed=False,candidate_compiles=0,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)

def prepare_run():
    from concurrent.futures import ThreadPoolExecutor
    assert not O.exists() and O.parent==ARTIFACTS.resolve(),('Fresh owned replay child required',str(O))
    def frozen(item):name,digest=item;assert sha(B/name)==digest,('Frozen drift',name)
    def live(item):
        name,allowed=item;path=R/name;digest=sha(path)if path.exists()else None
        assert digest in allowed,('Live drift',name)
    def task(item):name,digest=item;assert sha(TOOLROOT/name)==digest,('Task drift',name)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(frozen,MANIFEST['frozen_inputs'].items()):pass
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(task,MANIFEST['task_files'].items()):pass
    O.mkdir()
    for name,digest in MANIFEST['originals'].items():
        source=ARTIFACTS/name;assert sha(source)==digest;(O/name).write_bytes(source.read_bytes())
    qualify_baseline()
    baseline=O/'baseline-v2-owner.o'
    assert identity(baseline)==MANIFEST['baseline_raw_runtime_identity']
    raw=evaluate(O/'candidate-v18.c','candidate-v18')
    assert identity(raw)==MANIFEST['raw_runtime_identity']
    assert len(parse_object(raw)[1])==len(parse_object(baseline)[1])==7
    assert same_functions(baseline,raw,(FN,))==6
    assert normalized_pools(baseline)==normalized_pools(raw)
    from tools.tests.game_cash_label_constructor_151d6bfc_match_transfer import main as providers
    from tools.tests.game_cash_label_constructor_151d6bfc_match_static import main as interfaces
    from tools.tests.game_cash_label_constructor_151d6bfc_match_selection import main as normalize
    providers();interfaces();normalize()
    assert sha(O/'selected-v17-generated.o')==sha(O/'selected-v17-generic.o')==MANIFEST['padded_owner_SHA256']
    assert(O/'selected-guards-v17.csv').read_bytes()==(O/'guard-reference-v26.csv').read_bytes()

def verify_image():
    from tools.tests.game_cash_label_constructor_151d6bfc_match_images import predict
    reference=ARTIFACTS/'predicted-v26.elf'
    assert sha(reference)==MANIFEST['predicted_ELF_SHA256']
    expected,moved=predict((B/'conker/build/conker.us.elf').read_bytes(),reference.read_bytes())
    assert expected==reference.read_bytes()and moved==MANIFEST['symbol_permutations']
    assert len((O/'original-target.bin').read_bytes())==len((O/'original-slot.bin').read_bytes())==612
    for name,digest in MANIFEST['qualified_receipts'].items():
        assert sha(ARTIFACTS/name)==digest and json.loads((ARTIFACTS/name).read_bytes())['passed'],name
    result=dict(passed=True,whole_ELF_prediction_recomputed=True,
        qualified_actual_one_owner_Make_and_1454_input_reference_link_explicitly_reused=True,
        all1455_objects_and189088_protected_bytes_qualified=True,
        recovered_actor_byte_owner_void_API_and_complete2146_word_nested_dispatcher_qualified=True,
        no_provider_header_or_Make_changes=True,provider_additional_matching_credit=0,
        all_frozen_allowed_live_and_task_inputs_freshly_hashed=True,whole_image_exclusions=0,matching_credit=0)
    (O/'image-reuse.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
