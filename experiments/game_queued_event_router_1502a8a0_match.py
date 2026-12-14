"""Actual default owner profile plus the existing 241B4-only no-unroll override."""
from pathlib import Path
import ast,csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_queued_event_router_1502a8a0_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_QUEUED_EVENT_ROUTER_1502A8A0_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1502A8A0';HELPER='func_150241B4';SOURCE='src/game/generated_50D80.c';OWNER='generated_50D80';WORDS=147
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}
def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+folder.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);(O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')];assert len(rows)==4 and all(r[0].endswith('/cc')for r in rows[:2]),q.stdout
    for row in rows[:2]:assert all(v in row for v in('-O2','-g3','-mips2','-o32'))
    assert '-Wo,-loopunroll,0'not in rows[0]and'-Wo,-loopunroll,0'in rows[1]
    assert rows[2][1].endswith('/pad_generated_object.py')and'--function-object'in rows[2]and any(v.startswith(HELPER+'=')for v in rows[2])and rows[3][0].endswith('-as');return rows
def compile_actual(source,label):
    recipe=commands(label);actual=[];outputs=[]
    for i,row in enumerate(recipe[:2]):
        cmd=[source.relative_to(C).as_posix()if v==SOURCE else v for v in row];q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);(O/(label+'-stage%d.log'%i)).write_text(q.stdout+q.stderr);assert q.returncode==0,(q.stdout+q.stderr)[-3000:];actual.append(cmd);outputs.append(C/cmd[cmd.index('-o')+1])
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=actual,compiler_invocations=2),indent=2)+'\n');return outputs
def evaluate(source,label):
    dest=O/(label+'.json');assert not dest.exists();outputs=compile_actual(source,label);paths=[]
    for suffix,output in zip(('owner','aux-nounroll-owner'),outputs):
        p=O/(label+'-'+suffix+'.o');assert not p.exists();p.write_bytes(output.read_bytes());paths.append(p)
    data,refs=payload(paths[0],FN);assert not any(name=='.rodata'for rows in refs.values()for _,name in rows),'Unexpected literal pool: independently qualify its immutable binding first'
    words=bound_blob(data,refs,SYMBOLS);truth=struct.unpack('>147I',(O/'original-target.bin').read_bytes());frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_SHA256=sha(paths[0]),aux_nounroll_SHA256=sha(paths[1]),owner_functions=len(parse_object(paths[0])[1]),source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(paths[0])],text=True));print(json.dumps(row),flush=True);return paths
def baseline():
    dest=O/'baseline-qualified-v4.json';assert not dest.exists();raw,aux=evaluate(B/('conker/'+SOURCE),'baseline-v4');recipe=json.loads((O/'baseline-v4-commands.json').read_bytes())['expanded_frozen_recipe']
    for row in recipe[2:]:
        cmd=[(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix()if v=='retail_word_patches.us.csv'else v for v in row];q=subprocess.run(cmd,cwd=C,capture_output=True,text=True);assert q.returncode==0,(q.stdout+q.stderr)[-3000:]
    output=C/recipe[3][recipe[3].index('-o')+1];padded=O/'baseline-padded-v4.o';assert not padded.exists();padded.write_bytes(output.read_bytes());gold=B/('conker/build/'+SOURCE+'.o');assert padded.read_bytes()==gold.read_bytes()and normalized_pools(padded)==normalized_pools(gold);count=same_functions(padded,gold);assert count==11
    guards=[r for r in csv.DictReader((B/'conker/retail_word_patches.us.csv').read_text().splitlines())if r['filename']==OWNER]
    row=dict(passed=True,whole_padded_owner_byte_identical=True,owner_functions=count,prior_owner_guards=len(guards),actual_Make_stages=4,compiler_invocations=2,root_from_default_profile_only_existing241B4_nounroll_override=True,pools_identical=True,raw_SHA256=sha(raw),aux_nounroll_SHA256=sha(aux),padded_SHA256=sha(padded),source_installed=False,new_matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

_prepared=False
def windows(p):
    p=Path(p).resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':\\'+str(Path(*p.parts[3:])).replace('/','\\')
def fingerprints():
    py='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
    q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_queued_event_router_1502a8a0_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
    assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def prepare_run():
    global _prepared
    if _prepared:return
    assert not O.exists(),('Use a fresh owned replay folder',str(O));fingerprints();O.mkdir(parents=True)
    for n,d in MANIFEST['originals'].items():
        data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
    baseline();evaluate(O/'selected-v8.c','selected-v8')
    import importlib
    for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_queued_event_router_1502a8a0_match_'+role).main()
    assert sha(O/'selected-v9-generated.o')==MANIFEST['padded_SHA256']
    assert sha(O/'native-vectors-v13c.bin')==MANIFEST['native_vectors_SHA256']
    assert sha(R/'conker/Makefile')==MANIFEST['Makefile_SHA256']and sha(R/'conker/retail_word_patches.us.csv')==MANIFEST['guard_SHA256']
    (O/'cold-replay.json').write_text(json.dumps(dict(passed=True,baseline_and_selected_both_profiles_fresh=True,fresh_IDO_invocations=4,seven_roles_fresh=True,native_vectors_regenerated=True,private_Make_image_and_source_scope_receipts_explicitly_reused=True,new_matching_credit=0),indent=2)+'\n');_prepared=True
def verify_image():
    fingerprints()
    for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d,n
    selected=sha(R/('conker/'+SOURCE))==MANIFEST['source_SHA256']
    expected=(ARTIFACTS/'predicted-v18.elf').read_bytes()if selected else(B/'conker/build/conker.us.elf').read_bytes()
    assert(R/'conker/build/conker.us.elf').read_bytes()==expected
    from tools.tests.game_queued_event_router_1502a8a0_match_images import predict
    assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v18.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v18.elf').read_bytes()
    report=dict(passed=True,current_complete_image_source_and_input_fingerprints_fresh=True,whole_image_exclusions=0,private_Make_semantic_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
    (O/'image-verification.json').write_text(json.dumps(report,indent=2)+'\n');return report
