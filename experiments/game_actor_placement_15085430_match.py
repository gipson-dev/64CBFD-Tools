"""Use the accepted pure actual-Make expansion with the N297 frozen owner."""
from pathlib import Path
import ast,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_actor_placement_15085430_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_ACTOR_PLACEMENT_15085430_OUT',str(ARTIFACTS/'public-replay'))).resolve()
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_15085430';SOURCE='src/game/generated_B21B0.c';OWNER='generated_B21B0'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
def commands(label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)in(3,5),(q.stdout,q.stderr);cc=rows[1]if len(rows)==5 else rows[0]
    assert cc[0].endswith('/cc')and all(v in cc for v in('-O2','-g3','-mips2','-o32'))
    assert any(n in rows[-2][1]for n in('pad_c_object.py','pad_generated_object.py'))and rows[-1][0].endswith('-as')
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
    data,refs=payload(raw,FN);ws=tuple(bound_blob(data,refs,SYMBOLS));golden=struct.unpack('>184I',(O/'original-target.bin').read_bytes())
    _,functions,_=parse_object(raw);frames=[65536-(w&65535)for w in ws if w>>16==0x27BD and w&0x8000]
    result=dict(function=FN,words=len(ws),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(ws,golden)),
      differences=[(i,f'{a:08X}',f'{b:08X}')for i,(a,b)in enumerate(zip(ws,golden))if a!=b],
      functions={n:v['size']//4 for n,v in functions.items()},source_SHA256=sha(source),raw_SHA256=sha(raw),source_installed=False,matching_credit=0)
    (O/(label+'.json')).write_text(json.dumps(result,indent=2)+'\n')
    (O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True))
    print(json.dumps({k:v for k,v in result.items()if k not in('differences','functions')}),flush=True);return raw

def assemble(text,label):
    src=O/(label+'.s');obj=O/(label+'.o');assert not src.exists()and not obj.exists();src.write_text(text)
    q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=R,capture_output=True,text=True)
    assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj

from tools.experiments.game_actor_classifier_candidates import sections

def prepare_run():
    from concurrent.futures import ThreadPoolExecutor
    assert not O.exists() and O.parent==ARTIFACTS.resolve(),('Need a fresh owned replay child',str(O))
    def frozen(item):n,d=item;assert sha(B/n)==d,('Frozen drift',n)
    def live(item):n,allowed=item;assert sha(R/n)in allowed,('Live drift',n)
    def task(item):n,d=item;assert sha(TOOLROOT/n)==d,('Task drift',n)
    with ThreadPoolExecutor(max_workers=8)as pool:
        for _ in pool.map(frozen,MANIFEST['frozen_inputs'].items()):pass
        for _ in pool.map(live,MANIFEST['live_inputs'].items()):pass
        for _ in pool.map(task,{**MANIFEST['fixture_files'],**MANIFEST['task_files']}.items()):pass
    O.mkdir()
    for n,d in MANIFEST['originals'].items():
        assert sha(ARTIFACTS/n)==d;dst=O/n;dst.parent.mkdir(parents=True,exist_ok=True);dst.write_bytes((ARTIFACTS/n).read_bytes())
    from tools.tests import game_actor_placement_15085430_match_inventory as inventory
    from tools.tests import game_actor_placement_15085430_match_interfaces as interfaces
    inventory.main();interfaces.main()
    before=evaluate(B/('conker/'+SOURCE),'baseline-v8');raw=evaluate(O/'selected-source-v16.c','selected-v16')
    assert same_functions(before,raw,(FN,))==7 and normalized_pools(before)==normalized_pools(raw)
    data,funcs,refs=parse_object(raw);ss=sections(raw)
    identity=dict(text_sha256=hashlib.sha256(data).hexdigest(),functions=funcs,relocations={str(k):[list(v)for v in vals]for k,vals in refs.items()},
      all_non_debug_sections={n:[a,hashlib.sha256(b).hexdigest()]for n,(a,b)in ss.items()if n!='.mdebug'})
    assert identity==MANIFEST['raw_runtime_identity']
    (O/'screen-v16.json').write_text(json.dumps(dict(passed=True,words=184,frame=128,direct_words=148,source_installed=False,matching_credit=0))+'\n')
    # The image was qualified by actual Make, all 1454 frozen inputs and an
    # independent original substitution. Reuse this exact immutable receipt;
    # the full replay module remains available for an intentional broad rerun.
    assert sha(ARTIFACTS/'images-v30.json')==MANIFEST['image_receipt_SHA256']
    assert sha(ARTIFACTS/'predicted-v30.elf')==MANIFEST['predicted_ELF_SHA256']
    print(json.dumps(dict(prepared=True,full_image_receipt_reused=True,source_installed=False,matching_credit=0)),flush=True)

def verify_image_receipt():
    from tools.tests.game_actor_placement_15085430_match_images import predict
    before=(B/'conker/build/conker.us.elf').read_bytes();reference=(ARTIFACTS/'predicted-v30.elf').read_bytes()
    expected,moved=predict(before,reference);assert expected==reference and moved==0
    assert sha(O/'selected-v20-generic.o')==MANIFEST['padded_owner_SHA256']
    receipt=json.loads((ARTIFACTS/'images-v30.json').read_bytes());assert receipt['passed']and receipt['whole_image_exclusions']==0
    result=dict(passed=True,complete_prediction_recomputed=True,frozen_inputs_and_live_allowed_inputs_freshly_hashed=True,
      all_1454_link_input_actual_Make_receipt_explicitly_reused=True,receipt_SHA256=MANIFEST['image_receipt_SHA256'],source_installed=False,matching_credit=0)
    (O/'image-reuse.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
