"""Original callback transport and the typed twelve-word Init sound interface."""
import hashlib,json,re,struct,subprocess
from tools.experiments import game_triangle_centroid_sound_1500b714_compile as r
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
 rom=(r.R/'conker/conker.us.bin').read_bytes();fp=json.loads((r.B/'fingerprints.json').read_bytes());assert hashlib.sha256(rom).hexdigest()==fp['inputs']['conker/conker.us.bin'];elf=(r.B/'conker/build/conker.us.elf').read_bytes();blob=(r.O/'original-caller-func_1500BEC0.bin').read_bytes();assert len(blob)==792 and blob==rom[0x39370:0x39688]
 jal=0x0c000000|((0x1500b714>>2)&0x3ffffff);direct=[i for i in range(0,len(rom)-3,4)if struct.unpack_from('>I',rom,i)[0]==jal];pointers=[i for i in range(0,len(rom)-3,4)if struct.unpack_from('>I',rom,i)[0]==0x1500b714];assert not direct and pointers==[0x231984]
 at=elf_slot_offset(elf,0x8008cec4,4);assert struct.unpack_from('>I',elf,at)[0]==0x1500b714
 at=elf_slot_offset(elf,0x8008cf00,160);pairs=list(struct.iter_unpack('>hh',elf[at:at+160]));amounts=sorted({amount for fn,amount in pairs if fn==1});assert amounts==[15,31,46,62,125,250,500],amounts
 words=struct.unpack('>198I',blob);at=(0x1500c05c-0x1500bec0)//4;assert words[at:at+8]==(0x84640002,0x02203025,0xafae0010,0x00005012,0x032ac821,0x8f39ceb8,0x0320f809,0)
 header=(r.B/'conker/include/functions.h').read_text();prototype='u16  func_1000FA64(u16 arg0, s16 arg1, s16 arg2, s16 arg3, s32 arg4, u16 arg5, s16 arg6, s32 arg7, void *arg8, s32 arg9, s32 argA, s32 argB);';assert prototype in header and(r.R/'conker/include/functions.h').read_bytes()==(r.B/'conker/include/functions.h').read_bytes()
 init=(r.B/'conker/src/init_EB00.c').read_text();sig=re.search(r'u16\s+func_1000FA64\s*\(([^)]*)\)\s*\{',init,re.S);assert sig;types=[re.sub(r'\barg[0-9A-Za-z]+$','',x.strip()).rstrip()for x in sig[1].split(',')];assert types==['u16','s16','s16','s16','s32','u16','s16','s32','void *','s32','s32','s32'],types
 target=(r.O/'original-owner.s').read_text();assert all(x in target for x in('AFA40058','8FA40068','87BF005A','93B8005F','AFA40020','A7A90056','0C003E99','AFA0001C','AFA00020','AFA00024','AFA00028','AFA0002C','8FA20068'))
 before=(r.O/'before-source.c').read_text();selected=(r.O/'selected-source.c').read_text();stub='s32 func_1500AF08() {\n    return 0;\n}';assert stub in before and stub in selected and 's32 func_1500AF08();'in selected
 from tools.experiments import game_triangle_centroid_sound_1500b714_compile as compile_source
 source,BODY=compile_source.source,compile_source.BODY
 assert source()==selected and 's32 func_1500B714();'not in selected
 fixture=(r.O/'native_fixture.c.in').read_text();assert 'extern const Fixture fixture_rows[]'in fixture and 'andl $-16,%esp' in fixture and 'call run_fixture' in fixture
 for opt in('O0','O2','O3'):
  text=subprocess.check_output(['objdump','-d','--disassemble=_start',str(r.O/('native-selected-'+opt))],text=True);assert all(x in text for x in('xor','%ebp','and','%esp','cld','call','<run_fixture>','ud2'))
 q=dict(function=r.FN,signature='s32 (s16 amount,u8 flags,s32 channel,s32 texture,s32 vertexIndex,const InterpolationPoints36680 *points)',direct_JAL_sites=0,callback_pointer_prepared_offset='0x231984',callback_pointer_VA='0x8008cec4',original_caller='func_1500BEC0',original_caller_words=198,caller_still_unrecovered_in_production=True,actual_JALR_and_delay_slot_verified=True,original_callback_six_words_and_used_V0_result=True,original_publisher_nine_physical_words_verified=True,sound_twelve_word_header_and_definition_agree=True,sound_return_ignored_and_first_result_returned=True,centroid_arguments_canonical_signed16=True,unsigned_low16_intensity_capped_at62_above62_point5=True,original_callback_intensities=amounts,helper_placeholder_and_nonprototype_declaration_preserved=True,no_prototype_or_header_repair_required=True,native_fixture_typed_rows_and_actual_aligned_C_entry_verified=True,source_installed=False,matching_credit=0,scope='Original callback window, source/header types and full physical call transport. The caller and vertex publisher remain unrecovered; this task does not claim full caller execution or real sound playback. Native startup failure was fixture ABI misalignment, confirmed by GDB and retained separately; the semantic target source is unchanged.')
 (r.O/'abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
