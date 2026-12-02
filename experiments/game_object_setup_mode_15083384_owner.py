"""Derive only the proved delay-load clone; exercise both complete padders."""
import csv,hashlib,io,json,re,struct,subprocess
from tools.experiments import game_object_setup_mode_15083384_compile as r
from tools.experiments import game_object_setup_mode_15083384_block as proof
from tools import pad_generated_object as pg,pad_c_object as pc
def assemble(text,label):
 p=r.O/(label+'.s');p.write_text(text);obj=p.with_suffix('.o');q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def normalize(data,refs,rows):
 patches={int(x['offset'],0):x for x in rows};out=bytearray();bindings={};decode=lambda s:[] if s in ('','-') else [tuple(x.split(':',1)) for x in s.split(';')]
 for i,w in enumerate(struct.unpack('>'+str(len(data)//4)+'I',data)):
  off=4*i;rr=refs.get(off,[]);row=patches.get(off)
  if row:assert w==int(row['expected'],0) and rr==decode(row['expected_relocations']);w=int(row['replacement'],0);rr=decode(row['replacement_relocations'])
  if rr:bindings[len(out)]=rr
  out.extend(struct.pack('>I',w))
  if row and row['insert_after']:
   rr=decode(row['insert_after_relocations'])
   if rr:bindings[len(out)]=rr
   out.extend(struct.pack('>I',int(row['insert_after'],0)))
 return bytes(out),bindings
def main():
 raw,truth,table,retail,syms=proof.streams();q=proof.compare(raw,truth,table,retail);assert (r.O/'block-proof.json').exists()
 header='.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_15083384,@function\n.set jtbl_8009CD54,jtbl_8009CC40_game+0x114\n'
 body=re.sub(r'\bjlabel\s+(\S+)',r'\1:',(r.O/'original-target-body.s').read_text())
 original=assemble(header+body+'\n.size func_15083384,.-func_15083384\n','original-target')
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(original,r.FN);assert tuple(r.bound_blob(ob,orr,syms))==truth
 # The independent assembly uses the same section-base+0x114 expression as the
 # compiler, preserving the already audited data anchor without address guards.
 for off in (0x20,0x28):assert orr[off]==[('R_MIPS_HI16' if off==0x20 else 'R_MIPS_LO16','jtbl_8009CC40_game')]
 rows=[];enc=lambda x:';'.join(k+':'+n for k,n in x) or '-';rw=struct.unpack('>120I',rb);ow=struct.unpack('>121I',ob)
 for i,w in enumerate(rw):
  j=i+int(i>=56);after=ow[56] if i==55 else None
  # Raw section bindings are rebound by the stock padder, not guard rows.
  if w==ow[j] and after is None:continue
  assert i in (5,15,17,21,24,27,33,49,54,55)
  assert not rr.get(i*4) and not orr.get(j*4)
  rows.append(dict(filename='generated_AEB40',function=r.FN,offset=hex(4*i),expected=f'0x{w:08X}',replacement=f'0x{ow[j]:08X}',expected_relocations='-',replacement_relocations='-',note='Restore proved setup-mode delay-load clone and crossing branch distances',insert_after='' if after is None else f'0x{after:08X}',insert_after_relocations='',omit='false'))
 assert len(rows)==10 and sum(bool(x['insert_after']) for x in rows)==1
 base=r.B/'conker/retail_word_patches.us.csv';old=base.read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));assert not [x for x in csv.DictReader(io.StringIO(old.decode())) if x['function']==r.FN]
 s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'guard-additions.csv').write_text(s.getvalue());manifest=r.O/'proposed-guards.csv';manifest.write_bytes(old+s.getvalue().encode())
 nb,nr=normalize(rb,rr,rows);assert tuple(r.bound_blob(nb,nr,syms))==truth
 def emit(kind,patches,override=None):
  if kind=='generic':return pc.emit_padded_assembly(r.O/'selected-owner.o',r.B/'conker/retail_layout.us.txt','generated_AEB40',word_patches_path=patches,function_objects=override,rodata_symbol='jtbl_8009CC40_game')
  return pg.emit_padded_assembly(r.O/'selected-owner.o',r.B/'conker/asm/AEB40.s',filename='generated_AEB40',word_patches_path=patches,function_objects=override,rodata_symbol='jtbl_8009CC40_game')
 outputs=[]
 for kind in ('generated','generic'):
  a=assemble(emit(kind,manifest),'selected-'+kind+'-owner');b=assemble(emit(kind,base,{r.FN:original}),'independent-'+kind+'-owner');assert a.read_bytes()==b.read_bytes()
  data,refs=r.payload(a,r.FN);assert tuple(r.bound_blob(data,refs,syms))==truth
  assert r.same_functions(r.O/'before-padded-owner.o',a,{r.FN})==30 and r.normalized_pools(r.O/'before-padded-owner.o')==r.normalized_pools(a)
  outputs.append(a)
 assert r.same_functions(outputs[0],outputs[1],set())==31
 a=pg.parse_object(outputs[0]);b=pg.parse_object(outputs[1]);assert a[0]==b[0] and a[2]==b[2]
 # The generic layout manifest has no interior jump-label vocabulary. Account
 # for that API boundary explicitly rather than calling the objects identical.
 start,_,_,labels=pg.parse_retail_slice(r.B/'conker/asm/AEB40.s')
 declared=[(addr-start,name) for addr,names in labels.items() for name in names]
 stripped=(r.O/'selected-generated-owner.s').read_text()
 for offset,name in declared:
  exact=f'.globl {name}\n{name}:\n';assert stripped.count(exact)==1;stripped=stripped.replace(exact,'')
 stripped=stripped.replace('C-compiled functions padded to retail layout from AEB40.s.','C-compiled functions re-spaced using retail_layout.us.txt.')
 assert stripped==(r.O/'selected-generic-owner.s').read_text()
 correct=dict(zip(('generated','generic'),outputs));controls=[]
 for label in ('stale-expected','wrong-replacement','missing-row','missing-clone','wrong-clone'):
  bad=[dict(x) for x in rows]
  if label=='stale-expected':bad[0]['expected']=hex(int(bad[0]['expected'],0)^1)
  elif label=='wrong-replacement':bad[0]['replacement']=hex(int(bad[0]['replacement'],0)^1)
  elif label=='missing-row':bad.pop(0)
  else:bad[-1]['insert_after']='' if label=='missing-clone' else hex(int(bad[-1]['insert_after'],0)^1)
  s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(bad);p=r.O/(label+'-guards.csv');p.write_bytes(old+s.getvalue().encode())
  for kind in ('generated','generic'):
   try:a=assemble(emit(kind,p),label+'-'+kind+'-owner');assert a.read_bytes()!=correct[kind].read_bytes()
   except ValueError:pass
   controls.append(kind+'-'+label)
 q.update(function=r.FN,raw_words=120,retail_words=121,guard_rows=10,replacements=10,insertions=1,omissions=0,aligned_equal_words=110,both_complete_padders_text_and_relocations_equal=True,padder_objects_identical=False,generic_missing_interior_labels=declared,generic_label_boundary_completely_accounted=True,independent_original_substitution_whole_owner_equal=True,raw_and_padded_neighbors_preserved=30,padded_pools_unchanged=True,negative_controls=controls,original_assembly_table_base_addend='jtbl_8009CC40_game+0x114',source_SHA256=r.sha(r.O/'selected-source.c'),raw_owner_SHA256=r.sha(r.O/'selected-owner.o'),padded_owner_SHA256=r.sha(outputs[0]),proposed_guard_SHA256=r.sha(manifest),source_installed=False,matching_credit=0)
 (r.O/'pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
