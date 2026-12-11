"""Pin the real registry, complete dispatcher and actual producer layout."""
from tools.experiments.game_attachment_ring_update_1519d240_match import *
from tools.tests.game_owner_attachment_effect_1519d030_match_inventory import definition
import re
SELECTED=O/'candidate-v9.c'
def prefix():
    text=SELECTED.read_text();head=text[:text.index('void func_1519CF70(')]
    a=text.index('typedef struct {\n    OwnerEffectPoint1519D030 position;')
    b=text.index('/* Integrate the active ring',a)
    return head+'\n'+text[a:b]
def main():
    dest=O/'inventory-v12.json';assert not dest.exists()and json.loads((O/'objects-v11.json').read_bytes())['passed']
    rom=(R/'conker/conker.us.bin').read_bytes();pins=json.loads((B/'fingerprints.json').read_bytes())['inputs'];assert hashlib.sha256(rom).hexdigest()==pins['conker/conker.us.bin']
    needle=struct.pack('>I',0x1519d240);call=struct.pack('>I',0x0c000000|((0x1519d240>>2)&0x3ffffff))
    def hits(value):
        result=[];at=rom.find(value)
        while at!=-1:
            if at%4==0:result.append(at)
            at=rom.find(value,at+1)
        return result
    assert hits(needle)==[0x22eccc]and not hits(call)
    registry=(B/'conker/asm/data/22ECC0.rodata.s').read_text();assert '22ECCC 8008A20C 1519D240'in registry
    provider=(B/'conker/src/game/generated_174BF0.c').read_text();assert 'extern s32 (*D_8008A200[])(u8 *);'in provider
    parent=definition(provider,'func_15147740');assert 'D_8008A200[first](actor) == 0'in parent
    factory=definition(provider,'func_15147A80');assert 'created->position[0] = 0.0f;'in factory and 'created->position[1] = 0.0f;'in factory and 'created->position[2] = 0.0f;'in factory
    a=provider.index('typedef struct { s32 words[9]; } EffectOptional15147A80;');b=provider.index('void *func_15167A68(',a);header=provider[a:b];assert 'f32 position[3];'in header
    out=O/'inventory-v12';out.mkdir();elf=(B/'conker/build/conker.us.elf').read_bytes();records=[]
    for name,owner,address,already in((FN,'1CA420',0x1519d240,False),('func_15147740','174BF0',0x15147740,True),('func_15147A80','174BF0',0x15147a80,True),('func_1519D030','1CA420',0x1519d030,True)):
        assembly=(B/f'conker/asm/{owner}.s').read_text();fragment=assembly.split('glabel '+name+'\n',1)[1].split('endlabel '+name,1)[0]
        rows=re.findall(r'/\*\s*([0-9A-Fa-f]+)\s+([0-9A-Fa-f]{8})\s+([0-9A-Fa-f]{8})\s*\*/',fragment);data=struct.pack('>'+str(len(rows))+'I',*(int(r[2],16)for r in rows));off=int(rows[0][0],16)
        assert int(rows[0][1],16)==address and data==rom[off:off+len(data)]
        if already:at=elf_slot_offset(elf,address,len(data));assert elf[at:at+len(data)]==data,name
        (out/(name+'.bin')).write_bytes(data);records.append(dict(name=name,entry=hex(address),ROM=hex(off),words=len(rows),SHA256=hashlib.sha256(data).hexdigest(),current_literal_original=already))
    assert records[0]['words']==133 and records[1]['words']==100 and records[2]['words']==115 and records[3]['words']==132
    # Read actual known constructor presets through the linked data segment.
    at=elf_slot_offset(elf,0x800a8b80,5*64)
    preset_counts=[struct.unpack_from('>i',elf,at+i*64+12)[0]for i in(0,3,4)]
    result=dict(passed=True,function=FN,root_API='s32(u8*)',root_words=133,root_frame=8,selected_SHA256=sha(SELECTED),raw_SHA256=sha(O/'candidate-v9-owner.o'),literal_ROM_JAL_sites=[],literal_ROM_pointer_words=['0x22ECCC'],computed_callers_not_excluded=True,registry='D_8008A200[3]',registry_address='0x8008A20C',actual_registry_API='s32(*)(u8*)',actual_dispatcher='func_15147740',actual_dispatcher_words=100,return_zero_causes_expiration=True,actual_factory_header_position='f32[3]',factory_header_position_offset=84,particle_stride=36,payload_offset=152,entry_storage_pointer_offset=148,signed_count_head_tail_offsets=[44,45,46],capacity_byte_offset=37,preset_counts_at_confirmed_constructor_indices=dict(zip(('0','3','4'),preset_counts)),original_programs=records,source_installed=False,matching_credit=0,goal_status='active')
    dest.write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)
if __name__=='__main__':main()
