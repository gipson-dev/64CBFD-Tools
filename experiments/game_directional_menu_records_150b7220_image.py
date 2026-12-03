"""Zero-exclusion image prediction from frozen C plus independent original ASM."""
from tools.experiments import game_directional_menu_records_150b7220_match as p
from tools.experiments import game_directional_menu_records_150b7220_objects as q
import json,struct
from collections import Counter,defaultdict,deque
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers,token
from tools.check_game_data_layout import audit_layout
def link(obj,label,caller=None):
 key='build/src/game/generated_E4070.c.o';text=(p.B/'conker/build/conker.ld').read_text();assert text.count(key)==1;text=text.replace(key,obj.relative_to(p.C).as_posix());
 if caller is not None:
  key='build/src/game_36680.c.o';assert text.count(key)==1;text=text.replace(key,caller.relative_to(p.C).as_posix())
 script=p.O/(label+'.ld');script.write_text(text);elf=p.O/(label+'.elf');q.run(['mips-linux-gnu-ld','-T',script.relative_to(p.C).as_posix(),*['-T'+n for n in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(p.C).as_posix()],log=label+'-link.log');return elf
def main():
 baseline_link=link(p.B/'conker/build/src/game/generated_E4070.c.o','independent-baseline');assert baseline_link.read_bytes()==(p.B/'conker/build/conker.us.elf').read_bytes()
 original=q.assemble(q.emit('generated',p.O/'actual-before-raw.o',p.B/'conker/retail_word_patches.us.csv',{p.FN:p.O/'original-target.o'}),'independent-before-C-original-ASM');assert original.read_bytes()==(p.O/'selected-generic.o').read_bytes();reference=link(original,'independent-reference');actual=link(p.O/'actual-selected-make/src/game/generated_E4070.c.o','actual-candidate');before=(p.B/'conker/build/conker.us.elf').read_bytes();expected=bytearray(before);data=(p.O/'original-target.bin').read_bytes();at=elf_slot_offset(before,0x150B7220,464);changed_code=sum(a!=b for a,b in zip(before[at:at+464],data));expected[at:at+464]=data;hits=[(pos,row) for pos,n,row,_ in symbol_rows(expected) if n==p.FN];assert len(hits)==1;pos,row=hits[0];assert row[1]==0x150B7220;old_extent=row[2];struct.pack_into('>I',expected,pos+8,464)
 ref=reference.read_bytes();h,hr=headers(expected),headers(ref);assert h==hr and expected[:52]==ref[:52] and len(expected)==len(ref);old=symbol_rows(expected);new=symbol_rows(ref);assert Counter(token(n,r) for _,n,r,_ in old)==Counter(token(n,r) for _,n,r,_ in new);records=defaultdict(deque)
 for _,name,row,_ in old:records[token(name,row)].append(row)
 pool=bytearray(h['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
 for pos,name,row,_ in new:
  prior=records[token(name,row)].popleft();struct.pack_into('>IIIBBH',expected,pos,row[0],*prior[1:]);encoded=name.encode()+b'\0';start=row[0];assert start+len(encoded)<=len(pool)
  for i,v in enumerate(encoded):assert not covered[start+i] or pool[start+i]==v;pool[start+i]=v;covered[start+i]=1
 assert not any(records.values()) and all(covered);start=h['.strtab'][4];expected[start:start+len(pool)]=pool;assert expected==ref==actual.read_bytes();(p.O/'predicted.elf').write_bytes(expected);by_name=defaultdict(list);fixed=0
 for _,name,row,_ in symbol_rows(expected):by_name[name].append(row)
 for _,name,row,_ in symbol_rows(before):
  if name==p.FN or row[3]&15!=2 or not row[2] or row[5]==0:continue
  hit=by_name[name];assert len(hit)==1 and hit[0][1:3]==row[1:3];va,size=row[1:3];a=elf_slot_offset(before,va,size);b=elf_slot_offset(expected,va,size);assert before[a:a+size]==expected[b:b+size];fixed+=1
 report=dict(function=p.FN,strict_predicted_ELF_equal=True,independent_before_C_original_ASM_reference=True,changed_bytes=sum(a!=b for a,b in zip(before,expected)),changed_code_bytes=changed_code,target_extent_before=old_extent,target_extent_after=464,metadata_permutations=sum(a[1]!=b[1] for a,b in zip(old,new)),other_named_functions_fixed=fixed,protected_data=audit_layout(actual,p.R/'conker'),predicted_ELF_sha256=p.sha(p.O/'predicted.elf'),exclusions=0,raw_target_byte_exact=False,caller_source_unmodified=True,guards_added=106,insertions=0,omissions=0,source_installed=False,matching_credit=0);(p.O/'image-qualification.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
