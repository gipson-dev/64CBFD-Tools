"""Compile the closed generated owner using actual pre/postprocessing and profile."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_mesh_centroid_rotation_151196d4_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_MESH_CENTROID_151196D4_OUT',str(ARTIFACTS/'public-replay'))).resolve()
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_151196D4';SOURCE='src/game/generated_142560.c';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()

def commands(label,has_asm):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    args=['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix()]
    if has_asm:args.append('GLOBAL_ASM_C_FILES='+SOURCE)
    args.append(target.relative_to(C).as_posix());q=subprocess.run(args,cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    result=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(result)==(5 if has_asm else 3),(q.stdout,q.stderr)
    return result

def compile_actual(source,label,has_asm):
    recipe=commands(label,has_asm);args=recipe[1 if has_asm else 0];assert args[0].endswith('/cc')and '-O2'in args and '-g3'in args and '-mips2'in args and '-o32'in args
    executed=[];log=''
    for step in recipe[:3 if has_asm else 1]:
        step=[source.relative_to(C).as_posix()if x==SOURCE else x for x in step];executed.append(step)
        if '>'in step:
            assert step[-2]=='>'
            with(C/step[-1]).open('wb')as output:q=subprocess.run(step[:-2],cwd=C,stdout=output,stderr=subprocess.PIPE)
            log+=q.stderr.decode();(O/(label+'-diagnostics.txt')).write_text(log);assert q.returncode==0,'Compiler failure; see '+str(O/(label+'-diagnostics.txt'))
        else:
            q=subprocess.run(step,cwd=C,capture_output=True,text=True);log+=q.stdout+q.stderr;(O/(label+'-diagnostics.txt')).write_text(log);assert q.returncode==0,'Compiler failure; see '+str(O/(label+'-diagnostics.txt'))
    (O/(label+'-diagnostics.txt')).write_text(log);(O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=executed),indent=2)+'\n')
    raw=C/args[args.index('-o')+1];return raw

def evaluate(source,label,has_asm=False):
    raw=compile_actual(source,label,has_asm);frozen=O/(label+'-owner.o');assert not frozen.exists();frozen.write_bytes(raw.read_bytes())
    d,refs=payload(frozen,FN);symbols={n:SYMBOLS[n]for rows in refs.values()for _,n in rows};words=bound_blob(d,refs,symbols);truth=struct.unpack('>153I',(O/'original-target.bin').read_bytes())
    text,functions,relocs=parse_object(frozen)
    frames=[-(w&65535)+65536 for w in words if w>>16==0x27bd and w&0x8000]
    q=dict(words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],functions={n:v['size']//4 for n,v in functions.items()},pools=repr(normalized_pools(frozen)),source_SHA256=sha(source),raw_SHA256=sha(frozen),source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(frozen)],text=True));print(json.dumps({k:v for k,v in q.items()if k not in('differences','functions','pools')}),flush=True);return frozen

from tools.experiments.game_actor_state_tick_integration import symbol_rows
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}


def qualify_raw(path):
    """Enforce full runtime contents; only raw directory-dependent debug bytes vary."""
    from tools.experiments.game_actor_classifier_candidates import sections
    expected=MANIFEST['raw_runtime_identity'];data,functions,refs=parse_object(path)
    assert hashlib.sha256(data).hexdigest()==expected['text_sha256']
    assert functions==expected['functions']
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
    evaluate(B/'conker/src/game/generated_142560.c','baseline-v12',True)
    from tools.tests import game_mesh_centroid_rotation_151196d4_match_selection as selection
    selection.main()
    assert sha(O/'selected-source-v16.c')==MANIFEST['selected_source_SHA256']
    qualify_raw(O/'selected-v16-owner.o')
    assert sha(O/'selected-v16-generated.o')==sha(O/'selected-v16-generic.o')==MANIFEST['padded_owner_SHA256']
    assert (O/'selected-guards-v16.csv').read_bytes()==(O/'guard-reference-v28.csv').read_bytes()
