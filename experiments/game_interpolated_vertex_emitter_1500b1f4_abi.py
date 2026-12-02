"""Retail callback census, six-word incoming and nine-word outgoing o32 interface."""
import hashlib,json,re,struct
from tools.experiments import game_interpolated_vertex_emitter_1500b1f4_compile as r
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
 rom=(r.R/'conker/conker.us.bin').read_bytes();fp=json.loads((r.B/'fingerprints.json').read_bytes());assert hashlib.sha256(rom).hexdigest()==fp['inputs']['conker/conker.us.bin'];elf=(r.B/'conker/build/conker.us.elf').read_bytes();blob=(r.O/'original-caller-func_1500BEC0.bin').read_bytes();assert len(blob)==792 and blob==rom[0x39370:0x39688]
 # This caller remains a zero-return placeholder in production. Its complete
 # original body and linked callback-table binding are separately verified.
 jal=0x0c000000|((0x1500b1f4>>2)&0x3ffffff);direct=[i for i in range(0,len(rom)-3,4)if struct.unpack_from('>I',rom,i)[0]==jal];pointers=[i for i in range(0,len(rom)-3,4)if struct.unpack_from('>I',rom,i)[0]==0x1500b1f4];assert not direct and pointers==[0x231978]
 at=elf_slot_offset(elf,0x8008ceb8,4);assert struct.unpack_from('>I',elf,at)[0]==0x1500b1f4
 coef=elf_slot_offset(elf,0x8008cf00,160);pairs=list(struct.iter_unpack('>hh',elf[coef:coef+160]));counts=sorted({count for fn,count in pairs if fn==0});assert counts==[1,2,3,4,6,8]and max(counts)<=12
 words=struct.unpack('>198I',blob);at=(0x1500c05c-0x1500bec0)//4;assert words[at:at+8]==(0x84640002,0x02203025,0xafae0010,0x00005012,0x032ac821,0x8f39ceb8,0x0320f809,0)
 target=(r.O/'original-owner.s').read_text();helper=(r.O/'original-owner-inputs/func_1500AF08.s').read_text();assert all(x in target for x in('AFA40050','AFA50054','30B700FF','8FB30060','8FB20064','AFB30020','AFB7001C','AFAE0018'))
 assert all(x in helper for x in('AFA7003C','87AB0042','87AE0046','8FA70048','93B9004F','8FAE0050'))
 before=(r.O/'before-source.c').read_text();selected=(r.O/'selected-source.c').read_text();stub='s32 func_1500AF08() {\n    return 0;\n}';assert stub in before and stub in selected and 's32 func_1500AF08();'in selected
 # Removing the exact target source addition reconstructs the original owner.
 from tools.experiments import game_interpolated_vertex_emitter_1500b1f4_compile as compile_source
 source,BODY=compile_source.source,compile_source.BODY
 assert source()==selected and 's32 func_1500B1F4();'not in selected and 'Non-matching C placeholders for asm/nonmatchings/game_36680/func_1500B1F4.s'not in selected
 q=dict(function=r.FN,signature='s32 (s16 count,u8 flags,s32 channel,s32 texture,s32 vertexIndex,const InterpolationPoints36680 *points)',direct_JAL_sites=0,callback_pointer_prepared_offset='0x231978',callback_pointer_VA='0x8008ceb8',original_caller='func_1500BEC0',original_caller_words=198,caller_still_unrecovered_in_production=True,actual_JALR_and_delay_slot_verified=True,original_callback_six_words_and_used_V0_result=True,original_publisher_nine_physical_words_verified=True,helper_uses_low16_coordinates_and_low8_flags=True,helper_placeholder_and_nonprototype_declaration_preserved=True,helper_prototype_repair_deferred=True,ABI_types_preserve_original_default_promotions=True,source_installed=False,matching_credit=0,scope='Original callback instruction window qualifies argument transport; unrecovered caller and publisher are not restored or credited. Valid ordinary points and count0..12 follow the fixed weight-table extent; this is an object-domain requirement, not an assertion that every possible dispatcher value is valid.')
 q['frozen_dispatch_table_fn0_counts']=counts;q['actual_callback_counts_fit_weight_extent']=True
 (r.O/'abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
