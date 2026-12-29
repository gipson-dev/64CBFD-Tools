"""Actual frozen six-stage owner recipe, including the retained point-effect override."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_ground_rebound_effect_151389a8_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_GROUND_REBOUND_EFFECT_151389A8_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_151389A8';SOURCE='src/game_161520.c';OWNER='game_161520';EFFECTS_SOURCE='src/game/translation_units/161520_actor_point_effects.c'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
# The installed callback verifier resolves the current build. Historical replays
# continue to require their pinned ELF unless a caller explicitly selects one.
SYMBOL_ELF = Path(os.environ.get('CBFD_REBOUND_SYMBOL_ELF', B/'conker/build/conker.us.elf'))
SYMBOLS={n:r[1] for _,n,r,_ in symbol_rows(SYMBOL_ELF.read_bytes()) if n}
def commands(label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    rows=[shlex.split(s) for s in q.stdout.replace('\\\n','').splitlines() if s and not s.startswith('rm ')]
    assert len(rows)==6 and rows[0][1].endswith('asm_processor.py') and rows[2][1].endswith('asm_processor.py') and rows[4][1].endswith('pad_c_object.py')
    assert rows[3][-1]==EFFECTS_SOURCE and '--function-object' in rows[4] and rows[4][rows[4].index('--rodata-symbol')+1]=='jtbl_800A4350_game'
    assert all(all(f in rows[i] for f in('-O2','-g3','-mips2','-o32')) for i in(1,3));return rows,q.stderr
def compile_actual(source,label):
    recipe,warnings=commands(label);pre,cc,post,effects=recipe[:4]
    assert sha(C/EFFECTS_SOURCE)==sha(B/'conker'/EFFECTS_SOURCE)
    pre=[source.relative_to(C).as_posix() if v==SOURCE else v for v in pre];post=[source.relative_to(C).as_posix() if v==SOURCE else v for v in post]
    logs=[warnings];assert pre[-2]=='>'
    with (C/pre[-1]).open('wb') as dst:q=subprocess.run(pre[:-2],cwd=C,stdout=dst,stderr=subprocess.PIPE);logs.append(q.stderr.decode());assert q.returncode==0,logs[-1]
    for row in(cc,post,effects):
        q=subprocess.run(row,cwd=C,capture_output=True,text=True);logs.append(q.stdout+q.stderr);assert q.returncode==0,logs[-1]
    (O/(label+'-diagnostics.txt')).write_text(''.join(logs));(O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=[pre,cc,post,effects]),indent=2)+'\n')
    raw=O/(label+'-owner.o');fx=O/(label+'-effects.o');assert not raw.exists() and not fx.exists()
    raw.write_bytes((C/cc[cc.index('-o')+1]).read_bytes());fx.write_bytes((C/effects[effects.index('-o')+1]).read_bytes());return raw
def evaluate(source,label):
    dest=O/(label+'.json');assert not dest.exists();raw=compile_actual(source,label)
    data,refs=payload(raw,FN);words=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>134I',(O/'original-target.bin').read_bytes());_,functions,_=parse_object(raw)
    frames=[65536-(w&65535) for w in words if w>>16==0x27bd and w&0x8000]
    result=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),
        differences=[(i,f'{a:08X}',f'{b:08X}') for i,(a,b) in enumerate(zip(words,truth)) if a!=b],source_SHA256=sha(source),raw_SHA256=sha(raw),
        effects_SHA256=sha(O/(label+'-effects.o')),owner_functions=len(functions),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps({k:v for k,v in result.items() if k!='differences'}),flush=True);return raw
from tools.experiments.game_actor_classifier_candidates import sections as runtime_sections
def identity(path):
    data,funcs,refs=parse_object(path)
    return dict(text_SHA256=hashlib.sha256(data).hexdigest(),functions=funcs,relocations={str(k):[list(v) for v in vals] for k,vals in refs.items()},
        non_debug_sections={n:[a,hashlib.sha256(b).hexdigest()] for n,(a,b) in runtime_sections(path).items() if n!='.mdebug'})

def prepare_run():
    from concurrent.futures import ThreadPoolExecutor
    assert not O.exists() and O.parent==ARTIFACTS.resolve(),('Fresh owned replay child required',str(O))
    def frozen(item):n,d=item;assert sha(B/n)==d,('Frozen drift',n)
    def live(item):n,allowed=item;assert sha(R/n) in allowed,('Live drift',n)
    def task(item):n,d=item;assert sha(TOOLROOT/n)==d,('Task drift',n)
    with ThreadPoolExecutor(max_workers=8) as pool:
        for _ in pool.map(frozen,MANIFEST['frozen_inputs'].items()):pass
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(task,MANIFEST['task_files'].items()):pass
    O.mkdir()
    for n,d in MANIFEST['originals'].items():
        p=ARTIFACTS/n;assert sha(p)==d;target=O/n;target.parent.mkdir(parents=True,exist_ok=True);target.write_bytes(p.read_bytes())
    before=evaluate(B/('conker/'+SOURCE),'baseline-v6');raw=evaluate(O/'candidate-v12.c','candidate-v12')
    assert same_functions(before,raw,(FN,))==63 and normalized_pools(before)==normalized_pools(raw)
    assert identity(raw)==MANIFEST['raw_runtime_identity']
    assert identity(O/'candidate-v12-effects.o')==MANIFEST['effects_runtime_identity']
    from tools.tests.game_ground_rebound_effect_151389a8_match_selection import assemble,emit,main as select
    baseline=assemble(emit(before,B/'conker/retail_word_patches.us.csv',O/'baseline-v6-effects.o'),'baseline-pad-replay')
    assert baseline.read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
    select();assert sha(O/'normalized-v22.o')==MANIFEST['padded_owner_SHA256']

def verify_image():
    from tools.tests.game_ground_rebound_effect_151389a8_match_images import predict
    before=(B/'conker/build/conker.us.elf').read_bytes();reference=(ARTIFACTS/'predicted-v32.elf').read_bytes()
    assert sha(ARTIFACTS/'predicted-v32.elf')==MANIFEST['predicted_ELF_SHA256']
    expected,moved=predict(before,reference);assert expected==reference and moved==MANIFEST['symbol_permutations']
    for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d and json.loads((ARTIFACTS/n).read_bytes())['passed']
    report=dict(passed=True,whole_ELF_prediction_recomputed=True,unchanged_actual_six_stage_Make_and_1454_input_reference_link_receipts_explicitly_reused=True,
        frozen_and_allowed_live_inputs_freshly_hashed=True,whole_image_exclusions=0,source_installed=False,matching_credit=0)
    (O/'image-reuse.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
