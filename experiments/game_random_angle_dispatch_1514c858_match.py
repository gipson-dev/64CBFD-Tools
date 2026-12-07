"""Measure complete mixed owner using its frozen five-stage retail recipe."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_random_angle_dispatch_1514c858_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_RANDOM_ANGLE_DISPATCH_1514C858_OUT',str(ARTIFACTS/'public-replay'))).resolve()
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1514C858';SOURCE='src/game/generated_176A00.c';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

def commands(label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    args=['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()]
    q=subprocess.run(args,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    result=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(result)==5 and result[0][1].endswith('asm_processor.py')and result[2][1].endswith('asm_processor.py'),(q.stdout,q.stderr)
    assert result[1][0].endswith('/cc')and'pad_generated_object.py'in result[3][1]and result[4][0].endswith('-as')
    return result

def compile_actual(source,label):
    recipe=commands(label);pre,cc,post=recipe[:3]
    pre=[source.relative_to(C).as_posix()if x==SOURCE else x for x in pre]
    post=[source.relative_to(C).as_posix()if x==SOURCE else x for x in post]
    assert pre[-2]=='>'and all(x in cc for x in('-O2','-g3','-mips2','-o32','-DF3DEX_GBI_2'))
    logs=[]
    with(C/pre[-1]).open('wb')as stream:
        q=subprocess.run(pre[:-2],cwd=C,stdout=stream,stderr=subprocess.PIPE);logs.append(q.stderr.decode());assert q.returncode==0,logs[-1]
    for step in(cc,post):
        q=subprocess.run(step,cwd=C,capture_output=True,text=True);logs.append(q.stdout+q.stderr);assert q.returncode==0,logs[-1]
    (O/(label+'-diagnostics.txt')).write_text(''.join(logs))
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=[pre,cc,post]),indent=2)+'\n')
    return C/cc[cc.index('-o')+1]

def evaluate(source,label):
    raw=compile_actual(source,label);frozen=O/(label+'-owner.o');assert not frozen.exists();frozen.write_bytes(raw.read_bytes())
    d,refs=payload(frozen,FN);words=bound_blob(d,refs,{n:SYMBOLS[n]for rows in refs.values()for _,n in rows})
    truth=struct.unpack('>135I',(O/'original-target.bin').read_bytes());text,functions,relocs=parse_object(frozen)
    frames=[65536-(w&65535)for w in words if w>>16==0x27bd and w&0x8000]
    q=dict(words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],functions={n:v['size']//4 for n,v in functions.items()},pools=repr(normalized_pools(frozen)),source_SHA256=sha(source),raw_SHA256=sha(frozen),source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(frozen)],text=True))
    print(json.dumps({k:v for k,v in q.items()if k not in('differences','functions','pools')}),flush=True);return frozen



def qualify_raw(path):
    from tools.experiments.game_actor_classifier_candidates import sections
    expected=MANIFEST['raw_runtime_identity'];data,functions,refs=parse_object(path)
    assert hashlib.sha256(data).hexdigest()==expected['text_sha256']and functions==expected['functions']
    assert {str(at):[list(v)for v in values]for at,values in refs.items()}==expected['relocations']
    ss=sections(path);assert sorted(ss)==expected['section_names']
    assert {name:[address,hashlib.sha256(blob).hexdigest()]for name,(address,blob)in ss.items()if name!='.mdebug'}==expected['all_non_debug_sections']
    assert ss['.mdebug'][1][:2]==b'\x70\x09'

def prepare_run():
    from concurrent.futures import ThreadPoolExecutor
    assert not O.exists()and O.parent==ARTIFACTS.resolve(),('Need a fresh owned replay child',str(O))
    def tool(item):n,d=item;assert sha(TOOLROOT/n)==d,('Tools drift',n)
    def live(item):n,allowed=item;assert sha(R/n)in allowed,('Live drift',n)
    def frozen(item):n,d=item;assert sha(B/n)==d,('Frozen drift',n)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(frozen,MANIFEST['frozen_inputs'].items()):pass
    O.mkdir()
    for n,d in MANIFEST['originals'].items():
        assert sha(ARTIFACTS/n)==d;dst=O/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((ARTIFACTS/n).read_bytes())
    evaluate(B/'conker/src/game/generated_176A00.c','baseline-v7')
    from tools.tests import game_random_angle_dispatch_1514c858_match_selection as selection
    from tools.tests import game_random_angle_dispatch_1514c858_match_caller_compiler as compiler
    compiler.compile_caller(B/'conker/src/game/generated_E0F60.c','caller-baseline-v9')
    compiler.compile_caller(O/'caller-candidate-v9.c','caller-candidate-v9')
    selection.main()
    assert sha(O/'selected-source-v15.c')==MANIFEST['selected_source_SHA256'];qualify_raw(O/'selected-v15-owner.o')
    assert sha(O/'selected-v15-generated.o')==sha(O/'selected-v15-generic.o')==MANIFEST['padded_owner_SHA256']
    assert (O/'selected-guards-v15.csv').read_bytes()==(O/'guard-reference-v25.csv').read_bytes()
