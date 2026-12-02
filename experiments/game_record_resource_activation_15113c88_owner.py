"""Both complete padders against an independent original-body substitution."""
import csv,hashlib,io,json,struct,subprocess
from tools.experiments import game_record_resource_activation_15113c88_compile as r
from tools.experiments import game_record_resource_activation_15113c88_packet as target_packet
from tools import pad_generated_object as pg
from tools import pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
 label="replay-"+label
 p=r.O/(label+'.s');obj=p.with_suffix('.o');p.write_text(text)
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 target_packet.prepare()
 raw=r.O/'selected-owner.o';assembly=r.O/'original-owner.s';original=r.O/'replay-original-target.o';before=r.O/'baseline-recipe-owner.o'
 assert r.same_functions(before,raw,{r.FN})==33 and r.normalized_pools(before)==r.normalized_pools(raw)
 proof=json.loads((r.O/'replay-guard-proof.json').read_bytes());assert proof['normalization_proved']and proof['guard_rows']==19 and proof['omissions']==1 and proof['omitted_word_unreachable']
 old=r.B/'conker/retail_word_patches.us.csv';guards=r.O/'replay-proposed-guards.csv'
 def emit(kind,manifest=guards,override=None):
  if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt','generated_13D350',word_patches_path=manifest,function_objects=override),assembly)
  return pg.emit_padded_assembly(raw,assembly,filename='generated_13D350',word_patches_path=manifest,function_objects=override)
 outputs=[]
 for kind in('generic','generated'):
  obj=assemble(emit(kind),'selected-'+kind+'-owner');independent=assemble(emit(kind,old,{r.FN:original}),'independent-original-'+kind+'-owner')
  assert obj.read_bytes()==independent.read_bytes()and r.payload(obj,r.FN)==r.payload(original,r.FN)
  assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==33 and r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj);outputs.append(obj)
 assert outputs[0].read_bytes()==outputs[1].read_bytes()
 prior=old.read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));rows=list(csv.DictReader(io.StringIO(guards.read_bytes()[len(prior):].decode()),fieldnames=fields));assert len(rows)==19 and sum(x['omit']=='true'for x in rows)==1 and all(not x['insert_after']for x in rows)
 controls=[]
 for label,select in(('stale-word',lambda x:x['omit']=='false'),('stale-omitted-word',lambda x:x['omit']=='true')):
  bad=[dict(x)for x in rows];row=next(x for x in bad if select(x));row['expected']=hex(int(row['expected'],0)^1);out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(bad);path=r.O/(label+'-guards.csv');path.write_bytes(prior+out.getvalue().encode())
  for kind in('generic','generated'):
   try:emit(kind,path)
   except ValueError:controls.append(kind+'-'+label)
   else:raise AssertionError((kind,label))
 q=dict(function=r.FN,raw_body_words=116,retail_body_words=115,retail_slot_words=115,alignment_words=0,raw_frame=72,retail_frame=72,direct_words=97,guard_rows=19,insertions=0,omissions=1,both_complete_padders_equal=True,independent_original_substitution_whole_owner_every_byte_equal=True,raw_and_padded_neighbors=33,GLOBAL_ASM_references_preserved=2,literal_pools_unchanged=True,negative_controls=controls,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),proposed_guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
