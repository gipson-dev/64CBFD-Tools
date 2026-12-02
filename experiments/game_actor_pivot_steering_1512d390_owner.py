"""Compare direct raw C and both complete padders to original assembly."""
import csv,hashlib,json,re,shutil,struct,subprocess
from tools.experiments import game_actor_pivot_steering_1512d390_compile as r
from tools.experiments import game_actor_pivot_steering_1512d390_packet as target_packet
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
 label="replay-"+label
 p=r.O/(label+'.s');obj=p.with_suffix('.o');p.write_text(text)
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 target_packet.prepare()
 assembly=r.O/'original-owner.s';original=re.search(r'(glabel func_1512D390\s+.*?endlabel func_1512D390)',assembly.read_text(),re.S)[1]
 originalobj=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_1512D390,@function\n'+original+'\n.size func_1512D390,.-func_1512D390\n','original-target')
 raw=r.O/'selected-owner.o';syms={n:f[1]for _,n,f,_ in r.symbol_rows((r.B/'conker/build/conker.us.elf').read_bytes())if n}
 data,refs=r.payload(raw,r.FN);a,b=r.payload(originalobj,r.FN)
 assert (data,refs)==(a,b) and struct.pack('>115I',*r.bound_blob(data,refs,syms))==(r.O/'original-func_1512D390.bin').read_bytes()
 assert r.same_functions(r.O/'baseline-recipe-owner.o',raw,{r.FN})==0 and r.normalized_pools(r.O/'baseline-recipe-owner.o')==r.normalized_pools(raw)
 guards=r.B/'conker/retail_word_patches.us.csv';assert not[row for row in csv.DictReader(guards.open())if row['function']==r.FN]
 shutil.copyfile(guards,r.O/'replay-proposed-guards.csv')
 outputs=[]
 for kind in ('generic','generated'):
  def emit(override=None):
   if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt','generated_15A840',word_patches_path=guards,function_objects=override),assembly)
   return pg.emit_padded_assembly(raw,assembly,filename='generated_15A840',word_patches_path=guards,function_objects=override)
  obj=assemble(emit(),'selected-'+kind+'-owner');independent=assemble(emit({r.FN:originalobj}),'independent-original-'+kind+'-owner')
  assert obj.read_bytes()==independent.read_bytes();p,q=r.payload(obj,r.FN)
  assert p==data and q==refs
  outputs.append(obj)
 assert outputs[0].read_bytes()==outputs[1].read_bytes()
 q=dict(function=r.FN,raw_body_words=115,retail_body_words=115,retail_slot_words=116,alignment_words=1,raw_frame=32,retail_frame=32,direct_words=115,guard_rows=0,insertions=0,omissions=0,both_complete_padders_equal=True,independent_original_substitution_whole_owner_every_byte_equal=True,raw_and_padded_neighbors=0,literal_pools_unchanged=True,raw_words_and_relocation_bindings_equal_original=True,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),proposed_guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
