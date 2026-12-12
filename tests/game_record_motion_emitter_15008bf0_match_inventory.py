"""Bind the complete dispatcher and its actual table to ROM and the frozen ELF."""
from tools.experiments.game_record_motion_emitter_15008bf0_match import *
import re
def main():
    dest=O/'parent-v9.json';assert not dest.exists()
    rom=(R/'conker/conker.us.bin').read_bytes();calls=[];literals=[];jal=0x0C000000|((0x15008BF0&0x0FFFFFFF)>>2)
    for i,(w,)in enumerate(struct.iter_unpack('>I',rom)):
        if w==jal:calls.append(4*i)
        if w==0x15008BF0:literals.append(4*i)
    assert calls==[]and literals==[0x2279E4]
    (O/'caller-inventory-v7.json').write_text(json.dumps(dict(passed=True,all_aligned_direct_JAL_ROM_offsets=calls,all_aligned_function_pointer_ROM_offsets=literals,source_installed=False,new_matching_credit=0),indent=2)+'\n')
    rom=(R/'conker/conker.us.bin').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    data=(B/'conker/build/conker.us.elf').read_bytes();parent=rom[0x40E1C:0x40E5C];assert len(parent)==64
    at=elf_slot_offset(data,0x1501396C,64);assert data[at:at+64]==parent
    table=rom[0x22798C:0x2279E8];assert len(table)==23*4
    at=elf_slot_offset(data,0x80082ECC,len(table));assert data[at:at+len(table)]==table
    values=struct.unpack('>23I',table);assert values[22]==0x15008BF0 and values.count(0x15008BF0)==1
    text=(B/'conker/src/game_40490.c').read_text();a=text.index('s32 func_1501396C(struct16 *arg0) {');b=text.index('\n}',a)+2;body=text[a:b];assert 'arg0->unk17'in body and 'D_80082ECC[idx]'in body and 'return 1;'in body
    (O/'original-parent-v9.bin').write_bytes(parent);(O/'original-table-v9.bin').write_bytes(table);(O/'parent-source-v9.c').write_text(body+'\n')
    row=dict(passed=True,parent='func_1501396C',parent_words=16,parent_VA_start='1501396C',parent_ROM_start='40E1C',parent_SHA256=hashlib.sha256(parent).hexdigest(),parent_C_SHA256=hashlib.sha256(body.encode()).hexdigest(),parent_ROM_equals_current_complete_function=True,table='D_80082ECC',entries=23,selector=22,selector_offset=0x17,Root_argument_count=1,Root_return_ignored=True,parent_return=1,actual_null_selectors=[i for i,w in enumerate(values) if w==0],other_nonzero_callbacks_not_executed_or_converted=True,parent_and_table_unchanged=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)
if __name__=='__main__':main()
