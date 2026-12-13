"""Pin the complete original caller, script wrappers, smoother and data contracts."""
from tools.experiments.game_view_channels_150e1860_match import *

def main():
    dest=O/'interface-v12.json';assert not dest.exists()
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();pins=[]
    for name,entry,at,words,tail in (
        ('func_15130230',0x15130230,0x15D6E0,17,12),
        ('func_1509BE40',0x1509BE40,0xC92F0,92,0),
        ('func_1509BFB0',0x1509BFB0,0xC9460,92,0),
        ('func_150495B0',0x150495B0,0x76A60,54,0),
    ):
        data=rom[at:at+words*4];p=elf_slot_offset(elf,entry,words*4+tail)
        assert elf[p:p+words*4+tail]==data+bytes(tail),name
        (O/('original-'+name+'-v12.bin')).write_bytes(data)
        pins.append(dict(function=name,VA=hex(entry),ROM=hex(at),words=words,tail_bytes=tail,SHA256=hashlib.sha256(data).hexdigest(),original_and_current_literal_equal=True))
    table=rom[0x22E130:0x22E1C0];p=elf_slot_offset(elf,0x80089670,144)
    assert elf[p:p+144]==table and struct.unpack_from('>I',table,35*4)[0]==0x150E1860
    (O/'original-callback-table-v12.bin').write_bytes(table)
    arrays={n:SYMBOLS[n]for n in('D_80088990','D_800889A0','D_800889B0','D_800889C0','D_800889D0','D_800889E0')}
    assert list(arrays.values())==list(range(0x80088990,0x800889F0,16))
    for i in range(5):assert arrays[list(arrays)[i]]+16==arrays[list(arrays)[i+1]]
    start=elf_slot_offset(elf,0x80088990,80);(O/'original-channel-data-v12.bin').write_bytes(elf[start:start+80])
    assert not[c for c in csv.DictReader((B/'conker/retail_word_patches.us.csv').open())if c['filename']==OWNER]
    row=dict(passed=True,function=FN,API='void(struct108 *)',view_size=0x9A0,flags_offset=0x84,timestep_offset=0x7B4,provider_signatures={'func_1509BE40':'s32(s32,...)','func_1509BFB0':'void(s32,s32,s32,...)','func_150495B0':'void(f32*,f32,f32*,f32,f32,f32)'},original_current_code_pins=pins,callback_table_entries=36,callback_index=35,pointer_ROM='0x22E1BC',pointer_VA='0x800896FC',return_value_ignored_by_original_caller=True,arrays=arrays,legal_end_expression='&D_800889D0[4]',end_symbol_relation=arrays['D_800889D0']+16==arrays['D_800889E0'],smoother_calls_use_O32_integer_and_stack_float_slots=True,native_array_objects_need_no_physical_adjacency=True,source_installed=False,new_matching_credit=0)
    dest.write_text(json.dumps(row,indent=2)+'\n');print(json.dumps(row),flush=True)

if __name__=='__main__':main()
