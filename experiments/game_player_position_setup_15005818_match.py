"""Reuse the qualified pure Make compiler expansion with the fresh N296 inputs."""
from pathlib import Path
import ast,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_player_position_setup_15005818_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_PLAYER_POSITION_SETUP_15005818_OUT',str(ARTIFACTS/'public-replay'))).resolve()
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_15005818';SOURCE='src/game_32740.c';OWNER='game_32740'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={name:row[1]for _,name,row,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if name}

def commands(label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)in(3,5),(q.stdout,q.stderr);cc=rows[1]if len(rows)==5 else rows[0]
    assert cc[0].endswith('/cc')and all(v in cc for v in('-O2','-g3','-mips2','-o32'))
    assert 'pad_c_object.py'in rows[-2][1]and rows[-1][0].endswith('-as')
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
    assert not(O/(label+'.json')).exists()
    generated=compile_actual(source,label);raw=O/(label+'-owner.o');assert not raw.exists();raw.write_bytes(generated.read_bytes())
    data,refs=payload(raw,FN);ws=tuple(bound_blob(data,refs,SYMBOLS));golden=struct.unpack('>145I',(O/'original-target.bin').read_bytes())
    _,functions,_=parse_object(raw)
    frames=[65536-(word&65535)for word in ws if word>>16==0x27BD and word&0x8000]
    result=dict(function=FN,words=len(ws),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(ws,golden)),
        differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(ws,golden))if a!=b],
        functions={name:value['size']//4 for name,value in functions.items()},source_SHA256=sha(source),raw_SHA256=sha(raw),
        source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    (O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True))
    print(json.dumps({key:value for key,value in result.items()if key not in('differences','functions')}),flush=True);return raw


def qualify_raw(path):
    from tools.experiments.game_actor_classifier_candidates import sections
    expected=MANIFEST['raw_runtime_identity'];data,functions,refs=parse_object(path)
    assert hashlib.sha256(data).hexdigest()==expected['text_sha256']and functions==expected['functions']
    assert {str(at):[list(v)for v in values]for at,values in refs.items()}==expected['relocations']
    ss=sections(path);assert sorted(ss)==expected['section_names']
    assert {name:[address,hashlib.sha256(blob).hexdigest()]for name,(address,blob)in ss.items()if name!='.mdebug'}==expected['all_non_debug_sections']
    assert ss['.mdebug'][1][:2]==b'\x70\x09'

from tools import pad_generated_object as pg
sys.modules["pad_generated_object"]=pg
from tools import pad_c_object as pc

def assemble(text,label):
    source=O/(label+'.s');obj=O/(label+'.o');assert not source.exists()and not obj.exists();source.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32',
        '-I','conker/include','-o',str(obj),str(source)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

def emit(obj,override=None):
    return pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,
        word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects=override)

def prepare_run():
    from concurrent.futures import ThreadPoolExecutor
    from tools.tests.test_game_projected_packet_draw import native_command
    assert not O.exists() and O.parent==ARTIFACTS.resolve(),('Need a fresh owned replay child',str(O))
    def tool(item):n,d=item;assert sha(TOOLROOT/n)==d,('Tools drift',n)
    def live(item):n,allowed=item;assert sha(R/n) in allowed,('Live drift',n)
    def frozen(item):n,d=item;assert sha(B/n)==d,('Frozen drift',n)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(tool,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(frozen,MANIFEST['frozen_inputs'].items()):pass
    O.mkdir()
    for n,d in MANIFEST['originals'].items():
        assert sha(ARTIFACTS/n)==d;dst=O/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((ARTIFACTS/n).read_bytes())
    baseline=evaluate(B/'conker/src/game_32740.c','baseline-v9')
    raw=evaluate(O/'selected-source-v25.c','selected-v17');qualify_raw(raw)
    original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+
      (O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v17')
    truth=payload(original,FN);assert payload(raw,FN)==truth
    assert struct.pack('>145I',*bound_blob(*truth,SYMBOLS))==(O/'original-target.bin').read_bytes()
    before=assemble(emit(baseline),'baseline-v17-generic');assert before.read_bytes()==(B/'conker/build/src/game_32740.c.o').read_bytes()
    after=assemble(emit(raw),'selected-v17-generic')
    reference=assemble(emit(baseline,{FN:original}),'original-substitution-v17-generic')
    assert after.read_bytes()==reference.read_bytes() and sha(after)==MANIFEST['padded_owner_SHA256']
    assert same_functions(before,after,(FN,))==2 and normalized_pools(before)==normalized_pools(after)
    text=(O/'selected-source-v25.c').read_text();prefix=text[:text.index('/* Interfaces used by the player setup routines. */')]
    layout=O/'native-layout-replay.c';suffix=(O/'native-layout-v8.c').read_text().split('typedef char Field_unk23C',1)[1]
    layout.write_text(prefix+'typedef char Field_unk23C'+suffix)
    command=native_command('-O2')+['-c',str(layout),'-o',str(O/'native-layout-replay.o')]
    q=subprocess.run(command,cwd=R,capture_output=True,text=True);(O/'native-layout-replay.log').write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    from tools.tests import game_player_position_setup_15005818_match_inventory as inventory
    from tools.tests import game_player_position_setup_15005818_match_interfaces as interfaces
    inventory.main();interfaces.main()
    result=dict(passed=True,raw_words=145,frame=80,new_guards=0,SDK32_layout_fields=21,
      complete_raw_bytes_and_relocations_equal_original=True,whole_owner_equals_independent_original_substitution=True,
      final_source_SHA256=sha(O/'selected-source-v25.c'),source_installed=False,matching_credit=0)
    (O/'direct-selection-v17.json').write_text(json.dumps(result,indent=2)+'\n')
