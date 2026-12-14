"""Qualify the existing five-stage owner, including unchanged ASM providers."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_animation_effect_dispatch_1506de84_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_ANIMATION_EFFECT_DISPATCH_1506DE84_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_1506DE84';SOURCE='src/game_981E0.c';OWNER='game_981E0';WORDS=154
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str((B/'conker/Makefile') if label.startswith('baseline') else (O/'Makefile-v2')),'-n','-B','-o','Makefile','BUILD_DIR='+folder.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==5 and rows[1][0].endswith('/cc')and all(v in rows[1]for v in('-O2','-g3','-mips2','-o32'))
    assert rows[0][1].endswith('/asm_processor.py') and rows[2][1].endswith('/asm_processor.py') and '--post-process' in rows[2]
    assert rows[3][1].endswith('/pad_c_object.py')and rows[4][0].endswith('-as')
    return rows

def execute(source,label,whole=False):
    recipe=commands(label);paths={};actual=[]
    replace={SOURCE:source.relative_to(C).as_posix(),'retail_word_patches.us.csv':(B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix(),'retail_layout.us.txt':(B/'conker/retail_layout.us.txt').relative_to(C).as_posix()}
    for i,row in enumerate(recipe if whole else recipe[:3]):
        cmd=[replace.get(v,v)for v in row]
        if i==0:
            assert cmd[-2]=='>'
            target=C/cmd[-1]
            with target.open('wb') as output:
                q=subprocess.run(cmd[:-2],cwd=C,stdout=output,stderr=subprocess.PIPE)
            q.stdout='';q.stderr=q.stderr.decode('utf-8',errors='replace')
        else:
            q=subprocess.run(cmd,cwd=C,capture_output=True,text=True)
        (O/(label+'-stage%d.log'%i)).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,i,(q.stdout+q.stderr)[-3500:]);actual.append(cmd)
        if i in (1,2,4):
            if i==2:src=C/cmd[cmd.index('--post-process')+1]
            else:src=C/row[row.index('-o')+1]
            kind={1:'compiler',2:'owner',4:'padded'}[i];dst=O/(label+'-'+kind+'.o');assert not dst.exists();dst.write_bytes(src.read_bytes());paths[kind]=dst
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_stages=actual,compiler_invocations=1,actual_owner_stages=5,existing_ASM_processor_stages=2,new_ASM_providers=0),indent=2)+'\n');return paths


BASE='baseline-v3'
def compare(obj,label,baseline,stage):
    data,refs=payload(obj,FN);table='jtbl_80099D54_game';symbols=SYMBOLS.copy()
    assert symbols[table]==0x80099d54
    symbols['.rodata']=symbols[table]
    words=bound_blob(data,refs,symbols);truth=struct.unpack('>154I',(O/'original-target.bin').read_bytes())
    frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    pool=normalized_pools(obj);old=normalized_pools(baseline)
    tab=json.loads((O/'recovery-v2.json').read_bytes())['destination_offsets']
    off=pool['.rodata'];rows=[(x,n,y)for x,n,y in (off[1] if off else ()) if n==FN]
    print('rodata before',str(old['.rodata'])[:180],'after',str(off)[:600],flush=True)
    assert pool['.data']==old['.data']
    diffs=[[hex(4*i),hex(a),hex(b)]for i,(a,b)in enumerate(zip(words,truth)) if a!=b]
    unchanged=same_functions(baseline,obj,(FN,))
    row=dict(label=label,stage=stage,function=FN,words=len(words),frame=max(frames,default=0),direct=sum(a==b for a,b in zip(words,truth)),differences=diffs,owner_SHA256=sha(obj),unchanged_neighbors=unchanged,relocations=refs,table=rows,local_table_present=bool(rows),local_table_exact=bool(rows) and rows==[(i*4,FN,x) for i,x in enumerate(tab)],source_installed=False,new_matching_credit=0)
    print(label,stage,len(words),max(frames,default=0),'matched',row['direct'],'diffs',diffs[:8],'neighbors',unchanged,'local_table',row['local_table_present'],flush=True)
    (O/(label+'-'+stage+'-bound.bin')).write_bytes(struct.pack('>%dI'%len(words),*words))
    (O/(label+'-'+stage+'.json')).write_text(json.dumps(row,indent=2)+'\n')
    return row
def probe(source,label,whole=True):
    paths=execute(source,label,whole)
    for stage in ('owner','padded') if whole else ('owner',):
        compare(paths[stage],label,O/(BASE+'-'+stage+'.o'),stage)
def main():
    paths=execute(B/('conker/'+SOURCE),BASE,True);gold=B/('conker/build/'+SOURCE+'.o')
    assert paths['padded'].read_bytes()==gold.read_bytes()
    total=same_functions(paths['padded'],gold)
    print('baseline reproduced',sha(gold),total,flush=True)
    (O/'baseline-qualification-v3.json').write_text(json.dumps(dict(passed=True,complete_object_byte_identical=True,owner_functions=total,object_SHA256=sha(gold),source_installed=False,new_matching_credit=0),indent=2)+'\n')


_prepared=False
def windows(p):
 p=Path(p).resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':'+chr(92)+str(Path(*p.parts[3:])).replace('/',chr(92))
def fingerprints():
 py='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
 q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_animation_effect_dispatch_1506de84_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
 assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def prepare_run():
 global _prepared
 if _prepared:return
 assert not O.exists(),('Fresh replay directory required',str(O));fingerprints();O.mkdir(parents=True)
 for n,d in MANIFEST['originals'].items():
  data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
 main()
 import importlib
 for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_animation_effect_dispatch_1506de84_match_'+role).main()
 assert sha(O/'selected-v6.o')==MANIFEST['padded_SHA256']
 (O/'cold-replay.json').write_text(json.dumps(dict(passed=True,fresh_IDO_invocations=2,fresh_roles=5,private_actual_Make_scope_and_complete_image_receipts_explicitly_reused=True,new_matching_credit=0),indent=2)+chr(10));_prepared=True
def verify_image():
 fingerprints()
 for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d,n
 selected=sha(R/('conker/'+SOURCE))==MANIFEST['source_SHA256']
 assert sha(R/MANIFEST['makefile'])==(MANIFEST['selected_make_SHA256'] if selected else MANIFEST['previous_make_SHA256'])
 expected=(ARTIFACTS/'predicted-v22.elf').read_bytes() if selected else (B/'conker/build/conker.us.elf').read_bytes()
 assert (R/'conker/build/conker.us.elf').read_bytes()==expected
 from tools.tests.game_animation_effect_dispatch_1506de84_match_images import predict
 assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v22.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v22.elf').read_bytes()
 row=dict(passed=True,current_complete_image_fresh=True,source_and_inputs_fresh=True,Makefile_paired_with_source=True,whole_image_exclusions=0,private_actual_Make_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
 (O/'image-verification.json').write_text(json.dumps(row,indent=2)+chr(10));return row
