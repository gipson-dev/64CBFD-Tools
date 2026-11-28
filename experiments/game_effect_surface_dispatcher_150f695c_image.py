"""Full selected link versus an independent original-target assembly reference."""
from pathlib import Path
from tools.experiments import game_effect_surface_dispatcher_150f695c_packet as target_packet
import collections,hashlib,json,struct,subprocess,sys
R=target_packet.ROOT;O=target_packet.OUT;B=O/'baseline';C=R/'conker'
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols
from tools.check_game_data_layout import audit_layout
def link(label,owner):
 text=(B/'conker/build/conker.ld').read_text();replacements={'build/src/game/generated_1228D0.c.o':owner,'build/src/game_161520.c.o':O/'interface-owners/game_161520/after/src/game_161520.c.o'}
 for old,new in replacements.items():assert old in text;text=text.replace(old,new.relative_to(C).as_posix())
 script=O/(label+'.ld');script.write_text(text);elf=O/(label+'.elf');q=subprocess.run(['mips-linux-gnu-ld','-T',script.relative_to(C).as_posix(),*['-T'+n for n in('undefined_syms.us.txt','undefined_funcs.us.txt','undefined_syms_auto.txt','undefined_funcs_auto.txt')],'--no-check-sections','--no-warn-mismatch','-o',elf.relative_to(C).as_posix()],cwd=C,capture_output=True,text=True);assert q.returncode==0,q.stderr;return elf
def main():
 target_packet.prepare()
 assert json.loads((O/'private-make.json').read_bytes())['independent_original_ASM_whole_owner_equal']
 assert json.loads((O/'interface-owners.json').read_bytes())['all_complete_padded_objects_equal_frozen']
 reference=link('reference-image',O/'independent-original-owner.o');selected=link('selected-image',O/'make-owner/src/game/generated_1228D0.c.o');assert selected.read_bytes()==reference.read_bytes()
 before=(B/'conker/build/conker.us.elf').read_bytes();after=selected.read_bytes();assert len(before)==len(after);bs,ats=sections(B/'conker/build/conker.us.elf'),sections(selected);assert set(bs)==set(ats)
 changed=[n for n in bs if bs[n]!=ats[n]];assert set(changed)<={'.game','.symtab','.strtab'},changed
 assert collections.Counter(bs['.strtab'][1].split(b'\0'))==collections.Counter(ats['.strtab'][1].split(b'\0'))
 start=0x150f695c-bs['.game'][0];delta=[i for i,(a,b)in enumerate(zip(bs['.game'][1],ats['.game'][1]))if a!=b];assert delta and all(start<=i<start+412 for i in delta)
 old,new=canonical_symbols(before),canonical_symbols(after);removed=list((old-new).elements());added=list((new-old).elements());assert all(x[0]=='func_150F695C'for x in removed+added),(removed,added);assert all(x[1]==0x150f695c and x[2]==412 for x in added)
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',before);headers=[struct.unpack_from('>10I',before,h[6]+i*h[11])for i in range(h[12])];s=headers[h[13]];names=before[s[4]:s[4]+s[5]];ranges=[]
 for sh in headers:
  name=names[sh[0]:].split(b'\0',1)[0].decode()
  if name in('.symtab','.strtab'):ranges.append((sh[4],sh[4]+sh[5]))
  if name=='.game':ranges.append((sh[4]+start,sh[4]+start+412))
 assert all(a==b or any(lo<=i<hi for lo,hi in ranges)for i,(a,b)in enumerate(zip(before,after))),'Unexplained bytes outside target/qualified metadata'
 protected=audit_layout(selected,C);assert protected['exact'];q=dict(independent_original_target_ASM_reference=True,strict_complete_image_equal=True,whole_image_exclusions=0,changed_bytes=sum(a!=b for a,b in zip(before,after)),target_changed_bytes=len(delta),retail_alignment_bytes_preserved=8,changed_ELF_sections=changed,expected_definition_changes=dict(removed=removed,added=added),all_other_named_definitions_addresses_and_extents_preserved=True,string_pool_names_and_multiplicities_preserved=True,all_bytes_outside_target_and_qualified_metadata_preserved=True,provider_complete_object_equal_frozen=True,protected_data_audit=protected,before_sha256=hashlib.sha256(before).hexdigest(),predicted_ELF_sha256=hashlib.sha256(after).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True)
if __name__=='__main__':main()
