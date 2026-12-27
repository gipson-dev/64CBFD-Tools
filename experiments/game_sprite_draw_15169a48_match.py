"""Use the frozen actual owner recipe and measure full raw function words/frames."""
from pathlib import Path
import ast,csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_sprite_draw_15169a48_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_SPRITE_DRAW_15169A48_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_15169A48';SOURCE='src/game/generated_196DB0.c';OWNER='generated_196DB0';WORDS=135
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# Direct IDO verification supplies a live ELF and never runs frozen build recipes.
live_elf = os.environ.get('CBFD_SPRITE_DRAW_15169A48_ELF')
elf_path = Path(live_elf) if live_elf else B/'conker/build/conker.us.elf'
SYMBOLS={n:r[1] for _,n,r,_ in symbol_rows(elf_path.read_bytes()) if n}
if not live_elf:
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
    data,funcs,refs=parse_object(path)
    return dict(text_SHA256=hashlib.sha256(data).hexdigest(),functions=funcs,
        relocations={str(k):[list(v) for v in vals] for k,vals in refs.items()},
        non_debug_sections={n:[a,hashlib.sha256(b).hexdigest()] for n,(a,b) in runtime_sections(path).items() if n!='.mdebug'})

def prepare_run():
    global SOURCE,OWNER
    from concurrent.futures import ThreadPoolExecutor
    assert not O.exists() and O.parent==ARTIFACTS.resolve(),('Fresh owned replay child required',str(O))
    def frozen(item):n,d=item;assert sha(B/n)==d,('Frozen drift',n)
    def live(item):
        n,allowed=item;p=R/n;actual=sha(p) if p.exists() else None
        assert actual in allowed,('Live drift',n)
    def task(item):n,d=item;assert sha(TOOLROOT/n)==d,('Task drift',n)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for _ in pool.map(frozen,MANIFEST['frozen_inputs'].items()):pass
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(task,MANIFEST['task_files'].items()):pass
    O.mkdir()
    for n,d in MANIFEST['originals'].items():
        p=ARTIFACTS/n;assert sha(p)==d;(O/n).write_bytes(p.read_bytes())
    before=evaluate(B/('conker/'+SOURCE),'baseline-v2')
    raw=evaluate(O/'candidate-v21.c','candidate-v21')
    assert identity(raw)==MANIFEST['raw_runtime_identity']
    assert len(parse_object(before)[1])==len(parse_object(raw)[1])==4
    q=subprocess.run(['mips-linux-gnu-as','-EB','-march=vr4300','-mabi=32','-I','include','-o',str(O/'original-v6.o'),str(O/'original-v6.s')],cwd=C,capture_output=True,text=True)
    assert q.returncode==0,q.stderr
    assert tuple(bound_blob(*payload(O/'original-v6.o',FN),SYMBOLS))==struct.unpack('>135I',(O/'original-target.bin').read_bytes())
    from tools.tests.game_sprite_draw_15169a48_match_selection import main as select
    select();assert sha(O/'normalized-v13.o')==MANIFEST['padded_owner_SHA256']
    assert sha(O/'generic-route-v13.o')==MANIFEST['padded_owner_SHA256']
    # The related declaration uses its actual provider-owner recipe.
    prior=SOURCE,OWNER
    SOURCE='src/game/generated_C1D70.c';OWNER='generated_C1D70'
    try:
        for label,source in (('provider-baseline-v11',B/('conker/'+SOURCE)),('provider-signature-v21',O/'provider-signature-v21.c')):
            generated=compile_actual(source,label);saved=O/(label+'-owner.o')
            assert not saved.exists();saved.write_bytes(generated.read_bytes())
            recipe=json.loads((O/(label+'-commands.json')).read_bytes())['expanded_frozen_recipe']
            assert len(recipe)==3 and SOURCE in recipe[0]
            for row in recipe[-2:]:
                q=subprocess.run(row,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr
            padded=C/recipe[-1][recipe[-1].index('-o')+1]
            if label=='provider-baseline-v11':
                assert padded.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
            else:
                assert identity(saved)==MANIFEST['provider_raw_runtime_identity']
                assert sha(padded)==MANIFEST['provider_padded_owner_SHA256']
        assert same_functions(O/'provider-baseline-v11-owner.o',O/'provider-signature-v21-owner.o',('func_1509629C',))==18
        assert normalized_pools(O/'provider-baseline-v11-owner.o')==normalized_pools(O/'provider-signature-v21-owner.o')
    finally:SOURCE,OWNER=prior

def verify_image():
    from tools.tests.game_sprite_draw_15169a48_match_images import predict
    reference=ARTIFACTS/'predicted-v26.elf'
    assert sha(reference)==MANIFEST['predicted_ELF_SHA256']
    expected,moved=predict((B/'conker/build/conker.us.elf').read_bytes(),reference.read_bytes())
    assert expected==reference.read_bytes() and moved==MANIFEST['symbol_permutations']
    assert len((O/'original-target.bin').read_bytes())==540 and len((O/'original-slot.bin').read_bytes())==552
    for n,d in MANIFEST['qualified_receipts'].items():
        assert sha(ARTIFACTS/n)==d and json.loads((ARTIFACTS/n).read_bytes())['passed'],n
    report=dict(passed=True,whole_ELF_prediction_recomputed=True,
        qualified_actual_two_owner_Make_and_1454_input_reference_link_explicitly_reused=True,
        provider_ABI_only_placeholder_delta_explicitly_accounted_and_uncredited=True,
        frozen_allowed_live_and_task_inputs_freshly_hashed=True,whole_image_exclusions=0,matching_credit=0)
    (O/'image-reuse.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
