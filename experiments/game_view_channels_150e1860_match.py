"""Derive the real three-stage generated-owner recipe and measure its C."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_view_channels_150e1860_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve()
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline';C=ARTIFACTS/'compiler-context-v24/conker'
O=Path(os.environ.get('CBFD_VIEW_CHANNELS_150E1860_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
def relative(p):return Path(os.path.relpath(p,C)).as_posix()

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_150E1860';SOURCE='src/game/generated_10ED10.c';OWNER='generated_10ED10';WORDS=147
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+relative(folder),relative(target)],cwd=C,capture_output=True,text=True);(O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==3 and rows[0][0].endswith('/cc')
    assert all(v in rows[0]for v in('-O2','-g3','-mips2','-o32'))
    assert rows[1][1].endswith('/pad_generated_object.py')and'--function-object'not in rows[1]and rows[2][0].endswith('-as')
    return rows

def execute(source,label,whole=False):
    recipe=commands(label);actual=[];paths={}
    for i,row in enumerate(recipe[:3 if whole else 1]):
        cmd=[relative(source)if v==SOURCE else relative(B/'conker/retail_word_patches.us.csv')if v=='retail_word_patches.us.csv'else relative(B/'conker/asm/10ED10.s')if v=='asm/10ED10.s'else v for v in row]
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);text=q.stdout+q.stderr
        (O/(label+'-stage%d.log'%i)).write_text(text);assert q.returncode==0,(label,i,text[-5000:]);actual.append(cmd)
        if i in(0,2):
            raw=C/recipe[i][recipe[i].index('-o')+1]
            kind='owner'if i==0 else'padded';p=O/(label+'-'+kind+'.o');assert not p.exists();p.write_bytes(raw.read_bytes());paths[kind]=p
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_stages=actual,compiler_invocations=1,actual_plain_generated_owner_no_ASM_processor_stages=True),indent=2)+'\n')
    return paths

def evaluate(source,label,whole=False):
    dest=O/(label+'.json');assert not dest.exists();paths=execute(source,label,whole);data,refs=payload(paths['owner'],FN);words=bound_blob(data,refs,SYMBOLS);truth=struct.unpack('>147I',(O/'original-target.bin').read_bytes());frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_owner_SHA256=sha(paths['owner']),owner_functions=len(parse_object(paths['owner'])[1]),actual_Make_stages=3,ASM_processor_stages=0,source_installed=False,new_matching_credit=0)
    if label!='baseline-v4':
        row['unchanged_raw_neighbors']=same_functions(paths['owner'],O/'baseline-v4-owner.o',(FN,));assert row['unchanged_raw_neighbors']==0 and normalized_pools(paths['owner'])==normalized_pools(O/'baseline-v4-owner.o')
    dest.write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(paths['owner'])],text=True));print(json.dumps(row),flush=True);return paths

def qualify_baseline():
    dest=O/'baseline-qualified-v4.json';assert not dest.exists()and json.loads((O/'preparation-v3.json').read_bytes())['passed']
    reused=False
    paths=evaluate(B/('conker/'+SOURCE),'baseline-v4',whole=True)
    gold=B/('conker/build/'+SOURCE+'.o');assert paths['padded'].read_bytes()==gold.read_bytes()and normalized_pools(paths['padded'])==normalized_pools(gold);count=same_functions(paths['padded'],gold)
    assert count==1,count
    guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').read_text().splitlines())if r['filename']==OWNER]
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,0x150E1860,588);body=struct.unpack('>147I',elf[at:at+588]);truth=struct.unpack('>147I',(O/'original-target.bin').read_bytes());diff=sum(a!=b for a,b in zip(body,truth));assert diff>0,diff
    row=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=count,prior_owner_guards=len(guards),actual_Make_stages=3,compiler_invocations=1,existing_default_profile_unchanged=True,ASM_processor_stages=0,rodata_symbol=None,pools_identical=True,raw_owner_SHA256=sha(paths['owner']),padded_SHA256=sha(gold),padded_target_literal_slot_word_differences=diff,three_completed_stages_reused_for_receipt_only_slice_correction=reused,source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)



from tools.experiments.game_actor_classifier_candidates import sections
def identity(path):
    text,fns,refs=parse_object(path)
    return dict(text_SHA256=hashlib.sha256(text).hexdigest(),functions=fns,relocations={str(at):[list(v)for v in vs]for at,vs in refs.items()},non_debug_sections={n:[a,hashlib.sha256(b).hexdigest()]for n,(a,b)in sections(path).items()if n!='.mdebug'})

_prepared=False

def windows(p):
    p=Path(p).resolve();parts=p.parts
    assert parts[:2]==('/','mnt')and len(parts[2])==1,p
    return parts[2].upper()+':\\'+str(Path(*parts[3:])).replace('/','\\')

def fingerprints():
    native=Path('/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe')
    script=TOOLROOT/'tests/game_view_channels_150e1860_match_fingerprints_native.py'
    q=subprocess.run([str(native),'-I','-B','-X','utf8',windows(script),windows(R)],capture_output=True,text=True)
    assert q.returncode==0,(q.stdout,q.stderr)
    return json.loads(q.stdout)

def installed():return sha(R/('conker/'+SOURCE))==MANIFEST['selected_source_SHA256']

def prepare_run():
    global _prepared
    if _prepared:return
    assert not O.exists(),('Use a fresh owned replay directory',str(O))
    pins=fingerprints();O.mkdir(parents=True)
    for name,digest in MANIFEST['originals'].items():
        data=(ARTIFACTS/name).read_bytes();assert hashlib.sha256(data).hexdigest()==digest
        (O/name).write_bytes(data)
    qualify_baseline()
    source=O/MANIFEST['candidate_file'];evaluate(source,MANIFEST['candidate_label'])
    assert identity(O/'baseline-v4-owner.o')==MANIFEST['runtime_identities']['baseline']
    assert identity(O/(MANIFEST['candidate_label']+'-owner.o'))==MANIFEST['runtime_identities']['selected']
    import importlib
    for role in MANIFEST['roles']:
        module=importlib.import_module('tools.tests.game_view_channels_150e1860_match_'+role)
        module.main()
    selected=json.loads((O/'selected-source-v14.json').read_bytes())
    assert(selected['raw_words'],selected['retail_slot_words'],selected['frame'],selected['direct_words'],selected['guard_rows'])==(147,148,104,131,17)
    assert sha(O/'selected-v14-generated.o')==MANIFEST['padded_owner_SHA256']
    assert sha(O/'proposed-retail-word-patches-v11.csv')==MANIFEST['selected_guard_SHA256']
    assert sha(O/'native-vectors-v17.c')==MANIFEST['native_vectors_SHA256']
    row=dict(passed=True,nine_roles_fresh=True,fresh_compilers_and_models=True,fingerprints=pins,private_actual_Make_and_independent_image_receipts_explicitly_reused=True,source_installed=installed(),new_matching_credit=0)
    (O/'cold-replay.json').write_text(json.dumps(row,indent=2)+'\n')
    _prepared=True

def verify_image():
    pins=fingerprints()
    for name,digest in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/name)==digest,name
    before=(B/'conker/build/conker.us.elf').read_bytes();predicted=(ARTIFACTS/'predicted-v21.elf').read_bytes()
    assert hashlib.sha256(predicted).hexdigest()==MANIFEST['predicted_ELF_SHA256']
    from tools.tests.game_view_channels_150e1860_match_images import predict
    assert predict(before,predicted)[0]==predicted
    active=installed();actual=R/'conker/build/conker.us.elf';owner=R/('conker/build/'+SOURCE+'.o')
    assert actual.read_bytes()==(predicted if active else before)
    assert sha(owner)==(MANIFEST['padded_owner_SHA256']if active else MANIFEST['frozen_inputs']['conker/build/'+SOURCE+'.o'])
    O.mkdir(parents=True,exist_ok=True)
    row=dict(passed=True,fresh_current_canonical_image_and_source_guard_checks=True,complete_prediction_equal=True,source_installed=active,source_SHA256=sha(R/('conker/'+SOURCE)),ELF_SHA256=sha(actual),whole_image_exclusions=0,fingerprints=pins,prior_models_and_private_Make_explicitly_reused_under_exact_hashes=True,new_matching_credit=0)
    dest=O/'image-verification.json';assert not dest.exists();dest.write_text(json.dumps(row,indent=2)+'\n')
    return row
