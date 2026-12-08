"""Compile the full owner through the actual frozen retail Make profile."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_actor_pulse_callback_151332dc_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_ACTOR_PULSE_CALLBACK_151332DC_OUT',str(ARTIFACTS/'public-replay'))).resolve()
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_151332DC';SOURCE='src/game/generated_15F680.c';OWNER='generated_15F680'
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




from functools import lru_cache
def assemble(text,label):
    src=O/(label+'.s');obj=O/(label+'.o');assert not src.exists() and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
    return obj

def repeated_constant(w):
    return w==0x3c013f80 or w>>21==0x224 and w>>16&31==1 or w==0x24020001

def align(a,ar,b,br):
    @lru_cache(None)
    def dp(i,j,last_insert=False):
        if i==len(a) and j==len(b):return (0,())
        if j>=len(b) or j<i or j-i>4:return None
        candidates=[]
        if i<len(a) and ar.get(4*i)==br.get(4*j):
            v=dp(i+1,j+1,False)
            if v is not None:candidates.append((v[0]+int(a[i]!=b[j]),(('match',i,j),)+v[1]))
        if repeated_constant(b[j]) and not br.get(4*j) and not last_insert:
            v=dp(i,j+1,True)
            if v is not None:candidates.append((v[0],(('insert',i,j),)+v[1]))
        return min(candidates,key=lambda x:(x[0],x[1])) if candidates else None
    result=dp(0,0);assert result is not None;cost,route=result
    inserted=[j for kind,i,j in route if kind=='insert'];assert len(inserted)==4
    return dict(replacements=cost,direct_retained=137-cost,insertions=[dict(retail_index=j,word=f'{b[j]:08X}')for j in inserted],route=route)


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
    evaluate(B/'conker/src/game/generated_15F680.c','baseline-v5')
    raw=evaluate(O/'selected-source-v13.c','selected-v13');qualify_raw(raw)
    assert same_functions(O/'baseline-v5-owner.o',raw,(FN,))==30 and normalized_pools(O/'baseline-v5-owner.o')==normalized_pools(raw)
    assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.text\n'+(O/'original-target.s').read_text()+'\n.size '+FN+',.-'+FN+'\n','original-v9')
    data,refs=payload(raw,FN);truth,tr=payload(O/'original-v9.o',FN)
    row=dict(label='selected-v13',source='selected-source-v13.c',raw='selected-v13-owner.o',**align(struct.unpack('>137I',data),refs,struct.unpack('>141I',truth),tr))
    (O/'plan-v10.json').write_text(json.dumps(dict(rows=[row]),indent=2)+'\n')
    from tools.tests import game_actor_pulse_callback_151332dc_match_inventory as inventory
    from tools.tests import game_actor_pulse_callback_151332dc_match_interfaces as interfaces
    from tools.tests import game_actor_pulse_callback_151332dc_match_static as symbolic
    from tools.tests import game_actor_pulse_callback_151332dc_match_selection as selection
    inventory.main();interfaces.main();symbolic.main();selection.main()
    assert sha(O/'selected-source-v13.c')==MANIFEST['selected_source_SHA256']
    assert sha(O/'selected-v13-generated.o')==sha(O/'selected-v13-generic.o')==MANIFEST['padded_owner_SHA256']
    assert(O/'selected-guards-v13.csv').read_bytes()==(O/'guard-reference-v23.csv').read_bytes()
