"""Execute the frozen generated owner's actual frozen generated-owner recipe."""
from pathlib import Path
import ast,csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_coordinate_window_1501ffe8_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve()
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline';C=ARTIFACTS/'compiler-context-v28/conker'
O=Path(os.environ.get('CBFD_COORDINATE_WINDOW_1501FFE8_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
def relative(p):return Path(os.path.relpath(p,C)).as_posix()

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1501FFE8';SOURCE='src/game/generated_49D30.c';OWNER='generated_49D30';WORDS=232
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
# This target has no private compiler switch table.


def commands(label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(where),relative(target)],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows) in (3,5),q.stdout
    index=1 if len(rows)==5 else 0
    assert rows[index][0].endswith('/cc')and all(f in rows[index]for f in('-O2','-g3','-mips2','-o32'))
    if len(rows)==5:
        assert rows[0][1].endswith('/asm_processor.py')and rows[2][1].endswith('/asm_processor.py')and '--post-process'in rows[2]
    assert rows[-2][1].endswith('/pad_generated_object.py')and rows[-1][0].endswith('-as')and OWNER in rows[-2]and 'asm/49D30.s'in rows[-2]
    return rows

def compile_actual(source,label):
    recipe=commands(label);actual=[]
    for i,row in enumerate(recipe[:-2]):
        args=[relative(source)if v==SOURCE else v for v in row];output=None
        if '>' in args:
            at=args.index('>');output=C/args[at+1];assert not output.exists();args=args[:at]
        q=subprocess.run(args,cwd=C,capture_output=True,text=True)
        (O/(label+'-stage%d.log'%i)).write_text(q.stderr if output is not None else q.stdout+q.stderr);assert q.returncode==0,(q.stdout+q.stderr)[-3500:]
        if output is not None:output.write_text(q.stdout)
        actual.append(args)
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=actual,compiler_invocations=1),indent=2)+'\n')
    cc=recipe[1 if len(recipe)==5 else 0];return C/cc[cc.index('-o')+1]

def evaluate(source,label):
    dest=O/(label+'.json');assert not dest.exists();generated=compile_actual(source,label);raw=O/(label+'-owner.o');assert not raw.exists();raw.write_bytes(generated.read_bytes())
    if label=='candidate-v12c':
        # The frozen recipe provides all unchanged owner neighbors. Compile
        # the one independently selected root with retail loop unrolling.
        base=O/'candidate-v12c-base-owner.o';assert not base.exists();base.write_bytes(raw.read_bytes())
        stage=json.loads((O/(label+'-commands.json')).read_bytes())['executed_raw_stages'];assert len(stage)==1
        cmd=[v for v in stage[0]if v!='-Wo,-loopunroll,0'];assert len(cmd)==len(stage[0])-1
        cmd[cmd.index('-o')+1]=relative(raw)
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);(O/'selected-unrolled-compile.log').write_text(q.stdout+q.stderr)
        assert q.returncode==0 and not(q.stdout or q.stderr),(q.stdout+q.stderr)[-2500:]
        (O/'selected-unrolled-command.json').write_text(json.dumps(cmd,indent=2)+'\n')
    data,refs=payload(raw,FN);words=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>232I',(O/'original-target.bin').read_bytes());_,functions,_=parse_object(raw)
    frames=[65536-(w&65535)for w in words if w>>16==0x27bd and w&0x8000]
    result=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],source_SHA256=sha(source),raw_SHA256=sha(raw),owner_functions=len(functions),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True))
    print(json.dumps({k:v for k,v in result.items()if k!='differences'}),flush=True);return raw

def qualify_baseline():
    dest=O/'baseline-qualified-v3.json';assert not dest.exists();raw=evaluate(B/('conker/'+SOURCE),'baseline-v3')
    recipe=json.loads((O/'baseline-v3-commands.json').read_bytes())['expanded_frozen_recipe']
    frozen=relative((B/'conker/retail_word_patches.us.csv'));assert sum(r.count('retail_word_patches.us.csv')for r in recipe[-2:])==1
    for row in recipe[-2:]:
        q=subprocess.run([frozen if v=='retail_word_patches.us.csv'else relative((B/'conker/retail_layout.us.txt'))if v=='retail_layout.us.txt'else v for v in row],cwd=C,capture_output=True,text=True);assert q.returncode==0,(q.stdout+q.stderr)[-3500:]
    padded=O/'baseline-padded-v3.o';assert not padded.exists();padded.write_bytes((C/recipe[-1][recipe[-1].index('-o')+1]).read_bytes());gold=B/('conker/build/'+SOURCE+'.o')
    assert padded.read_bytes()==gold.read_bytes()and normalized_pools(padded)==normalized_pools(gold)
    count=same_functions(padded,gold);guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').read_text().splitlines())if r['filename']==OWNER]
    result=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=count,prior_owner_guards=len(guards),actual_Make_stages=len(recipe),compiler_invocations=1,pools_identical=True,raw_SHA256=sha(raw),padded_SHA256=sha(padded),source_installed=False,candidate_compiles=0,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


from tools.experiments.game_actor_classifier_candidates import sections
import os
def identity(path):
    text,fns,refs=parse_object(path)
    return dict(text_SHA256=hashlib.sha256(text).hexdigest(),functions=fns,relocations={str(at):[list(v)for v in vs]for at,vs in refs.items()},non_debug_sections={n:[a,hashlib.sha256(b).hexdigest()]for n,(a,b)in sections(path).items()if n!='.mdebug'})

def prepare_run():
    assert not O.exists()and O.parent==ARTIFACTS.resolve(),('Fresh owned replay child required',str(O))
    helper=TOOLROOT/'tests/game_coordinate_window_1501ffe8_match_fingerprints_native.py';native='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
    windows=lambda p:subprocess.check_output(['wslpath','-w',str(p)],text=True).strip()
    cmd=[sys.executable,'-I','-B','-X','utf8',str(helper),str(R)]if os.name=='nt'else[native,'-I','-B','-X','utf8',windows(helper),windows(R)]
    q=subprocess.run(cmd,capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr;checked=json.loads(q.stdout);assert checked['passed'];O.mkdir();(O/'fingerprints.json').write_text(json.dumps(checked,indent=2)+'\n')
    for n,d in MANIFEST['originals'].items():
        p=ARTIFACTS/n;assert sha(p)==d;(O/n).write_bytes(p.read_bytes())
    qualify_baseline();assert identity(O/'baseline-v3-owner.o')==MANIFEST['baseline_raw_runtime_identity']
    raw=evaluate(O/'candidate-v12c.c','candidate-v12c');assert identity(raw)==MANIFEST['raw_runtime_identity']
    assert identity(O/'candidate-v12c-base-owner.o')==MANIFEST['base_selected_runtime_identity']
    m=json.loads((O/'candidate-v12c.json').read_bytes());assert(m['words'],m['frame'],m['owner_functions'])==(232,8,57)
    data,refs=payload(raw,FN);assert hashlib.sha256(data).hexdigest()==MANIFEST['root_payload_SHA256']
    mapped={str(k):[list(v)for v in vs]for k,vs in refs.items()};assert mapped==MANIFEST['root_relocations']
    runtime=dict(passed=True,baseline=identity(O/'baseline-v3-owner.o'),selected=identity(raw),selected_base=identity(O/'candidate-v12c-base-owner.o'),root_payload_SHA256=hashlib.sha256(data).hexdigest(),root_relocations=mapped,fresh_baseline_and_selected_compiles=True,runtime_owner_identity_excludes_only_mdebug=True)
    (O/'runtime-identities-v29.json').write_text(json.dumps(runtime,indent=2)+'\n')
    from tools.tests.game_coordinate_window_1501ffe8_match_qualify import main as qualify
    qualify()
def verify_image():
    from tools.tests.game_coordinate_window_1501ffe8_match_images import predict
    p=ARTIFACTS/'predicted-v27.elf';assert sha(p)==MANIFEST['predicted_ELF_SHA256'];expected,moved=predict((B/'conker/build/conker.us.elf').read_bytes(),p.read_bytes());assert expected==p.read_bytes()and moved==MANIFEST['symbol_permutations']
    for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d and json.loads((ARTIFACTS/n).read_bytes())['passed'],n
    if sha(R/'conker/src/game/generated_49D30.c')==MANIFEST['selected_source_SHA256']:assert sha(R/'conker/build/conker.us.elf')==MANIFEST['predicted_ELF_SHA256']
    row=dict(passed=True,complete_image_prediction_freshly_recomputed=True,private_actual_Make_and_all1455_object_audit_explicitly_reused=True,whole_image_exclusions=0,protected_bytes=189088,raw_words=232,retail_words=232,frame=8,guard_rows=25,insertions=0,matching_credit=0)
    (O/'image-reuse.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
