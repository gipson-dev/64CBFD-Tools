"""Qualify the table-selected void API, field layout and actual provider ABI."""
from tools.experiments.game_actor_distance_trigger_1515fc60_match import *
from tools.tests.game_actor_distance_trigger_1515fc60_match_guest import TABLE_WORDS,SCALE_BITS,ENTRY
import re

def main():
    assert not(O/'fc60-ABI-v28.json').exists();text=(O/'selected-fc60-v35.c').read_text();before=(B/('conker/'+SOURCE)).read_text()
    assert 'void func_1515FC60(u8 *actorArg, u8 *trigger)'in text and 's32 func_1515FC60() {\n    return 0;\n}'in before
    assert 's32 func_1505D024(struct127 *, s32, u16, s32);'in text
    assert 'void func_15136C3C(void *, u8, u8, u8, u8, u8, u8, s32);'in text
    configuration=(O/'provider-inputs-v35/conker/asm/nonmatchings/game_161520/func_15136C3C.s').read_text()
    configuration_words=tuple(int(m[1],16)for m in re.finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',configuration))
    assert len(configuration_words)==197
    configuration_blob=struct.pack('>197I',*configuration_words)
    assert (R/'conker/conker.us.bin').read_bytes()[0x1640ec:0x164400]==configuration_blob
    from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
    # This activation provider is still a C placeholder. Qualify its retail
    # ABI from the original ROM; do not pretend its production slot is restored.
    prior=(B/'conker/build/conker.us.elf').read_bytes();p=elf_slot_offset(prior,0x15136c3c,788)
    provider_body,provider_refs=payload(B/'conker/build/src/game_161520.c.o','func_15136C3C')
    assert len(provider_body)==12 and not provider_refs
    assert prior[p:p+12]==provider_body and prior[p:p+788]!=configuration_blob
    byte_homes={w&65535 for w in configuration_words if w>>26==0x24 and w>>21&31==29}
    assert {0xbf,0xc3,0xc7,0xcb,0xcf,0xd3}<=byte_homes

    assert text.count('func_1505D024((struct127 *)')==5
    assert '#if defined(__sgi)'in text and 'volatile f32 converted = (f32)(s32)value;'in text
    assert 'triggerUnsignedFloat1515FC60'not in parse_object(O/'selected-fc60-v35-owner.o')[1]
    source=(B/'conker/asm/18A8F0.s').read_text();start=source.index('glabel func_1515F270\n');end=source.index('endlabel func_1515F270',start);caller=source[start:end]
    words=tuple(int(m[1],16)for m in re.finditer(r'/\*\s+[0-9A-F]+\s+[0-9A-F]+\s+([0-9A-F]{8})\s+\*/',caller));assert len(words)==18
    call=[i for i,w in enumerate(words)if w>>26==0 and w&63==9];assert call==[12]
    # After JALR the dispatcher only restores RA, pops SP and returns.
    assert words[14:]==(0x8fbf0014,0x27bd0018,0x03e00008,0)
    assert TABLE_WORDS[6]==ENTRY and len(TABLE_WORDS)==12 and SCALE_BITS==0x3c23d70a
    for name in('func_1515F2B8','func_1515FB94','func_1515FBC4','func_1515FC34'):
        assert payload(O/'selected-fc60-v35-owner.o',name)==payload(O/'fc60-before-owner-v8.o',name)
    result=dict(passed=True,function=FN,ABI='void(u8 *actor,u8 *descriptor)',real_dispatcher='func_1515F270',caller_words=18,caller_frame=24,callback_JALR='0x1515F2A0',table='D_8008B090[6], VA0x8008B0A8 ROM0x22FB68',callback_return_value_not_consumed=True,actor_size=0x320,actor_fields={'positionX':0x14,'positionZ':0x1c,'comparisonOffset':0xe4,'condition':0x31c},descriptor_size=32,descriptor_fields={'originX':0,'originZ':4,'thresholdUnits':6,'handlerIndex':24,'scaleUnits':28},gate_disable_byte=0x120,event_third_argument_retail_u16=True,four_existing_event_calls_pointer_annotations_object_unchanged=True,query='Original 14-word handwritten integer max+ceil(min/2) distance helper; A0..A3 integer arguments, V0 integer result',configuration_arguments=8,configuration_unsigned_byte_arguments=6,configuration_void_return=True,configuration_197_word_ABI_source_is_original_ROM=True,production_configuration_provider_remains_C_placeholder=True,remaining_four_activation_providers_opaque=True,native_only_helper_no_N64_function_or_matching_credit=True,layout_or_conversion_denominator_change=False,source_installed=False,matching_credit=0,Claude_calls_attempted=0)
    (O/'fc60-ABI-v28.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result),flush=True)

if __name__=='__main__':main()
