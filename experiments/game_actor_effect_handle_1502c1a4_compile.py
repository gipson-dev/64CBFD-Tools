from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-actor-effect-handle-1502c1a4-n190-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_actor_effect_handle_1502c1a4_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);q=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and q['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert q['all_inputs_valid'] and q['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_actor_effect_handle_1502c1a4_manifest.json').read_bytes()).hexdigest()
LIVE=q['source_installed'];O=Path(tempfile.mkdtemp(prefix='replay-'+q['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d
 if n.endswith('.json'):continue
 (O/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,O/n)

VIEW='typedef struct ActorDisplay58F80 {\n    s32 active;\n    u8 id;\n    u8 state;\n    u8 pad6[0x5F];\n    u8 unk65;\n    u8 flags66;\n    u8 pad67[0x21];\n    u8 unk88;\n    u8 pad89[0x43];\n    s16 unkCC;\n    u8 padCE[0x55];\n    u8 unk123;\n    u8 pad124[0x3C];\n    u16 unk160;\n    u8 pad162[0x22];\n    u32 flags;\n    u8 pad188[0x14C];\n    struct102 *effect;\n    u8 pad2D8[0x54];\n} ActorDisplay58F80;'
DECL='extern u8 D_800C3638, D_800C3656;\ns32 func_150229E4(struct127 *);\nvoid *func_1510D970(s32, void *, s32, s32, s32);\nvoid func_1516972C(struct102 *);\n'
"""Actor effect-handle source, closed scheduling proof and full-owner padders."""
from pathlib import Path
import csv,hashlib,io,json,re,shlex,shutil,struct,subprocess,sys

from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
FN='func_1502C1A4';SOURCE='conker/src/game/generated_58F80.c';SRC=SOURCE[7:];OWNER='generated_58F80';ENTRY=0x1502c1a4;ROM=0x59654;WORDS=119
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def report(name,q):
 (O/(name+'.json')).write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
def run(args,cwd=R,log=None):
 p=subprocess.run(args,cwd=cwd,capture_output=True,text=True)
 if log:(O/log).write_text(p.stdout+p.stderr)
 assert p.returncode==0,(args,p.stdout,p.stderr);return p.stdout
def assemble(text,label):
 p=O/(label+'.s');p.write_text(text);out=p.with_suffix('.o');run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(out),str(p)],log=label+'-as.log');return out
def symbols():return {n:f[1] for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n}
def body():
 text=(O/'selected-source.c').read_text();start=text.index('/* Keep each active actor\'s effect handle');end=text.index('\n}\n',start)+3;return text[start:end]
def compile_owner(label,text,full=False,guards=None):
 source=O/(label+'-source.c')
 if source.exists():assert source.read_text()==text
 else:source.write_text(text)
 build=O/(label+'-make');target=build/(SRC+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 dry=run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],C)
 commands=[shlex.split(x) for x in dry.replace('\\\n','').splitlines() if x and not x.startswith('rm ')]
 assert len(commands)==5 and commands[0][1].endswith('asm_processor.py') and '--post-process' in commands[2] and commands[3][1].endswith('pad_generated_object.py')
 assert commands[1][0]=='../ido/ido5.3_recomp/cc' and all(x in commands[1] for x in ('-O2','-g3','-mips2','-o32'))
 prefix=Path(__import__('os').path.relpath(TOOLROOT,C)).as_posix();guards=B/'conker/retail_word_patches.us.csv' if guards is None else guards
 commands=[[(source.relative_to(C).as_posix() if x==SRC else guards.relative_to(C).as_posix() if x=='retail_word_patches.us.csv' else prefix+x[len('../tools'):] if x.startswith('../tools/') else x) for x in row] for row in commands]
 (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');mk=O/(label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(x if x=='>' else shlex.quote(x) for x in row)+'\n' for row in (commands if full else commands[:3])))
 run(['make','--no-print-directory','-f',str(mk),'all'],C,label+'-Make.log');raw=O/(label+'-owner.o');shutil.copyfile(Path(str(target)+'.compact'),raw)
 padded=O/(label+'-padded-owner.o')
 if full:shutil.copyfile(target,padded)
 return raw,padded
def original():
 text=(B/'conker/asm/58F80.s').read_text();start=text.index('glabel '+FN);end=text.index('endlabel '+FN,start)+len('endlabel '+FN);part=text[start:end].replace('endlabel '+FN,'.size '+FN+',.-'+FN)
 (O/'original-target-body.s').write_text(part+'\n');return assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type '+FN+',@function\n'+part+'\n','original-target')
def structural(raw,refs,truth,trefs):
 assert len(raw)==118 and len(truth)==119
 # The only non-CFG changes are a permutation of four independent, nontrapping
 # ADDIU low halves, and SW moved from an unconditional branch delay slot.
 assert all(raw[i]>>26==9 and (raw[i]>>21&31)==(raw[i]>>16&31) for i in range(15,19))
 assert len({raw[i]>>16&31 for i in range(15,19)})==4
 assert raw[93]==0x10000007 and raw[94]==0xae2202d4 and truth[95]==0
 output=list(raw);bindings={k:list(v) for k,v in refs.items()}
 def setword(dst,src):
  output[dst]=raw[src]
  if src*4 in refs:bindings[dst*4]=list(refs[src*4])
  else:bindings.pop(dst*4,None)
 for dst,src in ((15,16),(16,17),(17,18),(18,15),(93,94),(94,93)):setword(dst,src)
 # Output index after the insertion; the two neighboring scheduled operations
 # retain their logical identities at swapped indices93/94.
 index=lambda i:18 if i==15 else i-1 if 16<=i<=18 else 94 if i==93 else 93 if i==94 else i+1 if i>=95 else i
 branches=[]
 for i,w in enumerate(raw):
  if w>>26 not in (1,4,5,6,7,20,21,22,23):continue
  displacement=((w&65535)^32768)-32768;destination=i+1+displacement;assert 0<=destination<len(raw)
  j=index(i);target=index(destination);newimm=target-(j+1);assert -32768<=newimm<32768
  source=94 if i==93 else i;output[source]=(w&0xffff0000)|(newimm&65535);branches.append(dict(raw=i,normalized=j,raw_destination=destination,normalized_destination=target))
 output.insert(95,0);bindings={(k+4 if k>=95*4 else k):v for k,v in bindings.items()}
 assert tuple(output)==tuple(truth) and bindings==trefs,'Every instruction, branch target and relocation is derived'
 return output,bindings,branches
def normalize(data,refs,rows):
 words=struct.unpack('>'+str(len(data)//4)+'I',data);patches={int(row['offset'],0):row for row in rows};out=[];bindings={};decode=lambda value:[] if value in ('','-') else [tuple(x.split(':',1)) for x in value.split(';')]
 for i,w in enumerate(words):
  row=patches.get(4*i);rel=refs.get(4*i,[])
  if row:
   assert w==int(row['expected'],0) and rel==decode(row['expected_relocations']);w=int(row['replacement'],0);rel=decode(row['replacement_relocations']);assert row['omit']=='false'
  if rel:bindings[len(out)*4]=rel
  out.append(w)
  if row and row['insert_after']:
   assert row['insert_after']=='0x00000000' and row['insert_after_relocations']=='-';out.append(0)
 return struct.pack('>'+str(len(out))+'I',*out),bindings
def proof_and_guards():
 selected=O/'selected-owner.o';ob,orr=payload(original(),FN);rb,rr=payload(selected,FN);raw=struct.unpack('>118I',rb);truth=struct.unpack('>119I',ob)
 output,bindings,branches=structural(raw,rr,truth,orr);assert struct.pack('>119I',*bound_blob(ob,orr,symbols()))==(O/'original-func_1502C1A4.bin').read_bytes()
 # Emit input-offset guards derived from the transformation, not a retail-word
 # overwrite. Relocations shift once after the inserted independent NOP.
 changes={15:16,16:17,17:18,18:15,93:94,94:93};mapindex=lambda i:i+1 if i>=95 else i;rows=[];enc=lambda refs:';'.join(k+':'+n for k,n in refs) or '-'
 for i,w in enumerate(raw):
  j=mapindex(i);desired=output[j];drefs=bindings.get(j*4,[]);oldrefs=rr.get(i*4,[])
  if w==desired and oldrefs==drefs and i!=94:continue
  rows.append(dict(filename=OWNER,function=FN,offset=hex(4*i),expected=f'0x{w:08X}',replacement=f'0x{desired:08X}',expected_relocations=enc(oldrefs),replacement_relocations=enc(drefs),note='Preserve proved independent address order and result-store branch-delay schedule',insert_after='0x00000000' if i==94 else '',insert_after_relocations='-' if i==94 else '',omit='false'))
 assert len(rows)==10 and normalize(rb,rr,rows)==(ob,orr)
 base=B/'conker/retail_word_patches.us.csv';prior=base.read_bytes();assert not [r for r in csv.DictReader(io.StringIO(prior.decode())) if r['function']==FN];fields=next(csv.reader(io.StringIO(prior.decode())));buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields,lineterminator='\n').writerows(rows)
 (O/'guard-additions.csv').write_text(buf.getvalue());(O/'proposed-guards.csv').write_bytes(prior+buf.getvalue().encode())
 controls=[]
 for name,i,xor in (('wrong-low-half-register',15,1<<16),('wrong-unconditional-branch',93,1<<21),('wrong-result-store',94,4),('wrong-loop-comparison',73,1),('wrong-branch-target',104,1)):
  bad=list(raw);bad[i]^=xor
  try:structural(tuple(bad),rr,truth,orr)
  except AssertionError:controls.append(name)
  else:raise AssertionError(('Ineffective structural control',name))
 q=dict(function=FN,raw_words=118,retail_words=119,raw_frame=72,retail_frame=72,saved_register_roles_spill_homes_and_call_boundaries_preserved=True,independent_LO_half_permutation=[16,17,18,15],store_and_unconditional_branch_delay_swap=[93,94],inserted_independent_NOP=95,raw_instructions_retained=108,replacements=10,guard_rows=10,insertions=1,omissions=0,branch_maps=branches,all_opcodes_immediates_registers_and_relocations_derived=True,all119_normalized_words_and_bindings_equal_original=True,proof='Four ADDIU low halves operate on distinct registers defined by prior LUI instructions and commute modulo2^32. A nontrapping unconditional branch changes no operands or memory; its SW delay operation can execute immediately before it, followed by a NOP delay slot. Every other operation is unchanged, with branch targets and relocations mapped explicitly. Same public operations and call arguments, saved state and outgoing homes for ordinary accessible RAM; provider contracts do not inspect caller return PCs. PC/exception/asynchronous-observer parity is claimed only for the normalized original-identical stream.',negative_controls=controls,source_installed=False,matching_credit=0)
 return report('normalization-proof',q)
def emit(kind,raw,guards,override=None):
 if kind=='generated':return pg.emit_padded_assembly(raw,B/'conker/asm/58F80.s',filename=OWNER,word_patches_path=guards,function_objects=override,rodata_symbol='jtbl_80096DF8_game')
 return pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=override,rodata_symbol='jtbl_80096DF8_game')
def owners():
 before,_=compile_owner('frozen-before',(B/SOURCE).read_text());selected,_=compile_owner('selected',(O/'selected-source.c').read_text())
 assert same_functions(before,selected,{FN})==37 and normalized_pools(before)==normalized_pools(selected)
 assert same_functions(before,O/'before-owner.o',set())==38 and same_functions(selected,PACKET/'qualified-inputs/selected-owner.o',set())==38
 report('source-owner-screen',dict(function=FN,raw_words=118,frame=72,raw_neighbors=37,pools_unchanged=True,source_SHA256=sha(O/'selected-source.c'),raw_owner_SHA256=sha(selected),source_installed=False,matching_credit=0))
 proof_and_guards();outputs={};prior=B/'conker/retail_word_patches.us.csv';guards=O/'proposed-guards.csv';original_object=O/'original-target.o';ob,orr=payload(original_object,FN)
 for kind in ('generated','generic'):
  a=assemble(emit(kind,before,prior),'before-'+kind+'-owner');b=assemble(emit(kind,selected,guards),'selected-'+kind+'-owner');independent=assemble(emit(kind,selected,prior,{FN:original_object}),'independent-'+kind+'-owner')
  assert b.read_bytes()==independent.read_bytes() and payload(b,FN)==(ob,orr)
  assert same_functions(a,b,{FN})==37 and normalized_pools(a)==normalized_pools(b)
  assert same_functions(B/'conker/build/src/game/generated_58F80.c.o',a,set())==38
  if kind=='generated':assert a.read_bytes()==(B/'conker/build/src/game/generated_58F80.c.o').read_bytes()
  outputs[kind]=b
 assert same_functions(outputs['generated'],outputs['generic'],set())==38 and normalized_pools(outputs['generated'])==normalized_pools(outputs['generic'])
 # Stale expected words fail closed in each full-owner API.
 fields=next(csv.reader(io.StringIO(prior.read_text())));rows=list(csv.DictReader((O/'guard-additions.csv').open(),fieldnames=fields));rows[0]['expected']=hex(int(rows[0]['expected'],0)^1);buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields,lineterminator='\n').writerows(rows);bad=O/'stale-expected-guards.csv';bad.write_bytes(prior.read_bytes()+buf.getvalue().encode());controls=[]
 for kind in outputs:
  try:emit(kind,selected,bad)
  except ValueError:controls.append(kind)
  else:raise AssertionError('Stale expected-word guard accepted')
 return report('pad-screen',dict(function=FN,raw_words=118,retail_words=119,frame=72,neighbors_preserved=37,pools_unchanged=True,guard_rows=10,replacements=10,insertions=1,omissions=0,both_complete_padders_match_original_substitution=True,both_padders_function_words_and_bindings_equal=True,stale_guard_controls=controls,source_SHA256=sha(O/'selected-source.c'),raw_owner_SHA256=sha(selected),padded_owner_SHA256=sha(outputs['generated']),guard_SHA256=sha(guards),source_installed=False,matching_credit=0))
def actual_and_abi():
 a,ap=compile_owner('actual-before',(B/SOURCE).read_text(),True)
 b,bp=compile_owner('actual-selected',(O/'selected-source.c').read_text(),True,O/'proposed-guards.csv')
 assert ap.read_bytes()==(B/'conker/build/src/game/generated_58F80.c.o').read_bytes() and bp.read_bytes()==(O/'selected-generated-owner.o').read_bytes()
 assert same_functions(a,b,{FN})==37 and normalized_pools(a)==normalized_pools(b)
 rom=(R/'conker/conker.us.bin').read_bytes();assert struct.unpack_from('>4I',rom,0x467dc)==(0x0d40b069,0,0x0d444f22,0)
 assert json.loads((PACKET/'qualified-inputs/anchor.json').read_bytes())['prepared_image_JAL_offsets']==['0x467dc'] and not json.loads((PACKET/'qualified-inputs/anchor.json').read_bytes())['prepared_aligned_pointer_literals']
 assert 'void *func_1510D970(s32 kind, void *owner, s32 mode, s32 flags, s32 variant)' in (B/'conker/src/game/generated_13AE20.c').read_text()
 assert 'void func_1516972C(struct102 *arg0)' in (B/'conker/src/game_1944C0.c').read_text()
 caller='conker/src/game_45B80.c';old=(B/caller).read_text();needle='s32 func_1502C1A4(void);';assert old.count(needle)==1 and old.count('    func_1502C1A4();')==1
 new=old.replace(needle,'void func_1502C1A4(void);');proposal=O/'selected-caller-source.c'
 if proposal.exists():assert proposal.read_text()==new
 else:proposal.write_text(new)
 ca,cap=compile_caller('actual-before-caller',old);cb,cbp=compile_caller('actual-selected-caller',new)
 assert cap.read_bytes()==cbp.read_bytes()==(B/'conker/build/src/game_45B80.c.o').read_bytes()
 assert same_functions(ca,cb,set())==16 and normalized_pools(ca)==normalized_pools(cb)
 return report('actual-ABI-screen',dict(function=FN,actual_Make_stages=16,complete_5_stage_original_and_selected_recipes=True,complete_3_stage_caller_before_and_selected_recipes=True,baseline_padded_object_reproduced=True,selected_padded_object_matches_qualified=True,neighbors=37,caller_functions=16,caller_raw_pools_and_complete_padded_object_unchanged=True,caller_prototype_repaired_to_void=True,caller_source_SHA256=sha(proposal),pools_unchanged=True,signature='void (void)',caller='func_15019130',original_JAL='0x1501932c',prepared='0x467dc',caller_next_JAL='func_15113C88',caller_discards_V0=True,aligned_literal_function_pointers=0,constructor='void * (s32, void *, s32, s32, s32)',disposal='void (struct102 *)',eligibility='s32 (struct127 *)',view_query='existing s32 (ActorDisplay58F80 *, s32) local declaration; actual one pointer plus full signed view word',source_installed=False,matching_credit=0))
def compile_caller(label,text):
 source=O/(label+'-source.c')
 if source.exists():assert source.read_text()==text
 else:source.write_text(text)
 src='src/game_45B80.c';build=O/(label+'-make');target=build/(src+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 dry=run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],C);commands=[shlex.split(x) for x in dry.replace('\\\n','').splitlines() if x and not x.startswith('rm ')];assert len(commands)==3 and commands[0][0]=='../ido/ido5.3_recomp/cc'
 prefix=Path(__import__('os').path.relpath(TOOLROOT,C)).as_posix();commands=[[(source.relative_to(C).as_posix() if x==src else (B/'conker/retail_word_patches.us.csv').relative_to(C).as_posix() if x=='retail_word_patches.us.csv' else prefix+x[len('../tools'):] if x.startswith('../tools/') else x) for x in row] for row in commands]
 (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');mk=O/(label+'-actual.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(shlex.quote(x) for x in row)+'\n' for row in commands));run(['make','--no-print-directory','-f',str(mk),'all'],C,label+'-Make.log');raw=O/(label+'-owner.o');padded=O/(label+'-padded-owner.o');shutil.copyfile(Path(str(target)+'.compact'),raw);shutil.copyfile(target,padded);return raw,padded
def main():owners();actual_and_abi()
if __name__=='__main__':main()
