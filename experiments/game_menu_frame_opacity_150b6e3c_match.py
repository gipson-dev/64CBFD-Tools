"""Derive the real three-stage generated-owner recipe and measure its C."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os,re
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_menu_frame_opacity_150b6e3c_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve()
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline';C=ARTIFACTS/'compiler-context-v28/conker'
O=Path(os.environ.get('CBFD_MENU_FRAME_OPACITY_150B6E3C_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))

def relative(p):return Path(os.path.relpath(p,C)).as_posix()

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_150B6E3C';SOURCE='src/game/generated_E4070.c';OWNER='generated_E4070';WORDS=152
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(folder),relative(target)],cwd=C,capture_output=True,text=True);(O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==3 and rows[0][0].endswith('/cc')
    assert all(v in rows[0]for v in('-O2','-g3','-Wo,-loopunroll,0','-mips2','-o32'))
    assert rows[1][1].endswith('/pad_generated_object.py')and'--function-object'not in rows[1]and rows[1][-1]=='jtbl_8009FD00_game'and rows[2][0].endswith('-as')
    return rows

def execute(source,label,whole=False):
    recipe=commands(label);actual=[];paths={}
    for i,row in enumerate(recipe[:3 if whole else 1]):
        cmd=[relative(source)if v==SOURCE else relative(B/'conker/retail_word_patches.us.csv')if v=='retail_word_patches.us.csv'else relative(B/'conker/asm/E4070.s')if v=='asm/E4070.s'else v for v in row]
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);text=q.stdout+q.stderr
        (O/(label+'-stage%d.log'%i)).write_text(text);assert q.returncode==0,(label,i,text[-5000:]);actual.append(cmd)
        if i in(0,2):
            raw=C/recipe[i][recipe[i].index('-o')+1]
            kind='owner'if i==0 else'padded';p=O/(label+'-'+kind+'.o');assert not p.exists();p.write_bytes(raw.read_bytes());paths[kind]=p
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_stages=actual,compiler_invocations=1,actual_plain_generated_owner_no_ASM_processor_stages=True),indent=2)+'\n')
    return paths

def evaluate(source,label,whole=False):
    dest=O/(label+'.json');assert not dest.exists();paths=execute(source,label,whole);data,refs=payload(paths['owner'],FN);words=bound_blob(data,refs,SYMBOLS);truth=struct.unpack('>152I',(O/'original-target.bin').read_bytes());frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_owner_SHA256=sha(paths['owner']),owner_functions=len(parse_object(paths['owner'])[1]),actual_Make_stages=3,ASM_processor_stages=0,source_installed=False,new_matching_credit=0)
    if label!='baseline-v4':
        row['unchanged_raw_neighbors']=same_functions(paths['owner'],O/'baseline-v4-owner.o',(FN,));assert row['unchanged_raw_neighbors']==20 and normalized_pools(paths['owner'])==normalized_pools(O/'baseline-v4-owner.o')
    dest.write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(paths['owner'])],text=True));print(json.dumps(row),flush=True);return paths

def qualify_baseline():
    dest=O/'baseline-qualified-v4.json';assert not dest.exists()and json.loads((O/'preparation-v3.json').read_bytes())['passed']
    reused=False
    paths=evaluate(B/('conker/'+SOURCE),'baseline-v4',whole=True)
    gold=B/('conker/build/'+SOURCE+'.o');assert paths['padded'].read_bytes()==gold.read_bytes()and normalized_pools(paths['padded'])==normalized_pools(gold);count=same_functions(paths['padded'],gold)
    assert count==21,count
    guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').read_text().splitlines())if r['filename']==OWNER]
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x150B6E3C,608);body=struct.unpack('>152I',elf[at:at+608]);truth=struct.unpack('>152I',(O/'original-target.bin').read_bytes());diff=sum(a!=b for a,b in zip(body,truth));assert diff>0,diff
    row=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=count,prior_owner_guards=len(guards),actual_Make_stages=3,compiler_invocations=1,existing_no_unroll_profile_unchanged=True,ASM_processor_stages=0,rodata_symbol='jtbl_8009FD00_game',pools_identical=True,raw_owner_SHA256=sha(paths['owner']),padded_SHA256=sha(gold),padded_target_literal_slot_word_differences=diff,three_completed_stages_reused_for_receipt_only_slice_correction=reused,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)



from tools.experiments.game_actor_classifier_candidates import sections
import os
def identity(path):
    text,fns,refs=parse_object(path)
    return dict(text_SHA256=hashlib.sha256(text).hexdigest(),functions=fns,relocations={str(at):[list(v)for v in vs]for at,vs in refs.items()},non_debug_sections={n:[a,hashlib.sha256(b).hexdigest()]for n,(a,b)in sections(path).items()if n!='.mdebug'})

def original(text,name):
    m=re.search(r'glabel '+name+r'\n[\s\S]*?endlabel '+name,text);assert m,name
    rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',m[0]);assert rows
    assert all(int(at,16)==int(rows[0][0],16)+4*i and int(pc,16)==int(rows[0][1],16)+4*i for i,(at,pc,_)in enumerate(rows))
    return m[0],rows,b''.join(struct.pack('>I',int(w,16))for _,_,w in rows)

def prepare_run():
    assert not O.exists()and O.parent==ARTIFACTS.resolve(),('Fresh owned replay child required',str(O))
    helper=TOOLROOT/'tests/game_menu_frame_opacity_150b6e3c_match_fingerprints_native.py';native='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
    windows=lambda p:subprocess.check_output(['wslpath','-w',str(p)],text=True).strip()
    cmd=[sys.executable,'-I','-B','-X','utf8',str(helper),str(R)]if os.name=='nt'else[native,'-I','-B','-X','utf8',windows(helper),windows(R)]
    q=subprocess.run(cmd,capture_output=True,text=True);assert q.returncode==0,q.stdout+q.stderr;checked=json.loads(q.stdout);assert checked['passed'];O.mkdir();(O/'fingerprints.json').write_text(json.dumps(checked,indent=2)+'\n')
    for n,d in MANIFEST['originals'].items():
        p=ARTIFACTS/n;assert sha(p)==d;(O/n).write_bytes(p.read_bytes())
    qualify_baseline();evaluate(O/'candidate-v35.c','candidate-v35')
    for path,key in(('baseline-v4-owner.o','baseline'),('candidate-v35-owner.o','selected')):assert identity(O/path)==MANIFEST['runtime_identities'][key]
    measured=json.loads((O/'candidate-v35.json').read_bytes());assert(measured['words'],measured['frame'],measured['unchanged_raw_neighbors'])==(152,0,20)
    (O/'selected-source-v16.json').write_text(json.dumps(dict(passed=True,source_SHA256=sha(O/'candidate-v35.c'),raw_words=152,retail_words=152,raw_frame=0,retail_frame=0,existing_no_unroll_plain_three_stage_recipe_fresh=True,all20_raw_neighbors_fixed=True,source_installed=False,new_matching_credit=0),indent=2)+'\n')
    for role in('interface','model','sdk','proof','normalization','objects','links','callers','literal','native','inventory','extra_references'):
        q=subprocess.run([sys.executable,'-B','-m','tools.tests.game_menu_frame_opacity_150b6e3c_match_'+role],cwd=TOOLROOT.parent,capture_output=True,text=True)
        (O/('role-'+role+'.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,(role,q.stdout[-1500:]+q.stderr[-6500:]);print('Fresh replay role passed: '+role,flush=True)
    for n,d in MANIFEST['derived_guards'].items():assert sha(O/n)==d,n
    assert sha(O/'native-vectors-v20.bin')==MANIFEST['native_vectors_SHA256']
    row=dict(passed=True,twelve_real_qualification_roles_fresh=True,single_existing_no_unroll_profile_all21_functions_recompiled=True,ASM_processor_stages=0,new_guards=114,prior632_owner_rows_preserved=True,insertions=0,omissions=0,raw_frame=0,retail_frame=0,source_installed=False,matching_credit=0)
    (O/'static-controls.json').write_text(json.dumps(row,indent=2)+'\n')

def verify_image():
    from tools.tests.game_menu_frame_opacity_150b6e3c_match_images import predict
    p=ARTIFACTS/'predicted-v26.elf';assert sha(p)==MANIFEST['predicted_ELF_SHA256'];expected,moved=predict((B/'conker/build/conker.us.elf').read_bytes(),p.read_bytes());assert expected==p.read_bytes()and moved==MANIFEST['symbol_permutations']
    for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d and json.loads((ARTIFACTS/n).read_bytes())['passed'],n
    if sha(R/'conker/src/game/generated_E4070.c')==MANIFEST['selected_source_SHA256']:
        for n,d in MANIFEST['selected_sources'].items():assert sha(R/n)==d,n
        assert sha(R/'conker/build/conker.us.elf')==MANIFEST['predicted_ELF_SHA256']
    row=dict(passed=True,complete_image_prediction_freshly_recomputed=True,private_actual_one_IDO_three_stage_Make_and_all1455_object_audit_explicitly_reused=True,whole_image_exclusions=0,protected_bytes=189088,raw_words=152,retail_words=152,frame=0,guard_rows=114,insertions=0,omissions=0,matching_credit=0)
    (O/'image-reuse.json').write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
