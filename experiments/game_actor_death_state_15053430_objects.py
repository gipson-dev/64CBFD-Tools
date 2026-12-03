"""Guard only the measured return-tail layout; preserve every semantic C word."""
from tools.experiments import game_actor_death_state_15053430_match as p
import csv,io,json,shlex,shutil,struct,sys
from tools import pad_generated_object as pg
sys.modules['pad_generated_object']=pg
from tools import pad_c_object as pc
R=p.R;C=p.C;O=p.O;B=p.B;OWNER='game_77AD0';FN=p.FN
def run(args,cwd=C,log=None):
 q=p.subprocess.run([str(a) for a in args],cwd=cwd,capture_output=True,text=True)
 if log:(O/log).write_text(q.stdout+q.stderr)
 assert q.returncode==0,(args,q.stdout[-2000:],q.stderr[-2000:]);return q.stdout
def assembly(data,refs):
 text='.set noat\n.set noreorder\n.text\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'
 for i,(w,) in enumerate(struct.iter_unpack('>I',data)):
  for kind,name in refs.get(4*i,[]):text+=f'.reloc ., {kind}, {name}\n'
  text+=f'.word 0x{w:08X}\n'
 return text+'.size '+FN+',.-'+FN+'\n'
def assemble(text,label):
 f=O/(label+'.s');obj=f.with_suffix('.o');f.write_text(text);run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',obj,f],R,label+'-as.log');return obj
def actual(selected):
 phase='selected' if selected else 'before';source=O/'selected-source.c' if selected else B/p.SRC;copy=O/('actual-'+phase+'-source.c');copy.write_text(source.read_text());build=O/('actual-'+phase+'-make');target=build/'src/game_77AD0.c.o';target.parent.mkdir(parents=True,exist_ok=True);dry=run(['make','--no-print-directory','-f',B/'conker/Makefile','-n','-B','-o','Makefile','BUILD_DIR='+build.relative_to(C).as_posix(),target.relative_to(C).as_posix()]);commands=[shlex.split(s) for s in dry.replace('\\\n','').splitlines() if s and not s.startswith('rm ')];assert len(commands)==5
 cc=next(c for c in commands if c[0]=='../ido/ido5.3_recomp/cc');assert all(f in cc for f in ('-O2','-g3','-mips2','-o32'))
 guard=O/'selected-guards.csv' if selected else B/'conker/retail_word_patches.us.csv';commands=[[(copy.relative_to(C).as_posix() if v=='src/game_77AD0.c' else guard.relative_to(C).as_posix() if v=='retail_word_patches.us.csv' else v) for v in row] for row in commands];(O/('actual-'+phase+'-commands.json')).write_text(json.dumps(commands,indent=2)+'\n');mk=O/('actual-'+phase+'.mk');mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+' '.join(v if v=='>' else shlex.quote(v) for v in row)+'\n' for row in commands));run(['make','--no-print-directory','-f',mk,'all'],log='actual-'+phase+'-Make.log');raw=O/('actual-'+phase+'-raw.o');shutil.copyfile(p.Path(str(target)+'.compact'),raw);return raw,target
def synthetic():
 rows=pc.load_layout(B/'conker/retail_layout.us.txt',OWNER);rom=(R/'conker/conker.us.bin').read_bytes();lines=['/* Complete ROM-derived owner inventory, not recovered source. */']
 for row in rows:
  lines.append('glabel '+row['name'])
  for va in range(row['address'],row['end'],4):
   at=va-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,at)[0];lines.append(f'/* {at:06X} {va:08X} {w:08X} */ .word 0x{w:08X}')
 f=O/'owner-layout.s';f.write_text('\n'.join(lines)+'\n');return f
def main():
 shutil.copyfile(O/'candidate02-source.c',O/'selected-source.c');shutil.copyfile(O/'candidate02.o',O/'selected-owner.o');raw,refs=p.payload(O/'selected-owner.o',FN);truth,tr=p.payload(O/'original-target.o',FN);assert len(raw)==444 and len(truth)==452 and refs==tr
 words=list(struct.unpack('>111I',raw));target=list(struct.unpack('>113I',truth));rows=[];retbranches=(12,24,66,73,79,93,99)
 for i in retbranches:
  assert words[i]>>26==4 and words[i]>>16&1023==0;dest=i+1+(((words[i]&65535)^32768)-32768);assert dest==106;assert target[i]==words[i]+2;rows.append([OWNER,FN,hex(i*4),hex(words[i]),hex(target[i]),'-','-','Restore return-branch displacement for two compiler-eliminated retail tail words','','','false'])
 assert words[104]==0x24050001 and words[105]==0x24020001 and words[106]==0x8fbf0024
 rows.append([OWNER,FN,hex(104*4),hex(words[104]),hex(words[104]),'-','-','Retain retail return branch before its existing result-one delay word','0x10000002','-','false'])
 rows.append([OWNER,FN,hex(105*4),hex(words[105]),hex(words[105]),'-','-','Retain unreachable retail fallback result after its existing result-one word','0x00001025','-','false'])
 rows.sort(key=lambda r:int(r[2],0));buf=io.StringIO();csv.writer(buf,lineterminator='\n').writerows(rows);add=buf.getvalue();(O/'guard-additions.csv').write_text(add);old=(B/'conker/retail_word_patches.us.csv').read_bytes();assert old.endswith(b'\n');(O/'selected-guards.csv').write_bytes(old+add.encode())
 normalized=[];mapping={};branch_offsets=[]
 for i,w in enumerate(words):
  mapping[i]=len(normalized)
  if i in retbranches:w+=2;branch_offsets.append(i)
  normalized.append(w)
  if i==104:normalized.append(0x10000002)
  if i==105:normalized.append(0x00001025)
 assert normalized==target and mapping[105]==106 and mapping[106]==108
 # Closed CFG correspondence: every C instruction survives with identical
 # operands/bindings. Existing return targets shift; one branch expands the
 # final result-one step. The fallback zero has no reachable predecessor.
 assert target[105]==0x10000002 and target[106]==words[105] and target[107]==0x00001025
 entries=dict(mapping);entries[105]=105
 for i,w in enumerate(words):
  ni=mapping[i];op=w>>26
  if op in (4,5,20,21):
   dest=i+1+(((w&65535)^32768)-32768);nd=ni+1+(((target[ni]&65535)^32768)-32768);assert nd==entries[dest] and target[ni]>>16==w>>16,(i,dest,nd,entries[dest])
  else:assert target[ni]==w
 assert refs==tr and all(mapping[at//4]*4==at for at in refs)
 proof=dict(function=FN,raw_words=111,retail_words=113,frame=56,all111_C_words_preserved_in_order=True,semantic_word_omissions=0,original_binding_sites_fixed=True,existing_branch_conditions_and_destinations_correspond=True,inserted_branch_has_existing_result_one_as_delay=True,inserted_fallback_zero_unreachable_from_entry=True,raw_to_retail_word_map=mapping,raw_to_retail_control_entry_map=entries,return_displacements=branch_offsets,scope='Instruction CFG correspondence under ordinary returning o32 providers; raw instruction count/timing/PC reflection excluded. Normalized code is literal retail.',source_installed=False,matching_credit=0);(O/'layout-proof.json').write_text(json.dumps(proof,indent=2)+'\n');assemble(assembly(struct.pack('>113I',*normalized),tr),'normalized-target')
 before,oldobj=actual(False);after,newobj=actual(True);assert oldobj.read_bytes()==(B/'conker/build/src/game_77AD0.c.o').read_bytes();assert p.payload(after,FN)==(raw,refs);assert p.same_functions(before,after,{FN})==57 and p.normalized_pools(before)==p.normalized_pools(after);inventory=synthetic();outputs={}
 for kind,emit in [('generic',lambda obj,g,override=None:pc.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=g,function_objects=override)),('generated',lambda obj,g,override=None:pg.emit_padded_assembly(obj,inventory,filename=OWNER,word_patches_path=g,function_objects=override))]:
  base=assemble(emit(before,B/'conker/retail_word_patches.us.csv'),'before-'+kind);assert base.read_bytes()==oldobj.read_bytes();selected=assemble(emit(after,O/'selected-guards.csv'),'selected-'+kind);assert selected.read_bytes()==newobj.read_bytes();assert p.payload(selected,FN)==(truth,tr) and p.same_functions(base,selected,{FN})==57 and p.normalized_pools(base)==p.normalized_pools(selected);independent=assemble(emit(after,B/'conker/retail_word_patches.us.csv',{FN:O/'original-target.o'}),'original-substitution-'+kind);assert independent.read_bytes()==selected.read_bytes();outputs[kind]=selected
 assert outputs['generic'].read_bytes()==outputs['generated'].read_bytes();report=dict(function=FN,words=113,raw_words=111,frame=56,guards=9,replaced_words=7,insertions=2,omissions=0,raw_byte_exact=False,all111_semantic_C_words_preserved=True,unchanged_neighbors=57,raw_and_padded_pools_fixed=True,both_complete_padders_equal=True,original_substitution_literal_equal=True,actual_Make_stages=10,compiler_profile_fixed=True,headers_and_Makefile_fixed=True,selected_source_sha256=p.sha(O/'selected-source.c'),selected_raw_object_sha256=p.sha(O/'selected-owner.o'),selected_padded_sha256=p.sha(outputs['generic']),selected_guards_sha256=p.sha(O/'selected-guards.csv'),source_installed=False,matching_credit=0);(O/'objects.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
