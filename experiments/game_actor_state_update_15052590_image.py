"""Three explicit body/extent transitions and a zero-exclusion full-image prediction."""
from tools.experiments import game_actor_state_update_15052590_match as p
from tools.experiments import game_actor_state_update_15052590_objects as q
import json,struct
from collections import Counter,defaultdict,deque
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers,token
from tools.check_game_data_layout import audit_layout
O=p.O;R=p.R;B=p.B
def assembly(name,blob):
 return '.set noat\n.set noreorder\n.text\n.globl '+name+'\n.type '+name+',@function\n'+name+':\n'+''.join(f'.word 0x{word:08X}\n' for word, in struct.iter_unpack('>I',blob))+'.size '+name+',.-'+name+'\n'
def link(objects,label):
 text=(B/'conker/build/conker.ld').read_text()
 for source,obj in objects.items():
  old=source.removeprefix('conker/');assert text.count(old)==1;text=text.replace(old,obj.relative_to(p.C).as_posix())
 script=O/(label+'.ld');script.write_text(text);elf=O/(label+'.elf');q.run(['mips-linux-gnu-ld','-T',script.relative_to(p.C).as_posix(),*['-T'+n for n in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(p.C).as_posix()],log=label+'-link.log');return elf
def main():
 data=(O/'original-target.bin').read_bytes();changes={p.FN:(0x15052590,data), 'func_15054F74':(0x15054f74,bytes.fromhex('afa400000000102503e0000800000000')),'func_1502178C':(0x1502178c,bytes.fromhex('afa40000afa50004afa600080000102503e0000800000000'))};objects={};selected={}
 for label,source,owner,stub in [('owner',p.SRC,'game_77AD0','func_15054F74'),('helper','conker/src/game/generated_49D30.c','generated_49D30','func_1502178C')]:
  stubobject=q.assemble(assembly(stub,changes[stub][1]),'reference-'+stub);override={stub:stubobject}
  if label=='owner':override[p.FN]=O/'original-target.o'
  text=q.pc.emit_padded_assembly(O/('actual-'+label+'-before-raw.o'),B/'conker/retail_layout.us.txt',owner,word_patches_path=B/'conker/retail_word_patches.us.csv',function_objects=override);reference=q.assemble(text,'reference-before-C-original-ABI-'+label);assert reference.read_bytes()==(O/(label+'-selected-generic.o')).read_bytes()
  key='conker/build/'+source.removeprefix('conker/')+'.o';objects[key]=reference;selected[key]=O/('actual-'+label+'-selected-make')/(source.removeprefix('conker/')+'.o')
 caller_key='conker/build/src/game/generated_11FF10.c.o';caller_obj=O/'actual-caller-selected-make/src/game/generated_11FF10.c.o';assert caller_obj.read_bytes()==(B/caller_key).read_bytes();objects[caller_key]=B/caller_key;selected[caller_key]=caller_obj
 reference=link(objects,'independent-reference');actual=link(selected,'actual-candidate');before=(B/'conker/build/conker.us.elf').read_bytes();expected=bytearray(before);changed_code={}
 for name,(va,blob) in changes.items():
  at=elf_slot_offset(before,va,len(blob));changed_code[name]=sum(a!=b for a,b in zip(before[at:at+len(blob)],blob));expected[at:at+len(blob)]=blob;syms=[(pos,row) for pos,n,row,_ in symbol_rows(expected) if n==name];assert len(syms)==1;pos,row=syms[0];assert row[1:3]==(va,12);struct.pack_into('>I',expected,pos+8,len(blob))
 h,hr=headers(expected),headers(reference.read_bytes());ref=reference.read_bytes();assert h==hr and expected[:52]==ref[:52] and len(expected)==len(ref),'ELF geometry changed';old=symbol_rows(expected);new=symbol_rows(ref);assert Counter(token(n,row) for _,n,row,_ in old)==Counter(token(n,row) for _,n,row,_ in new),'Unexpected named definitions'
 records=defaultdict(deque)
 for _,name,row,_ in old:records[token(name,row)].append(row)
 pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
 for pos,name,row,_ in new:
  prior=records[token(name,row)].popleft();struct.pack_into('>IIIBBH',expected,pos,row[0],*prior[1:]);encoded=name.encode()+b'\0';start=row[0];assert start+len(encoded)<=len(pool)
  for i,value in enumerate(encoded):assert not covered[start+i] or pool[start+i]==value;pool[start+i]=value;covered[start+i]=1
 assert not any(records.values()) and all(covered);start=h['.strtab'][4];expected[start:start+len(pool)]=pool;assert expected==ref==actual.read_bytes();(O/'predicted.elf').write_bytes(expected)
 fixed=0;by_name=defaultdict(list)
 for _,name,row,_ in symbol_rows(expected):by_name[name].append(row)
 for _,name,row,_ in symbol_rows(before):
  if name in changes or row[3]&15!=2 or not row[2] or row[5]==0:continue
  hit=by_name[name];assert len(hit)==1 and hit[0][1:3]==row[1:3];va,size=row[1:3];a=elf_slot_offset(before,va,size);b=elf_slot_offset(expected,va,size);assert before[a:a+size]==expected[b:b+size];fixed+=1
 report=dict(function=p.FN,strict_predicted_ELF_equal=True,independent_before_C_original_ASM_and_typed_placeholder_ABI_reference=True,caller_entire_padded_object_unchanged=True,changed_bytes=sum(a!=b for a,b in zip(before,expected)),changed_code_bytes=changed_code,extent_transitions={name:dict(before=12,after=len(blob)) for name,(va,blob) in changes.items()},metadata_permutations=sum(a[1]!=b[1] for a,b in zip(old,new)),other_named_functions_fixed=fixed,protected_data=audit_layout(actual,R/'conker'),predicted_ELF_sha256=p.sha(O/'predicted.elf'),exclusions=0,raw_target_byte_exact=True,guards_added=0,typed_placeholder_matching_credit=0,source_installed=False,matching_credit=0)
 (O/'image-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
