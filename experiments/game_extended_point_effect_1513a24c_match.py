"""Actual frozen six-stage owner recipe, including the retained point-effect override."""
from pathlib import Path
import hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_extended_point_effect_1513a24c_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_EXTENDED_POINT_EFFECT_1513A24C_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1513A24C';SOURCE='src/game_161520.c';OWNER='game_161520';EFFECTS_SOURCE='src/game/translation_units/161520_actor_point_effects.c'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1] for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n}
def commands(label):
    where=O/(label+'-make');target=where/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+where.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
    rows=[shlex.split(s) for s in q.stdout.replace('\\\n','').splitlines() if s and not s.startswith('rm ')]
    assert len(rows)==6 and rows[0][1].endswith('asm_processor.py') and rows[2][1].endswith('asm_processor.py') and rows[4][1].endswith('pad_c_object.py')
    assert rows[3][-1]==EFFECTS_SOURCE and '--function-object' in rows[4] and rows[4][rows[4].index('--rodata-symbol')+1]=='jtbl_800A4350_game'
    assert all(all(f in rows[i] for f in('-O2','-g3','-mips2','-o32')) for i in(1,3));return rows,q.stderr
def compile_actual(source,label):
    recipe,warnings=commands(label);pre,cc,post,effects=recipe[:4]
    assert sha(C/EFFECTS_SOURCE)==sha(B/'conker'/EFFECTS_SOURCE)
    pre=[source.relative_to(C).as_posix() if v==SOURCE else v for v in pre];post=[source.relative_to(C).as_posix() if v==SOURCE else v for v in post]
    logs=[warnings];assert pre[-2]=='>'
    with (C/pre[-1]).open('wb') as dst:q=subprocess.run(pre[:-2],cwd=C,stdout=dst,stderr=subprocess.PIPE);logs.append(q.stderr.decode());assert q.returncode==0,logs[-1]
    for row in(cc,post,effects):
        q=subprocess.run(row,cwd=C,capture_output=True,text=True);logs.append(q.stdout+q.stderr)
        if q.returncode:
            (O/(label+'-failed-diagnostics.txt')).write_text(''.join(logs))
            raise AssertionError(logs[-1][-3000:])
    (O/(label+'-diagnostics.txt')).write_text(''.join(logs));(O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_raw_stages=[pre,cc,post,effects]),indent=2)+'\n')
    raw=O/(label+'-owner.o');fx=O/(label+'-effects.o');assert not raw.exists() and not fx.exists()
    raw.write_bytes((C/cc[cc.index('-o')+1]).read_bytes());fx.write_bytes((C/effects[effects.index('-o')+1]).read_bytes());return raw
def evaluate(source,label):
    dest=O/(label+'.json');assert not dest.exists();raw=compile_actual(source,label)
    data,refs=payload(raw,FN);words=tuple(bound_blob(data,refs,SYMBOLS));truth=struct.unpack('>144I',(O/'original-target.bin').read_bytes());_,functions,_=parse_object(raw)
    frames=[65536-(w&65535) for w in words if w>>16==0x27bd and w&0x8000]
    result=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),
        differences=[(i,f'{a:08X}',f'{b:08X}') for i,(a,b) in enumerate(zip(words,truth)) if a!=b],source_SHA256=sha(source),raw_SHA256=sha(raw),
        effects_SHA256=sha(O/(label+'-effects.o')),owner_functions=len(functions),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(raw)],text=True));print(json.dumps({k:v for k,v in result.items() if k!='differences'}),flush=True);return raw
def baseline():
    dest=O/'baseline-qualified-v4.json';assert not dest.exists() and json.loads((O/'preparation-v3.json').read_bytes())['passed']
    raw=evaluate(B/'conker'/SOURCE,'baseline-v6');rows=json.loads((O/'baseline-v6-commands.json').read_bytes())['expanded_frozen_recipe']
    for row in rows[-2:]:
        p=subprocess.run(row,cwd=C,capture_output=True,text=True);assert p.returncode==0,p.stdout+p.stderr
    output=C/rows[-1][rows[-1].index('-o')+1];padded=O/'baseline-padded-v6.o';assert not padded.exists();padded.write_bytes(output.read_bytes());before=B/('conker/build/'+SOURCE+'.o')
    assert padded.read_bytes()==before.read_bytes() and same_functions(before,padded)==65 and normalized_pools(before)==normalized_pools(padded)
    result=dict(passed=True,whole_owner_functions=65,whole_padded_owner_byte_identical=True,pools_identical=True,existing_owner_guards=63,
        actual_Make_stages=6,compiler_invocations=2,retained_override_function='func_15138BC0',raw_SHA256=sha(raw),padded_SHA256=sha(padded),effects_SHA256=sha(O/'baseline-v6-effects.o'),
        source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

_prepared=False
def windows(p):
    p=Path(p).resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':\\'+str(Path(*p.parts[3:])).replace('/','\\')
def fingerprints():
    py='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
    q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_extended_point_effect_1513a24c_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
    assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def prepare_run():
    global _prepared
    if _prepared:return
    assert not O.exists(),('Use a fresh owned replay folder',str(O));fingerprints();O.mkdir(parents=True)
    for n,d in MANIFEST['originals'].items():
        data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
    baseline();evaluate(O/'selected-v16.c','selected-v16')
    import importlib
    for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_extended_point_effect_1513a24c_match_'+role).main()
    assert sha(O/'selected-v19-canonical.o')==MANIFEST['padded_SHA256']
    assert sha(O/'native-vectors-v21b.bin')==MANIFEST['native_vectors_SHA256']
    assert sha(R/'conker/Makefile')==MANIFEST['Makefile_SHA256']and sha(R/'conker/retail_word_patches.us.csv')==MANIFEST['guard_SHA256']
    (O/'cold-replay.json').write_text(json.dumps(dict(passed=True,baseline_and_selected_both_profiles_fresh=True,fresh_IDO_invocations=4,six_roles_fresh=True,native_vectors_regenerated=True,private_Make_image_and_source_scope_receipts_explicitly_reused=True,new_matching_credit=0),indent=2)+'\n');_prepared=True
def verify_image():
    fingerprints()
    for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d,n
    selected=sha(R/('conker/'+SOURCE))==MANIFEST['source_SHA256']
    expected=(ARTIFACTS/'predicted-v27.elf').read_bytes()if selected else(B/'conker/build/conker.us.elf').read_bytes()
    assert(R/'conker/build/conker.us.elf').read_bytes()==expected
    from tools.tests.game_extended_point_effect_1513a24c_match_images import predict
    assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v27.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v27.elf').read_bytes()
    report=dict(passed=True,current_complete_image_source_and_input_fingerprints_fresh=True,whole_image_exclusions=0,private_Make_semantic_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
    (O/'image-verification.json').write_text(json.dumps(report,indent=2)+'\n');return report
