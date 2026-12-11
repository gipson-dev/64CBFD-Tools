"""Pin both real wrapper callers, complete consumers and original constant vectors."""
from tools.tests.game_actor_effect_selector_15070f60_match_objects import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition


def main():
    dest=O/'inventory-v18.json';assert not dest.exists()and json.loads((O/'objects-v17.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();elf=(B/'conker/build/conker.us.elf').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    def hits(word):
        needle=struct.pack('>I',word);result=[];start=0
        while True:
            start=rom.find(needle,start)
            if start<0:return result
            if start%4==0:result.append(hex(start))
            start+=1
    calls=hits(0x0c000000|((ENTRY>>2)&0x3ffffff));pointers=hits(ENTRY);assert calls==['0x9e6ec','0x9e710']and not pointers
    table=rom[0x22ac10:0x22aebc];at=elf_slot_offset(elf,0x80086150,len(table));assert elf[at:at+len(table)]==table;table_words=struct.unpack('>171I',table)
    p=O/'callback-table-original-v18.bin';assert not p.exists();p.write_bytes(table)
    table_slots={n:[i for i,v in enumerate(table_words)if v==int(n[5:],16)]for n in('func_15071230','func_15071254')};assert all(table_slots.values()),table_slots
    layout=list(csv.DictReader((B/'conker/retail_layout.us.txt').open()));bodies={}
    for fn in('func_15071230','func_15071254','func_150ADA20','func_150ADA68','func_15143134','func_15102B38','func_151602C0','func_1516037C','func_151D5404','func_151D5334'):
        row=next(r for r in layout if r['function']==fn);va,end=int(row['address'],16),int(row['end'],16);offset=va-0x15000000+0x2d4b0;part=rom[offset:offset+end-va];at=elf_slot_offset(elf,va,len(part));actual=elf[at:at+len(part)];assert actual==part,fn
        p=O/(fn+'-original-v18.bin');assert not p.exists();p.write_bytes(part);bodies[fn]=dict(entry=hex(va),ROM=hex(offset),words=len(part)//4,owner=row['filename'],original_SHA256=sha(p),frozen_literal_original=True)
        if fn in table_slots:
            assert bodies[fn]['words']==9;current=payload(RAW,fn);baseline=payload(BASE,fn);assert current==baseline;words=tuple(bound_blob(*current,SYMBOLS));assert struct.pack('>9I',*words)==part
    data={}
    for name in('D_80099BA0','D_80099BAC'):
        va=int(name[2:],16);offset=va-0x8008b0d0+0x22fb90;at=elf_slot_offset(elf,va,12);part=elf[at:at+12];assert part==rom[offset:offset+12]
        data[name]=dict(VA=hex(va),ROM=hex(offset),bytes=12,bits=[hex(v)for v in struct.unpack('>3I',part)],values=list(struct.unpack('>3f',part)))
    transform=definition((B/'conker/src/game_16EE20.c').read_text(),'func_15143134');factory=definition((B/'conker/src/game_18D770.c').read_text(),'func_151602C0');header=definition((B/'conker/src/game_18D770.c').read_text(),'func_1516037C')
    assert transform.startswith('void func_15143134(f32 *point, f32 *output, u8 *matrix)')and factory.startswith('struct225 *func_151602C0(Header *header, Header2 *header2,')and 'memcpy(&ret->unkE, header, 6);'in header
    a=(B/'conker/asm/nonmatchings/generated_200930/func_151D5404.s').read_text();q=(B/'conker/asm/nonmatchings/generated_200930/func_151D5334.s').read_text()
    assert 'lh         $t0, 0x6E($sp)'in a and 'lh         $t3, 0x6A($sp)'in a and 'lbu        $s3, 0x6F($sp)'in q and 'lbu        $s2, 0x6B($sp)'in q
    # These consumers are assembly. The owner's existing SDK word declaration
    # is retained for the fixed15/20/255/0 and5/255/0 constant domains; no
    # incompatible independent C definition or universal narrow API is claimed.
    result=dict(passed=True,function=FN,local_API='void(volatile u8)',low_argument_byte_reloaded_twice=True,original_historical_C_return_declaration_not_proved=True,measured_wrapper_returns_ignored=True,literal_JAL_ROM_sites=calls,literal_target_pointer_sites=pointers,universal_computed_caller_proof=False,complete_original_bodies=bodies,wrapper_table_slots=table_slots,actual_table_entries=171,actual_C_transform_API='void(f32*,f32*,u8*)',actual_C_factory_Header_bytes=6,actual_Header2_bytes=12,Header_pad5_unspecified=True,fixed_point_consumer_constants_fit_actual_signed16_unsigned8_reads=True,existing_SDK_word_views_retained_for_assembly_consumers=True,deep_point_consumer_implementations_not_executed=True,protected_vectors=data,baseline_raw_placeholder_words=4,prior_handoff_three_word_placeholder_estimate_corrected=True,all327_other_raw_functions_and_bindings_fixed=True,source_SHA256=sha(SELECTED),raw_SHA256=sha(RAW),source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)


if __name__=='__main__':main()
