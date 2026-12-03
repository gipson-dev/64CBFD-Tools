from pathlib import Path
import hashlib,json,os,shutil,tempfile,subprocess
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-framebuffer-outline-15040fcc-n197-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_framebuffer_outline_15040fcc_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid'] and proof['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_framebuffer_outline_15040fcc_manifest.json').read_bytes()).hexdigest()
LIVE=proof['source_installed'];O=Path(tempfile.mkdtemp(prefix='replay-'+proof['label']+'-',dir=PACKET))
for n in MANIFEST['replay_files']:
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==MANIFEST['qualified_inputs'][n];shutil.copyfile(src,O/n)
FN='func_15040FCC';SRC='src/game_6E240.c';SOURCE='conker/'+SRC;OWNER='game_6E240';ENTRY=0x15040fcc;ROM=0x6e47c;WORDS=180
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.tests.game_owner_pool import normalized_pools
def run(args,cwd=C,log=None):
 p=subprocess.run(args,cwd=cwd,capture_output=True,text=True)
 if log:(O/log).write_text(p.stdout+p.stderr)
 assert p.returncode==0,(args,p.stdout[-2500:],p.stderr[-2500:]);return p.stdout

"""Complete direct-C ordinary-owner recipes and both padding APIs, no guards."""
from pathlib import Path
import hashlib,json,os,shlex,shutil,struct,sys
from tools.experiments.game_actor_state_tick_integration import symbol_rows,elf_slot_offset
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
sha=lambda path:hashlib.sha256(path.read_bytes()).hexdigest()
def report(name,value):
 (O/(name+'.json')).write_text(json.dumps(value,indent=2)+'\n');print(json.dumps(value),flush=True);return value
def symbols():return {n:f[1] for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n}
def prepare():
 for old,new in [('candidate27-tidy-names-source.c','selected-source.c'),('candidate27-tidy-names-owner.o','selected-owner.o')]:
  if (O/new).exists():assert (O/new).read_bytes()==(O/old).read_bytes()
  else:shutil.copyfile(O/old,O/new)
def assemble(text,label):
 path=O/(label+'.s');obj=path.with_suffix('.o')
 if path.exists():assert path.read_text()==text
 else:path.write_text(text)
 if not obj.exists():run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(path)],R,label+'-as.log')
 return obj
def compile_owner(label,text):
 source=O/(label+'-source.c');build=O/(label+'-make');target=build/(SRC+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 if source.exists():assert source.read_text()==text
 else:source.write_text(text)
 dry=run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()]);commands=[shlex.split(s) for s in dry.replace('\\\n','').splitlines() if s and not s.startswith('rm ')]
 assert len(commands)==3 and commands[0][0]=='../ido/ido5.3_recomp/cc' and commands[1][1]=='../tools/pad_c_object.py' and commands[2][0]=='mips-linux-gnu-as'
 assert all(v in commands[0] for v in ('-O2','-g3','-mips2','-o32')) and '--rodata-symbol' not in commands[1]
 prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix();commands=[[(source.relative_to(C).as_posix() if v==SRC else prefix+v[len('../tools'):] if v.startswith('../tools/') else v) for v in row] for row in commands];(O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');mk=O/(label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(shlex.quote(v) for v in row)+'\n' for row in commands));raw=O/(label+'-owner.o');padded=O/(label+'-padded-owner.o')
 if raw.exists() or padded.exists():assert raw.exists() and padded.exists() and raw.read_bytes()==Path(str(target)+'.compact').read_bytes() and padded.read_bytes()==target.read_bytes()
 else:run(['make','--no-print-directory','-f',str(mk),'all'],log=label+'-Make.log');shutil.copyfile(Path(str(target)+'.compact'),raw);shutil.copyfile(target,padded)
 return raw,padded
def layout():
 rows=pc.load_layout(B/'conker/retail_layout.us.txt',OWNER);assert len(rows)==4;rom=(R/'conker/conker.us.bin').read_bytes();lines=['/* Complete ROM/layout-derived inventory; not recovered assembly source. */']
 for row in rows:
  lines.append('glabel '+row['name'])
  for address in range(row['address'],row['end'],4):
   at=address-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,at)[0];lines.append(f'/* {at:06X} {address:08X} {w:08X} */ .word 0x{w:08X}')
 path=O/'retail-owner-layout.s';text='\n'.join(lines)+'\n'
 if path.exists():assert path.read_text()==text
 else:path.write_text(text)
 return path
def emit(kind,raw,override=None):
 if kind=='generic':return pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects=override)
 return pg.emit_padded_assembly(raw,layout(),filename=OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects=override)
def main():
 prepare();a,ap=compile_owner('actual-before',(B/SOURCE).read_text());b,bp=compile_owner('actual-selected',(O/'selected-source.c').read_text());assert ap.read_bytes()==(B/'conker/build/src/game_6E240.c.o').read_bytes();assert same_functions(a,O/'before-owner.o',set())==4 and same_functions(b,O/'selected-owner.o',set())==4 and same_functions(a,b,{FN})==3
 truth=payload(O/'original-target.o',FN);assert payload(b,FN)==truth and len(truth[0])==720;assert normalized_pools(a)==normalized_pools(b);outputs={}
 for kind in ('generic','generated'):
  before=assemble(emit(kind,a),'before-'+kind+'-owner');selected=assemble(emit(kind,b),'selected-'+kind+'-owner');independent=assemble(emit(kind,b,{FN:O/'original-target.o'}),'independent-'+kind+'-owner');assert before.read_bytes()==ap.read_bytes();assert payload(selected,FN)==truth and selected.read_bytes()==independent.read_bytes();assert same_functions(before,selected,{FN})==3 and normalized_pools(before)==normalized_pools(selected);outputs[kind]=selected
 assert outputs['generic'].read_bytes()==outputs['generated'].read_bytes()==bp.read_bytes()
 return report('pad-screen',dict(function=FN,raw_words=180,retail_words=180,frame=16,guard_rows=0,insertions=0,omissions=0,unchanged_neighbors=3,actual_Make_stages=6,complete_padders=['generic','generated'],all_raw_words_and_named_bindings_literal_retail=True,independent_original_substitution_literal_equal=True,pools_fixed=True,compiler_profile_fixed=True,Makefile_and_guards_and_headers_fixed=True,selected_source_sha256=sha(O/'selected-source.c'),selected_raw_owner_sha256=sha(b),selected_padded_sha256=sha(bp),source_installed=False,matching_credit=0))
if __name__=='__main__':main()
