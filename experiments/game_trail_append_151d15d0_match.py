"""Qualify the existing three-stage owner using the current IDO recipe."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_trail_append_151d15d0_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_TRAIL_APPEND_151D15D0_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_151D15D0';SOURCE='src/game/generated_1FA770.c';OWNER='generated_1FA770';WORDS=235
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

def reconstruct(old,body):
    stub=b's32 func_151D15D0() {\n    return 0;\n}\n\n'
    prior=b"""typedef struct {
    f32 x, y, z, segmentLength;
    u8 private10[4];
    u8 level;
    u8 private15[7];
    f32 width;
    u8 private20[8];
} TrailSample151D197C;"""
    current=b"""typedef struct { f32 x, z; } TrailXZ151D15D0;

typedef struct {
    f32 x, y, z, segmentLength;
    f32 inverseLength;
    u8 level;
    u8 private15[3];
    f32 phase;
    f32 width;
    TrailXZ151D15D0 normal;
} TrailSample151D197C;"""
    assert old.count(stub)==1 and old.count(prior)==1
    return old.replace(stub,b'').replace(prior,current).rstrip()+b'\n\n'+body.rstrip()+b'\n'


TRAIL_LITERALS=((224,248,112,'D_800AB0A8',0x41aecccd),(748,816,116,'D_800AB0AC',0x38d1b717))
def trail_words(data,refs,symbols=SYMBOLS):
    assert len(refs)==7 and refs[8]==[('R_MIPS_HI16','D_800BE9E4')] and refs[12]==[('R_MIPS_LO16','D_800BE9E4')]
    assert refs[304]==[('R_MIPS_26','func_15144528')]
    buf=bytearray(data);new=dict(refs)
    for hi,lo,pool,name,expected in TRAIL_LITERALS:
        for at,kind,addend in ((hi,'HI',0),(lo,'LO',pool)):
            assert refs[at]==[('R_MIPS_'+kind+'16','.rodata')]
            assert int.from_bytes(buf[at+2:at+4],'big')==addend
            new[at]=[('R_MIPS_'+kind+'16',name)];buf[at+2:at+4]=bytes(2)
    return bound_blob(buf,new,symbols)
def check_pool(obj):
    prior=normalized_pools(O/'baseline-v4-owner.o');now=normalized_pools(obj)
    assert prior['.data']==now['.data'] and not prior['.rodata'][1] and not now['.rodata'][1]
    prev=prior['.rodata'][0];after=now['.rodata'][0]
    assert len(prev)==112 and len(after)==128 and prev==after[:112] and after[120:]==bytes(8)
    image=(B/'conker/build/conker.us.elf').read_bytes()
    for hi,lo,pos,name,x in TRAIL_LITERALS:
        offset=elf_slot_offset(image,SYMBOLS[name],4)
        assert after[pos:pos+4]==x.to_bytes(4,'big')==image[offset:offset+4]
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
        q=subprocess.run(cmd,cwd=C,capture_output=True,text=True)
        (O/(label+'-stage%d.log'%i)).write_text(q.stdout+q.stderr);assert q.returncode==0,(label,i,(q.stdout+q.stderr)[-3500:]);actual.append(cmd)
        if i in (0,2):
            src=C/row[row.index('-o')+1]
            kind={0:'owner',2:'padded'}[i];dst=O/(label+'-'+kind+'.o');assert not dst.exists();dst.write_bytes(src.read_bytes());paths[kind]=dst
    (O/(label+'-commands.json')).write_text(json.dumps(dict(expanded_frozen_recipe=recipe,executed_stages=actual,compiler_invocations=1,actual_owner_stages=3,existing_ASM_processor_stages=0,new_ASM_providers=0),indent=2)+'\n');return paths


def evaluate(source,label,whole=False):
    dest=O/(label+'.json');assert not dest.exists();paths=execute(source,label,whole);data,refs=payload(paths['owner'],FN);words=bound_blob(data,refs,SYMBOLS) if label=='baseline-v4' else trail_words(data,refs);truth=struct.unpack('>235I',(O/'original-target.bin').read_bytes())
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
 q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_trail_append_151d15d0_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
 assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def prepare_run():
 global _prepared
 if _prepared:return
 assert not O.exists(),('Fresh replay directory required',str(O));fingerprints();O.mkdir(parents=True)
 for n,d in MANIFEST['originals'].items():
  data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
 main()
 import importlib
 for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_trail_append_151d15d0_match_'+role).main()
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
 from tools.tests.game_trail_append_151d15d0_match_images import predict
 assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v22.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v22.elf').read_bytes()
 row=dict(passed=True,current_complete_image_fresh=True,source_and_inputs_fresh=True,Makefile_paired_with_source=True,whole_image_exclusions=0,private_actual_Make_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
 (O/'image-verification.json').write_text(json.dumps(row,indent=2)+chr(10));return row
