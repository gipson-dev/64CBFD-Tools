"""Normal C whole-owner padding equals an independent original-ASM override."""
import csv,hashlib,io,json,subprocess
from tools.experiments import game_actor_slot_link_clearer_15060d54_compile as r
from tools.experiments import game_actor_slot_link_clearer_15060d54_packet as target_packet
from tools import pad_c_object as pc
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(text,label):
 label="replay-"+label
 src=r.O/(label+'.s');obj=src.with_suffix('.o');src.write_text(text)
 q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(src)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def main():
 target_packet.prepare()
 raw=r.O/'selected-owner.o';before=r.O/'baseline-recipe-owner.o';assert r.same_functions(before,raw,{r.FN})==88 and r.normalized_pools(before)==r.normalized_pools(raw)
 proof=json.loads((r.O/'replay-guard-proof.json').read_bytes());assert proof['normalization_proved']and proof['guard_rows']==31 and proof['insertions']==3
 layout=r.B/'conker/retail_layout.us.txt';old=r.B/'conker/retail_word_patches.us.csv';guards=r.O/'replay-proposed-guards.csv'
 def emit(manifest=guards,override=None):return pc.emit_padded_assembly(raw,layout,'game_83300',word_patches_path=manifest,function_objects=override)
 actual=assemble(emit(),'selected-generic-owner');independent=assemble(emit(old,{r.FN:r.O/'replay-original-target.o'}),'independent-original-generic-owner')
 assert actual.read_bytes()==independent.read_bytes()and r.payload(actual,r.FN)==r.payload(r.O/'replay-original-target.o',r.FN)
 assert r.same_functions(r.O/'before-owner.o',actual,{r.FN})==88 and r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(actual)
 prior=old.read_bytes();fields=next(csv.reader(io.StringIO(prior.decode())));rows=list(csv.DictReader(io.StringIO(guards.read_bytes()[len(prior):].decode()),fieldnames=fields));assert len(rows)==31 and sum(bool(x['insert_after'])for x in rows)==3 and all(x['omit']=='false'for x in rows)
 controls=[]
 for label,key in(('stale-word','expected'),('stale-insert','insert_after')):
  bad=[dict(x)for x in rows];row=next(x for x in bad if x[key]);row[key]=hex(int(row[key],0)^1);out=io.StringIO(newline='');csv.DictWriter(out,fieldnames=fields,lineterminator='\n').writerows(bad);path=r.O/(label+'-guards.csv');path.write_bytes(prior+out.getvalue().encode())
  if key=='expected':
   try:emit(path)
   except ValueError:controls.append(label)
   else:raise AssertionError(label)
  else:
   obj=assemble(emit(path),'wrong-insertion-owner');assert obj.read_bytes()!=independent.read_bytes();controls.append(label)
 q=dict(function=r.FN,raw_body_words=114,retail_body_words=117,retail_slot_words=117,alignment_words=0,raw_frame=0,retail_frame=0,direct_words=83,guard_rows=31,insertions=3,omissions=0,normal_C_padder_qualified=True,independent_original_substitution_whole_owner_every_byte_equal=True,raw_and_padded_neighbors=88,literal_pools_unchanged=True,negative_controls=controls,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(actual),proposed_guard_SHA256=sha(guards),source_installed=target_packet.installed(),matching_credit=0)
 (r.O/'replay-pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
