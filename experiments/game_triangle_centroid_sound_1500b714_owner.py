"""Two complete padders, independent original substitution and bad-guard checks."""
import csv,hashlib,io,json,struct,subprocess
from tools.experiments import game_triangle_centroid_sound_1500b714_compile as r
from tools import pad_generated_object as pg,pad_c_object as pc
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(s,label):
 p=r.O/(label+'.s');obj=p.with_suffix('.o');p.write_text(s);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def normalize(data,refs,rows):
 patches={int(x['offset'],0):x for x in rows};out=bytearray();bindings={}
 decode=lambda s:[]if s in('','-')else[tuple(x.split(':',1))for x in s.split(';')]
 for i,w in enumerate(struct.unpack('>119I',data)):
  off=i*4;row=patches.get(off);rr=refs.get(off,[])
  if row:assert w==int(row['expected'],0)and rr==decode(row['expected_relocations']);w=int(row['replacement'],0);rr=decode(row['replacement_relocations'])
  if rr:bindings[len(out)]=rr
  out.extend(struct.pack('>I',w))
  if row and row['insert_after']:
   rr=decode(row['insert_after_relocations'])
   if rr:bindings[len(out)]=rr
   out.extend(struct.pack('>I',int(row['insert_after'],0)))
 return bytes(out),bindings
def main():
 raw=r.O/'selected-owner.o';original=r.O/'original-target.o';base=r.B/'conker/retail_word_patches.us.csv';rows=[x for x in csv.DictReader((r.O/'proposed-guards.csv').open())if x['function']==r.FN];truth,bindings=r.payload(original,r.FN)
 assert len(rows)==75 and sum(bool(x['insert_after'])for x in rows)==1 and all(x['omit']=='false'for x in rows)and normalize(*r.payload(raw,r.FN),rows)==(truth,bindings)
 assert r.same_functions(r.O/'baseline-recipe-owner.o',raw,{r.FN})==81 and r.normalized_pools(r.O/'baseline-recipe-owner.o')==r.normalized_pools(raw)
 def emit(kind,manifest,override=None):
  if kind=='generic':return pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt','game_36680',word_patches_path=manifest,function_objects=override)
  return pg.emit_padded_assembly(raw,r.O/'original-owner-full.s',filename='game_36680',word_patches_path=manifest,function_objects=override)
 outputs=[];controls=[]
 for kind in('generic','generated'):
  obj=assemble(emit(kind,r.O/'proposed-guards.csv'),'selected-'+kind+'-owner');ind=assemble(emit(kind,base,{r.FN:original}),'independent-original-'+kind+'-owner');assert obj.read_bytes()==ind.read_bytes()and r.payload(obj,r.FN)==(truth,bindings)
  assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==81 and r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj);outputs.append(obj)
 assert outputs[0].read_bytes()==outputs[1].read_bytes();fields=next(csv.reader(base.open()))
 for label in('stale-expected','wrong-replacement','missing-row','wrong-binding','missing-insert','wrong-insert'):
  bad=[dict(x)for x in rows]
  if label=='stale-expected':bad[0]['expected']=hex(int(bad[0]['expected'],0)^1)
  elif label=='wrong-replacement':bad[0]['replacement']=hex(int(bad[0]['replacement'],0)^1)
  elif label=='missing-row':bad.pop(0)
  elif label in('missing-insert','wrong-insert'):
   x=next(x for x in bad if x['insert_after']);x['insert_after']=''if label=='missing-insert'else'0x01C03824';x['insert_after_relocations']=''if label=='missing-insert'else'-'
  else:
   data,refs=r.payload(raw,r.FN);off=next(k for k,v in refs.items()if v==[('R_MIPS_26','func_1500AF08')]);w=struct.unpack_from('>I',data,off)[0];x=dict(rows[0],offset=hex(off),expected=hex(w),replacement=hex(w),expected_relocations='R_MIPS_26:func_1500AF08',replacement_relocations='R_MIPS_26:func_1000FA64');bad.append(x)
  s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(bad);manifest=r.O/(label+'-guards.csv');manifest.write_bytes(base.read_bytes()+s.getvalue().encode())
  for kind in('generic','generated'):
   try:obj=assemble(emit(kind,manifest),label+'-'+kind);assert obj.read_bytes()!=outputs[0].read_bytes()
   except ValueError:pass
   controls.append(kind+'-'+label)
 q=dict(function=r.FN,raw_words=119,retail_words=120,slot_words=120,frame=88,guard_rows=75,insertions=1,omissions=0,both_complete_padders_equal=True,independent_original_substitution_whole_owner_equal=True,raw_and_padded_neighbors_preserved=81,literal_pools_unchanged=True,normalized_words_and_bindings_equal_original=True,negative_controls=controls,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),proposed_guard_SHA256=sha(r.O/'proposed-guards.csv'),source_installed=False,matching_credit=0);(r.O/'pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
