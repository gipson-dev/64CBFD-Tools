from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-actor-record-launch-15071fdc-n198-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_actor_record_launch_15071fdc_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid'] and proof['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_actor_record_launch_15071fdc_manifest.json').read_bytes()).hexdigest()
LIVE=proof['source_installed'];O=Path(tempfile.mkdtemp(prefix='replay-'+proof['label']+'-',dir=PACKET))
for n in MANIFEST['replay_files']:
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==MANIFEST['qualified_inputs'][n]
 dst=O/n;dst.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,dst)
for n,row in MANIFEST['header_objects'].items():
 src=PACKET/row['path'];assert hashlib.sha256(src.read_bytes()).hexdigest()==row['after_sha256']
 dst=O/'header-shadow'/n.removeprefix('conker/build/');dst.parent.mkdir(parents=True,exist_ok=True);os.link(src,dst)

"""N198 complete ordinary-owner actual Make and padding qualification."""
from pathlib import Path
import csv,hashlib,io,json,os,shlex,shutil,struct,sys
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows
from tools.tests.game_owner_pool import normalized_pools
FN='func_15071FDC';SRC='src/game_981E0.c';SOURCE='conker/'+SRC;OWNER='game_981E0'
import subprocess
def run(args,cwd=C,log=None):
 p=subprocess.run(args,cwd=cwd,capture_output=True,text=True)
 if log:(O/log).write_text(p.stdout+p.stderr)
 assert p.returncode==0,(args,p.stdout[-2500:],p.stderr[-2500:]);return p.stdout

ENTRY=0x15071fdc;ROM=0x9f48c;WORDS=114

from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
from tools.experiments.game_path_heading_turn_roles import bound_blob
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
def report(name,value):
    (O/(name+'.json')).write_text(json.dumps(value,indent=2)+'\n');print(json.dumps(value),flush=True);return value
def symbols():return {n:f[1] for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n}
def body():
    text=(O/'selected-source.c').read_text();a=text.index('/* Copy the selected actor parameters before');b=text.index('\n}\n',a)+3
    return text[a:b]
def assemble(text,label):
    src=O/(label+'.s')
    if src.exists():assert src.read_text()==text
    else:src.write_text(text)
    out=src.with_suffix('.o')
    if not out.exists():run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(out),str(src)],R,label+'-as.log')
    return out
def overlay(phase):
    dest=O/('owner-'+phase+'-overlay');dest.mkdir(exist_ok=True)
    for name in ('functions.h','variables.h','structs.h'):
        source=O/'proposed-structs.h' if name=='structs.h' and phase=='after' else B/('conker/include/'+name)
        content=source.read_bytes();path=dest/name
        if path.exists():assert path.read_bytes()==content
        else:path.write_bytes(content)
    return dest
def compile_owner(label,text,phase,guards):
    source=O/(label+'-source.c')
    if source.exists():assert source.read_text()==text
    else:source.write_text(text)
    build=O/(label+'-make');target=build/(SRC+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    dry=run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()])
    commands=[shlex.split(s) for s in dry.replace('\\\n','').splitlines() if s and not s.startswith('rm ')]
    assert len(commands)==5 and commands[0].count('>')==1 and commands[0][0]=='python3'
    assert commands[1][0]=='../ido/ido5.3_recomp/cc' and all(x in commands[1] for x in ('-O2','-g3','-mips2','-o32'))
    assert '--post-process' in commands[2] and commands[3][1]=='../tools/pad_c_object.py' and commands[3][4]==OWNER
    prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
    commands=[[(source.relative_to(C).as_posix() if v==SRC else guards.relative_to(C).as_posix() if v=='retail_word_patches.us.csv' else prefix+v[len('../tools'):] if v.startswith('../tools/') else v) for v in row] for row in commands]
    commands[1][1:1]=['-I',overlay(phase).relative_to(C).as_posix()]
    (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n')
    mk=O/(label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(v if v=='>' else shlex.quote(v) for v in row)+'\n' for row in commands))
    raw=O/(label+'-owner.o');padded=O/(label+'-padded-owner.o')
    if raw.exists() or padded.exists():
        assert raw.exists() and padded.exists() and target.exists()
        assert raw.read_bytes()==Path(str(target)+'.compact').read_bytes() and padded.read_bytes()==target.read_bytes()
    else:
        run(['make','--no-print-directory','-f',str(mk),'all'],log=label+'-Make.log')
        shutil.copyfile(Path(str(target)+'.compact'),raw);shutil.copyfile(target,padded)
    return raw,padded
def layout():
    rows=pc.load_layout(B/'conker/retail_layout.us.txt',OWNER);assert len(rows)==328
    rom=(R/'conker/conker.us.bin').read_bytes();lines=['/* ROM-derived complete owner layout, not recovered assembly source. */']
    for row in rows:
        lines.append('glabel '+row['name'])
        for address in range(row['address'],row['end'],4):
            offset=address-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,offset)[0]
            lines.append(f'/* {offset:06X} {address:08X} {w:08X} */ .word 0x{w:08X}')
    path=O/'retail-owner-layout.s';text='\n'.join(lines)+'\n'
    if path.exists():assert path.read_text()==text
    else:path.write_text(text)
    start,end,functions,jumps=pg.parse_retail_slice(path)
    assert functions=={r['name']:r['address'] for r in rows} and start==rows[0]['address'] and end==max(r['end'] for r in rows) and not jumps
    return path
def emit(kind,raw,guards,override=None):
    if kind=='generated':return pg.emit_padded_assembly(raw,layout(),filename=OWNER,word_patches_path=guards,function_objects=override)
    return pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=override)
def main():
    from tools.experiments import game_actor_record_launch_15071fdc_proof as proof
    proof.main();prior=B/'conker/retail_word_patches.us.csv';guards=O/'proposed-guards.csv'
    a,ap=compile_owner('actual-before',(B/SOURCE).read_text(),'before',prior)
    b,bp=compile_owner('actual-selected',(O/'selected-source.c').read_text(),'after',guards)
    assert same_functions(a,O/'before-owner.o',set())==328 and same_functions(b,O/'selected-owner.o',set())==328
    assert same_functions(a,b,{FN})==327 and normalized_pools(a)==normalized_pools(b)
    assert ap.read_bytes()==(B/'conker/build/src/game_981E0.c.o').read_bytes()
    outputs={};failures={}
    for kind in ('generic','generated'):
        try:before=assemble(emit(kind,a,prior),'before-'+kind+'-owner')
        except ValueError as error:
            failures[kind]=str(error);continue
        selected=assemble(emit(kind,b,guards),'selected-'+kind+'-owner')
        independent=assemble(emit(kind,b,prior,{FN:O/'original-target.o'}),'independent-'+kind+'-owner')
        assert selected.read_bytes()==independent.read_bytes() and payload(selected,FN)==payload(O/'original-target.o',FN)
        assert same_functions(before,selected,{FN})==327 and normalized_pools(before)==normalized_pools(selected)
        assert same_functions(before,ap,set())==328
        outputs[kind]=selected
    assert 'generic' in outputs and outputs['generic'].read_bytes()==bp.read_bytes()
    if 'generated' in outputs:assert same_functions(outputs['generic'],outputs['generated'],set())==328 and normalized_pools(outputs['generic'])==normalized_pools(outputs['generated'])
    fields=next(csv.reader(io.StringIO(prior.read_text())));rows=list(csv.DictReader((O/'guard-additions.csv').open(),fieldnames=fields));controls=[]
    for label,index,key,value in [('word',0,'expected','0'),('binding',next(i for i,r in enumerate(rows)if r['expected_relocations']!='-'),'expected_relocations','-')]:
        changed=[dict(r) for r in rows];changed[index][key]=value
        buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields,lineterminator='\n').writerows(changed)
        bad=O/('stale-'+label+'-guards.csv');bad.write_bytes(prior.read_bytes()+buf.getvalue().encode())
        for kind in outputs:
            try:emit(kind,b,bad)
            except ValueError:controls.append(kind+'-'+label)
            else:raise AssertionError('Stale '+label+' guard accepted')
    return report('pad-screen',dict(function=FN,raw_words=114,retail_words=114,frame=64,unchanged_neighbors=327,pools_unchanged=True,actual_Make_stages_per_owner=5,actual_Make_owners=2,guard_rows=45,insertions=0,omissions=0,completed_padding_paths=list(outputs),unavailable_padding_paths=failures,original_substitution_equal=True,stale_guard_controls=controls,source_SHA256=sha(O/'selected-source.c'),header_SHA256=sha(O/'proposed-structs.h'),raw_owner_SHA256=sha(b),padded_owner_SHA256=sha(bp),guard_SHA256=sha(guards),source_installed=False,matching_credit=0))
if __name__=='__main__':main()
