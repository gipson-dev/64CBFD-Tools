"""Both complete padders versus independent original replacement in frozen old raw owner."""
import csv,hashlib,io,json,subprocess
from tools.experiments import game_accumulator_burst_1515b21c_compile as r
from tools.experiments import game_accumulator_burst_1515b21c_packet as target_packet
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
from tools import check_accumulator_burst_1515b21c_pool as pool_checker
from tools.experiments import game_accumulator_burst_1515b21c_pool as pool_screen
OWNER='generated_188440';sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
 src=r.O/(label+'.s');obj=src.with_suffix('.o');src.write_text(text)
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=r.R,capture_output=True,text=True)
 assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 target_packet.prepare()
 raw=r.O/'selected-owner.o';before=r.O/'baseline-recipe-owner.o';guards=r.O/'replay-proposed-guards.csv';old=r.B/'conker/retail_word_patches.us.csv';asm=r.O/'original-owner.s'
 pool_screen.neighbor_audit();pool_checker.verify(raw,r.O/'pool-manifest.json');proof=json.loads((r.O/'replay-guard-proof.json').read_bytes());assert proof['normalization_proved']
 def emit(kind,manifest=guards,reference=False):
  obj=before if reference else raw;override={r.FN:r.O/'replay-original-target.o'}if reference else None
  if kind=='generic':return restore_labels(pc.emit_padded_assembly(obj,r.B/'conker/retail_layout.us.txt',OWNER,word_patches_path=manifest,function_objects=override),asm)
  return pg.emit_padded_assembly(obj,asm,filename=OWNER,word_patches_path=manifest,function_objects=override)
 outputs=[]
 for kind in('generic','generated'):
  obj=assemble(emit(kind),'replay-burst-selected-'+kind+'-owner');independent=assemble(emit(kind,old,True),'replay-burst-independent-original-'+kind+'-owner')
  assert obj.read_bytes()==independent.read_bytes();assert r.payload(obj,r.FN)==r.payload(r.O/'replay-original-target.o',r.FN)
  assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==11;assert r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj);outputs.append(obj)
 assert outputs[0].read_bytes()==outputs[1].read_bytes()
 rows=list(csv.DictReader(io.StringIO(guards.read_text())));controls=[]
 for name,field in(('stale-new-expected','expected'),('wrong-new-word','replacement')):
  altered=[dict(x)for x in rows];hit=next(x for x in altered if x['function']==r.FN);hit[field]=hex(int(hit[field],0)^1)
  path=r.O/(name+'.csv');s=io.StringIO(newline='');w=csv.DictWriter(s,fieldnames=list(rows[0]),lineterminator='\n');w.writeheader();w.writerows(altered);path.write_text(s.getvalue())
  for kind in('generic','generated'):
   try:bad=assemble(emit(kind,path),'replay-burst-bad-'+name+'-'+kind)
   except ValueError:assert field=='expected';controls.append(kind+'-'+name)
   else:assert field=='replacement'and bad.read_bytes()!=outputs[0].read_bytes();controls.append(kind+'-'+name)
 q=dict(function=r.FN,raw_body_words=246,retail_slot_words=246,guarded_extent_words=246,alignment_words=0,raw_frame=264,retail_frame=264,guard_rows=proof['guard_rows'],insertions=0,omissions=0,both_complete_padders_equal=True,independent_original_substitution_whole_owner_every_byte_equal=True,original_slot_kept_all984_bytes=True,raw_unaffected_neighbors=10,raw_prior_burst_only_five_proved_literal_rebases=True,padded_neighbors=11,padded_literal_pools_unchanged=True,negative_controls=controls,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),proposed_guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-burst-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
