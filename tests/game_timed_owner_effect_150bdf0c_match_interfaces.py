"""Capture the actual callback table, complete driver and registering constructor."""
from tools.experiments.game_timed_owner_effect_150bdf0c_match import *
import re

def retain_capture(path,blob):
    if path.exists():
        assert path.read_bytes()==blob,('Prior partial capture drift',path.name)
    else:
        path.write_bytes(blob)

def main():
    dest=O/'interfaces-v12.json';assert not dest.exists()
    inv=json.loads((O/'inventory-v3.json').read_bytes());assert not inv['actual_direct_callers']and inv['exact_word_pointer_literals']==['0x22f0e4']
    image=(B/'conker/build/conker.us.elf').read_bytes();rom=(C/'conker.us.bin').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs']
    assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    asm=(B/'conker/asm/data/22EF80.rodata.s').read_text();block=asm.split('dlabel D_8008A4E8\n',1)[1].split('enddlabel D_8008A4E8',1)[0]
    rows=re.findall(r'/\* ([0-9A-F]+) ([0-9A-F]{8}) ([0-9A-F]{8}) \*/',block)
    assert len(rows)==98
    table=struct.pack('>98I',*(int(w,16)for a,b,w in rows));at=elf_slot_offset(image,0x8008a4e8,len(table))
    assert table==image[at:at+len(table)]==rom[0x22efa8:0x22f130]
    indices=[i for i,v in enumerate(struct.unpack('>98I',table))if v==0x150bdf0c];assert indices==[0x4f]
    path=O/'original-callback-table-v12.bin';retain_capture(path,table)
    layout={r['function']:r for r in csv.DictReader((B/'conker/retail_layout.us.txt').open())};captures={}
    for name in('func_15149264','func_150BDE90','func_15149130'):
        row=layout[name];start,end=int(row['address'],0),int(row['end'],0);delta=0x15000000-0x2d4b0
        blob=rom[start-delta:end-delta];position=elf_slot_offset(image,start,len(blob));words=struct.unpack('>'+str(len(blob)//4)+'I',blob)
        path=O/(name+'-original-v12.bin');retain_capture(path,blob)
        captures[name]=dict(owner=row['filename'],address=hex(start),ROM=hex(start-delta),words=len(words),SHA256=sha(path),
                            current_complete_ELF_slot_equals_original=image[position:position+len(blob)]==blob,
                            direct_call_sites=[dict(index=i,target=hex(((start+4*i+4)&0xf0000000)|((w&0x3ffffff)<<2)))for i,w in enumerate(words)if w>>26==3],
                            indirect_call_indices=[i for i,w in enumerate(words)if w>>26==0 and w&63==9])
    assert captures['func_15149264']['words']==45 and captures['func_150BDE90']['words']==31
    constructor=struct.unpack('>31I',(O/'func_150BDE90-original-v12.bin').read_bytes())
    assert 0x2406004f in constructor and 0x24180008 in constructor and 0xafb80018 in constructor
    assert captures['func_150BDE90']['current_complete_ELF_slot_equals_original']
    descriptor_provider=(B/'conker/src/game/generated_17CAF0.c').read_text()
    opening=descriptor_provider.index('void *func_1515548C(');closing=descriptor_provider.index('\nvoid func_15155564',opening)
    exact=descriptor_provider[opening:closing]
    for fact in('s32 extraBytes, u8 slot, s32 context','extraBytes + 0x70','memcpy(created + 0x10, descriptor, 0x58)','created[0x68] |= (u8)callback;'):
        assert fact in exact,fact
    result=dict(passed=True,root_API_pointer_void_callback_contract_pending_execution=True,
                callback_table=dict(address='0x8008A4E8',ROM='0x22EFA8',entries=98,SHA256=hashlib.sha256(table).hexdigest(),selected_index=79,selected_word_address='0x8008A624'),
                complete_originals=captures,constructor_registers_callback79_and8_byte_owner_payload=True,
                existing_context_owner_at0_timer_at4_context_size8=True,root_context_at_record_plus40=True,
                actual_child_factory_API='void*(u8*descriptor,s32callback,s32*pair,s32pairCount,s32extraBytes,u8slot,s32context)',
                child_descriptor_copied88_bytes_to_plus16=True,child_extra88_allocation_total200_and_payload_copy_to_plus112=True,
                pair_NULL_and_pairCount0_gate_skips_overlap_provider=True,private_descriptor_and_payload_addresses_not_retained_by_actual_factory_or_memcpy=True,
                live_float_rate_scale_bits='40820C4A',live_float_rate_base_bits='4020D4FE',
                all_existing_parent_constructor_and_provider_sources_unchanged_and_uncredited=True,
                complete_callback_guest_liveness_native_and_image_gates_still_required=True,source_installed=False,matching_credit=0)
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
