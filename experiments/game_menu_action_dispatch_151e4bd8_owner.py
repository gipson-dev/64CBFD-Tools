"""Normalize only the proved register/schedule relation; audit both full padders."""
import csv,io,json,re,struct,subprocess
from tools.experiments import game_menu_action_dispatch_151e4bd8_compile as r
from tools.experiments import game_menu_action_dispatch_151e4bd8_block as proof
from tools import pad_generated_object as pg,pad_c_object as pc
def assemble(text,label):
 p=r.O/(label+'.s');obj=p.with_suffix('.o');p.write_text(text);q=subprocess.run(['mips-linux-gnu-as','-EB','-mtune=vr4300','-march=vr4300','-mabi=32','-I','conker/include','-o',str(obj),str(p)],cwd=r.R,capture_output=True,text=True);assert q.returncode==0 and not(q.stdout or q.stderr),q.stderr;return obj
def normalize(data,refs,rows):
 words=list(struct.unpack('>123I',data));bindings={k:list(v) for k,v in refs.items()};dec=lambda s:[] if s in ('','-') else [tuple(x.split(':',1)) for x in s.split(';')]
 for row in rows:
  off=int(row['offset'],0);assert words[off//4]==int(row['expected'],0) and bindings.get(off,[])==dec(row['expected_relocations']);words[off//4]=int(row['replacement'],0);v=dec(row['replacement_relocations'])
  if v:bindings[off]=v
  else:bindings.pop(off,None)
 return struct.pack('>123I',*words),bindings
def main():
 report=json.loads((r.O/'block-proof.json').read_bytes());assert report['symbolic_executions']==25600 and len(report['effective_controls'])==6
 raw,truth,syms=proof.streams();body=re.sub(r'\bjlabel\s+(\S+)',r'\1:',(r.O/'original-target-body.s').read_text());original=assemble('.include "macro.inc"\n.set noat\n.set noreorder\n.set gp=64\n.section .text,"ax"\n.type func_151E4BD8,@function\n'+body+'\n.size func_151E4BD8,.-func_151E4BD8\n','original-target')
 rb,rr=r.payload(r.O/'selected-owner.o',r.FN);ob,orr=r.payload(original,r.FN);assert tuple(r.bound_blob(ob,orr,syms))==truth
 rows=[];enc=lambda x:';'.join(k+':'+n for k,n in x) or '-'
 for i,(a,b) in enumerate(zip(struct.unpack('>123I',rb),struct.unpack('>123I',ob))):
  ar,br=rr.get(i*4,[]),orr.get(i*4,[])
  if a==b and ar==br:continue
  rows.append(dict(filename='generated_20AE20',function=r.FN,offset=hex(i*4),expected=f'0x{a:08X}',replacement=f'0x{b:08X}',expected_relocations=enc(ar),replacement_relocations=enc(br),note='Restore proved menu-action register carriers and independent address/constant schedule',insert_after='',insert_after_relocations='',omit='false'))
 assert len(rows)==42;assert normalize(rb,rr,rows)==(ob,orr)
 base=r.B/'conker/retail_word_patches.us.csv';old=base.read_bytes();fields=next(csv.reader(io.StringIO(old.decode())));assert not [x for x in csv.DictReader(io.StringIO(old.decode())) if x['function']==r.FN];s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(rows);(r.O/'guard-additions.csv').write_text(s.getvalue());manifest=r.O/'proposed-guards.csv';manifest.write_bytes(old+s.getvalue().encode())
 def emit(kind,patches,override=None):
  if kind=='generated':return pg.emit_padded_assembly(r.O/'selected-owner.o',r.B/'conker/asm/20AE20.s',filename='generated_20AE20',word_patches_path=patches,function_objects=override,rodata_symbol='jtbl_800AB994')
  return pc.emit_padded_assembly(r.O/'selected-owner.o',r.B/'conker/retail_layout.us.txt','generated_20AE20',word_patches_path=patches,function_objects=override,rodata_symbol='jtbl_800AB994')
 outputs={}
 for kind in ('generated','generic'):
  a=assemble(emit(kind,manifest),'selected-'+kind+'-owner');b=assemble(emit(kind,base,{r.FN:original}),'independent-'+kind+'-owner');assert a.read_bytes()==b.read_bytes();assert r.payload(a,r.FN)==(ob,orr);assert r.same_functions(r.O/'before-padded-owner.o',a,{r.FN})==59 and r.normalized_pools(r.O/'before-padded-owner.o')==r.normalized_pools(a);outputs[kind]=a
 a=pg.parse_object(outputs['generated']);b=pg.parse_object(outputs['generic']);assert a[0]==b[0] and a[2]==b[2] and r.same_functions(outputs['generated'],outputs['generic'],set())==60
 start,_,_,labels=pg.parse_retail_slice(r.B/'conker/asm/20AE20.s');declared=[(addr-start,n) for addr,names in labels.items() for n in names];stripped=(r.O/'selected-generated-owner.s').read_text()
 for offset,name in declared:exact=f'.globl {name}\n{name}:\n';assert stripped.count(exact)==1;stripped=stripped.replace(exact,'')
 stripped=stripped.replace('C-compiled functions padded to retail layout from 20AE20.s.','C-compiled functions re-spaced using retail_layout.us.txt.')
 zero_runs=[]
 def merge(match):
  sizes=[int(x,16) for x in re.findall(r'\.space 0x([0-9A-F]+), 0\n',match[0])];zero_runs.append(sizes);return f'.space 0x{sum(sizes):X}, 0\n'
 stripped=re.sub(r'(?:\.space 0x[0-9A-F]+, 0\n){2,}',merge,stripped)
 assert stripped==(r.O/'selected-generic-owner.s').read_text()
 controls=[]
 for label in ('stale-expected','wrong-replacement','missing-row','wrong-relocation'):
  bad=[dict(x) for x in rows]
  if label=='stale-expected':bad[0]['expected']=hex(int(bad[0]['expected'],0)^1)
  elif label=='wrong-replacement':bad[0]['replacement']=hex(int(bad[0]['replacement'],0)^1)
  elif label=='missing-row':bad.pop(0)
  else:
   row=next(x for x in bad if x['replacement_relocations']!='-');row['replacement_relocations']=row['replacement_relocations'].split(':',1)[0]+':D_800E0A90'
  s=io.StringIO(newline='');csv.DictWriter(s,fieldnames=fields,lineterminator='\n').writerows(bad);p=r.O/(label+'-guards.csv');p.write_bytes(old+s.getvalue().encode())
  for kind in outputs:
   try:a=assemble(emit(kind,p),label+'-'+kind+'-owner');assert a.read_bytes()!=outputs[kind].read_bytes()
   except ValueError:pass
   controls.append(kind+'-'+label)
 q=dict(function=r.FN,raw_words=123,retail_words=123,frame=32,guard_rows=42,replacements=42,insertions=0,omissions=0,aligned_equal_words=81,both_complete_padders_text_and_relocations_equal=True,independent_original_substitution_whole_owner_equal=True,generic_missing_interior_labels=declared,split_zero_padding_runs=zero_runs,generic_label_and_zero_padding_boundary_completely_accounted=True,raw_and_padded_neighbors_preserved=59,pools_unchanged=True,negative_controls=controls,source_SHA256=r.sha(r.O/'selected-source.c'),raw_owner_SHA256=r.sha(r.O/'selected-owner.o'),padded_owner_SHA256=r.sha(outputs['generated']),proposed_guard_SHA256=r.sha(manifest),source_installed=False,matching_credit=0)
 (r.O/'pad-screen.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps({k:v for k,v in q.items() if k!='generic_missing_interior_labels'}),flush=True)
if __name__=='__main__':main()
