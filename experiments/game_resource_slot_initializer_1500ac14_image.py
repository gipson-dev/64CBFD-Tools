"""Independent original-ASM reference and complete selected-header image."""
from pathlib import Path
from tools.experiments import game_resource_slot_initializer_1500ac14_packet as target_packet
import collections,hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols,symbol_rows
from tools.check_game_data_layout import audit_layout
def link(label,main):
 text=(B/'conker/build/conker.ld').read_text();plan=json.loads((O/'header-audit-plan.json').read_bytes())
 replacements={row['target'][len('conker/'):]:O/'header-audit'/row['owner']/'after'/('src/'+row['owner']+'.c.o')for row in plan['owners']}
 replacements.update({'build/src/game_36680.c.o':main,'build/src/game/generated_1A89B0.c.o':O/'make-owners/src/game/generated_1A89B0.c.o','build/src/game_3B920.c.o':O/'make-owners/src/game_3B920.c.o'})
 for old,new in replacements.items():assert old in text,old;text=text.replace(old,new.relative_to(C).as_posix())
 script=O/(label+'.ld');script.write_text(text);elf=O/(label+'.elf')
 q=subprocess.run(['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr
 return elf
def main():
 target_packet.prepare()
 assert json.loads((O/'header-metadata-audit.json').read_bytes())['all206_header_dependents_audited']
 assert json.loads((O/'private-make.json').read_bytes())['independent_whole_owner_original_ASM_reference_equal']
 reference=link('reference-image',O/'independent-original-owner.o');selected=link('selected-image',O/'make-owners/src/game_36680.c.o');assert reference.read_bytes()==selected.read_bytes()
 before=(B/'conker/build/conker.us.elf').read_bytes();after=selected.read_bytes();assert len(before)==len(after)
 bs,ats=sections(B/'conker/build/conker.us.elf'),sections(selected);assert set(bs)==set(ats)
 changed=[n for n in bs if bs[n]!=ats[n]];assert set(changed)<={'.game','.symtab','.strtab'},changed
 assert collections.Counter(bs['.strtab'][1].split(b'\0'))==collections.Counter(ats['.strtab'][1].split(b'\0')),'String pool contains an unexplained name'
 delta=[i for i,(a,b)in enumerate(zip(bs['.game'][1],ats['.game'][1]))if a!=b];start=0x1500ac14-bs['.game'][0];assert delta and all(start<=i<start+368 for i in delta)
 old=canonical_symbols(before);new=canonical_symbols(after);removed=list((old-new).elements());added=list((new-old).elements())
 assert all(x[0]=='func_1500AC14'for x in removed+added),(removed,added)
 assert all(x[1]==0x1500ac14 and x[2]==368 for x in added),added
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',before);headers=[struct.unpack_from('>10I',before,h[6]+i*h[11])for i in range(h[12])];strings=headers[h[13]];names=before[strings[4]:strings[4]+strings[5]]
 ranges=[]
 for s in headers:
  name=names[s[0]:].split(b'\0',1)[0].decode()
  if name in('.symtab','.strtab'):ranges.append((s[4],s[4]+s[5]))
  if name=='.game':ranges.append((s[4]+start,s[4]+start+368))
 assert all(a==b or any(lo<=i<hi for lo,hi in ranges)for i,(a,b)in enumerate(zip(before,after))),'Unexplained image bytes outside target or qualified symbol metadata'
 # Source recovery changes the retail-sized target definition from its old
 # padded placeholder, never another function or global/data symbol.
 q=dict(independent_reference_uses_original_target_ASM=True,independent_whole_owner_reference_equal=True,selected_all206_header_owners_linked=True,all_other_code_data_addresses_and_extents_preserved=True,expected_definition_changes=dict(removed=removed,added=added),symbol_and_string_pool_permutation_qualified=True,no_new_or_lost_symbol_names=True,all_bytes_outside_target_and_qualified_metadata_preserved=True,strict_complete_image_equal=True,whole_image_exclusions=0,changed_bytes=sum(a!=b for a,b in zip(before,after)),target_changed_bytes=len(delta),before_sha256=hashlib.sha256(before).hexdigest(),predicted_ELF_sha256=hashlib.sha256(after).hexdigest(),protected_data_audit=audit_layout(selected,R/'conker'),source_installed=target_packet.installed(),matching_credit=0)
 assert q['protected_data_audit']['exact'];(O/'private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
