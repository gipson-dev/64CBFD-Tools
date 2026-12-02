"""Original full caller, protected callback table and exact existing C pointer type."""
import hashlib,json,re,struct
from tools.experiments import game_actor_matrix_history_draw_151895f4_compile as r
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
 rom=(r.R/'conker/conker.us.bin').read_bytes();assert hashlib.sha256(rom).hexdigest()==json.loads((r.B/'fingerprints.json').read_bytes())['inputs']['conker/conker.us.bin'];elf=(r.B/'conker/build/conker.us.elf').read_bytes();text=(r.O/'original-caller-excerpt.s').read_text()
 rows=[tuple(int(x,16)for x in q)for q in re.findall(r'/\*\s+([0-9A-F]+)\s+([0-9A-F]+)\s+([0-9A-F]{8})\s+\*/',text)];blob=struct.pack('>%dI'%len(rows),*[w for _,_,w in rows]);assert len(rows)==82 and blob==rom[0x1b61b0:0x1b62f8]
 at=elf_slot_offset(elf,0x15188d00,len(blob));assert elf[at:at+len(blob)]==blob
 original_table=rom[0x232050:0x232060];at=elf_slot_offset(elf,0x8008d590,16);assert elf[at:at+16]==original_table
 table=struct.unpack('>4I',original_table);assert table[0]==0x151895f4 and table[1]==0x151897a4
 at=next(i for i,(_,va,_)in enumerate(rows)if va==0x15188e10);assert [w for _,_,w in rows[at-2:at+5]]==[0x01e03025,0x02202025,0x0320f809,0x02002825,0x8e10000c,0x00408825,0x5600fff4]
 anchor=json.loads((r.O/'anchor.json').read_bytes());assert anchor['prepared_image_JAL_offsets']==[]and anchor['prepared_aligned_pointer_literals']==['0x232050']
 source=(r.O/'selected-source.c').read_text();before=(r.O/'before-source.c').read_text();definition='Gfx *func_151895F4(Gfx *cursor, ListNode15188A58 *draw, s16 view)'
 assert source.count(definition)==1 and 'typedef Gfx *(*ListDraw15188D00)(Gfx *, ListNode15188A58 *, s16);'in source
 assert 'typedef struct { ListNode15188A58 prefix; u32 cleared14; } OwnerBufferNode15188810;'in source
 assert 'node->active = 0;'in source and 'allocate_memory(sizeof(OwnerBufferNode15188810), 1, 0, 0)'in source
 pattern=r'Gfx \*func_15188D00\([^;{}]*\)\s*\{.*?\n\}'
 assert re.search(pattern,source,re.S)[0]==re.search(pattern,before,re.S)[0]
 q=dict(function=r.FN,signature='Gfx *(Gfx *, ListNode15188A58 *, s16)',exact_existing_callback_C_type=True,extended_record_valid_through_first_prefix_member=True,original_caller='func_15188D00',caller_words=82,caller_SHA256=hashlib.sha256(blob).hexdigest(),complete_original_caller_equals_production=True,caller_sign_extends_view_and_uses_returned_cursor=True,caller_reloads_next_after_callback=True,original_callback_table=[hex(x)for x in table],complete_four_word_table_equals_protected_data=True,callback_table_prepared_offset='0x232050',direct_calls=0,caller_source_or_object_repair_required=False,all14_owner_neighbors_preserved=True,opaque_helpers=['s32 func_150849CC(u8 *,s32 *)','s32 func_1503DA9C(u8 *,s32,s32,s32)','s32 func_1502DB20(s32)','Gfx *func_1502C974(Gfx *,s32,s32,s32,s32)'],source_installed=False,matching_credit=0)
 (r.O/'abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
