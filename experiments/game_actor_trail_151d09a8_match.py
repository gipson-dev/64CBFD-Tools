"""Qualify the existing three-stage owner using the current IDO recipe."""
from pathlib import Path
import csv,hashlib,json,shlex,struct,subprocess,sys
import os
TOOLROOT=Path(__file__).resolve().parents[1]
MANIFEST=json.loads(Path(__file__).with_name('game_actor_trail_151d09a8_match_manifest.json').read_bytes())
R=Path(os.environ.get('CBFD_CONSUMER_ROOT',str(TOOLROOT.parent))).resolve();C=R/'conker'
ARTIFACTS=R/MANIFEST['build'];B=ARTIFACTS/'baseline'
O=Path(os.environ.get('CBFD_ACTOR_TRAIL_151D09A8_OUT',str(ARTIFACTS/'public-replay'))).resolve()
sys.path.insert(0,str(TOOLROOT.parent))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools.pad_generated_object import parse_object
FN='func_151D09A8';SOURCE='src/game/generated_1FA770.c';OWNER='generated_1FA770';WORDS=332
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
SYMBOLS={n:r[1]for _,n,r,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes())if n}

SYMBOLS['.rodata']=0x800ab06c-40
def reconstruct(old,body):
    stub=b's32 func_151D09A8() {\n    return 0;\n}'
    assert old.count(stub)==1
    for line in (b'typedef struct { f32 x, y, z; } PositionVector151D0F60;\n',b'extern PositionVector151D0F60 D_800A5480;\n'):
        assert old.count(line)==body.count(line)==1
        old=old.replace(line,b'')
    return old.replace(stub,body.rstrip())

# Retail positions take these compiler positions. Each moved instruction
# executes exactly once and stays in its original call interval.
ORDER=list(range(332))
ORDER[48],ORDER[50]=50,48
ORDER[70],ORDER[77]=77,70
ORDER[98:106]=[*range(99,106),98]
ORDER[119:131]=[128,119,120,121,122,123,124,129,125,130,127,126]
ORDER[137:139]=[138,137]
ORDER[140:159]=[143,140,141,142,158,*range(144,158)]

def accesses(w):
    """Read and write sets for each instruction crossed by the permutation."""
    op=w>>26;rs=w>>21&31;rt=w>>16&31;rd=w>>11&31
    if op==3:return set(),{31}
    if op==0 and w&63==37:return {rs,rt},{rd}
    if op in (9,12,15,35):return {rs},{rt}
    if op==17 and rs==4:return {rt},{32+rd}
    if op==49:return {rs},{32+rt}
    assert op in (40,41,43,57) and rs!=0,hex(w)
    # Store bases used here are sp or known pointers to disjoint
    # stack fields. Only stack stores trade places with other stores.
    dest=set()
    if rs==29:
        off=w&65535
        size={40:1,41:2,43:4,57:4}[op]
        dest=set(range(1000+off,1000+off+size))
    return {rs,rt+32 if op==57 else rt},dest

def validate_schedule(ws):
    assert sorted(ORDER)==list(range(332))
    assert all(i==ORDER[i] for i,w in enumerate(ws)if w>>26==3)
    assert ws[49]>>26==3 and ws[48]==0x02002825 and ws[50]==0xe7a801d8
    # A JAL sets ra before the delay slot. Both the argument and the
    # final direction store still execute before the callee starts.
    for k,i in enumerate(ORDER):
        for j in ORDER[k+1:]:
            if i<=j:continue
            a,b=accesses(ws[i]);c,d=accesses(ws[j])
            assert not (b&(c|d) or d&a),(i,j,a,b,c,d)
            ops=(ws[i]>>26,ws[j]>>26)
            if 3 in ops:assert {i,j}<={48,49,50}
            if all(op in (35,40,41,43,49,57)for op in ops):
                assert all(op in (40,41,43,57)for op in ops) and all((ws[z]>>21&31)==29 for z in (i,j))

def translated(data,refs):
    raw=struct.unpack('>332I',data)
    validate_schedule(raw)
    fixed=list(raw);new=dict(refs);hi=None;offsets=[]
    for at,rs in sorted(refs.items()):
        (kind,name),=rs
        if name!='.rodata':continue
        i=at//4
        if kind=='R_MIPS_HI16':
            assert hi is None and raw[i]==0x3c010000
            hi=at
        else:
            assert kind=='R_MIPS_LO16' and hi is not None and raw[i]>>21==0x621
            delta=raw[i]&65535
            offsets.append(delta)
            symbol='D_%08X'%(0x800ab06c+delta-40)
            assert SYMBOLS[symbol]==SYMBOLS['.rodata']+delta
            new[hi]=[('R_MIPS_HI16',symbol)]
            new[at]=[(kind,symbol)]
            fixed[i]&=0xffff0000
            hi=None
    assert hi is None and offsets==list(range(40,100,4))
    return struct.pack('>332I',*(fixed[i] for i in ORDER)),{4*k:new[4*i] for k,i in enumerate(ORDER) if 4*i in new}

def guard_rows(data,refs):
    dst,new=translated(data,refs)
    def rel(rs):return ':'.join(rs[0]) if rs else '-'
    lines=[]
    for at in range(0,len(data),4):
        a,b=[struct.unpack_from('>I',d,at)[0]for d in(data,dst)]
        r,t=rel(refs.get(at)),rel(new.get(at))
        if (a,r)==(b,t):continue
        note='Bind actor trail float literal' if at//4==ORDER[at//4] else 'Restore independent actor trail schedule from word %d'%ORDER[at//4]
        lines.append(f'{OWNER},{FN},0x{at:X},0x{a:08x},0x{b:08x},{r},{t},{note},,,false\n')
    assert len(lines)==67,len(lines)
    return ''.join(lines).encode()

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
    dest=O/(label+'.json');assert not dest.exists();paths=execute(source,label,whole);data,refs=payload(paths['owner'],FN);words=bound_blob(data,refs,SYMBOLS);truth=struct.unpack('>332I',(O/'original-target.bin').read_bytes())
    frames=[65536-(w&65535)for w in words if w>>16==0x27BD and w&0x8000]
    row=dict(function=FN,words=len(words),frame=max(frames,default=0),direct_words=sum(a==b for a,b in zip(words,truth)),source_SHA256=sha(source),raw_owner_SHA256=sha(paths['owner']),owner_functions=len(parse_object(paths['owner'])[1]),actual_Make_stages=3,ASM_processor_stages=0,source_installed=False,new_matching_credit=0)
    if label!='baseline-v4':
        row['unchanged_raw_neighbors']=same_functions(paths['owner'],O/'baseline-v4-owner.o',(FN,));assert row['unchanged_raw_neighbors']==51
        pool=normalized_pools(paths['owner'])
        before=normalized_pools(O/'baseline-v4-owner.o')
        with (C/'conker.us.bin').open('rb') as rom:
            rom.seek(0x24fae8)
            head=rom.read(40)
            assert before=={'.rodata':(head+bytes(8),()),'.data':None}
            rom.seek(0x24fb2c)
            assert pool=={'.rodata':(head+rom.read(60)+bytes(12),()),'.data':None}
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
 q=subprocess.run([py,'-I','-B','-X','utf8',windows(TOOLROOT/'tests/game_actor_trail_151d09a8_match_fingerprints_native.py'),windows(R)],capture_output=True,text=True)
 assert q.returncode==0,(q.stdout,q.stderr);return json.loads(q.stdout)
def prepare_run():
 global _prepared
 if _prepared:return
 assert not O.exists(),('Fresh replay directory required',str(O));fingerprints();O.mkdir(parents=True)
 for n,d in MANIFEST['originals'].items():
  data=(ARTIFACTS/n).read_bytes();assert hashlib.sha256(data).hexdigest()==d,n;(O/n).write_bytes(data)
 main()
 import importlib
 for role in MANIFEST['roles']:importlib.import_module('tools.tests.game_actor_trail_151d09a8_match_'+role).main()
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
 from tools.tests.game_actor_trail_151d09a8_match_images import predict
 assert predict((B/'conker/build/conker.us.elf').read_bytes(),(ARTIFACTS/'predicted-v22.elf').read_bytes())[0]==(ARTIFACTS/'predicted-v22.elf').read_bytes()
 row=dict(passed=True,current_complete_image_fresh=True,source_and_inputs_fresh=True,Makefile_paired_with_source=True,whole_image_exclusions=0,private_actual_Make_receipts_explicitly_reused=True,source_installed=selected,new_matching_credit=0)
 (O/'image-verification.json').write_text(json.dumps(row,indent=2)+chr(10));return row
