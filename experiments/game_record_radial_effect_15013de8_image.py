"""Two independent whole-image links and a complete no-exclusion prediction."""
from tools.experiments import game_record_radial_effect_15013de8_packet as target_packet
from concurrent.futures import ThreadPoolExecutor
import collections,hashlib,json,shutil,struct
from tools.experiments.game_record_radial_effect_15013de8_link import R, O, B, C, link
from tools.experiments.game_actor_classifier_candidates import sections
from tools.tests.test_game_one_shot_timer_match import canonical_symbols
from tools.experiments.game_actor_state_tick_integration import symbol_rows
from tools.check_game_data_layout import audit_layout
SERIALIZATION_CYCLES=[
 ['D_8009666C','D_800D2394'],
 ['D_80096664','D_800A81A4'],
 ['D_80096660','D_800A81A0','D_80096230'],
 ['D_80096668','D_800A81A8'],
 ['D_80096674','D_8009F644','D_800999C4','D_80096244'],
 ['D_80096670','D_8009F640','D_80096240'],
 ['D_80096678','func_15169A48','D_8009FB18'],
 ['func_150089D0','func_151D8FC8'],
 ['D_8009665C','D_8009622C'],
]
FN='func_15013DE8';ENTRY=0x15013de8;SIZE=436
def prediction(before):
 expected=bytearray(before);all_rows=symbol_rows(before);rows={}
 for name in [n for group in SERIALIZATION_CYCLES for n in group]+[FN]:
  hits=[row for row in all_rows if row[1]==name];assert len(hits)==1,name;rows[name]=hits[0]
 for group in SERIALIZATION_CYCLES:
  entries=[rows[n]for n in group]
  assert all(entries[i+1][0]==entries[i][0]+16 and entries[i+1][3]==entries[i][3]+len(group[i])+1 for i in range(len(group)-1))
  first=entries[0][3];old=b''.join(n.encode()+b'\0'for n in group);assert before[first:first+len(old)]==old
  order=group[1:]+group[:1];replacement=b''.join(n.encode()+b'\0'for n in order);assert len(old)==len(replacement);expected[first:first+len(old)]=replacement
  string_base=first-entries[0][2][0];position=first
  for slot,name in zip(entries,order):
   fields=(position-string_base,*rows[name][2][1:]);struct.pack_into('>IIIBBH',expected,slot[0],*fields);position+=len(name)+1
 offset,name,fields,string=rows[FN];assert fields[1:3]==(ENTRY,12);struct.pack_into('>I',expected,offset+8,SIZE)
 h=struct.unpack_from('>16sHHIIIIIHHHHHH',before);headers=[struct.unpack_from('>10I',before,h[6]+i*h[11])for i in range(h[12])];section=headers[fields[-1]];code_offset=section[4]+ENTRY-section[3]
 original=(O/'original-function.bin').read_bytes();assert len(original)==SIZE;expected[code_offset:code_offset+SIZE]=original
 return bytes(expected)
def main():
 target_packet.prepare()
 assert json.loads((O/'replay-owner.json').read_bytes())['independent_original_ASM_reference_equal']
 reference_owner=O/'replay-independent-original-owner/src/game_40490.c.o';reference_owner.parent.mkdir(parents=True,exist_ok=True);shutil.copyfile(O/'replay-independent-original-owner.o',reference_owner)
 with ThreadPoolExecutor(max_workers=2)as pool:
  jobs=[pool.submit(link,'replay-reference-image',reference_owner),pool.submit(link,'replay-proposed-image',O/'replay-qualified-make/src/game_40490.c.o')];results=[f.result()for f in jobs]
 reference,selected=results[0][0],results[1][0];assert reference.read_bytes()==selected.read_bytes()
 before=(B/'conker/build/conker.us.elf').read_bytes();after=selected.read_bytes();assert len(before)==len(after)
 oldsec,newsec=sections(B/'conker/build/conker.us.elf'),sections(selected);assert set(oldsec)==set(newsec)
 changed=[n for n in oldsec if oldsec[n]!=newsec[n]];assert set(changed)=={'.game','.symtab','.strtab'},changed
 assert collections.Counter(oldsec['.strtab'][1].split(b'\0'))==collections.Counter(newsec['.strtab'][1].split(b'\0'))
 game_start=oldsec['.game'][0];lo=ENTRY-game_start;delta=[i for i,(a,b)in enumerate(zip(oldsec['.game'][1],newsec['.game'][1]))if a!=b];assert delta and all(lo<=i<lo+SIZE for i in delta)
 old,new=canonical_symbols(before),canonical_symbols(after);removed=list((old-new).elements());added=list((new-old).elements());assert len(removed)==len(added)==1 and removed[0][0]==added[0][0]==FN
 assert removed[0][1:3]==(ENTRY,12)and added[0][1:3]==(ENTRY,SIZE)
 expected=prediction(before);assert expected==after,'Complete byte prediction differs; no metadata masks or exclusions are permitted'
 (O/'replay-strict-predicted-image.elf').write_bytes(expected);protected=audit_layout(selected,C);assert protected['exact']
 q=dict(independent_original_ASM_complete_reference_equal=True,actual_private_GNU_Make_owner=True,whole_image_exclusions=0,changed_bytes=sum(a!=b for a,b in zip(before,after)),target_code_changed_bytes=len(delta),changed_ELF_sections=changed,target_size_and_explicit_serialization_cycles_only=True,symbol_serialization_cycles=SERIALIZATION_CYCLES,named_definition_changes=dict(removed=removed,added=added),all_other_named_definitions_addresses_extents_and_string_multiplicities_preserved=True,exported_definition_count=32,protected_data=protected,links=[dict(label=p.stem,exit=0,command=args)for p,args in results],predicted_ELF_sha256=hashlib.sha256(after).hexdigest(),source_installed=target_packet.installed(),matching_credit=0)
 (O/'replay-private-image.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
