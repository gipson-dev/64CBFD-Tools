"""Independent original substitution and a literal zero-exclusion image delta."""
import json,struct
from collections import Counter,defaultdict,deque
from tools.experiments import game_sine_particle_stream_151c4820_match as p
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset,symbol_rows
from tools.experiments.game_composite_preset_150b5a3c_image import headers,token
from tools.check_game_data_layout import audit_layout
C=p.R/'conker';KEY='build/src/game/generated_1EF500.c.o';ENTRY=0x151c4820;SIZE=656
def link(obj,label):
 text=(p.B/'conker/build/conker.ld').read_text();assert text.count(KEY)==1;text=text.replace(KEY,obj.relative_to(C).as_posix());script=p.O/(label+'.ld');elf=p.O/(label+'.elf');assert not script.exists()and not elf.exists();script.write_text(text)
 args=['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),*['-T'+n for n in ('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()]
 q=p.subprocess.run(args,cwd=C,capture_output=True,text=True);(p.O/(label+'-link.log')).write_text(q.stdout+q.stderr);assert q.returncode==0,q.stderr[-2000:];return elf
def main():
 assert json.loads((p.O/'actual-Make-screen.json').read_text())['compiler_invocations']==2
 before=(p.B/'conker/build/conker.us.elf').read_bytes();baseline=link(p.B/'conker/build/src/game/generated_1EF500.c.o','independent-baseline');assert baseline.read_bytes()==before
 ref=link(p.O/'screen-original-generated.o','independent-reference');candidate=link(p.O/'screen-selected-generated.o','candidate-link');assert ref.read_bytes()==candidate.read_bytes()
 truth=(p.O/'original-target.bin').read_bytes();assert len(truth)==SIZE
 expected=bytearray(before);at=elf_slot_offset(before,ENTRY,SIZE);code_changes=sum(a!=b for a,b in zip(before[at:at+SIZE],truth));expected[at:at+SIZE]=truth
 found=[(pos,row)for pos,name,row,_ in symbol_rows(before)if name==p.FN];assert len(found)==1 and found[0][1][1:3]==(ENTRY,12);struct.pack_into('>I',expected,found[0][0]+8,SIZE)
 old_headers,new_headers=headers(expected),headers(ref.read_bytes());assert old_headers==new_headers and expected[:52]==ref.read_bytes()[:52]and len(expected)==len(ref.read_bytes())
 old,new=symbol_rows(expected),symbol_rows(ref.read_bytes());assert Counter(token(n,r)for _,n,r,_ in old)==Counter(token(n,r)for _,n,r,_ in new)
 # Derive only closed name/string permutations from original-assembly linkage;
 # preserve every named value/type/extent and all section/header bytes.
 permuted=[(a[1],b[1])for a,b in zip(old,new)if a[1]!=b[1]]
 records=defaultdict(deque)
 for _,name,row,_ in old:records[token(name,row)].append(row)
 pool=bytearray(old_headers['.strtab'][5]);covered=bytearray(len(pool));covered[0]=1
 for pos,name,row,_ in new:
  prior=records[token(name,row)].popleft();struct.pack_into('>IIIBBH',expected,pos,row[0],*prior[1:]);start=row[0];encoded=name.encode()+b'\0';assert start+len(encoded)<=len(pool)
  for i,v in enumerate(encoded):assert not covered[start+i]or pool[start+i]==v;pool[start+i]=v;covered[start+i]=1
 assert not any(records.values())and all(covered);start=old_headers['.strtab'][4];expected[start:start+len(pool)]=pool
 assert expected==ref.read_bytes()==candidate.read_bytes();(p.O/'predicted.elf').write_bytes(expected)
 fixed=0;by_name=defaultdict(list)
 for _,name,row,_ in symbol_rows(expected):by_name[name].append(row)
 for _,name,row,_ in symbol_rows(before):
  if name==p.FN or row[3]&15!=2 or not row[2]or row[5]==0:continue
  hit=by_name[name];assert len(hit)==1 and hit[0][1:3]==row[1:3];va,n=row[1:3];a,b=elf_slot_offset(before,va,n),elf_slot_offset(expected,va,n);assert before[a:a+n]==expected[b:b+n];fixed+=1
 protected=audit_layout(candidate,C);assert protected['exact']and protected['different_bytes']==0
 report=dict(function=p.FN,baseline_link_reproduced=True,independent_before_C_original_ASM_reference=True,strict_predicted_ELF_equal=True,changed_bytes=sum(a!=b for a,b in zip(before,expected)),changed_code_bytes=code_changes,target_extent_before=12,target_extent_after=SIZE,raw_target_byte_exact=False,guards_added=7,insertions=1,omissions=0,metadata_permutations=permuted,other_named_functions_fixed=fixed,protected_data=protected,predicted_ELF_sha256=p.sha(p.O/'predicted.elf'),exclusions=0,source_installed=p.SOURCE_INSTALLED,matching_credit=0)
 (p.O/'image-screen.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps(report),flush=True)
if __name__=='__main__':main()
