"""Both owner padders, independent original substitution and insertion controls."""
import csv,hashlib,io,json,struct,subprocess
from tools.experiments import game_animated_quad_placement_15171d4c_compile as r
from tools import pad_generated_object as pg,pad_c_object as pc
from tools.experiments.game_height_interpolation_151155c0_match import restore_labels
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(s,label):
 p=r.O/(label+'.s');obj=p.with_suffix('.o');p.write_text(s);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def decode(s):return []if s in('', '-')else[tuple(x.split(':',1))for x in s.split(';')]
def normalize(data,refs,rows):
 patches={int(x['offset'],0):x for x in rows};out=bytearray();bindings={}
 for i,w in enumerate(struct.unpack('>109I',data)):
  at=i*4;row=patches.get(at);rr=refs.get(at,[])
  if row:
   assert w==int(row['expected'],0)and rr==decode(row['expected_relocations']);w=int(row['replacement'],0);rr=decode(row['replacement_relocations'])
  if rr:bindings[len(out)]=rr
  out.extend(struct.pack('>I',w))
  if row and row['insert_after']:
   inserted=decode(row['insert_after_relocations'])
   if inserted:bindings[len(out)]=inserted
   out.extend(struct.pack('>I',int(row['insert_after'],0)))
 return bytes(out),bindings
def main():
 raw=r.O/'selected-owner.o';original=r.O/'original-target.o';assembly=r.O/'original-owner.s';data,refs=r.payload(raw,r.FN);truth,bindings=r.payload(original,r.FN);base=r.B/'conker/retail_word_patches.us.csv';proof=json.loads((r.O/'guard-proof.json').read_bytes());rows=[x for x in csv.DictReader((r.O/'proposed-guards.csv').open())if x['function']==r.FN]
 assert len(rows)==proof['guard_rows']and sum(bool(x['insert_after'])for x in rows)==1 and normalize(data,refs,rows)==(truth,bindings)
 assert proof['complete_four_path_symbolic_relation']and r.same_functions(r.O/'baseline-recipe-owner.o',raw,{r.FN})==6 and r.normalized_pools(r.O/'baseline-recipe-owner.o')==r.normalized_pools(raw)
 assert(r.O/'proposed-guards.csv').read_bytes().startswith(base.read_bytes());outputs=[];controls=[]
 def emit(kind,manifest,override=None):
  if kind=='generic':return restore_labels(pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt','generated_19F150',word_patches_path=manifest,function_objects=override),assembly)
  return pg.emit_padded_assembly(raw,assembly,filename='generated_19F150',word_patches_path=manifest,function_objects=override)
 for kind in('generic','generated'):
  obj=assemble(emit(kind,r.O/'proposed-guards.csv'),'selected-'+kind+'-owner');ind=assemble(emit(kind,base,{r.FN:original}),'independent-original-'+kind+'-owner');assert obj.read_bytes()==ind.read_bytes()and r.payload(obj,r.FN)==(truth,bindings)
  assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==6 and r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj);outputs.append(obj)
 assert outputs[0].read_bytes()==outputs[1].read_bytes()
 fields=next(csv.reader(base.open()))
 for label in('stale-expected','missing-NOP','wrong-inserted-word'):
  bad=[dict(x)for x in rows]
  if label=='stale-expected':bad[0]['expected']=hex(int(bad[0]['expected'],0)^1)
  else:
   p=next(x for x in bad if x['insert_after']);p['insert_after']=''if label=='missing-NOP'else'0x24020001';p['insert_after_relocations']='-'if p['insert_after']else''
  s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(bad);manifest=r.O/(label+'-guards.csv');manifest.write_bytes(base.read_bytes()+s.getvalue().encode())
  for kind in('generic','generated'):
   try:
    obj=assemble(emit(kind,manifest),label+'-'+kind)
    assert obj.read_bytes()!=outputs[0].read_bytes()
   except ValueError:pass
   controls.append(kind+'-'+label)
 q=dict(function=r.FN,raw_words=109,retail_words=110,slot_words=110,raw_frame=48,retail_frame=48,guard_rows=len(rows),insertions=1,omissions=0,both_complete_padders_equal=True,independent_original_substitution_whole_owner_equal=True,all6_raw_and_padded_neighbors_unchanged=True,literal_pools_unchanged=True,normalized_words_and_relocation_bindings_equal_original=True,negative_controls=controls,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),proposed_guard_SHA256=sha(r.O/'proposed-guards.csv'),source_installed=False,matching_credit=0)
 (r.O/'pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
