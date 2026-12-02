"""Compare both complete owners to an independent original-ASM substitution."""
import csv,hashlib,io,json,re,struct,subprocess
from tools.experiments import game_actor_matrix_history_draw_151895f4_compile as r
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
 p=r.O/(label+'.s');obj=p.with_suffix('.o');p.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def decode(s):return []if s=='-'else[tuple(x.split(':',1))for x in s.split(';')]
def main():
 raw=r.O/'selected-owner.o';originalobj=r.O/'original-target.o';assembly=r.O/'original-owner.s';data,refs=r.payload(raw,r.FN);truth,bindings=r.payload(originalobj,r.FN);rows=[row for row in csv.DictReader((r.O/'proposed-guards.csv').open())if row['function']==r.FN];assert len(rows)==68
 normalized=bytearray(data);newrefs=dict(refs)
 for row in rows:
  off=int(row['offset'],0);assert struct.unpack_from('>I',data,off)[0]==int(row['expected'],0) and refs.get(off,[])==decode(row['expected_relocations']);struct.pack_into('>I',normalized,off,int(row['replacement'],0));repl=decode(row['replacement_relocations'])
  if repl:newrefs[off]=repl
  else:newrefs.pop(off,None)
 assert (bytes(normalized),newrefs)==(truth,bindings)
 assert r.same_functions(r.O/'baseline-recipe-owner.o',raw,{r.FN})==14 and r.normalized_pools(r.O/'baseline-recipe-owner.o')==r.normalized_pools(raw)
 guards=r.B/'conker/retail_word_patches.us.csv';assert not[row for row in csv.DictReader(guards.open())if row['function']==r.FN];assert (r.O/'proposed-guards.csv').read_bytes().startswith(guards.read_bytes());assert json.loads((r.O/'guard-proof.json').read_bytes())['ordinary_ABI_loop_relation_proved'];outputs=[]
 for kind in ('generic','generated'):
  def emit(override=None,manifest=None):
   manifest=manifest or r.O/'proposed-guards.csv'
   if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt','generated_1B5CC0',word_patches_path=manifest,function_objects=override),assembly)
   return pg.emit_padded_assembly(raw,assembly,filename='generated_1B5CC0',word_patches_path=manifest,function_objects=override)
  obj=assemble(emit(),'selected-'+kind+'-owner');independent=assemble(emit({r.FN:originalobj},guards),'independent-original-'+kind+'-owner');assert obj.read_bytes()==independent.read_bytes();assert r.payload(obj,r.FN)==(truth,bindings)
  assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==14 and r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj);outputs.append(obj)
 assert outputs[0].read_bytes()==outputs[1].read_bytes();fields=next(csv.reader(guards.open()));bad=[dict(row)for row in rows];bad[0]['expected']=hex(int(bad[0]['expected'],0)^1);buffer=io.StringIO(newline='');csv.DictWriter(buffer,fieldnames=fields,lineterminator='\n').writerows(bad);stale=r.O/'stale-expected-guards.csv';stale.write_bytes(guards.read_bytes()+buffer.getvalue().encode());controls=[]
 for kind in ('generic','generated'):
  try:emit(manifest=stale)
  except ValueError:controls.append(kind+'-stale-expected-word')
  else:raise AssertionError(kind)
 q=dict(function=r.FN,raw_body_words=108,retail_body_words=108,retail_slot_words=108,alignment_words=0,raw_frame=144,retail_frame=144,direct_words=40,guard_rows=68,insertions=0,omissions=0,both_complete_padders_equal=True,independent_original_substitution_whole_owner_every_byte_equal=True,raw_and_padded_neighbors=14,GLOBAL_ASM_references_preserved=0,literal_pools_unchanged=True,normalized_words_and_relocation_bindings_equal_original=True,negative_controls=controls,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),proposed_guard_SHA256=sha(r.O/'proposed-guards.csv'),source_installed=False,matching_credit=0)
 (r.O/'pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
