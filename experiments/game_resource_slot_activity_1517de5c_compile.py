from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-resource-slot-activity-1517de5c-n193-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_resource_slot_activity_1517de5c_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid'] and proof['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_resource_slot_activity_1517de5c_manifest.json').read_bytes()).hexdigest()
LIVE=proof['source_installed'];O=Path(tempfile.mkdtemp(prefix='replay-'+proof['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d
 if n.endswith('.json') and n!='anchor.json':continue
 (O/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,O/n)

"""N193 complete owner padding and explicit typed-placeholder ABI audit."""
from pathlib import Path
import csv,hashlib,io,json,os,shlex,shutil,struct,subprocess,sys
sys.path.insert(0,str(R))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.tests.game_owner_pool import normalized_pools
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
FN='func_1517DE5C';HELPER='func_1517BBAC';SOURCE='conker/src/game/generated_1A89B0.c';SRC=SOURCE[7:];OWNER='generated_1A89B0';ENTRY=0x1517de5c;ROM=0x1ab30c;WORDS=128
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
def report(name,value):
 (O/(name+'.json')).write_text(json.dumps(value,indent=2)+'\n');print(json.dumps(value),flush=True);return value
def run(args,cwd=R,log=None):
 p=subprocess.run(args,cwd=cwd,capture_output=True,text=True)
 if log:(O/log).write_text(p.stdout+p.stderr)
 assert p.returncode==0,(args,p.stdout[-3000:],p.stderr[-3000:]);return p.stdout
def symbols():return {n:f[1] for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n}
def bound_blob(data,refs,places):
 # ELF relocation sequence is significant when several same-symbol HI addends overlap.
 original=list(struct.unpack('>'+str(len(data)//4)+'I',data));words=original[:];pending={}
 for offset,bindings in refs.items():
  assert len(bindings)==1;kind,name=bindings[0];i=offset//4;address=places[name]
  if kind=='R_MIPS_HI16':pending.setdefault(name,[]).append(i)
  elif kind=='R_MIPS_LO16':
   low=((original[i]&65535)^32768)-32768
   for hi in pending.pop(name,[]):words[hi]=(original[hi]&0xffff0000)|(((address+((original[hi]&65535)<<16)+low+0x8000)>>16)&65535)
   words[i]=(original[i]&0xffff0000)|((address+low)&65535)
  else:
   assert kind=='R_MIPS_26';words[i]=(original[i]&0xfc000000)|(((address+((original[i]&0x3ffffff)<<2))>>2)&0x3ffffff)
 assert not pending,pending
 return tuple(words)
def body():
 text=(O/'selected-source.c').read_text();a=text.index('/* Clear activity before');b=text.index('\n}\n',a)+3;return text[a:b]
def assemble(text,label):
 src=O/(label+'.s');src.write_text(text);out=src.with_suffix('.o')
 run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(out),str(src)],log=label+'-as.log');return out
def normalize(data,refs,rows):
 words=struct.unpack('>'+str(len(data)//4)+'I',data);out=list(words);bindings=dict(refs);seen=set()
 decode=lambda v:[] if v in ('','-') else [tuple(x.split(':',1)) for x in v.split(';')]
 for row in rows:
  offset=int(row['offset'],0);assert offset%4==0 and offset not in seen;seen.add(offset)
  assert not row['insert_after'] and row['omit']=='false'
  assert words[offset//4]==int(row['expected'],0) and refs.get(offset,[])==decode(row['expected_relocations'])
  out[offset//4]=int(row['replacement'],0);replacement=decode(row['replacement_relocations'])
  if replacement:bindings[offset]=replacement
  else:bindings.pop(offset,None)
 return struct.pack('>'+str(len(out))+'I',*out),bindings
def compile_owner(label,text,full=False,guards=None):
 source=O/(label+'-source.c')
 if source.exists():assert source.read_text()==text
 else:source.write_text(text)
 build=O/(label+'-make');target=build/(SRC+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 dry=run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],C)
 commands=[shlex.split(x) for x in dry.replace('\\\n','').splitlines() if x and not x.startswith('rm ')]
 assert len(commands)==3 and commands[0][0]=='../ido/ido5.3_recomp/cc' and all(f in commands[0] for f in ('-O2','-g3','-mips2','-o32'))
 guards=B/'conker/retail_word_patches.us.csv' if guards is None else guards;prefix=Path(os.path.relpath(TOOLROOT,C)).as_posix()
 commands=[[(source.relative_to(C).as_posix() if x==SRC else guards.relative_to(C).as_posix() if x=='retail_word_patches.us.csv' else prefix+x[len('../tools'):] if x.startswith('../tools/') else x) for x in row] for row in commands]
 (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');mk=O/(label+'-actual.mk')
 mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(shlex.quote(x) for x in row)+'\n' for row in (commands if full else commands[:1])))
 run(['make','--no-print-directory','-f',str(mk),'all'],C,label+'-Make.log');raw=O/(label+'-owner.o');padded=O/(label+'-padded-owner.o');shutil.copyfile(Path(str(target)+'.compact'),raw)
 if full:shutil.copyfile(target,padded)
 return raw,padded
def emit(kind,raw,guards,override=None):
 if kind=='generated':return pg.emit_padded_assembly(raw,B/'conker/asm/1A89B0.s',filename=OWNER,word_patches_path=guards,function_objects=override)
 return pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=override)
def proof_and_guards():
 from tools.experiments import game_resource_slot_activity_1517de5c_proof as proof
 proof.main();raw,refs=payload(O/'selected-owner.o',FN);truth,trefs=payload(O/'original-target.o',FN)
 words=struct.unpack('>128I',raw);retail=struct.unpack('>128I',truth);proof.prove(words,refs,retail,trefs)
 prior=(B/'conker/retail_word_patches.us.csv').read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())))
 assert not [r for r in csv.DictReader(io.StringIO(prior.decode())) if r['function']==FN]
 enc=lambda r:';'.join(k+':'+n for k,n in r) or '-';rows=[]
 for i,(a,b) in enumerate(zip(words,retail)):
  if a!=b or refs.get(i*4,[])!=trefs.get(i*4,[]):rows.append(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=enc(refs.get(i*4,[])),replacement_relocations=enc(trefs.get(i*4,[])),note='Normalize proved register roles, pure address schedule and fixed record-field aliases',insert_after='',insert_after_relocations='',omit='false'))
 assert len(rows)==71;buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields,lineterminator='\n').writerows(rows)
 (O/'guard-additions.csv').write_text(buf.getvalue());(O/'proposed-guards.csv').write_bytes(prior+buf.getvalue().encode())
 assert normalize(raw,refs,rows)==(truth,trefs)
 return report('normalization-proof',dict(function=FN,words=128,frame=40,guard_rows=71,insertions=0,omissions=0,proof= json.loads((O/'dataflow-proof-screen.json').read_bytes()),source_installed=False,matching_credit=0))
def helper_audit(before,selected):
 old,or_=payload(before,HELPER);new,nr=payload(selected,HELPER)
 assert or_==nr=={} and struct.unpack('>3I',old)==(0x00001025,0x03e00008,0)
 assert struct.unpack('>7I',new)==(0xafa40000,0xafa50004,0xafa60008,0xafa7000c,0x00001025,0x03e00008,0)
 rom=(R/'conker/conker.us.bin').read_bytes();jal=0x0c000000|((0x1517bbac>>2)&0x3ffffff)
 calls=[i for i in range(0,len(rom)-3,4) if struct.unpack_from('>I',rom,i)[0]==jal]
 assert calls==[ROM+42*4],calls
 return dict(name=HELPER,old_words=3,new_words=7,incoming_full_word_homes=[0,4,8,12],return_word=0,still_nonmatching=True,matching_credit=0,sole_JAL_prepared=hex(calls[0]),ABI='s32(s32,s32,s32,s32,f32,s32,s32,s32)')
def owners():
 before,_=compile_owner('qual-before',(B/SOURCE).read_text());selected,_=compile_owner('qual-selected',(O/'selected-source.c').read_text())
 assert same_functions(before,selected,{FN,HELPER})==12 and normalized_pools(before)==normalized_pools(selected)
 assert same_functions(before,O/'before-owner.o',set())==14 and same_functions(selected,O/'selected-owner.o',set())==14
 companion=helper_audit(before,selected);proof_and_guards();outputs={};prior=B/'conker/retail_word_patches.us.csv';guards=O/'proposed-guards.csv';truth=payload(O/'original-target.o',FN)
 for kind in ('generated','generic'):
  a=assemble(emit(kind,before,prior),'before-'+kind+'-owner');b=assemble(emit(kind,selected,guards),'selected-'+kind+'-owner')
  independent=assemble(emit(kind,selected,prior,{FN:O/'original-target.o'}),'independent-'+kind+'-owner')
  assert b.read_bytes()==independent.read_bytes() and payload(b,FN)==truth
  assert same_functions(a,b,{FN,HELPER})==12 and normalized_pools(a)==normalized_pools(b)
  assert payload(b,HELPER)==payload(selected,HELPER)
  assert same_functions(B/'conker/build/src/game/generated_1A89B0.c.o',a,set())==14
  if kind=='generated':assert a.read_bytes()==(B/'conker/build/src/game/generated_1A89B0.c.o').read_bytes()
  outputs[kind]=b
 assert same_functions(outputs['generated'],outputs['generic'],set())==14 and normalized_pools(outputs['generated'])==normalized_pools(outputs['generic'])
 fields=next(csv.reader(io.StringIO(prior.read_text())));rows=list(csv.DictReader((O/'guard-additions.csv').open(),fieldnames=fields));rows[0]['expected']=hex(int(rows[0]['expected'],0)^1)
 buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields,lineterminator='\n').writerows(rows);bad=O/'stale-expected-guards.csv';bad.write_bytes(prior.read_bytes()+buf.getvalue().encode());controls=[]
 for kind in outputs:
  try:emit(kind,selected,bad)
  except ValueError:controls.append(kind)
  else:raise AssertionError('Stale guard accepted')
 return report('pad-screen',dict(function=FN,raw_words=128,retail_words=128,frame=40,unchanged_neighbors=12,companion=companion,pools_unchanged=True,guard_rows=71,insertions=0,omissions=0,both_complete_padders_match_original_substitution=True,stale_guard_controls=controls,source_SHA256=sha(O/'selected-source.c'),raw_owner_SHA256=sha(selected),padded_owner_SHA256=sha(outputs['generated']),guard_SHA256=sha(guards),source_installed=False,matching_credit=0))
def actual_and_abi(reuse=False):
 if reuse:
  for label,text in [('actual-before',(B/SOURCE).read_text()),('actual-selected',(O/'selected-source.c').read_text())]:
   assert (O/(label+'-source.c')).read_text()==text and len(json.loads((O/(label+'-commands.json')).read_bytes()))==3
   assert 'Error' not in (O/(label+'-Make.log')).read_text()
  a,ap=O/'actual-before-owner.o',O/'actual-before-padded-owner.o';b,bp=O/'actual-selected-owner.o',O/'actual-selected-padded-owner.o'
  assert same_functions(a,O/'qual-before-owner.o',set())==14 and same_functions(b,O/'qual-selected-owner.o',set())==14
 else:
  a,ap=compile_owner('actual-before',(B/SOURCE).read_text(),True);b,bp=compile_owner('actual-selected',(O/'selected-source.c').read_text(),True,O/'proposed-guards.csv')
 assert ap.read_bytes()==(B/'conker/build/src/game/generated_1A89B0.c.o').read_bytes() and bp.read_bytes()==(O/'selected-generated-owner.o').read_bytes()
 assert same_functions(a,b,{FN,HELPER})==12 and normalized_pools(a)==normalized_pools(b)
 anchor=json.loads((O/'anchor.json').read_bytes());assert anchor['prepared_image_JAL_offsets']==['0x1a1f18'] and not anchor['prepared_aligned_pointer_literals']
 rom=(R/'conker/conker.us.bin').read_bytes();assert sha(R/'conker/conker.us.bin')==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
 assert struct.unpack_from('>I',rom,0x1a1f18)[0]==0x0d45f797
 return report('actual-ABI-screen',dict(function=FN,actual_Make_stages=6,unchanged_profile=True,signature='void(void)',sole_caller='func_151749F8',sole_JAL_prepared='0x1a1f18',eight_helper_argument_words=True,companion=helper_audit(a,b),baseline_and_selected_padding_reproduced=True,neighbors=12,pools_unchanged=True,source_installed=False,matching_credit=0))
def main():
 selected=O/'selected-source.c';candidate=O/'candidate01-source.c';obj=O/'selected-owner.o'
 if selected.exists():assert selected.read_bytes()==candidate.read_bytes()
 else:shutil.copyfile(candidate,selected)
 if obj.exists():assert obj.read_bytes()==(O/'candidate01-owner.o').read_bytes()
 else:shutil.copyfile(O/'candidate01-owner.o',obj)
 owners();actual_and_abi()
if __name__=='__main__':main()
