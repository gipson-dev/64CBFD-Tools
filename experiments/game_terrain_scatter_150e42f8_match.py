"""Actual frozen owner recipe with constant-preserving word/frame measurements."""
from pathlib import Path
import ast,csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_terrain_scatter_150e42f8_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_TERRAIN_SCATTER_150E42F8_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_150E42F8';SOURCE='src/game/generated_111670.c';OWNER='generated_111670'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1] for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n}
accepted=(B/'tools/experiments/game_actor_placement_15085430_match.py').read_text()
for name in ('commands','compile_actual'):
    node=next(n for n in ast.parse(accepted).body if isinstance(n,ast.FunctionDef) and n.name==name);exec(compile(ast.get_source_segment(accepted,node),'<qualified-frozen-recipe-'+name+'>','exec'),globals())
def evaluate(source,label):
    dest=O/(label+'.json');assert not dest.exists();generated=compile_actual(source,label);raw=O/(label+'-owner.o');assert not raw.exists();raw.write_bytes(generated.read_bytes())
    data,refs=payload(raw,FN);words=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>135I',(O/'original-target.bin').read_bytes());_,functions,_=parse_object(raw)
    frames=[65536-(w&65535) for w in words if w>>16==0x27BD and w&0x8000]
    result=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}') for i,(a,b) in enumerate(zip(words,truth)) if a!=b],
        source_SHA256=sha(source),raw_SHA256=sha(raw),owner_functions=len(functions),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps({k:v for k,v in result.items() if k!='differences'}),flush=True);return raw
from tools.experiments.game_actor_classifier_candidates import sections as runtime_sections
def identity(path):
    data,funcs,refs=parse_object(path)
    return dict(text_SHA256=hashlib.sha256(data).hexdigest(),functions=funcs,relocations={str(k):[list(v) for v in vals] for k,vals in refs.items()},
        non_debug_sections={n:[a,hashlib.sha256(b).hexdigest()] for n,(a,b) in runtime_sections(path).items() if n!='.mdebug'})

def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists() and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(obj),str(source)],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr;return obj

def prepare_run():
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
        p=ARTIFACTS/n;assert sha(p)==d;target=O/n;target.write_bytes(p.read_bytes())
    before=evaluate(B/('conker/'+SOURCE),'baseline-v6')
    raw=evaluate(O/'candidate-root-v20.c','candidate-root-v20')
    assert identity(raw)==MANIFEST['raw_runtime_identity']
    assert len(parse_object(before)[1])==9 and len(parse_object(raw)[1])==1
    compiled=compile_actual(O/'split-main-v10.c','split-main-v10')
    (O/'split-main-v10-owner.o').write_bytes(compiled.read_bytes())
    assert len(parse_object(O/'split-main-v10-owner.o')[1])==8
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','include','-o',str(O/'original-v8.o'),str(O/'original-v8.s')],cwd=C,capture_output=True,text=True)
    assert q.returncode==0,q.stderr
    assert tuple(bound_blob(*payload(O/'original-v8.o',FN),SYMBOLS))==struct.unpack('>135I',(O/'original-target.bin').read_bytes())
    from tools import pad_generated_object as pg
    baseline=assemble(pg.emit_padded_assembly(before,B/'conker/asm/111670.s',word_patches_path=B/'conker/retail_word_patches.us.csv',filename=OWNER),'baseline-pad-replay')
    assert baseline.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
    assemble(pg.emit_padded_assembly(before,B/'conker/asm/111670.s',function_objects={FN:O/'original-v8.o'},word_patches_path=B/'conker/retail_word_patches.us.csv',filename=OWNER),'baseline-template-with-original-v11')
    from tools.tests.game_terrain_scatter_150e42f8_match_selection import main as select
    select();assert sha(O/'normalized-v23.o')==MANIFEST['padded_owner_SHA256']

def verify_image():
    from tools.tests.game_terrain_scatter_150e42f8_match_images import predict
    before=(B/'conker/build/conker.us.elf').read_bytes();reference=(ARTIFACTS/'predicted-v37.elf').read_bytes()
    assert sha(ARTIFACTS/'predicted-v37.elf')==MANIFEST['predicted_ELF_SHA256']
    expected,moved=predict(before,reference);assert expected==reference and moved==MANIFEST['symbol_permutations']
    for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d and json.loads((ARTIFACTS/n).read_bytes())['passed']
    report=dict(passed=True,whole_ELF_prediction_recomputed=True,unchanged_actual_four_stage_Make_and_1454_input_reference_link_receipts_explicitly_reused=True,
        frozen_and_allowed_live_inputs_freshly_hashed=True,whole_image_exclusions=0,source_installed=False,matching_credit=0)
    (O/'image-reuse.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
