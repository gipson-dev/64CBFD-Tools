"""Complete owner, both padders, independent ASM, stale guards and caller owner."""
from pathlib import Path
from tools.experiments import game_direction_sample_grid_150124a0_packet as target_packet
import csv,io,json,shlex,struct,subprocess,sys,hashlib
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments import game_direction_sample_grid_150124a0_compile as compiler
from tools import pad_generated_object as generated
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
from tools.experiments.game_actor_state_tick_integration import same_functions
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.game_owner_pool import normalized_pools
from tools.tests.game_direction_sample_grid_150124a0_reference import SYMBOLS
payload,bound_blob=compiler.payload,compiler.bound_blob
FN='func_150124A0';OWNER='game_3F820';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,obj):
 src=obj.with_suffix('.s');src.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def main():
 target_packet.prepare()
 raw=O/'qualified-owner.o'
 if not raw.exists():compiler.evaluate(O/'qualified-source.c','qualified')
 assert payload(raw,FN)==payload(O/'recovered-homes-owner.o',FN)
 before=O/'before-owner.o';oldguards=B/'conker/retail_word_patches.us.csv';guards=O/'proposed-word-patches.csv'
 assert guards.read_bytes().startswith(oldguards.read_bytes())
 assert same_functions(before,raw,(FN,))==2 and normalized_pools(before)==normalized_pools(raw)
 # ROM-derived layout fixture for the second padder; its words do not supply
 # candidate instructions. Code always comes from compiled/override objects.
 rom=(R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];retail=O/'original-owner-layout.s';lines=[]
 starts={0x15012370:'func_15012370',0x15012470:'func_15012470',0x150124a0:FN}
 for va in range(0x15012370,0x15012720,4):
  if va in starts:lines.append('glabel '+starts[va])
  off=va-0x15000000+0x2d4b0;w=struct.unpack_from('>I',rom,off)[0];lines.append(f'/* {off:X} {va:08X} {w:08X} */ .word 0x{w:08X}')
 retail.write_text('\n'.join(lines)+'\n')
 src=(O/'original-function.s').read_text();a=src.index('glabel '+FN+'\n')+len('glabel '+FN+'\n');z=src.index('endlabel '+FN,a)
 original=O/'independent-original-target.o';assemble('.set noat\n.set noreorder\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+src[a:z]+'\n.size '+FN+',.-'+FN+'\n',original)
 assert bound_blob(*payload(original,FN),SYMBOLS)==list(struct.unpack('>157I',(O/'original-function.bin').read_bytes()))
 def emit(obj,kind,guard):
  return generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guard)if kind=='generic'else generated.emit_padded_assembly(obj,retail,filename=OWNER,word_patches_path=guard)
 for phase,obj,guard in [('before',before,oldguards),('proposed',raw,guards)]:
  for kind in ['generic','generated']:
   p=O/(phase+'-'+kind+'.o');assemble(emit(obj,kind,guard),p)
   if phase=='before':assert p.read_bytes()==(B/'conker/build/src/game_3F820.c.o').read_bytes()
   else:
    d,rr=payload(p,FN);assert len(d)==628 and bound_blob(d,rr,SYMBOLS)==list(struct.unpack('>157I',(O/'original-function.bin').read_bytes()))
    assert same_functions(O/('before-'+kind+'.o'),p,(FN,))==2
  assert(O/(phase+'-generic.o')).read_bytes()==(O/(phase+'-generated.o')).read_bytes()
 text=generic.emit_padded_assembly(before,B/'conker/retail_layout.us.txt',OWNER,function_objects={FN:original},word_patches_path=oldguards);independent=O/'independent-original-owner.o';assemble(text,independent);assert independent.read_bytes()==(O/'proposed-generic.o').read_bytes()
 commands=json.loads((O/'qualified-commands.json').read_bytes())['expanded_frozen_recipe'];recipes=[]
 for args in commands:
  args=[(O/'qualified-source.c').relative_to(C).as_posix()if x=='src/game_3F820.c'else guards.relative_to(C).as_posix()if x=='retail_word_patches.us.csv'else str(target_packet.TOOLROOT/x[9:])if x.startswith('../tools/')else x for x in args];recipes.append(shlex.join(args))
 mk=O/'actual-recipe.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+s+'\n'for s in recipes))
 q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/'actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr
 target=O/'qualified-make/src/game_3F820.c.o';assert target.read_bytes()==(O/'proposed-generic.o').read_bytes()
 fresh=O/'qualified-make/src/game_3F820.c.o.compact';assert same_functions(raw,fresh)==3 and normalized_pools(raw)==normalized_pools(fresh)
 aa,bb=sections(raw),sections(fresh);assert set(aa)==set(bb)and all(aa[n]==bb[n]for n in aa if n!='.mdebug')
 parsed=list(csv.DictReader(io.StringIO(guards.read_text())));fields=list(parsed[0]);controls=0
 for index,row in enumerate(parsed):
  if row['filename']!=OWNER or row['function']!=FN:continue
  for field,value in [('expected',hex(int(row['expected'],0)^1)),('expected_relocations','R_MIPS_26:unexpected_guard_symbol')]:
   bad=[dict(r)for r in parsed];bad[index][field]=value;stream=io.StringIO(newline='');writer=csv.DictWriter(stream,fields,lineterminator='\n');writer.writeheader();writer.writerows(bad);p=O/'bad-guards.csv';p.write_text(stream.getvalue())
   for kind in ['generic','generated']:
    try:emit(raw,kind,p)
    except ValueError as e:assert 'stale'in str(e);controls+=1
    else:raise AssertionError(('missed guard rejection',index,field,kind))
 # A local void prototype fixes the active parent's implicit-int declaration;
 # every compiled parent function, pool and padded byte must remain unchanged.
 compiler.SOURCE='src/game/done/game_3C230.c'
 parent_objects=[]
 for label,source in [('before-parent',B/'conker/src/game/done/game_3C230.c'),('qualified-parent',O/'qualified-parent.c')]:
  obj=O/(label+'-owner.o')
  if not obj.exists():obj.write_bytes(compiler.compile_actual(source,label).read_bytes())
  parent_objects.append(obj)
 assert same_functions(*parent_objects)==3 and normalized_pools(parent_objects[0])==normalized_pools(parent_objects[1])
 parent=O/'qualified-parent-padded.o';assemble(generic.emit_padded_assembly(parent_objects[1],B/'conker/retail_layout.us.txt','game_3C230',word_patches_path=oldguards),parent);assert parent.read_bytes()==(B/'conker/build/src/game/done/game_3C230.c.o').read_bytes()
 q=dict(body_words=157,raw_C_words=156,slot_words=160,alignment_words=3,frame=248,guards=18,insertions=1,omissions=0,all2_raw_and_padded_neighbors_unchanged=True,pools_unchanged=True,prior_guard_bytes_unchanged=True,both_padders_equal=True,actual_Make_commands=3,profile='unchanged O2 g3',independent_original_ASM_reference_equal=True,stale_word_and_relocation_controls=controls,active_parent_local_void_prototype_all3_functions_and_padded_object_unchanged=True,padded_SHA256=sha(target),source_installed=False,matching_credit=0)
 (O/'owner.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
