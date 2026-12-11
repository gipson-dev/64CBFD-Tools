"""Pin real callback table, callers, typed providers and constant-vector extents."""
from tools.tests.game_callback_effect_pair_15070d24_match_objects import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
SELECTED=O/'candidate-v16.c';RAW=O/'candidate-v16-owner.o'

def main():
    dest=O/'inventory-v17.json';assert not dest.exists()and json.loads((O/'objects-v15.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    def hits(word):
        needle=struct.pack('>I',word);out=[];at=0
        while True:
            at=rom.find(needle,at)
            if at<0:return out
            if at%4==0:out.append(hex(at))
            at+=1
    jals=hits(0x0c000000|((ENTRY>>2)&0x3ffffff));pointers=hits(ENTRY);assert not jals and pointers==['0x22ad40']
    table=rom[0x22ac10:0x22aebc];assert len(table)==171*4 and struct.unpack_from('>I',table,76*4)[0]==ENTRY
    at=elf_slot_offset(elf,0x80086150,len(table));assert elf[at:at+len(table)]==table
    p=O/'callback-table-original-v17.bin';assert not p.exists();p.write_bytes(table)
    layout=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));bodies={}
    for fn in('func_15071D38','func_1507B884','func_15070224','func_150718E4','func_15071A64','func_150ADA20','func_150ADA68','func_15143134','func_15102B38','func_151602C0','func_1516037C'):
        rows=[r for r in layout if r['function']==fn];assert len(rows)==1;row=rows[0];va,end=int(row['address'],16),int(row['end'],16);offset=va-0x15000000+0x2d4b0;part=rom[offset:offset+end-va];at=elf_slot_offset(elf,va,len(part));actual=elf[at:at+len(part)]
        p=O/(fn+'-original-v17.bin');assert not p.exists();p.write_bytes(part)
        bodies[fn]=dict(entry=hex(va),ROM=hex(offset),words=len(part)//4,owner=row['filename'],original_SHA256=sha(p),frozen_literal_original=actual==part)
    data={}
    for name,size in(('D_80099B88',12),('D_80099B94',12),('D_80099BBC',12),('D_800A5480',12),('D_80099F2C',4)):
        va=int(name[2:],16);offset=va-0x8008b0d0+0x22fb90;at=elf_slot_offset(elf,va,size);part=elf[at:at+size];assert part==rom[offset:offset+size]
        data[name]=dict(VA=hex(va),ROM=hex(offset),bytes=size,bits=[hex(v)for v in struct.unpack('>%dI'%(size//4),part)],values=list(struct.unpack('>%df'%(size//4),part)))
    # Actual C definitions are authoritative for the two C provider interfaces;
    # the legacy owner's pointer/integer transform declaration is rejected.
    transform=definition((B/'conker/src/game_16EE20.c').read_text(),'func_15143134');factory=definition((B/'conker/src/game_18D770.c').read_text(),'func_151602C0');header=definition((B/'conker/src/game_18D770.c').read_text(),'func_1516037C')
    assert transform.startswith('void func_15143134(f32 *point, f32 *output, u8 *matrix)')and factory.startswith('struct225 *func_151602C0(Header *header, Header2 *header2,')and 'memcpy(&ret->unkE, header, 6);'in header
    result=dict(passed=True,function=FN,actual_API='void(s32)',SDK_table='void(*D_80086150[])(s32)',actual_table_entries=171,table_index=76,literal_JAL_sites=jals,literal_pointer_sites=pointers,universal_indirect_caller_proof=False,complete_original_bodies=bodies,protected_data=data,actual_transform_C_API='void(f32*,f32*,u8*)',actual_factory_C_API='struct225*(Header*,Header2*,s32,s32,s32,s32,u8,u8,s32,u8,s32)',actual_header_copy_bytes=6,actual_Header_bytes=6,actual_Header2_bytes=12,Header_padding_byte5_unspecified=True,typed_factory_neighbor='func_15070224',typed_matrix_neighbors=['func_150718E4','func_15071A64'],new_root_compatible_transform_point_array_union=True,all328_raw_functions_and_bindings_equal_to_previous_runtime_qualified_candidate=True,full_original_root143_words=True,source_SHA256=sha(SELECTED),raw_SHA256=sha(RAW),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
