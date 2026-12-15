"""Qualify the existing three-stage owner using the current IDO recipe."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_actor_ribbon_151d014c_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_ACTOR_RIBBON_151D014C_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_151D014C';SOURCE='src/game/generated_1FA770.c';OWNER='generated_1FA770';WORDS=489
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

def reconstruct(old,body):
    stub=b's32 func_151D014C() {\n    return 0;\n}\n\n'
    assert old.count(stub)==1
    return old.replace(stub,b'').rstrip()+b'\n\n'+body.rstrip()+b'\n'

PROVIDERS=['func_151D5D60','func_15143134','func_15144B34','func_15142B7C','func_15142E24','func_1513F4E4','func_15142C10','func_15142FBC','func_15143E64','sinf']
LITERALS=[(213,214,156),(237,238,160),(239,240,164),(231,246,168),(270,337,176),(351,391,180),(459,461,184)]
def resolved(data,refs):
    # The shared compact pool has a duplicate 1/6 literal between the
    # two sets of constants. Bind each HI to its actual LO by ELF order.
    assert len(refs)==38
    for i,name in zip([45,63,74,76,83,99,103,111,124,139,261,342],[PROVIDERS[0],PROVIDERS[1],*PROVIDERS[1:],PROVIDERS[-1]]):
        assert refs[4*i]==[('R_MIPS_26',name)]
    pairs=[(i//4,r[0][0])for i,r in refs.items()if r[0][1]=='.rodata']
    assert pairs==[(pos,kind) for hi,lo,_ in LITERALS for pos,kind in ((hi,'R_MIPS_HI16'),(lo,'R_MIPS_LO16'))]
    fixed=bytearray(data);new=dict(refs)
    for j,(hi,lo,add) in enumerate(LITERALS):
        name='D_%08X'%(0x800ab050+j*4)
        assert int.from_bytes(data[4*hi+2:4*hi+4],'big')==0 and int.from_bytes(data[4*lo+2:4*lo+4],'big')==add
        fixed[4*lo+2:4*lo+4]=bytes(2)
        new[4*hi]=[('R_MIPS_HI16',name)];new[4*lo]=[('R_MIPS_LO16',name)]
    return bytes(fixed),new
def ribbon_words(data,refs,symbols=SYMBOLS):
    return bound_blob(*resolved(data,refs),symbols)
def check_pool(obj):
    old=normalized_pools(O/'baseline-v4-owner.o');now=normalized_pools(obj)
    assert set(old)==set(now) and all(old[n]==now[n]for n in old if n!='.rodata')
    a,ar=old['.rodata'];b,br=now['.rodata']
    assert a==b[:156]+bytes(4) and ar==br and b[156:]==bytes.fromhex('3e2aaaab3ca3d70a3f19999a3f19999a3e2aaaab3f060a9243aaaaab3e2aaaab00000000')
    elf=(B/'conker/build/conker.us.elf').read_bytes()
    pos=elf_slot_offset(elf,0x800ab050,28)
    assert b''.join(b[add:add+4] for _,_,add in LITERALS)==elf[pos:pos+28]==(C/'conker.us.bin').read_bytes()[0x24fb10:0x24fb2c]
def commands(label):
    folder=O/(label+'-make');target=folder/(SOURCE+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    q=subprocess.run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+folder.relative_to(C).as_posix(),target.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True)
    (O/(label+'-Make-dry.txt')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr
    rows=[shlex.split(s)for s in q.stdout.replace('\\\n','').splitlines()if s and not s.startswith('rm ')]
    assert len(rows)==3 and all(r[0].endswith('/cc')and all(v in r for v in ('-O2','-g3','-mips2','-o32'))for r in rows[:1])
    assert rows[1][1].endswith('/pad_generated_object.py')and rows[2][0].endswith('-as')
    assert '--function-object' not in rows[1]
    return rows

def execute(source,label,whole=False):
    recipe=commands(label);paths={};actual=[]
    replace={SOURCE:source.relative_to(C).as_posix(),'retail_word_patches.us.csv':((B/'conker/retail_word_patches.us.csv')if source.is_relative_to(B) else O/'selected-guards-v11.csv').relative_to(C).as_posix(),'asm/1FA770.s':(B/'conker/asm/1FA770.s').relative_to(C).as_posix()}
    for i,row in enumerate(recipe if whole else recipe[:1]):
        cmd=[replace.get(v,v)for v in row]
        if i==0:assert all(not any(c.isspace()for c in v) for v in cmd)
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True)
        (O/(label+'-stage%d.log'%i)).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,i,(q.stdout+q.stderr)[-3500:]);actual.append(cmd)
        if i in (0,2):
            src=C/row[row.index('-o')+1]
            kind={0:'owner',2:'padded'}[i];dst=O/(label+'-'+kind+'.o');assert not dst.exists();dst.write_bytes(src.read_bytes());paths[kind]=dst
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_stages=actual,compiler_invocations=1,actual_owner_stages=3,existing_ASM_processor_stages=0,new_ASM_providers=0),indent=2)+'\n');return paths


def evaluate(source,label,whole=False):
    dest=O/(label+'.json');assert not dest.exists();paths=execute(source,label,whole);data,refs=payload(paths['owner'],FN);words=bound_blob(data,refs,SYMBOLS) if label=='baseline-v4' else ribbon_words(data,refs);truth=struct.unpack('>489I',(O/'original-target.bin').read_bytes())
    frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_owner_SHA256=sha(paths['owner']),owner_functions=len(parse_object(paths['owner'])[1]),actual_Make_stages=3,ASM_processor_stages=0,source_installed=False,new_matching_credit=0)
    if label!='baseline-v4':
        row['unchanged_raw_neighbors']=same_functions(paths['owner'],O/'baseline-v4-owner.o',(FN,));assert row['unchanged_raw_neighbors']==51
        check_pool(paths['owner'])
    dest.write_text(json.dumps(row,indent=2)+'\n');(O/(label+'-disasm.txt')).write_text(subprocess.check_output(['mips-linux-gnu-objdump','-dr',str(paths['owner'])],text=True));print(json.dumps(row),flush=True);return paths


def main():
    paths=evaluate(B/('conker/'+SOURCE),'baseline-v4',True)
    assert paths['padded'].read_bytes()==(B/('conker/build/'+SOURCE+'.o')).read_bytes()
    assert reconstruct((B/('conker/'+SOURCE)).read_text().encode(),(O/'candidate-v11.c').read_bytes())==(O/'selected-v29.c').read_bytes()

_prepared=False
def windows(p):
 p=Path(p).resolve();assert p.parts[:2]==('/','mnt');return p.parts[2].upper()+':'+chr(92)+str(Path(*p.parts[3:])).replace('/',chr(92))
def fingerprints():
 py='/mnt/c/Users/grego/AppData/Roaming/uv/tools/graphifyy/Scripts/python.exe'
 q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_actor_ribbon_151d014c_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
 assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def prepare_run():
 global _prepared
 if _prepared:return
 assert not O.exists(),('Fresh replay directory required',str(O));fingerprints();O.mkdir(parents=True)
 for n,d in MANIFEST['originals'].items():
  data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
 main()
 import importlib
 for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_actor_ribbon_151d014c_match_'+role).main()
 assert sha(O/'selected-v31-generated.o')==MANIFEST['padded_SHA256']
 (O/'cold-replay.json').write_text(json.dumps(dict(passed=True,fresh_IDO_invocations=2,fresh_roles=4,private_actual_Make_scope_and_complete_image_receipts_explicitly_reused=True,new_matching_credit=0),indent=2)+chr(10));_prepared=True
def verify_image():
 fingerprints()
 for n,d in MANIFEST['qualified_receipts'].items():assert sha(ARTIFACTS/n)==d,n
 selected=sha(R/('conker/'+SOURCE))==MANIFEST['source_SHA256']
 assert sha(C/'retail_word_patches.us.csv')==sha(ARTIFACTS/'selected-guards-v11.csv' if selected else B/'conker/retail_word_patches.us.csv')
 assert sha(R/MANIFEST['makefile'])==(MANIFEST['selected_make_SHA256'] if selected else MANIFEST['previous_make_SHA256'])
 expected=(ARTIFACTS/'predicted-v22.elf').read_bytes() if selected else (B/'conker/build/conker.us.elf').read_bytes()
 assert (R/'conker/build/conker.us.elf').read_bytes()==expected
 from tools.tests.game_actor_ribbon_151d014c_match_images import predict
 assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v22.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v22.elf').read_bytes()
 row=dict(passed=True,current_complete_image_fresh=True,source_and_inputs_fresh=True,Makefile_paired_with_source=True,whole_image_exclusions=0,private_actual_Make_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
 (O/'image-verification.json').write_text(json.dumps(row,indent=2)+chr(10));return row
