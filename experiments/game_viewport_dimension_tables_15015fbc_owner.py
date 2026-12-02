"""Both complete owner padders, original substitution and CSE insertion controls."""
import csv,hashlib,io,json,struct,subprocess
from tools.experiments import game_viewport_dimension_tables_15015fbc_compile as r
from tools import pad_generated_object as pg,pad_c_object as pc
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def assemble(s,label):
 p=r.O/(label+'.s');obj=p.with_suffix('.o');p.write_text(s);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def decode(s):return []if s in('', '-')else[tuple(x.split(':',1))for x in s.split(';')]
def normalize(data,refs,rows):
 patches={int(x['offset'],0):x for x in rows};out=bytearray();bindings={}
 for i,w in enumerate(struct.unpack('>102I',data)):
  off=i*4;row=patches.get(off);rr=refs.get(off,[])
  if row:assert w==int(row['expected'],0)and rr==decode(row['expected_relocations']);w=int(row['replacement'],0);rr=decode(row['replacement_relocations'])
  if rr:bindings[len(out)]=rr
  out.extend(struct.pack('>I',w))
  if row and row['insert_after']:
   br=decode(row['insert_after_relocations'])
   if br:bindings[len(out)]=br
   out.extend(struct.pack('>I',int(row['insert_after'],0)))
 return bytes(out),bindings
def main():
 raw=r.O/'selected-owner.o';original=r.O/'original-target.o';assembly=r.O/'original-owner-full.s';data,refs=r.payload(raw,r.FN);truth,bindings=r.payload(original,r.FN);base=r.B/'conker/retail_word_patches.us.csv';proof=json.loads((r.O/'guard-proof.json').read_bytes());rows=[x for x in csv.DictReader((r.O/'proposed-guards.csv').open())if x['function']==r.FN]
 assert len(rows)==100 and sum(bool(x['insert_after'])for x in rows)==4 and normalize(data,refs,rows)==(truth,bindings)
 assert proof['all32bit_dimensions_symbolically_equal']and r.same_functions(r.O/'baseline-recipe-owner.o',raw,{r.FN})==1 and r.normalized_pools(r.O/'baseline-recipe-owner.o')==r.normalized_pools(raw)
 assert(r.O/'proposed-guards.csv').read_bytes().startswith(base.read_bytes());outputs=[];controls=[]
 def emit(kind,manifest,override=None):
  if kind=='generic':return pc.emit_padded_assembly(raw,r.B/'conker/retail_layout.us.txt','game_433F0',rodata_symbol='jtbl_800966C0_game',word_patches_path=manifest,function_objects=override)
  return pg.emit_padded_assembly(raw,assembly,filename='game_433F0',rodata_symbol='jtbl_800966C0_game',word_patches_path=manifest,function_objects=override)
 for kind in('generic','generated'):
  obj=assemble(emit(kind,r.O/'proposed-guards.csv'),'selected-'+kind+'-owner');ind=assemble(emit(kind,base,{r.FN:original}),'independent-original-'+kind+'-owner');assert obj.read_bytes()==ind.read_bytes()and r.payload(obj,r.FN)==(truth,bindings)
  assert r.same_functions(r.O/'before-owner.o',obj,{r.FN})==1 and r.normalized_pools(r.O/'before-owner.o')==r.normalized_pools(obj);outputs.append(obj)
 assert outputs[0].read_bytes()==outputs[1].read_bytes()
 fields=next(csv.reader(base.open()))
 for label in('stale-expected','missing-CSE-word','wrong-inserted-word','wrong-inserted-binding'):
  bad=[dict(x)for x in rows]
  if label=='stale-expected':bad[0]['expected']=hex(int(bad[0]['expected'],0)^1)
  else:
   p=next(x for x in bad if x['insert_after'])
   if label=='missing-CSE-word':p['insert_after']='';p['insert_after_relocations']=''
   elif label=='wrong-inserted-word':p['insert_after']='0x24020001';p['insert_after_relocations']='-'
   else:p['insert_after_relocations']='R_MIPS_HI16:D_800BE660'
  s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(bad);manifest=r.O/(label+'-guards.csv');manifest.write_bytes(base.read_bytes()+s.getvalue().encode())
  for kind in('generic','generated'):
   try:obj=assemble(emit(kind,manifest),label+'-'+kind);assert obj.read_bytes()!=outputs[0].read_bytes()
   except ValueError:pass
   controls.append(kind+'-'+label)
 q=dict(function=r.FN,raw_words=102,retail_words=106,slot_words=109,frame=0,guard_rows=100,insertions=4,omissions=0,both_complete_padders_equal=True,independent_original_substitution_whole_owner_equal=True,neighbor_raw_and_padded_unchanged=True,literal_pools_unchanged=True,existing_rodata_anchor_preserved='jtbl_800966C0_game',normalized_words_and_relocation_bindings_equal_original=True,negative_controls=controls,source_SHA256=sha(r.O/'selected-source.c'),raw_owner_SHA256=sha(raw),padded_owner_SHA256=sha(outputs[0]),proposed_guard_SHA256=sha(r.O/'proposed-guards.csv'),source_installed=False,matching_credit=0)
 (r.O/'pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
