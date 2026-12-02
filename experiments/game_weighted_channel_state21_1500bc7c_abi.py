"""Census the sole static callback pointer and its positive-count input domain."""
import hashlib,json,struct
from tools.experiments import game_weighted_channel_state21_1500bc7c_compile as r
from tools.experiments.game_actor_state_tick_integration import elf_slot_offset
def main():
 rom=(r.R/'conker/conker.us.bin').read_bytes();fp=json.loads((r.B/'fingerprints.json').read_bytes());assert hashlib.sha256(rom).hexdigest()==fp['inputs']['conker/conker.us.bin'];elf=(r.B/'conker/build/conker.us.elf').read_bytes();entry=0x1500bc7c
 jal=0x0c000000|((entry>>2)&0x3ffffff);calls=[i for i in range(0,len(rom)-3,4)if struct.unpack_from('>I',rom,i)[0]==jal];ptrs=[i for i in range(0,len(rom)-3,4)if struct.unpack_from('>I',rom,i)[0]==entry];assert not calls and ptrs==[0x2319b4]
 at=elf_slot_offset(elf,0x8008cef4,4);assert struct.unpack_from('>I',elf,at)[0]==entry;at=elf_slot_offset(elf,0x8008cf00,160);pairs=list(struct.iter_unpack('>hh',elf[at:at+160]));counts=sorted({count for fn,count in pairs if fn==5});assert counts==list(range(1,7))
 symbols={n:f[1]for _,n,f,_ in r.symbol_rows(elf)if n};assert symbols['D_800DDBD0']==0x800ddbd0 and symbols['D_800DDBE0']-symbols['D_800DDBD0']==16
 body=rom[0x39370:0x39688];assert len(body)==792;words=struct.unpack('>198I',body)
 def word(va):return words[(va-0x1500bec0)//4]
 assert [word(x)for x in(0x1500bfd8,0x1500bff0,0x1500bff4,0x1500bff8,0x1500bffc,0x1500c000,0x1500c004)]==[0x3c15000f,0x01156824,0x11a0002b,0x00088c02,0x02140019,0x322e000f,0x25d1ffff]
 assert [word(x)for x in(0x1500c05c,0x1500c060,0x1500c064,0x1500c068,0x1500c06c,0x1500c070,0x1500c074,0x1500c078)]==[0x84640002,0x02203025,0xafae0010,0x00005012,0x032ac821,0x8f39ceb8,0x0320f809,0]
 (r.O/'original-caller-func_1500BEC0.bin').write_bytes(body)
 original=(r.O/'original-owner.s').read_text();assert 'AFA20060'in original and '8FA20060'not in original and 'A02EDBD0'in original
 selected=(r.O/'selected-source.c').read_text();assert 'Matching qualification excludes zero.'in selected and 'D_800DDBD0[channel] = 0x21;'in selected and 'return vertexIndex;'in selected
 q=dict(function=r.FN,direct_JAL_sites=0,sole_aligned_pointer_prepared='0x2319b4',sole_aligned_pointer_VA='0x8008cef4',original_caller='func_1500BEC0',caller_words=198,frozen_descriptor_function_index=5,frozen_descriptor_counts=counts,known_caller_channel_range=[0,14],state_object_bytes=16,native_object_domain_channels=[0,15],original_six_word_JALR_transport_verified=True,zero_count_does_not_establish_V0=True,zero_count_C_return_equivalence_claimed=False,contract_inference='All valid frozen descriptor entries selecting callback5 supply counts1..6. The caller channel gate derives0..14. Arbitrary forged indirect calls or corrupted descriptors are outside this inferred contract.',source_installed=False,matching_credit=0)
 (r.O/'caller-contract.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q


caller_main=main
def main():
 q=caller_main()
 import subprocess
 selected=(r.O/'selected-source.c').read_text();before=(r.O/'before-source.c').read_text()
 from tools.experiments import game_weighted_channel_state21_1500bc7c_compile as compile_source
 source,BODY=compile_source.source,compile_source.BODY
 assert source()==selected and 's32 func_1500BC7C();'not in selected
 stub='s32 func_1500AF08() {\n    return 0;\n}'
 assert stub in before and stub in selected and 's32 func_1500AF08();'in selected
 helper=(r.O/'original-owner-inputs/func_1500AF08.s').read_text()
 assert all(x in helper for x in('AFA7003C','87AB0042','87AE0046','8FA70048','93B9004F','8FAE0050'))
 entries=[]
 for opt in('O0','O2','O3'):
  d=subprocess.check_output(['objdump','-d',str(r.O/('native-selected-'+opt))],text=True)
  entry=d.split('<_start>:',1)[1].split('\n\n',1)[0]
  assert 'and' in entry and '$0xfffffff0,%esp'in entry and 'call'in entry and '<run_fixture>'in entry
  entries.append(opt)
 q.update(signature='s32 (s16,u8,s32,s32,s32,const InterpolationPoints36680 *)',original_six_incoming_and_nine_outgoing_words_verified=True,helper_placeholder_and_nonprototype_declaration_preserved=True,source_builder_agrees=True,native_entry_real_aligned_C_call_profiles=entries,zero_count_C_return_equivalence_claimed=False)
 (r.O/'abi-audit.json').write_text(json.dumps(q,indent=2)+'\n');print(json.dumps(q),flush=True);return q
if __name__=='__main__':main()
