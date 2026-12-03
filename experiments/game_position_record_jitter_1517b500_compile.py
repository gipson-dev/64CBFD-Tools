from pathlib import Path
import hashlib,json,os,shutil,tempfile
R=Path(os.environ['CBFD_CONSUMER_ROOT']).resolve();C=R/'conker';TOOLROOT=Path(__file__).resolve().parents[1]
PACKET=R/'conker/build/game-position-record-jitter-1517b500-n191-private';B=PACKET/'baseline'
MANIFEST=json.loads((TOOLROOT/'experiments/game_position_record_jitter_1517b500_manifest.json').read_bytes())
receipt=Path(os.environ['CBFD_INPUT_PREFLIGHT']);proof=json.loads(receipt.read_bytes())
assert hashlib.sha256(receipt.read_bytes()).hexdigest()==os.environ['CBFD_INPUT_PREFLIGHT_SHA256'] and proof['nonce']==os.environ['CBFD_INPUT_PREFLIGHT_NONCE']
assert proof['all_inputs_valid'] and proof['manifest_sha256']==hashlib.sha256((TOOLROOT/'experiments/game_position_record_jitter_1517b500_manifest.json').read_bytes()).hexdigest()
LIVE=proof['source_installed'];O=Path(tempfile.mkdtemp(prefix='replay-'+proof['label']+'-',dir=PACKET))
for n,d in MANIFEST['qualified_inputs'].items():
 src=PACKET/'qualified-inputs'/n;assert hashlib.sha256(src.read_bytes()).hexdigest()==d
 if n.endswith('.json') and n!='anchor.json':continue
 (O/n).parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(src,O/n)

"""N191 register liveness, guarded owner padding and actual callback ABI."""
from pathlib import Path
import csv, hashlib, io, json, re, shlex, shutil, struct, subprocess, sys


sys.path.insert(0,str(R))
from tools.experiments.game_paired_ground_constructor_match import payload
from tools.experiments.game_actor_state_tick_integration import same_functions,symbol_rows,elf_slot_offset
from tools.experiments.game_path_heading_turn_roles import bound_blob
from tools.tests.game_owner_pool import normalized_pools
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc

FN='func_1517B500'; SOURCE='conker/src/game/generated_1A89B0.c'; SRC=SOURCE[7:]
OWNER='generated_1A89B0'; ENTRY=0x1517b500; ROM=0x1a89b0; WORDS=122
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
U=lambda v:v&0xffffffff
S=lambda v:((v&0xffffffff)^0x80000000)-0x80000000
VOLATILE={1,2,3,*range(4,16),24,25,32,33}
CYCLE=[8,9,10,11,12,13,14,15,24,25]
SUFFIX=dict(zip(CYCLE,CYCLE[1:]+CYCLE[:1]))

def report(name,value):
 (O/(name+'.json')).write_text(json.dumps(value,indent=2)+'\n');print(json.dumps(value),flush=True);return value

def run(args,cwd=R,log=None):
 p=subprocess.run(args,cwd=cwd,capture_output=True,text=True)
 if log:(O/log).write_text(p.stdout+p.stderr)
 assert p.returncode==0,(args,p.stdout[-3000:],p.stderr[-3000:]);return p.stdout

def symbols():return {n:f[1] for _,n,f,_ in symbol_rows((B/'conker/build/conker.us.elf').read_bytes()) if n}

def body():
 text=(O/'selected-source.c').read_text();a=text.index('/* Advance the wrapped counter');b=text.index('\n}\n',a)+3;return text[a:b]

def assemble(text,label):
 src=O/(label+'.s');src.write_text(text);out=src.with_suffix('.o')
 run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(out),str(src)],log=label+'-as.log');return out

def role(index,reg):return ({} if index<22 else {7:9,9:10} if index<27 else SUFFIX).get(reg,reg)

def fields(w):
 op,fn=w>>26,w&63
 if op==0:
  if fn in (0,2,3):return (16,11)
  if fn in (33,35,37,42):return (21,16,11)
  if fn==26:return (21,16)
  if fn==16:return (11,)
  if fn==8:return (21,)
  assert fn==13,hex(w);return ()
 if op in (2,3):return ()
 if op==1:return (21,)
 if op==15:return (16,)
 assert op in (4,5,9,12,32,33,35,36,40,41,43),hex(w);return (21,16)

def mapped(w,i):
 out=w
 for bit in fields(w):out=(out&~(31<<bit))|(role(i,w>>bit&31)<<bit)
 return out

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

def uses_defs(w):
 op,fn,rs,rt,rd=w>>26,w&63,w>>21&31,w>>16&31,w>>11&31
 if op==0:
  if fn in (0,2,3):uses,defs={rt},{rd}
  elif fn in (33,35,37,42):uses,defs={rs,rt},{rd}
  elif fn==26:uses,defs={rs,rt},{32,33}
  elif fn==16:uses,defs={32},{rd}
  elif fn==8:uses,defs={rs},set()
  else:assert fn==13;uses,defs=set(),set()
 elif op==3:uses,defs=set(),{31}
 elif op==1:uses,defs={rs},set()
 elif op in (4,5):uses,defs={rs,rt},set()
 elif op in (9,12):uses,defs={rs},{rt}
 elif op==15:uses,defs=set(),{rt}
 elif op in (32,33,35,36):uses,defs={rs},{rt}
 else:assert op in (40,41,43);uses,defs={rs,rt},set()
 return uses-{0},defs-{0}

def cfg(words):
 # Pending transfers clone delay slots; a call's clobbers occur after its delay.
 edges={};todo=[(0,None)]
 while todo:
  state=todo.pop()
  if state in edges:continue
  i,pending=state
  if i=='exit':edges[state]=[];continue
  if i=='call':nxt=[(pending+2,None)]
  else:
   w=words[i];op,fn=w>>26,w&63
   if pending is not None:
    assert not(op in (1,3,4,5) or op==0 and fn==8)
    nxt=[('call',pending[1])] if pending[0]=='call' else [('exit','return')] if pending[0]=='return' else [(pending[1],None)]
   elif op==3:nxt=[(i+1,('call',i))]
   elif op==0 and fn==8:nxt=[(i+1,('return',0))]
   elif op==0 and fn==13:nxt=[('exit','trap')]
   elif op in (1,4,5):
    d=((w&65535)^32768)-32768;dest=i+1+d
    assert 0<=dest<len(words)
    # Keep both edges even for an unconditional BEQ zero,zero. This is stronger.
    nxt=[(i+1,('branch',dest)),(i+1,('branch',i+2))]
   else:nxt=[(i+1,None)]
  edges[state]=nxt;todo+=nxt
 return edges

def live_sets(words,edges):
 incoming={n:set() for n in edges};outgoing={n:set() for n in edges};ud={}
 for n in edges:
  if n[0]=='exit':ud[n]=({2,*range(16,24),28,29,30,31} if n[1]=='return' else {29},set())
  elif n[0]=='call':ud[n]=({29},VOLATILE)
  else:ud[n]=uses_defs(words[n[0]])
 changed=True
 while changed:
  changed=False
  for n in reversed(list(edges)):
   out=set().union(*(incoming[s] for s in edges[n]));uses,defs=ud[n];inc=uses|(out-defs)
   if out!=outgoing[n] or inc!=incoming[n]:outgoing[n]=out;incoming[n]=inc;changed=True
 return incoming,outgoing,ud

def liveness(raw,truth):
 e=cfg(raw);assert e==cfg(truth);a,ao,au=live_sets(raw,e);b,bo,bu=live_sets(truth,e);edges_checked=0
 def at(n):return n[1]+2 if n[0]=='call' else 121 if n[0]=='exit' else n[0]
 for n in e:
  i=at(n)
  for left,right in ((a[n],b[n]),(ao[n],bo[n])):
   image={role(i,r) for r in left};assert len(image)==len(left) and image==right,(n,left,right,image)
  if isinstance(n[0],int):
   for left,right in zip(au[n],bu[n]):assert {role(i,r) for r in left}==right,(n,'operand classes')
  for successor in e[n]:
   j=at(successor)
   assert all(role(i,r)==role(j,r) for r in a[successor]),(n,successor,'live role changed')
   edges_checked+=1
 return dict(nodes=len(e),edges=edges_checked,all_live_in_out_maps_injective=True,
             both_segment_boundaries_dead_for_changed_roles=True,
             pending_delay_slots_and_post_delay_call_clobbers=True,
             RNG_argument_words=0,call_clobbers=sorted(VOLATILE),
             return_ABI_live_registers=[2,*range(16,24),28,29,30,31],
             physical_volatile_register_or_fault_context_identity_not_claimed=True)

def proof_and_guards():
 raw,refs=payload(O/'selected-owner.o',FN);truth,trefs=payload(O/'original-target.o',FN)
 words=struct.unpack('>122I',raw);retail=struct.unpack('>122I',truth)
 assert len(raw)==len(truth)==488 and refs==trefs and tuple(mapped(w,i) for i,w in enumerate(words))==retail
 assert struct.pack('>122I',*bound_blob(truth,trefs,symbols()))==(O/'original-func_1517B500.bin').read_bytes()
 live=liveness(words,retail);controls=[]
 for name,i,xor in (('wrong-stride',19,64),('wrong-threshold',28,1),('wrong-branch',36,1),('wrong-spill',53,4),('wrong-store',49,1)):
  bad=list(words);bad[i]^=xor
  assert tuple(mapped(w,j) for j,w in enumerate(bad))!=retail;controls.append(name)
 prior=(B/'conker/retail_word_patches.us.csv').read_bytes();fields_=next(csv.reader(io.StringIO(prior.decode())))
 assert not [r for r in csv.DictReader(io.StringIO(prior.decode())) if r['function']==FN]
 enc=lambda r:';'.join(k+':'+n for k,n in r) or '-';rows=[]
 for i,(a,b) in enumerate(zip(words,retail)):
  if a!=b:rows.append(dict(filename=OWNER,function=FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=enc(refs.get(i*4,[])),replacement_relocations=enc(trefs.get(i*4,[])),note='Normalize proved transient roles and closed temporary-register cycle',insert_after='',insert_after_relocations='',omit='false'))
 assert len(rows)==54;buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields_,lineterminator='\n').writerows(rows)
 (O/'guard-additions.csv').write_text(buf.getvalue());(O/'proposed-guards.csv').write_bytes(prior+buf.getvalue().encode())
 return report('normalization-proof',dict(function=FN,raw_words=122,retail_words=122,frame=48,
  replacements=54,insertions=0,omissions=0,all_instructions_and_bindings_derived=True,
  all_opcodes_immediates_call_positions_branch_targets_and_spill_homes_preserved=True,
  liveness=live,negative_controls=controls,source_installed=False,matching_credit=0))

def compile_owner(label,text,full=False,guards=None):
 source=O/(label+'-source.c')
 if source.exists():assert source.read_text()==text
 else:source.write_text(text)
 build=O/(label+'-make');target=build/(SRC+'.o');target.parent.mkdir(parents=True,exist_ok=True)
 dry=run(['make','-f',str(B/'conker/Makefile'),'-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()],C)
 commands=[shlex.split(x) for x in dry.replace('\\\n','').splitlines() if x and not x.startswith('rm ')]
 assert len(commands)==3 and commands[0][0]=='../ido/ido5.3_recomp/cc' and all(f in commands[0] for f in ('-O2','-g3','-mips2','-o32'))
 guards=B/'conker/retail_word_patches.us.csv' if guards is None else guards;prefix=Path(__import__('os').path.relpath(TOOLROOT,C)).as_posix()
 commands=[[(source.relative_to(C).as_posix() if x==SRC else guards.relative_to(C).as_posix() if x=='retail_word_patches.us.csv' else prefix+x[len('../tools'):] if x.startswith('../tools/') else x) for x in row] for row in commands]
 (O/(label+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');mk=O/(label+'-actual.mk')
 mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(shlex.quote(x) for x in row)+'\n' for row in (commands if full else commands[:1])))
 run(['make','--no-print-directory','-f',str(mk),'all'],C,label+'-Make.log');raw=O/(label+'-owner.o');padded=O/(label+'-padded-owner.o');shutil.copyfile(Path(str(target)+'.compact'),raw)
 if full:shutil.copyfile(target,padded)
 return raw,padded

def emit(kind,raw,guards,override=None):
 if kind=='generated':return pg.emit_padded_assembly(raw,B/'conker/asm/1A89B0.s',filename=OWNER,word_patches_path=guards,function_objects=override)
 return pc.emit_padded_assembly(raw,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guards,function_objects=override)

def owners():
 before,_=compile_owner('qual-before',(B/SOURCE).read_text());selected,_=compile_owner('qual-selected',(O/'selected-source.c').read_text())
 assert same_functions(before,selected,{FN})==13 and normalized_pools(before)==normalized_pools(selected)
 assert same_functions(before,O/'before-owner.o',set())==14 and same_functions(selected,O/'selected-owner.o',set())==14
 report('source-owner-screen',dict(function=FN,raw_words=122,frame=48,raw_neighbors=13,pools_unchanged=True,source_SHA256=sha(O/'selected-source.c'),raw_owner_SHA256=sha(selected),source_installed=False,matching_credit=0))
 proof_and_guards();outputs={};prior=B/'conker/retail_word_patches.us.csv';guards=O/'proposed-guards.csv';truth=payload(O/'original-target.o',FN)
 for kind in ('generated','generic'):
  a=assemble(emit(kind,before,prior),'before-'+kind+'-owner');b=assemble(emit(kind,selected,guards),'selected-'+kind+'-owner')
  independent=assemble(emit(kind,selected,prior,{FN:O/'original-target.o'}),'independent-'+kind+'-owner')
  assert b.read_bytes()==independent.read_bytes() and payload(b,FN)==truth
  assert same_functions(a,b,{FN})==13 and normalized_pools(a)==normalized_pools(b)
  assert same_functions(B/'conker/build/src/game/generated_1A89B0.c.o',a,set())==14
  if kind=='generated':assert a.read_bytes()==(B/'conker/build/src/game/generated_1A89B0.c.o').read_bytes()
  outputs[kind]=b
 assert same_functions(outputs['generated'],outputs['generic'],set())==14 and normalized_pools(outputs['generated'])==normalized_pools(outputs['generic'])
 fields_=next(csv.reader(io.StringIO(prior.read_text())));rows=list(csv.DictReader((O/'guard-additions.csv').open(),fieldnames=fields_));rows[0]['expected']=hex(int(rows[0]['expected'],0)^1)
 buf=io.StringIO(newline='');csv.DictWriter(buf,fieldnames=fields_,lineterminator='\n').writerows(rows);bad=O/'stale-expected-guards.csv';bad.write_bytes(prior.read_bytes()+buf.getvalue().encode());controls=[]
 for kind in outputs:
  try:emit(kind,selected,bad)
  except ValueError:controls.append(kind)
  else:raise AssertionError('Stale guard accepted')
 return report('pad-screen',dict(function=FN,raw_words=122,retail_words=122,frame=48,neighbors_preserved=13,pools_unchanged=True,
  guard_rows=54,replacements=54,insertions=0,omissions=0,both_complete_padders_match_original_substitution=True,
  stale_guard_controls=controls,source_SHA256=sha(O/'selected-source.c'),raw_owner_SHA256=sha(selected),
  padded_owner_SHA256=sha(outputs['generated']),guard_SHA256=sha(guards),source_installed=False,matching_credit=0))

def actual_and_abi():
 a,ap=compile_owner('actual-before',(B/SOURCE).read_text(),True)
 b,bp=compile_owner('actual-selected',(O/'selected-source.c').read_text(),True,O/'proposed-guards.csv')
 assert ap.read_bytes()==(B/'conker/build/src/game/generated_1A89B0.c.o').read_bytes() and bp.read_bytes()==(O/'selected-generated-owner.o').read_bytes()
 assert same_functions(a,b,{FN})==13 and normalized_pools(a)==normalized_pools(b)
 anchor=json.loads((O/'anchor.json').read_bytes());assert not anchor['prepared_image_JAL_offsets'] and anchor['prepared_aligned_pointer_literals']==['0x231988']
 rom=(R/'conker/conker.us.bin').read_bytes();assert sha(R/'conker/conker.us.bin')==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin']
 assert struct.unpack_from('>I',rom,0x231988)[0]==ENTRY
 assert struct.unpack_from('>4I',rom,0x1a9b98)==(0x0040f809,0xafad00d4,0x3c0c800c,0x258ce9c0)
 assert struct.unpack_from('>2I',rom,0x1a9ba8)==(0x1040000d,0x8fad00d4)
 assert struct.unpack_from('>H',rom,0x2319e0)[0]==1
 assert 's32 func_151EF610(void);' in (B/'conker/src/game_981E0.c').read_text()
 rng=rom[0x21cac0:0x21caec];assert len(rng)==44 and struct.unpack_from('>I',rng,32)[0]==0x00051082
 return report('actual-ABI-screen',dict(function=FN,actual_Make_stages=6,complete_three_stage_original_and_selected_recipes=True,
  baseline_padded_object_reproduced=True,selected_padded_object_matches_qualified=True,neighbors=13,pools_unchanged=True,
  signature='s32 (PositionRecord1A89B0 *, s16 *, s32 *, u8 *)',caller='func_1517BBAC',caller_JALR='0x1517c6e8',
  caller_prepared='0x1a9b98',caller_arguments=['record','output vertices','callerSP+0xBC counter','output+0xF alpha'],
  caller_consumes_full_V0=True,table_entry=1,table_pointer_prepared='0x231988',aligned_literal_function_pointers=1,
  constructor_dispatcher_is_separate=True,RNG_signature='s32 (void)',RNG_original_words=11,RNG_logical_shift_limits_result_to_30_bits=True,
  no_shared_header_or_caller_source_change=True,source_installed=False,matching_credit=0))

def main():owners();actual_and_abi()
if __name__=='__main__':main()
