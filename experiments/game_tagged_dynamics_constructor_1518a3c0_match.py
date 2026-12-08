"""Compile the full owner through the actual frozen retail Make profile."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_tagged_dynamics_constructor_1518a3c0_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_TAGGED_DYNAMICS_CONSTRUCTOR_1518A3C0_OUT',str(ARTIFACTS/'public-replay'))).resolve()
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1518A3C0';SOURCE='src/game/generated_1B7870.c';OWNER='generated_1B7870'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
def commands(label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)in(3,5),(q.stdout,q.stderr);cc=rows[1]if len(rows)==5 else rows[0]
    assert cc[0].endswith('/cc')and all(v in cc for v in('-O2','-g3','-mips2','-o32'))
    assert 'pad_generated_object.py'in rows[-2][1]and rows[-1][0].endswith('-as')
    return rows
def compile_actual(source,label):
    recipe=commands(label);logs=[]
    if len(recipe)==5:
        pre,cc,post=recipe[:3];pre=[source.relative_to(C).as_posix()if v==SOURCE else v for v in pre];post=[source.relative_to(C).as_posix()if v==SOURCE else v for v in post]
        assert pre[-2]=='>'
        with(C/pre[-1]).open('wb')as dst:q=subprocess.run(pre[:-2],cwd=C,stdout=dst,stderr=subprocess.PIPE);logs.append(q.stderr.decode());assert q.returncode==0,logs[-1]
        executed=[pre,cc,post]
        for row in(cc,post):
            q=subprocess.run(row,cwd=C,capture_output=True,text=True);logs.append(q.stdout+q.stderr);assert q.returncode==0,logs[-1]
    else:
        cc=[source.relative_to(C).as_posix()if v==SOURCE else v for v in recipe[0]];executed=[cc]
        q=subprocess.run(cc,cwd=C,capture_output=True,text=True);logs.append(q.stdout+q.stderr);assert q.returncode==0,logs[-1]
    (O/(label+'-diagnostics.txt')).write_text(''.join(logs));(O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=executed),indent=2)+'\n')
    return C/cc[cc.index('-o')+1]
def evaluate(source,label):
    raw=compile_actual(source,label);frozen=O/(label+'-owner.o');assert not frozen.exists();frozen.write_bytes(raw.read_bytes());data,refs=payload(frozen,FN);words=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>141I',(O/'original-target.bin').read_bytes());_,functions,_=parse_object(frozen)
    frames=[65536-(w&65535)for w in words if w>>16==0x27bd and w&0x8000]
    q=dict(words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(words,truth))if a!=b],functions={n:v['size']//4 for n,v in functions.items()},source_SHA256=sha(source),raw_SHA256=sha(frozen),actual_recipe_stages=len(json.loads((O/(label+'-commands.json')).read_bytes())['expanded_frozen_recipe']),source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(q,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(frozen)],text=True));print(json.dumps({k:v for k,v in q.items()if k not in('differences','functions')}),flush=True);return frozen

def qualify_raw(path):
    from tools.experiments.game_actor_classifier_candidates import sections
    expected=MANIFEST['raw_runtime_identity'];data,functions,refs=parse_object(path)
    assert hashlib.sha256(data).hexdigest()==expected['text_sha256']and functions==expected['functions']
    assert {str(at):[list(v)for v in values]for at,values in refs.items()}==expected['relocations']
    ss=sections(path);assert sorted(ss)==expected['section_names']
    assert {name:[address,hashlib.sha256(blob).hexdigest()]for name,(address,blob)in ss.items()if name!='.mdebug'}==expected['all_non_debug_sections']
    assert ss['.mdebug'][1][:2]==b'\x70\x09'



def assemble(text,label):
    p=O/(label+'.s');obj=O/(label+'.o');assert not p.exists()and not obj.exists();p.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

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
    evaluate(B/'conker/src/game/generated_1B7870.c','baseline-v10')
    raw=evaluate(O/'selected-source-v31.c','selected-v31');qualify_raw(raw)
    assert same_functions(O/'baseline-v10-owner.o',raw,(FN,))==2 and normalized_pools(O/'baseline-v10-owner.o')==normalized_pools(raw)
    assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v20')
    from tools.tests import game_tagged_dynamics_constructor_1518a3c0_match_inventory as inventory
    from tools.tests import game_tagged_dynamics_constructor_1518a3c0_match_interfaces as interfaces
    from tools.tests import game_tagged_dynamics_constructor_1518a3c0_match_static as symbolic
    from tools.tests import game_tagged_dynamics_constructor_1518a3c0_match_selection as selection
    inventory.main();interfaces.main();symbolic.main();selection.main()
    assert sha(O/'selected-source-v31.c')==MANIFEST['selected_source_SHA256']
    assert sha(O/'selected-v23-generated.o')==sha(O/'selected-v23-generic.o')==MANIFEST['padded_owner_SHA256']
    assert(O/'selected-guards-v23.csv').read_bytes()==(O/'guard-reference-v34.csv').read_bytes()
