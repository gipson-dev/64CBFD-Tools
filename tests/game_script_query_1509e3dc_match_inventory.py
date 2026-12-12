"""Pin the sole callback entry and complete original variadic caller."""
from tools.experiments.game_script_query_1509e3dc_match import *
from tools.experiments.game_actor_classifier_candidates import sections
import re
def main():
    dest=O/'caller-inventory-v18.json';assert not dest.exists()and json.loads((O/'selection-v13.json').read_bytes())['passed'];elf=(B/'conker/build/conker.us.elf').read_bytes();address,blob=sections(B/'conker/build/conker.us.elf')['.game_data'];needle=struct.pack('>I',0x1509e3dc);hits=[address+i for i in range(0,len(blob)-3,4)if blob[i:i+4]==needle];assert hits==[0x800884d0]
    at=elf_slot_offset(elf,0x80088498,60);table=elf[at:at+60];assert struct.unpack_from('>I',table,56)[0]==0x1509e3dc;(O/'original-callback-table-v18.bin').write_bytes(table)
    p=B/'conker/asm/nonmatchings/game_C8950/func_1509BE40.s';text=p.read_text();rows=[tuple(int(m[i],16)for i in(1,2,3))for m in re.finditer(r'/\* ([0-9A-F]+) ([0-9A-F]+) ([0-9A-F]{8}) \*/',text)];assert len(rows)==92 and rows[0][:2]==(0xc92f0,0x1509be40);original=struct.pack('>92I',*(r[2]for r in rows));rom=(R/'conker/conker.us.bin').read_bytes();assert original==rom[0xc92f0:0xc9460]
    raw,refs=payload(B/'conker/build/src/game_C8950.c.o','func_1509BE40');assert struct.pack('>92I',*bound_blob(raw,refs,SYMBOLS))==original
    (O/'original-caller-func_1509BE40-v18.bin').write_bytes(original);row=dict(passed=True,sole_aligned_game_data_callback=hex(hits[0]),callback_table='D_80088498',table_index=14,callback_type='s32(s32,s32,s32*)',complete_original_caller='func_1509BE40',original_caller_words=92,existing_padded_C_caller_already_byte_exact=True,original_indirect_call='1509BF90',argument_buffer='D_800D2F60',saved_and_restored_argument_count='D_800D3840',callback_table_SHA256=sha(O/'original-callback-table-v18.bin'),caller_SHA256=sha(O/'original-caller-func_1509BE40-v18.bin'),caller_source_SHA256=sha(B/'conker/src/game_C8950.c'),source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
