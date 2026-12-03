"""Independent before-C/original-ASM link and zero-exclusion whole-ELF predictor."""
from tools.experiments import game_composite_record_preset_150f0a24_match as p
from tools.experiments import game_composite_record_preset_150f0a24_objects as q
import json,struct,hashlib
from collections import Counter,defaultdict,deque
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers,token
from tools.check_game_data_layout import audit_layout
O=p.O;R=p.R;B=p.B;FN=p.FN;ENTRY=0x150f0a24
def link(obj,label):
 text=(B/'conker/build/conker.ld').read_text();old='build/src/game/generated_11C2B0.c.o';assert text.count(old)==1;text=text.replace(old,obj.relative_to(p.C).as_posix());script=O/(label+'.ld');script.write_text(text);elf=O/(label+'.elf')
 p.run(['mips-linux-gnu-ld','-T',script.relative_to(p.C).as_posix(),*['-T'+n for n in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(p.C).as_posix()],log=label+'-link.log');return elf
def predict(before,reference):
 data=(O/'original-target.bin').read_bytes();expected=bytearray(before);at=elf_slot_offset(before,ENTRY,len(data));expected[at:at+len(data)]=data
 syms=[(pos,row) for pos,name,row,_ in symbol_rows(expected) if name==FN];assert len(syms)==1;pos,row=syms[0];assert row[1:3]==(ENTRY,12);struct.pack_into('>I',expected,pos+8,456)
 h,hr=headers(expected),headers(reference);assert h==hr and expected[:52]==reference[:52] and len(expected)==len(reference),'ELF geometry changed'
 oldrows=symbol_rows(expected);newrows=symbol_rows(reference);assert Counter(token(n,v) for _,n,v,_ in oldrows)==Counter(token(n,v) for _,n,v,_ in newrows),'Unexpected named definition change'
 records=defaultdict(deque)
 for _,name,row,_ in oldrows:records[token(name,row)].append(row)
 pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
 for pos,name,row,_ in newrows:
  old=records[token(name,row)].popleft();struct.pack_into('>IIIBBH',expected,pos,row[0],*old[1:]);encoded=name.encode()+b'\0';start=row[0];assert start+len(encoded)<=len(pool)
  for i,value in enumerate(encoded):
   at=start+i;assert not covered[at] or pool[at]==value;pool[at]=value;covered[at]=1
 assert not any(records.values()) and all(covered)
 start=h['.strtab'][4];expected[start:start+len(pool)]=pool;assert expected==reference,'Independent prediction differs'
 moved=[dict(index=i,before=a[1],after=b[1]) for i,(a,b) in enumerate(zip(oldrows,newrows)) if a[1]!=b[1]]
 return bytes(expected),moved
def main():
 asm=q.pc.emit_padded_assembly(O/'before-owner.o',B/'conker/retail_layout.us.txt',q.OWNER,word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects={FN:O/'original-target.o'})
 independent=q.assemble(asm,'independent-before-C-original-ASM');assert independent.read_bytes()==(O/'selected-generated.o').read_bytes()
 reference=link(independent,'independent-reference');before=(B/'conker/build/conker.us.elf').read_bytes();predicted,moved=predict(before,reference.read_bytes());(O/'predicted.elf').write_bytes(predicted)
 actual=link(O/('actual-selected-make/'+p.SRC+'.o'),'actual-candidate');assert actual.read_bytes()==predicted
 oldfunctions={n:(v[1],v[2],before[elf_slot_offset(before,v[1],v[2]):elf_slot_offset(before,v[1],v[2])+v[2]]) for _,n,v,_ in symbol_rows(before) if v[3]&15==2 and v[2] and v[5]!=0}
 # Every named non-target function must keep address, extent and bytes.
 fixed=0
 for _,name,row,_ in symbol_rows(predicted):
  if name not in oldfunctions or name==FN:continue
  va,size,data=oldfunctions[name];assert row[1:3]==(va,size);at=elf_slot_offset(predicted,va,size);assert predicted[at:at+size]==data;fixed+=1
 report=dict(function=FN,reference_uses_frozen_before_C_and_original_ASM=True,complete_reference_owner_equals_selected=True,strict_predicted_ELF_equal=True,predicted_ELF_sha256=p.sha(O/'predicted.elf'),baseline_ELF_sha256=p.sha(B/'conker/build/conker.us.elf'),changed_bytes=sum(a!=b for a,b in zip(before,predicted)),changed_code_bytes=sum(a!=b for a,b in zip((O/'original-target.bin').read_bytes(),before[elf_slot_offset(before,ENTRY,456):elf_slot_offset(before,ENTRY,456)+456])),metadata_moved_records=moved,other_named_functions_fixed=fixed,exclusions=0,protected_data_audit=audit_layout(actual,R/'conker'),source_installed=False,matching_credit=0)
 (O/'image-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({k:v for k,v in report.items() if k!='metadata_moved_records'}),flush=True)
if __name__=='__main__':main()
