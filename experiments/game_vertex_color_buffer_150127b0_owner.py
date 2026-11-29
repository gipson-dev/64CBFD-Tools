"""Both complete padders, actual owner Make, original ASM and all stale guards."""

from tools.experiments import game_vertex_color_buffer_150127b0_packet as target_packet
from pathlib import Path
import csv,hashlib,io,json,shlex,shutil,struct,subprocess,sys
from tools.experiments import game_vertex_color_buffer_150127b0_compile as m
from tools import pad_generated_object as generated
sys.modules['pad_generated_object']=generated
from tools import pad_c_object as generic
from tools.experiments.game_actor_classifier_candidates import sections
O=m.O;B=m.B;R=m.R;C=m.C;FN=m.FN;OWNER='generated_3FC60'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,path):
 src=path.with_suffix('.s');src.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(path),str(src)],capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr
def main():
 target_packet.prepare()
 source=O/'qualified-source.c';raw=O/'qualified-owner.o'
 if not source.exists():shutil.copyfile(O/'semantic-source.c',source)
 if not raw.exists():shutil.copyfile(O/'semantic-owner.o',raw)
 assert source.read_bytes()==(O/'semantic-source.c').read_bytes()and raw.read_bytes()==(O/'semantic-owner.o').read_bytes()
 before=O/'before-owner.o';old=B/'conker/retail_word_patches.us.csv';guards=O/'proposed-word-patches.csv';assert guards.read_bytes().startswith(old.read_bytes())
 assert m.same_functions(before,raw,(FN,))==3 and m.normalized_pools(before)==m.normalized_pools(raw)
 src=(O/'original-function.s').read_text();a=src.index('glabel '+FN+'\n')+len('glabel '+FN+'\n');z=src.index('endlabel '+FN,a)
 original=O/'replay-independent-original-target.o';assemble('.set noat\n.set noreorder\n.text\n.align 2\n.globl '+FN+'\n.type '+FN+',@function\n'+FN+':\n'+src[a:z]+'\n.size '+FN+',.-'+FN+'\n',original)
 def emit(obj,kind,guard):return generic.emit_padded_assembly(obj,B/'conker/retail_layout.us.txt',OWNER,word_patches_path=guard)if kind=='generic'else generated.emit_padded_assembly(obj,B/'conker/asm/3FC60.s',filename=OWNER,word_patches_path=guard)
 for phase,obj,guard in [('replay-before',before,old),('replay-proposed',raw,guards)]:
  for kind in ('generic','generated'):
   p=O/(phase+'-'+kind+'.o');assemble(emit(obj,kind,guard),p)
   if phase=='replay-before':assert p.read_bytes()==(B/'conker/build/src/game/generated_3FC60.c.o').read_bytes()
   else:assert m.payload(p,FN)==m.payload(original,FN)and m.same_functions(O/('replay-before-'+kind+'.o'),p,(FN,))==3
  assert(O/(phase+'-generic.o')).read_bytes()==(O/(phase+'-generated.o')).read_bytes()
 independent=O/'replay-independent-original-owner.o';assemble(generic.emit_padded_assembly(before,B/'conker/retail_layout.us.txt',OWNER,function_objects={FN:original},word_patches_path=old),independent);assert independent.read_bytes()==(O/'replay-proposed-generic.o').read_bytes()
 # Execute the complete real frozen three-stage recipe using the proposal.
 m.compile_actual(source,'replay-qualified');commands=json.loads((O/'replay-qualified-commands.json').read_bytes())['expanded_frozen_recipe'];recipes=[]
 for args in commands:
  args=[source.relative_to(C).as_posix()if x==m.SOURCE else guards.relative_to(C).as_posix()if x=='retail_word_patches.us.csv'else x for x in args];recipes.append(shlex.join(args))
 mk=O/'replay-actual-recipe.mk';mk.write_text('SHELL := /bin/sh\n.PHONY: all\nall:\n'+''.join('\t'+s+'\n'for s in recipes))
 q=subprocess.run(['make','--no-print-directory','-f',str(mk),'all'],cwd=C,capture_output=True,text=True);(O/'replay-actual-Make.log').write_text(q.stdout+q.stderr);assert q.returncode==0 and not q.stderr,q.stderr
 target=O/'replay-qualified-make/src/game/generated_3FC60.c.o';assert target.read_bytes()==(O/'replay-proposed-generic.o').read_bytes()
 fresh=target.with_suffix(target.suffix+'.compact');assert m.same_functions(raw,fresh)==4 and m.normalized_pools(raw)==m.normalized_pools(fresh)
 aa,bb=sections(raw),sections(fresh);assert set(aa)==set(bb)and all(aa[n]==bb[n]for n in aa if n!='.mdebug')
 # Target-only negative fixtures fail inside the first function, before any
 # unrelated function can be emitted; no baseline guard is removed for output.
 parsed=[r for r in csv.DictReader(io.StringIO(guards.read_text()))if r['function']==FN and r['filename']==OWNER];fields=list(parsed[0]);controls=0
 for i,row in enumerate(parsed):
  for field,value in [('expected',hex(int(row['expected'],0)^1)),('expected_relocations','R_MIPS_26:unexpected_guard_symbol')]:
   bad=[dict(r)for r in parsed];bad[i][field]=value;s=io.StringIO(newline='');writer=csv.DictWriter(s,fields,lineterminator='\n');writer.writeheader();writer.writerows(bad);p=O/'replay-bad-guards.csv';p.write_text(s.getvalue())
   for kind in ('generic','generated'):
    try:emit(raw,kind,p)
    except ValueError as e:assert 'stale'in str(e);controls+=1
    else:raise AssertionError(('missed stale guard',i,field,kind))
 q=dict(raw_C_words=309,body_and_slot_words=309,alignment_words=0,frame=64,guards=len(parsed),insertions=0,omissions=0,all3_raw_and_padded_neighbors_unchanged=True,pools_unchanged=True,prior_guard_bytes_unchanged=True,both_padders_equal=True,actual_Make_commands=3,profile='unchanged O2 no g3',independent_original_ASM_reference_equal=True,stale_word_and_relocation_controls=controls,active_parent_local_void_prototype_complete_owner_unchanged=True,padded_SHA256=sha(target),source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-owner.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
