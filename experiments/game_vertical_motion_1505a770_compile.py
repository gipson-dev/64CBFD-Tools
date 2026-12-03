from pathlib import Path
import hashlib,json,os,shutil,tempfile,subprocess
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-vertical-motion-1505a770-n195-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_vertical_motion_1505a770_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid'] and proof['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_vertical_motion_1505a770_manifest.json').read_bytes()).hexdigest()
LIVE=proof['source_installed'];O=Path(tempfile.mkdtemp(prefix='replay-'+proof['label']+'-',dir=PACKET))
for n in MANIFEST['replay_files']:
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==MANIFEST['qualified_inputs'][n]
 shutil.copyfile(src,O/n)
FN='func_1505A770';SRC='src/game_83300.c';SOURCE='conker/'+SRC;OWNER='game_83300'
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
def run(args,cwd=C,log=None):
 p=subprocess.run(args,cwd=cwd,capture_output=True,text=True)
 if log:(O/log).write_text(p.stdout+p.stderr)
 assert p.returncode==0,(args,p.stdout[-2500:],p.stderr[-2500:]);return p.stdout

"""N195 direct C with a checked existing literal-pool parent, no word guards."""
from pathlib import Path
import hashlib,json,os,shlex,shutil,struct,sys
ENTRY=0x1505a770;ROM=0x87c20;WORDS=143
from tools.experiments.game_actor_state_tick_integration import symbol_rows,elf_slot_offset
from tools.experiments.game_actor_classifier_candidates import sections
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
U=lambda n:n&0xffffffff
S=lambda n:((n&0xffffffff)^0x80000000)-0x80000000
def report(name,value):
    (O/(name+'.json')).write_text(json.dumps(value,indent=2)+'\n');print(json.dumps(value),flush=True);return value
def symbols():return {n:f[1] for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n}
def body():
    text=(O/'selected-source.c').read_text();a=text.index('/* Advance height');b=text.index('\n}\n',a)+3;return text[a:b]
def assemble(text,label):
    source=O/(label+'.s');obj=source.with_suffix('.o')
    if source.exists():assert source.read_text()==text
    else:source.write_text(text)
    if not obj.exists():run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(source)],R,label+'-as.log')
    return obj
def canonical(data,refs):
    words=list(struct.unpack('>'+str(len(data)//4)+'I',data));out={};pending=[]
    for at,bindings in refs.items():
        assert len(bindings)==1;kind,name=bindings[0];i=at//4
        if name=='D_800994E4':
            assert words[i]&65535==0
            if kind=='R_MIPS_HI16':pending.append(i)
            else:
                assert kind=='R_MIPS_LO16' and pending;words[i]=(words[i]&0xffff0000)|4;pending=[]
            name='D_800994E0'
        out[at]=[(kind,name)]
    assert not pending
    return struct.pack('>'+str(len(words))+'I',*words),out
def literal_audit(raw):
    pool=normalized_pools(raw);before=normalized_pools(O/'before-owner.o')
    assert before['.rodata'] is None and pool['.rodata']==(bytes.fromhex('3d4ccccd3d4ccccd0000000000000000'),())
    assert pool['.data']==before['.data']
    text,funcs,refs=pg.parse_object(raw);uses={at:r for at,r in refs.items() if any(n=='.rodata' for _,n in r)}
    target=funcs[FN];assert len(uses)==4 and all(target['value']<=at<target['value']+target['size'] for at in uses)
    offsets=[at-target['value'] for at in uses];assert offsets==[112,116,196,200],offsets
    assert [int.from_bytes(text[at:at+4],'big') for at in uses]==[0x3c010000,0xc42c0000,0x3c010000,0xc42c0004]
    assert list(uses.values())==[[('R_MIPS_HI16','.rodata')],[('R_MIPS_LO16','.rodata')]]*2
    a=symbols();assert a['D_800994E4']==a['D_800994E0']+4
    elf=(B/'conker/build/conker.us.elf').read_bytes();at=elf_slot_offset(elf,a['D_800994E0'],8)
    assert elf[at:at+8]==pool['.rodata'][0][:8]
    # Only two LWC1 values escape this compiler pool. Its eight trailing zero
    # bytes are alignment, have no relocation/symbol consumer, and are not
    # emitted by either text padder. No runtime data is inserted or overwritten.
    return dict(compact_rodata_bytes=16,used_literal_bytes=8,unused_zero_alignment_bytes=8,literal_bits=['0x3d4ccccd']*2,retail_parent='D_800994E0',retail_second_field='D_800994E4',second_offset=4,text_relocation_offsets=offsets,all_pool_references_inside_target=True,no_pool_relocations=True,other_data_fixed=True,original_eight_literal_bytes_equal=True)
def prepare():
    for old,new in [('candidate08-decrement-first-source.c','selected-source.c'),('candidate08-decrement-first-owner.o','selected-owner.o')]:
        if (O/new).exists():assert (O/new).read_bytes()==(O/old).read_bytes()
        else:shutil.copyfile(O/old,O/new)
    text=(B/'conker/Makefile').read_text();needle='$(BUILD_DIR)/$(SRC_DIR)/game_40490.c.o: RETAIL_RODATA_SYMBOL := jtbl_800965E4_game\n'
    assert text.count(needle)==1 and 'game_83300.c.o: RETAIL_RODATA_SYMBOL' not in text
    text=text.replace(needle,needle+'# Vertical motion reuses the two adjacent retail 0.05f literal slots.\n$(BUILD_DIR)/$(SRC_DIR)/game_83300.c.o: RETAIL_RODATA_SYMBOL := D_800994E0\n')
    dest=O/'proposed-Makefile'
    if dest.exists():assert dest.read_text()==text
    else:dest.write_text(text)
def compile_owner(label,text,makefile):
    source=O/(label+'-source.c');build=O/(label+'-make');target=build/(SRC+'.o');target.parent.mkdir(parents=True,exist_ok=True)
    if source.exists():assert source.read_text()==text
    else:source.write_text(text)
    dry=run(['make','-f',str(makefile),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()])
    commands=[shlex.split(s) for s in dry.replace('\\\n','').splitlines() if s and not s.startswith('rm ')]
    assert len(commands)==5 and commands[0].count('>')==1 and commands[1][0]=='../ido/ido5.3_recomp/cc' and '--post-process' in commands[2]
    assert all(f in commands[1] for f in ('-O2','-g3','-mips2','-o32')) and commands[3][1]=='../tools/pad_c_object.py'
    assert ('--rodata-symbol' in commands[3])==(makefile.name=='proposed-Makefile')
    if '--rodata-symbol' in commands[3]:assert commands[3][-2:]==['--rodata-symbol','D_800994E0']
    prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
    commands=[[(source.relative_to(C).as_posix() if v==SRC else prefix+v[len('../tools'):] if v.startswith('../tools/') else v) for v in row] for row in commands]
    (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');mk=O/(label+'-actual.mk')
    mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(v if v=='>' else shlex.quote(v) for v in row)+'\n' for row in commands))
    raw=O/(label+'-owner.o');padded=O/(label+'-padded-owner.o')
    if raw.exists() or padded.exists():assert raw.exists() and padded.exists() and target.exists() and raw.read_bytes()==Path(str(target)+'.compact').read_bytes() and padded.read_bytes()==target.read_bytes()
    else:
        run(['make','--no-print-directory','-f',str(mk),'all'],log=label+'-Make.log');shutil.copyfile(Path(str(target)+'.compact'),raw);shutil.copyfile(target,padded)
    return raw,padded
def layout():
    rows=pc.load_layout(B/'conker/retail_layout.us.txt',OWNER);assert len(rows)==89;rom=(R/'conker/conker.us.bin').read_bytes();lines=['/* Complete ROM/layout-derived inventory; not recovered assembly source. */']
    for row in rows:
        lines.append('glabel '+row['name'])
        for address in range(row['address'],row['end'],4):
            at=address-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,at)[0];lines.append(f'/* {at:06X} {address:08X} {w:08X} */ .word 0x{w:08X}')
    path=O/'retail-owner-layout.s';text='\n'.join(lines)+'\n'
    if path.exists():assert path.read_text()==text
    else:path.write_text(text)
    return path
def emit(kind,raw,override=None):
    guards=B/'conker/retail_word_patches.us.csv'
    if kind=='generic':return pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,rodata_symbol='D_800994E0',function_objects=override)
    return pg.emit_padded_assembly(raw,layout(),filename=OWNER,word_patches_path=guards,rodata_symbol='D_800994E0',function_objects=override)
def owners():
    prepare();a,ap=compile_owner('actual-before',(B/SOURCE).read_text(),B/'conker/Makefile');b,bp=compile_owner('actual-selected',(O/'selected-source.c').read_text(),O/'proposed-Makefile')
    assert same_functions(a,O/'before-owner.o',set())==89 and same_functions(b,O/'selected-owner.o',set())==89
    assert same_functions(a,b,{FN})==88 and ap.read_bytes()==(B/'conker/build/src/game_83300.c.o').read_bytes()
    literals=literal_audit(b);truth=payload(O/'original-target.o',FN);outputs={};bindings={}
    for kind in ('generic','generated'):
        before=assemble(emit(kind,a),'before-'+kind+'-owner');selected=assemble(emit(kind,b),'selected-'+kind+'-owner');independent=assemble(emit(kind,b,{FN:O/'original-target.o'}),'independent-'+kind+'-owner')
        assert before.read_bytes()==ap.read_bytes() and canonical(*payload(selected,FN))==canonical(*truth)
        assert same_functions(before,selected,{FN})==88 and normalized_pools(before)==normalized_pools(selected)
        assert same_functions(selected,independent,{FN})==88 and normalized_pools(selected)==normalized_pools(independent)
        assert canonical(*payload(independent,FN))==canonical(*payload(selected,FN))
        assert all(n!='.rodata' for rows in payload(selected,FN)[1].values() for _,n in rows)
        outputs[kind]=selected
    assert outputs['generic'].read_bytes()==bp.read_bytes()==outputs['generated'].read_bytes()
    return report('pad-screen',dict(function=FN,raw_words=143,retail_words=143,frame=0,guard_rows=0,insertions=0,omissions=0,unchanged_neighbors=88,actual_Make_stages=10,compiler_profile_unchanged=True,all143_canonical_words_and_bindings_literal_retail=True,complete_padders=['generic','generated'],independent_original_substitution_equal_under_literal_parent=True,literal_pool=literals,padded_pools_fixed=True,selected_source_sha256=sha(O/'selected-source.c'),selected_raw_owner_sha256=sha(b),selected_padded_sha256=sha(bp),selected_Makefile_sha256=sha(O/'proposed-Makefile'),source_installed=False,matching_credit=0))
def main():owners()
if __name__=='__main__':main()
